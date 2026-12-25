from datetime import date, time
from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select

from app.api.deps import CurrentUser, CurrentUserSysAdmin, SessionDep
from app.core.audit import log_audit
from app.models.centre import AkshayaCentre
from app.models.engagement import RequestRating
from app.models.interaction import CentreSlotSettings, CentreVisitSlot
from app.models.profile import CentreAdministrator, EmployeeProfile
from app.models.request import ServiceRequest
from app.models.assignment import RequestAssignment
from app.models.service import CentreSupportedService, Service
from app.models.user import User
from app.schemas.centre import AkshayaCentreCreate, AkshayaCentreResponse, AkshayaCentreUpdate
from app.schemas.engagement import CentreScorecardResponse, StaffScorecardItem
from app.schemas.interaction import (
    CentreSlotSettingsResponse,
    CentreSlotSettingsUpdate,
    CentreVisitSlotResponse,
)
from app.schemas.service import (
    CentreSupportedServiceCreate,
    CentreSupportedServiceResponse,
    CentreSupportedServiceUpdate,
)

router = APIRouter()


@router.get("/", response_model=list[AkshayaCentreResponse])
def get_centres(
    session: SessionDep,
    district: str | None = None,
    active: bool = True,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
) -> Any:
    stmt = select(AkshayaCentre)
    if district:
        stmt = stmt.where(AkshayaCentre.district == district)
    if active:
        stmt = stmt.where(AkshayaCentre.is_active)

    stmt = stmt.offset(skip).limit(limit)
    centres = session.scalars(stmt).all()
    return centres


@router.get("/{centre_id}", response_model=AkshayaCentreResponse)
def get_centre(
    centre_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")
    # TODO: Include supported services summary in the future slice
    return centre


@router.post("/", response_model=AkshayaCentreResponse, status_code=status.HTTP_201_CREATED)
def create_centre(
    *,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    centre_in: AkshayaCentreCreate,
) -> Any:
    existing = session.scalar(select(AkshayaCentre).where(AkshayaCentre.code == centre_in.code))
    if existing:
        raise HTTPException(status_code=409, detail="Centre code already exists")

    centre = AkshayaCentre(**centre_in.model_dump())
    session.add(centre)
    log_audit(
        session,
        actor_id=current_user.id,
        action="create_centre",
        target_resource_type="AkshayaCentre",
        target_resource_id=str(centre.id),
        details={"code": centre.code, "name": centre.name},
    )
    session.commit()
    session.refresh(centre)
    return centre


@router.patch("/{centre_id}", response_model=AkshayaCentreResponse)
def update_centre(
    *,
    session: SessionDep,
    current_user: CurrentUserSysAdmin,
    centre_id: UUID,
    centre_in: AkshayaCentreUpdate,
) -> Any:
    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    update_data = centre_in.model_dump(exclude_unset=True)

    if "code" in update_data and update_data["code"] != centre.code:
        existing = session.scalar(
            select(AkshayaCentre).where(AkshayaCentre.code == update_data["code"])
        )
        if existing:
            raise HTTPException(status_code=409, detail="Centre code already exists")

    for field, value in update_data.items():
        setattr(centre, field, value)

    session.add(centre)
    log_audit(
        session,
        actor_id=current_user.id,
        action="update_centre",
        target_resource_type="AkshayaCentre",
        target_resource_id=str(centre.id),
        details=update_data,
    )
    session.commit()
    session.refresh(centre)
    return centre


def _verify_centre_admin_or_sysadmin(session: SessionDep, user: User, centre_id: UUID) -> None:
    if user.role == "system_administrator":
        return
    if user.role != "centre_administrator":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    admin = session.get(CentreAdministrator, user.id)
    if not admin or admin.centre_id != centre_id:
        raise HTTPException(status_code=403, detail="Not authorized to access this centre")


@router.get("/{centre_id}/services", response_model=list[CentreSupportedServiceResponse])
def get_centre_services(
    centre_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    stmt = select(CentreSupportedService).where(CentreSupportedService.centre_id == centre_id)
    return session.scalars(stmt).all()


@router.post(
    "/{centre_id}/services",
    response_model=CentreSupportedServiceResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_centre_service(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    centre_id: UUID,
    service_in: CentreSupportedServiceCreate,
) -> Any:
    _verify_centre_admin_or_sysadmin(session, current_user, centre_id)

    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    service = session.get(Service, service_in.service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    existing = session.scalar(
        select(CentreSupportedService).where(
            CentreSupportedService.centre_id == centre_id,
            CentreSupportedService.service_id == service_in.service_id,
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Service already supported by centre")

    supported_service = CentreSupportedService(centre_id=centre_id, **service_in.model_dump())
    session.add(supported_service)
    log_audit(
        session,
        actor_id=current_user.id,
        action="add_centre_service",
        target_resource_type="CentreSupportedService",
        target_resource_id=f"{centre_id}:{service_in.service_id}",
        details={"service_id": str(service_in.service_id)},
    )
    session.commit()
    session.refresh(supported_service)
    return supported_service


@router.patch("/{centre_id}/services/{service_id}", response_model=CentreSupportedServiceResponse)
def update_centre_service(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    centre_id: UUID,
    service_id: UUID,
    service_in: CentreSupportedServiceUpdate,
) -> Any:
    _verify_centre_admin_or_sysadmin(session, current_user, centre_id)

    supported_service = session.get(CentreSupportedService, (centre_id, service_id))
    if not supported_service:
        raise HTTPException(status_code=404, detail="Supported service not found")

    update_data = service_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(supported_service, field, value)

    session.add(supported_service)
    log_audit(
        session,
        actor_id=current_user.id,
        action="update_centre_service",
        target_resource_type="CentreSupportedService",
        target_resource_id=f"{centre_id}:{service_id}",
        details=update_data,
    )
    session.commit()
    session.refresh(supported_service)
    return supported_service


@router.delete(
    "/{centre_id}/services/{service_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def remove_centre_service(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    centre_id: UUID,
    service_id: UUID,
) -> None:
    _verify_centre_admin_or_sysadmin(session, current_user, centre_id)

    supported_service = session.get(CentreSupportedService, (centre_id, service_id))
    if not supported_service:
        raise HTTPException(status_code=404, detail="Supported service not found")

    session.delete(supported_service)
    log_audit(
        session,
        actor_id=current_user.id,
        action="remove_centre_service",
        target_resource_type="CentreSupportedService",
        target_resource_id=f"{centre_id}:{service_id}",
        details={"service_id": str(service_id)},
    )
    session.commit()
    return None


@router.get("/{centre_id}/slot-settings", response_model=CentreSlotSettingsResponse)
def get_centre_slot_settings(
    centre_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    settings_row = session.get(CentreSlotSettings, centre_id)
    if not settings_row:
        return CentreSlotSettingsResponse(
            centre_id=centre_id,
            working_days=[0, 1, 2, 3, 4, 5],
            start_time=time(9, 30),
            end_time=time(17, 0),
            slot_length_minutes=15,
            updated_at=None,
        )
    return CentreSlotSettingsResponse(
        centre_id=centre_id,
        working_days=[int(d) for d in settings_row.working_days.split(",") if d != ""],
        start_time=settings_row.start_time,
        end_time=settings_row.end_time,
        slot_length_minutes=settings_row.slot_length_minutes,
        updated_at=settings_row.updated_at,
    )


@router.put("/{centre_id}/slot-settings", response_model=CentreSlotSettingsResponse)
def update_centre_slot_settings(
    *,
    centre_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: CentreSlotSettingsUpdate,
) -> Any:
    _verify_centre_admin_or_sysadmin(session, current_user, centre_id)
    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    settings_row = session.get(CentreSlotSettings, centre_id)
    if not settings_row:
        settings_row = CentreSlotSettings(centre_id=centre_id)

    settings_row.working_days = ",".join(str(d) for d in body.working_days)
    settings_row.start_time = body.start_time
    settings_row.end_time = body.end_time
    settings_row.slot_length_minutes = body.slot_length_minutes
    settings_row.updated_by_id = current_user.id

    session.add(settings_row)
    log_audit(
        session,
        actor_id=current_user.id,
        action="update_centre_slot_settings",
        target_resource_type="CentreSlotSettings",
        target_resource_id=str(centre_id),
        details={
            "working_days": body.working_days,
            "start_time": str(body.start_time),
            "end_time": str(body.end_time),
            "slot_length_minutes": body.slot_length_minutes,
        },
    )
    session.commit()
    session.refresh(settings_row)
    return CentreSlotSettingsResponse(
        centre_id=centre_id,
        working_days=body.working_days,
        start_time=settings_row.start_time,
        end_time=settings_row.end_time,
        slot_length_minutes=settings_row.slot_length_minutes,
        updated_at=settings_row.updated_at,
    )


@router.get("/{centre_id}/visit-slots", response_model=list[CentreVisitSlotResponse])
def list_centre_visit_slots(
    centre_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    slot_date: date | None = None,
) -> Any:
    if current_user.role == "system_administrator":
        pass
    elif current_user.role == "centre_administrator":
        admin = session.get(CentreAdministrator, current_user.id)
        if not admin or admin.centre_id != centre_id:
            raise HTTPException(status_code=403, detail="Not authorized for this centre")
    elif current_user.role == "centre_employee":
        emp = session.get(EmployeeProfile, current_user.id)
        if not emp or emp.approval_status != "APPROVED" or emp.centre_id != centre_id:
            raise HTTPException(status_code=403, detail="Not authorized for this centre")
    else:
        raise HTTPException(status_code=403, detail="Not authorized")

    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    stmt = select(CentreVisitSlot).where(CentreVisitSlot.centre_id == centre_id)
    if slot_date is not None:
        stmt = stmt.where(CentreVisitSlot.slot_date == slot_date)
    stmt = stmt.order_by(CentreVisitSlot.slot_date.asc(), CentreVisitSlot.start_time.asc())
    return session.scalars(stmt).all()


MIN_SCORECARD_COUNT = 5
SLA_ON_TIME_HOURS = 72.0


@router.get("/{centre_id}/scorecard", response_model=CentreScorecardResponse)
def get_centre_scorecard(
    centre_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    centre = session.get(AkshayaCentre, centre_id)
    if not centre:
        raise HTTPException(status_code=404, detail="Centre not found")

    completed_reqs = session.scalars(
        select(ServiceRequest).where(
            ServiceRequest.selected_centre_id == centre_id,
            ServiceRequest.status.in_(["COMPLETED", "CLOSED"]),
        )
    ).all()
    ratings = session.scalars(
        select(RequestRating).where(RequestRating.centre_id == centre_id)
    ).all()

    total_completed = len(completed_reqs)
    rating_count = len(ratings)
    has_enough_data = total_completed >= MIN_SCORECARD_COUNT

    avg_rating: float | None = None
    avg_hours: float | None = None
    on_time_rate: float | None = None
    message: str | None = None

    if has_enough_data:
        if rating_count > 0:
            avg_rating = round(sum(r.rating for r in ratings) / rating_count, 2)
        durations: list[float] = []
        on_time = 0
        for req in completed_reqs:
            if req.submitted_at and req.completed_at:
                hrs = (req.completed_at - req.submitted_at).total_seconds() / 3600.0
                if hrs >= 0:
                    durations.append(hrs)
                    if hrs <= SLA_ON_TIME_HOURS:
                        on_time += 1
        if durations:
            avg_hours = round(sum(durations) / len(durations), 2)
            on_time_rate = round((on_time / len(durations)) * 100.0, 1)
    else:
        message = "not enough data"

    # Individual staff figures visible ONLY to that centre's Manager or System Administrator
    can_view_staff = False
    if current_user.role == "system_administrator":
        can_view_staff = True
    elif current_user.role == "centre_administrator":
        admin = session.get(CentreAdministrator, current_user.id)
        if admin and admin.centre_id == centre_id:
            can_view_staff = True

    staff_metrics: list[StaffScorecardItem] | None = None
    if can_view_staff:
        employees = session.scalars(
            select(EmployeeProfile).where(EmployeeProfile.centre_id == centre_id)
        ).all()
        staff_metrics = []
        completed_by_req = {r.id: r for r in completed_reqs}
        for emp in employees:
            emp_assignments = session.scalars(
                select(RequestAssignment).where(
                    RequestAssignment.employee_id == emp.user_id,
                    RequestAssignment.is_active.is_(True),
                )
            ).all()
            emp_completed = [
                completed_by_req[a.request_id]
                for a in emp_assignments
                if a.request_id in completed_by_req
            ]
            emp_ratings = [r.rating for r in ratings if r.employee_id == emp.user_id]
            emp_durations = [
                (r.completed_at - r.submitted_at).total_seconds() / 3600.0
                for r in emp_completed
                if r.submitted_at and r.completed_at and r.completed_at >= r.submitted_at
            ]
            staff_metrics.append(
                StaffScorecardItem(
                    employee_id=emp.user_id,
                    full_name=emp.full_name,
                    completed_count=len(emp_completed),
                    average_rating=(
                        round(sum(emp_ratings) / len(emp_ratings), 2) if emp_ratings else None
                    ),
                    avg_completion_hours=(
                        round(sum(emp_durations) / len(emp_durations), 2)
                        if emp_durations
                        else None
                    ),
                )
            )

    return CentreScorecardResponse(
        centre_id=centre.id,
        centre_name=centre.name,
        total_completed=total_completed,
        rating_count=rating_count,
        has_enough_data=has_enough_data,
        message=message,
        average_rating=avg_rating,
        avg_completion_hours=avg_hours,
        on_time_rate=on_time_rate,
        staff_metrics=staff_metrics,
    )
