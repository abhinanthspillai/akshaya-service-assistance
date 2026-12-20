from datetime import date, datetime, time
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CentreVisitSlotCreate(BaseModel):
    slot_date: date
    start_time: time
    end_time: time
    capacity: int = Field(..., ge=1, le=500)

    @model_validator(mode="after")
    def validate_time_range(self) -> "CentreVisitSlotCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class CentreVisitSlotUpdate(BaseModel):
    capacity: int | None = Field(default=None, ge=1, le=500)
    is_active: bool | None = None


class CentreVisitSlotResponse(BaseModel):
    id: UUID
    centre_id: UUID
    slot_date: date
    start_time: time
    end_time: time
    capacity: int
    booked_count: int
    available_spots: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BookVisitSlotRequest(BaseModel):
    interaction_id: UUID
    slot_id: UUID


class PostponeVisitSlotRequest(BaseModel):
    new_slot_id: UUID | None = None
    reason: str | None = None


class ManagerInteractionDecisionRequest(BaseModel):
    decision: Literal["RESCHEDULE", "CANCEL"]
    new_slot_id: UUID | None = None
    reason: str | None = None


class RequireInteractionRequest(BaseModel):
    requirement_id: UUID
    reason: str = Field(..., min_length=3)
    instructions: str | None = None


class ScheduleInteractionRequest(BaseModel):
    interaction_id: UUID
    scheduled_at: datetime


class InteractionOutcomeRequest(BaseModel):
    outcome: str
    note: str | None = None


class RequestInteractionResponse(BaseModel):
    id: UUID
    request_id: UUID
    requirement_id: UUID
    requested_by_id: UUID
    scheduled_by_id: UUID | None
    outcome_recorded_by_id: UUID | None
    status: str
    reason: str
    instructions: str | None
    scheduled_at: datetime | None
    slot_id: UUID | None = None
    postpone_count: int = 0
    outcome_note: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
