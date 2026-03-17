
from __future__ import annotations

from datetime import datetime, timedelta

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.schemas.analytics import AnalyticsSummary, ChartItem, TotalsSummary


async def _group_counts(
    db: AsyncIOMotorDatabase,
    field: str,
    match: dict | None = None,
    limit: int = 10,
) -> list[ChartItem]:
    pipeline: list[dict] = []
    if match:
        pipeline.append({"$match": match})
    pipeline.extend(
        [
            {"$group": {"_id": f"${field}", "value": {"$sum": 1}}},
            {"$sort": {"value": -1, "_id": 1}},
            {"$limit": limit},
        ]
    )
    results = await db.tickets.aggregate(pipeline).to_list(length=limit)
    return [ChartItem(name=str(item["_id"] or "Unknown"), value=int(item["value"])) for item in results]


async def build_analytics_summary(db: AsyncIOMotorDatabase) -> AnalyticsSummary:
    total = await db.tickets.count_documents({})
    open_count = await db.tickets.count_documents({"status": {"$in": ["Open", "In Progress"]}})
    resolved_count = await db.tickets.count_documents({"status": "Resolved"})
    high_priority = await db.tickets.count_documents({"priority": "High"})

    now = datetime.utcnow()
    fourteen_days_ago = now - timedelta(days=14)

    resolution_pipeline = [
        {"$match": {"status": "Resolved", "resolved_at": {"$ne": None}, "created_at": {"$ne": None}}},
        {
            "$project": {
                "hours": {
                    "$divide": [{"$subtract": ["$resolved_at", "$created_at"]}, 1000 * 60 * 60]
                }
            }
        },
        {"$group": {"_id": None, "avg_hours": {"$avg": "$hours"}}},
    ]
    assignment_pipeline = [
        {"$match": {"assigned_at": {"$ne": None}, "created_at": {"$ne": None}}},
        {
            "$project": {
                "hours": {
                    "$divide": [{"$subtract": ["$assigned_at", "$created_at"]}, 1000 * 60 * 60]
                }
            }
        },
        {"$group": {"_id": None, "avg_hours": {"$avg": "$hours"}}},
    ]
    at_risk_pipeline = [
        {"$match": {"status": {"$in": ["Open", "In Progress"]}, "sla_target_hours": {"$ne": None}}},
        {
            "$addFields": {
                "age_hours": {
                    "$divide": [{"$subtract": [now, "$created_at"]}, 1000 * 60 * 60]
                }
            }
        },
        {
            "$match": {
                "$expr": {"$gte": ["$age_hours", {"$multiply": ["$sla_target_hours", 0.75]}]}
            }
        },
        {"$count": "value"},
    ]
    trend_pipeline = [
        {"$match": {"created_at": {"$gte": fourteen_days_ago}}},
        {
            "$group": {
                "_id": {"$dateToString": {"format": "%m-%d", "date": "$created_at"}},
                "value": {"$sum": 1},
            }
        },
        {"$sort": {"_id": 1}},
    ]

    resolution_result = await db.tickets.aggregate(resolution_pipeline).to_list(length=1)
    assignment_result = await db.tickets.aggregate(assignment_pipeline).to_list(length=1)
    at_risk_result = await db.tickets.aggregate(at_risk_pipeline).to_list(length=1)
    trend_result = await db.tickets.aggregate(trend_pipeline).to_list(length=20)

    totals = TotalsSummary(
        all_tickets=total,
        open_tickets=open_count,
        resolved_tickets=resolved_count,
        high_priority_tickets=high_priority,
        avg_resolution_hours=round(float(resolution_result[0]["avg_hours"]) if resolution_result else 0.0, 2),
        avg_assignment_hours=round(float(assignment_result[0]["avg_hours"]) if assignment_result else 0.0, 2),
        sla_at_risk=int(at_risk_result[0]["value"]) if at_risk_result else 0,
    )

    return AnalyticsSummary(
        totals=totals,
        by_category=await _group_counts(db, "category"),
        by_department=await _group_counts(db, "employee.department"),
        by_priority=await _group_counts(db, "priority"),
        by_status=await _group_counts(db, "status"),
        by_team=await _group_counts(db, "assigned_base_team"),
        recent_trend=[ChartItem(name=str(item["_id"]), value=int(item["value"])) for item in trend_result],
    )
