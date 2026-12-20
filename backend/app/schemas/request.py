from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ServiceRequestCreate(BaseModel):
    service_id: UUID
    family_member_id: UUID | None = None


class SelectCentreRequest(BaseModel):
    centre_id: UUID


class RequestPreValidationItem(BaseModel):
    requirement_id: UUID
    requirement_name: str
    status: str
    messages: list[str] = []


class RequestPreValidationResponse(BaseModel):
    request_id: UUID
    is_valid: bool
    items: list[RequestPreValidationItem]
    warnings: list[str] = []


class UnableToProceedRequest(BaseModel):
    reason: str


class ReassignRequest(BaseModel):
    employee_id: UUID
    centre_id: UUID | None = None


class ServiceRequestResponse(BaseModel):
    id: UUID
    citizen_id: UUID
    service_id: UUID
    selected_centre_id: UUID | None
    status: str
    service_type_snapshot: str
    service_name_snapshot: str
    fee_snapshot: Decimal | None
    applicant_snapshot: dict[str, Any] | None = None
    tracking_code: str | None = None
    submitted_at: datetime | None
    completed_at: datetime | None
    cancelled_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedRequests(BaseModel):
    items: list[ServiceRequestResponse]
    total: int
    page: int
    pages: int
    status_counts: dict[str, int] | None = None


class RecentActivityItem(BaseModel):
    id: UUID
    request_id: UUID
    action: str
    note: str | None
    created_at: datetime
    actor_id: UUID | None
    request_service_name: str
    request_citizen_id: UUID


class DashboardBuckets(BaseModel):
    new: int
    in_review: int
    awaiting_citizen: int
    completed_today: int
    rejected_last_30_days: int


class DashboardStatsResponse(BaseModel):
    new: int
    in_review: int
    awaiting_citizen: int
    completed_today: int
    rejected_last_30_days: int


class DashboardResponse(BaseModel):
    status_counts: dict[str, int]
    completed_today: int
    rejected_last_30_days: int
    buckets: DashboardBuckets
    needs_attention: list[ServiceRequestResponse]
    recent_activity: list[RecentActivityItem]
