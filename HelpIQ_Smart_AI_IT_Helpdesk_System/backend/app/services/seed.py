
from __future__ import annotations

from datetime import datetime

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.datasets import get_employees, get_historical_tickets_df, get_sla_target, map_historical_issue
from app.services.routing import compute_routing


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.tickets.create_index("ticket_id", unique=True)
    await db.tickets.create_index("employee_id")
    await db.tickets.create_index("status")
    await db.tickets.create_index("priority")
    await db.tickets.create_index("category")
    await db.tickets.create_index("created_at")


async def seed_historical_tickets(db: AsyncIOMotorDatabase) -> None:
    existing_count = await db.tickets.estimated_document_count()
    if existing_count > 0:
        return

    employees = get_employees()
    historical = get_historical_tickets_df()

    batch: list[dict] = []
    for row in historical.to_dict(orient="records"):
        employee = employees.get(row["employee_id"])
        if employee is None:
            continue

        category, subcategory = map_historical_issue(row["actual_issue_type"])
        routing = compute_routing(category=category, employee=employee)
        priority = row["priority"] if row["priority"] in {"Low", "Medium", "High"} else "High"
        status = row["status"]
        if status == "Closed":
            status = "Resolved"
        elif status not in {"Open", "In Progress", "Resolved"}:
            status = "Open"

        created_at = row["created_time"]
        assigned_at = row["assigned_time"]
        resolved_at = row["resolved_time"] if status == "Resolved" else None

        batch.append(
            {
                "ticket_id": row["ticket_id"],
                "employee_id": employee["employee_id"],
                "employee": employee,
                "issue_description": f"Seeded historical ticket for {row['reported_issue_type']}.",
                "ai_summary": f"Historical ticket imported from dataset: {row['actual_issue_type']}.",
                "category": category,
                "subcategory": subcategory,
                "urgency": "High" if priority == "High" else ("Medium" if priority == "Medium" else "Low"),
                "priority": priority,
                "assigned_team": routing["assigned_team"],
                "assigned_base_team": routing["assigned_base_team"],
                "status": status,
                "classification_confidence": 1.0,
                "classification_source": "historical_dataset",
                "suggestion_source": None,
                "suggested_resolution_steps": [],
                "routing_notes": routing["routing_notes"],
                "sla_target_hours": get_sla_target(priority),
                "source": "historical",
                "created_at": created_at.to_pydatetime() if hasattr(created_at, "to_pydatetime") else created_at,
                "updated_at": (
                    resolved_at.to_pydatetime() if hasattr(resolved_at, "to_pydatetime") else resolved_at
                ) or (assigned_at.to_pydatetime() if hasattr(assigned_at, "to_pydatetime") else assigned_at) or (created_at.to_pydatetime() if hasattr(created_at, "to_pydatetime") else created_at),
                "assigned_at": assigned_at.to_pydatetime() if hasattr(assigned_at, "to_pydatetime") else assigned_at,
                "resolved_at": resolved_at.to_pydatetime() if hasattr(resolved_at, "to_pydatetime") else resolved_at,
            }
        )

        if len(batch) >= 1000:
            await db.tickets.insert_many(batch, ordered=False)
            batch.clear()

    if batch:
        await db.tickets.insert_many(batch, ordered=False)
