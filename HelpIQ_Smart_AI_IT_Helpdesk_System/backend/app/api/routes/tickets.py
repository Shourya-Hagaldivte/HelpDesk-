
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException, Query, status

from app.db.mongodb import get_database
from app.schemas.ticket import TicketCreateRequest, TicketResponse, TicketStatusUpdateRequest
from app.services.ai import ai_service
from app.services.datasets import get_employee, get_sla_target
from app.services.priority import compute_priority
from app.services.routing import compute_routing
from app.services.websocket_manager import manager
from app.utils.serializers import serialize_ticket

router = APIRouter(tags=["Tickets"])


async def _generate_ticket_id() -> str:
    db = get_database()
    live_count = await db.tickets.count_documents({"source": "live"})
    return f"HLP-{live_count + 10001}"


async def _enrich_ticket_with_suggestions(document: dict[str, Any]) -> dict[str, Any]:
    if document.get("suggested_resolution_steps"):
        return document

    suggestions, suggestion_source = await ai_service.generate_resolution_steps(document)
    document["suggested_resolution_steps"] = suggestions.steps
    document["suggestion_source"] = suggestion_source
    document["updated_at"] = datetime.utcnow()

    db = get_database()
    await db.tickets.update_one(
        {"ticket_id": document["ticket_id"]},
        {
            "$set": {
                "suggested_resolution_steps": document["suggested_resolution_steps"],
                "suggestion_source": document["suggestion_source"],
                "updated_at": document["updated_at"],
            }
        },
    )
    return document


@router.post("/ticket", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(payload: TicketCreateRequest) -> TicketResponse:
    employee = get_employee(payload.employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found in mock dataset.")

    classification, classification_source = await ai_service.classify_ticket(
        issue_description=payload.issue_description,
        employee=employee,
    )

    priority, priority_reasons = compute_priority(
        issue_description=payload.issue_description,
        urgency=classification.urgency,
        job_level=employee["job_level"],
        category=classification.category,
    )

    routing = compute_routing(classification.category, employee)

    now = datetime.utcnow()
    ticket_document = {
        "ticket_id": await _generate_ticket_id(),
        "employee_id": employee["employee_id"],
        "employee": employee,
        "issue_description": payload.issue_description.strip(),
        "ai_summary": classification.summary.strip(),
        "category": classification.category,
        "subcategory": classification.subcategory.strip(),
        "urgency": classification.urgency,
        "priority": priority,
        "assigned_team": routing["assigned_team"],
        "assigned_base_team": routing["assigned_base_team"],
        "status": "Open",
        "classification_confidence": round(float(classification.confidence), 3),
        "classification_source": classification_source,
        "suggestion_source": None,
        "suggested_resolution_steps": [],
        "routing_notes": routing["routing_notes"] + priority_reasons,
        "sla_target_hours": get_sla_target(priority),
        "source": "live",
        "created_at": now,
        "updated_at": now,
        "assigned_at": now,
        "resolved_at": None,
    }

    suggestions, suggestion_source = await ai_service.generate_resolution_steps(ticket_document)
    ticket_document["suggested_resolution_steps"] = suggestions.steps
    ticket_document["suggestion_source"] = suggestion_source

    db = get_database()
    insert_result = await db.tickets.insert_one(ticket_document)
    stored_document = {**ticket_document, "_id": insert_result.inserted_id}
    serialized = serialize_ticket(stored_document)

    await manager.broadcast({"event": "ticket_created", "ticket": serialized})
    return TicketResponse(**serialized)


@router.get("/tickets", response_model=list[TicketResponse])
async def list_tickets(
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = None,
    category: str | None = None,
    team: str | None = None,
    search: str | None = None,
    limit: int = Query(default=200, ge=1, le=1000),
) -> list[TicketResponse]:
    db = get_database()
    query: dict[str, Any] = {}

    if status_filter:
        query["status"] = status_filter
    if priority:
        query["priority"] = priority
    if category:
        query["category"] = category
    if team:
        query["assigned_base_team"] = team
    if search:
        query["$or"] = [
            {"ticket_id": {"$regex": search, "$options": "i"}},
            {"employee_id": {"$regex": search, "$options": "i"}},
            {"issue_description": {"$regex": search, "$options": "i"}},
            {"employee.department": {"$regex": search, "$options": "i"}},
        ]

    cursor = db.tickets.find(query).sort("created_at", -1).limit(limit)
    documents = await cursor.to_list(length=limit)
    return [TicketResponse(**serialize_ticket(document)) for document in documents]


@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: str) -> TicketResponse:
    db = get_database()
    document = await db.tickets.find_one({"ticket_id": ticket_id})
    if document is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")

    document = await _enrich_ticket_with_suggestions(document)
    return TicketResponse(**serialize_ticket(document))


@router.put("/ticket/{ticket_id}", response_model=TicketResponse)
async def update_ticket_status(ticket_id: str, payload: TicketStatusUpdateRequest) -> TicketResponse:
    db = get_database()
    document = await db.tickets.find_one({"ticket_id": ticket_id})
    if document is None:
        raise HTTPException(status_code=404, detail="Ticket not found.")

    update_data: dict[str, Any] = {
        "status": payload.status,
        "updated_at": datetime.utcnow(),
    }

    if payload.status == "Resolved":
        update_data["resolved_at"] = datetime.utcnow()
    elif document.get("resolved_at") is not None:
        update_data["resolved_at"] = None

    await db.tickets.update_one({"ticket_id": ticket_id}, {"$set": update_data})
    updated_document = await db.tickets.find_one({"ticket_id": ticket_id})
    serialized = serialize_ticket(updated_document)

    await manager.broadcast({"event": "ticket_updated", "ticket": serialized})
    return TicketResponse(**serialized)
