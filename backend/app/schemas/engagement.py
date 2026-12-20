from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RequestRatingCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)


class RequestRatingResponse(BaseModel):
    id: UUID
    request_id: UUID
    citizen_id: UUID
    centre_id: UUID
    employee_id: UUID | None
    rating: int
    comment: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StaffScorecardItem(BaseModel):
    employee_id: UUID
    full_name: str
    completed_count: int
    average_rating: float | None
    avg_completion_hours: float | None


class CentreScorecardResponse(BaseModel):
    centre_id: UUID
    centre_name: str
    total_completed: int
    rating_count: int
    has_enough_data: bool
    message: str | None = None
    average_rating: float | None = None
    avg_completion_hours: float | None = None
    on_time_rate: float | None = None
    staff_metrics: list[StaffScorecardItem] | None = None
