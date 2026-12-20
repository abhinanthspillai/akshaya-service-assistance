from datetime import date, datetime, time
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CentreSlotSettingsUpdate(BaseModel):
    working_days: list[int] = Field(default=[0, 1, 2, 3, 4, 5])
    start_time: time = time(9, 30)
    end_time: time = time(17, 0)
    slot_length_minutes: int = Field(default=15, ge=5, le=240)

    @field_validator("working_days")
    @classmethod
    def validate_working_days(cls, v: list[int]) -> list[int]:
        if not v:
            raise ValueError("At least one working day is required")
        cleaned = sorted(set(v))
        if any(d < 0 or d > 6 for d in cleaned):
            raise ValueError("Working days must be between 0 (Monday) and 6 (Sunday)")
        return cleaned

    @model_validator(mode="after")
    def validate_hours(self) -> "CentreSlotSettingsUpdate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class CentreSlotSettingsResponse(BaseModel):
    centre_id: UUID
    working_days: list[int]
    start_time: time
    end_time: time
    slot_length_minutes: int
    updated_at: datetime | None = None


class CentreVisitSlotResponse(BaseModel):
    id: UUID
    centre_id: UUID
    assigned_staff_id: UUID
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


class AllotVisitSlotRequest(BaseModel):
    interaction_id: UUID
    slot_date: date
    start_time: time
    attending_staff_id: UUID


class PostponeVisitSlotRequest(BaseModel):
    reason: str | None = None


class ManagerInteractionDecisionRequest(BaseModel):
    decision: Literal["RESCHEDULE", "CANCEL"]
    slot_date: date | None = None
    start_time: time | None = None
    attending_staff_id: UUID | None = None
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
    attending_staff_id: UUID | None = None
    attending_staff_name: str | None = None
    slot_date: date | None = None
    slot_start_time: time | None = None
    slot_end_time: time | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
