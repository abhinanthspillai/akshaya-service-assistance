from uuid import UUID

from pydantic import BaseModel


class StaffWorkloadItem(BaseModel):
    employee_id: UUID
    full_name: str
    active_assigned_count: int
    max_active_requests: int


class CentreAnalyticsResponse(BaseModel):
    centre_id: UUID
    centre_name: str
    total_requests: int
    active_requests: int
    completed_requests: int
    cancelled_requests: int
    open_escalations: int
    avg_completion_hours: float | None
    status_counts: dict[str, int]
    staff_workload: list[StaffWorkloadItem]


class PlatformCentreSummaryItem(BaseModel):
    centre_id: UUID
    centre_name: str
    district: str
    total_requests: int
    completed_requests: int
    active_requests: int


class TopServiceItem(BaseModel):
    service_id: UUID
    service_name: str
    request_count: int


class PlatformAnalyticsResponse(BaseModel):
    total_centres: int
    active_centres: int
    total_requests: int
    open_escalations: int
    status_counts: dict[str, int]
    centres_summary: list[PlatformCentreSummaryItem]
    top_services: list[TopServiceItem]
