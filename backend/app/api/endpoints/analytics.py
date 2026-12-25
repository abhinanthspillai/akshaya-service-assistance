from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import func, select

from app.api.deps import CurrentUser, CurrentUserSysAdmin, SessionDep
from app.core.audit import log_audit
from app.models.assignment import RequestAssignment
from app.services.reminders import run_daily_reminders
from app.models.centre import AkshayaCentre
from app.models.escalation import Escalation
from app.models.profile import CentreAdministrator, EmployeeProfile
from app.models.request import ServiceRequest
from app.schemas.analytics import (
    CentreAnalyticsResponse,
    PlatformAnalyticsResponse,
    PlatformCentreSummaryItem,
    StaffWorkloadItem,
    TopServiceItem,
)

router = APIRouter()

TERMINAL_STATUSES = {"COMPLETED", "CLOSED", "CANCELLED", "UNABLE_TO_PROCEED"}


@router.get("/centre", response_model=CentreAnalyticsResponse)
def get_centre_analytics(
    session: SessionDep,
    current_user: CurrentUser,
    centre_id: UUID | None = Query(default=None),
) -> Any:
    if current_user.role == "centre_administrator":
        admin = session.get(CentreAdministrator, current_user.id)
        if not admin:
            raise HTTPException(status_code=403, detail="Centre administrator profile not found")
        if centre_id is not None and centre_id != admin.centre_id:
            raise HTTPException(status_code=403, detail="Not authorized for another centre")
        target_centre_id = admin.centre_id
    elif current_user.role == "system_administrator":
        if centre_id is None:
            raise HTTPException(status_code=422, detail="centre_id is required for system admin")
        target_centre_id = centre_id
    else:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    centre = session.get(AkshayaCentre, target_centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    requests = session.scalars(
        select(ServiceRequest).where(ServiceRequest.selected_centre_id == target_centre_id)
    ).all()

    status_counts: dict[str, int] = {}
    completion_durations_hours: list[float] = []
    active_count = 0
    completed_count = 0
    cancelled_count = 0

    for req in requests:
        status_counts[req.status] = status_counts.get(req.status, 0) + 1
        if req.status not in TERMINAL_STATUSES:
            active_count += 1
        if req.status in {"COMPLETED", "CLOSED"}:
            completed_count += 1
            if req.submitted_at and req.completed_at:
                diff = (req.completed_at - req.submitted_at).total_seconds() / 3600.0
                if diff >= 0:
                    completion_durations_hours.append(diff)
        elif req.status == "CANCELLED":
            cancelled_count += 1

    avg_hours = (
        round(sum(completion_durations_hours) / len(completion_durations_hours), 2)
        if completion_durations_hours
        else None
    )

    open_escalations = (
        session.scalar(
            select(func.count(Escalation.id))
            .join(ServiceRequest, Escalation.request_id == ServiceRequest.id)
            .where(
                ServiceRequest.selected_centre_id == target_centre_id,
                Escalation.is_resolved.is_(False),
            )
        )
        or 0
    )

    employees = session.scalars(
        select(EmployeeProfile).where(EmployeeProfile.centre_id == target_centre_id)
    ).all()
    staff_workload: list[StaffWorkloadItem] = []
    for emp in employees:
        assigned_count = (
            session.scalar(
                select(func.count(RequestAssignment.id))
                .join(ServiceRequest, RequestAssignment.request_id == ServiceRequest.id)
                .where(
                    RequestAssignment.employee_id == emp.user_id,
                    RequestAssignment.is_active.is_(True),
                    ServiceRequest.status.notin_(TERMINAL_STATUSES),
                )
            )
            or 0
        )
        staff_workload.append(
            StaffWorkloadItem(
                employee_id=emp.user_id,
                full_name=emp.full_name,
                active_assigned_count=assigned_count,
                max_active_requests=emp.max_active_requests,
            )
        )

    return CentreAnalyticsResponse(
        centre_id=centre.id,
        centre_name=centre.name,
        total_requests=len(requests),
        active_requests=active_count,
        completed_requests=completed_count,
        cancelled_requests=cancelled_count,
        open_escalations=open_escalations,
        avg_completion_hours=avg_hours,
        status_counts=status_counts,
        staff_workload=staff_workload,
    )


@router.get("/platform", response_model=PlatformAnalyticsResponse)
def get_platform_analytics(
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
) -> Any:
    centres = session.scalars(select(AkshayaCentre)).all()
    requests = session.scalars(select(ServiceRequest)).all()

    status_counts: dict[str, int] = {}
    centre_stats: dict[UUID, dict[str, int]] = {}
    service_counts: dict[tuple[UUID, str], int] = {}

    for req in requests:
        status_counts[req.status] = status_counts.get(req.status, 0) + 1
        if req.selected_centre_id:
            cs = centre_stats.setdefault(
                req.selected_centre_id, {"total": 0, "completed": 0, "active": 0}
            )
            cs["total"] += 1
            if req.status in {"COMPLETED", "CLOSED"}:
                cs["completed"] += 1
            elif req.status not in TERMINAL_STATUSES:
                cs["active"] += 1
        key = (req.service_id, req.service_name_snapshot)
        service_counts[key] = service_counts.get(key, 0) + 1

    open_escalations = (
        session.scalar(select(func.count(Escalation.id)).where(Escalation.is_resolved.is_(False)))
        or 0
    )

    centres_summary = [
        PlatformCentreSummaryItem(
            centre_id=c.id,
            centre_name=c.name,
            district=c.district,
            total_requests=centre_stats.get(c.id, {}).get("total", 0),
            completed_requests=centre_stats.get(c.id, {}).get("completed", 0),
            active_requests=centre_stats.get(c.id, {}).get("active", 0),
        )
        for c in centres
    ]

    top_services = [
        TopServiceItem(service_id=sid, service_name=sname, request_count=cnt)
        for (sid, sname), cnt in sorted(
            service_counts.items(), key=lambda x: x[1], reverse=True
        )[:10]
    ]

    return PlatformAnalyticsResponse(
        total_centres=len(centres),
        active_centres=sum(1 for c in centres if c.is_active),
        total_requests=len(requests),
        open_escalations=open_escalations,
        status_counts=status_counts,
        centres_summary=centres_summary,
        top_services=top_services,
    )


@router.post("/reminders/run")
def trigger_daily_reminders(
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
) -> dict[str, Any]:
    counts = run_daily_reminders(session)
    log_audit(
        session,
        actor_id=current_user.id,
        action="run_daily_reminders",
        target_resource_type="ReminderLog",
        target_resource_id="batch",
        details=counts,
    )
    session.commit()
    return {"sent_counts": counts, "total_sent": sum(counts.values())}

