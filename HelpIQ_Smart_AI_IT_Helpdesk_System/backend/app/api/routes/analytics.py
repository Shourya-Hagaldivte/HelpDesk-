
from fastapi import APIRouter

from app.db.mongodb import get_database
from app.schemas.analytics import AnalyticsSummary
from app.services.analytics import build_analytics_summary

router = APIRouter(tags=["Analytics"])


@router.get("/analytics/summary", response_model=AnalyticsSummary)
async def get_analytics_summary() -> AnalyticsSummary:
    db = get_database()
    return await build_analytics_summary(db)
