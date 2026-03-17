
from pydantic import BaseModel


class ChartItem(BaseModel):
    name: str
    value: int


class TotalsSummary(BaseModel):
    all_tickets: int
    open_tickets: int
    resolved_tickets: int
    high_priority_tickets: int
    avg_resolution_hours: float
    avg_assignment_hours: float
    sla_at_risk: int


class AnalyticsSummary(BaseModel):
    totals: TotalsSummary
    by_category: list[ChartItem]
    by_department: list[ChartItem]
    by_priority: list[ChartItem]
    by_status: list[ChartItem]
    by_team: list[ChartItem]
    recent_trend: list[ChartItem]
