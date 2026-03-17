
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.employee import EmployeeContext


CategoryLiteral = Literal["Hardware", "Software", "Network", "Access", "Security"]
PriorityLiteral = Literal["Low", "Medium", "High"]
UrgencyLiteral = Literal["Low", "Medium", "High"]
StatusLiteral = Literal["Open", "In Progress", "Resolved"]


class TicketCreateRequest(BaseModel):
    employee_id: str = Field(..., min_length=3, max_length=32)
    issue_description: str = Field(..., min_length=10, max_length=3000)


class TicketStatusUpdateRequest(BaseModel):
    status: StatusLiteral


class TicketResponse(BaseModel):
    id: str | None = None
    ticket_id: str
    employee_id: str
    employee: EmployeeContext
    issue_description: str
    ai_summary: str
    category: CategoryLiteral
    subcategory: str
    urgency: UrgencyLiteral
    priority: PriorityLiteral
    assigned_team: str
    assigned_base_team: str
    status: StatusLiteral
    classification_confidence: float | None = None
    classification_source: str | None = None
    suggestion_source: str | None = None
    suggested_resolution_steps: list[str] = []
    routing_notes: list[str] = []
    sla_target_hours: int | None = None
    source: str = "live"
    created_at: datetime
    updated_at: datetime
    assigned_at: datetime | None = None
    resolved_at: datetime | None = None


class TicketClassificationOutput(BaseModel):
    category: CategoryLiteral
    subcategory: str
    urgency: UrgencyLiteral
    summary: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class ResolutionSuggestionOutput(BaseModel):
    short_explanation: str
    steps: list[str] = Field(min_length=3, max_length=6)
