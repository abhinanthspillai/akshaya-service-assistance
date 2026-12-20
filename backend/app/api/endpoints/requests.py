import json
import secrets
from collections.abc import Sequence
from datetime import UTC, date, datetime, time, timedelta
from hashlib import sha256
from pathlib import Path, PurePath
from typing import Annotated, Any, cast
from uuid import UUID, uuid4

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import (
    CurrentUser,
    CurrentUserCentreAdmin,
    CurrentUserCitizen,
    CurrentUserEmployee,
    SessionDep,
)
from app.core.audit import log_audit
from app.core.config import get_settings
from app.models.assignment import RequestAssignment, RequestHistory
from app.models.centre import AkshayaCentre
from app.models.document import DOCUMENT_REVIEW_DECISIONS, RequestDocument, RequestDocumentReview
from app.models.engagement import RequestRating
from app.models.enums import RequestAction
from app.models.interaction import CentreSlotSettings, CentreVisitSlot, RequestInteraction
from app.models.message import Conversation, RequestMessage
from app.models.notification import Notification
from app.models.otp import OtpRequest
from app.models.output import CompletedOutput
from app.models.payment import RequestPayment
from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile
from app.models.request import ServiceRequest
from app.models.service import (
    CentreSupportedService,
    Service,
    ServiceDocumentRequirement,
    ServiceInteractionRequirement,
)
from app.models.user import User
from app.models.vault import FamilyMember, VaultDocument
from app.models.verification import CertificateVerification
from app.schemas.engagement import RequestRatingCreate, RequestRatingResponse
from app.schemas.vault import AttachFromVaultRequest
from app.schemas.document import (
    RequestDocumentResponse,
    RequestDocumentReviewCreate,
    RequestDocumentReviewResponse,
)
from app.schemas.history import RequestHistoryResponse
from app.schemas.interaction import (
    AllotVisitSlotRequest,
    InteractionOutcomeRequest,
    ManagerInteractionDecisionRequest,
    PostponeVisitSlotRequest,
    RequestInteractionResponse,
    RequireInteractionRequest,
    ScheduleInteractionRequest,
)
from app.schemas.message import RequestMessageCreate, RequestMessageResponse
from app.schemas.otp import (
    OtpCreateResponse,
    OtpResolveRequest,
    OtpStateResponse,
    OtpSubmitRequest,
)
from app.schemas.output import CompletedOutputCreate, CompletedOutputResponse
from app.schemas.payment import (
    RazorpayOrderResponse,
    RazorpayVerifyRequest,
    RequestPaymentResponse,
)
from app.schemas.request import (
    DashboardStatsResponse,
    PaginatedRequests,
    ReassignRequest,
    RecentActivityItem,
    RequestPreValidationItem,
    RequestPreValidationResponse,
    SelectCentreRequest,
    ServiceRequestCreate,
    ServiceRequestResponse,
    UnableToProceedRequest,
)

router = APIRouter()

ALLOWED_TRANSITIONS = {
    "DRAFT": [("SUBMITTED", ["citizen"]), ("CANCELLED", ["citizen"])],
    "SUBMITTED": [("WAITING_FOR_CENTRE", ["citizen", "system"]), ("CANCELLED", ["citizen"])],
    "WAITING_FOR_CENTRE": [("ACCEPTED", ["centre_employee"]), ("CANCELLED", ["citizen"])],
    "ACCEPTED": [
        ("UNDER_REVIEW", ["centre_employee"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
        ("CANCELLED", ["citizen"]),
    ],
    "UNDER_REVIEW": [
        ("CORRECTION_REQUIRED", ["centre_employee"]),
        ("INTERACTION_REQUIRED", ["centre_employee"]),
        ("READY_FOR_PROCESSING", ["centre_employee"]),
        ("PAYMENT_PENDING", ["centre_employee"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
        ("CANCELLED", ["citizen"]),
    ],
    "CORRECTION_REQUIRED": [
        ("UNDER_REVIEW", ["citizen", "centre_employee", "system"]),
        ("INTERACTION_REQUIRED", ["centre_employee"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
        ("CANCELLED", ["citizen"]),
    ],
    "INTERACTION_REQUIRED": [
        ("INTERACTION_SCHEDULED", ["citizen", "centre_employee", "centre_administrator"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
        ("CANCELLED", ["citizen", "centre_administrator"]),
    ],
    "INTERACTION_SCHEDULED": [
        ("UNDER_REVIEW", ["centre_employee", "system"]),
        ("INTERACTION_REQUIRED", ["centre_employee", "system"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
        ("CANCELLED", ["citizen", "centre_administrator"]),
    ],
    "READY_FOR_PROCESSING": [
        ("PROCESSING", ["centre_employee"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
    ],
    "PROCESSING": [
        ("PAYMENT_PENDING", ["centre_employee"]),
        ("COMPLETED", ["centre_employee", "centre_administrator", "system_administrator"]),
        ("UNABLE_TO_PROCEED", ["centre_employee", "centre_administrator", "system_administrator"]),
    ],
    "PAYMENT_PENDING": [
        ("PROCESSING", ["citizen", "centre_employee", "system"]),
        ("PAYMENT_PENDING", ["citizen", "centre_employee", "system"]),
        ("COMPLETED", ["centre_employee", "centre_administrator", "system_administrator"]),
    ],
    "COMPLETED": [("CLOSED", ["citizen", "system"])],
    "CLOSED": [],
    "CANCELLED": [],
    "UNABLE_TO_PROCEED": [],
}

TERMINAL_REQUEST_STATUSES = ("COMPLETED", "CLOSED", "CANCELLED", "UNABLE_TO_PROCEED")


def _perform_transition(
    session: Session,
    service_request: ServiceRequest,
    current_user: User,
    to_status: str,
    action: str | RequestAction,
    note: str | None = None,
    notification_title: str | None = None,
    notification_body: str | None = None,
    notification_event: str | None = None,
) -> None:
    from fastapi import HTTPException

    # Lock the row for update to prevent concurrent transitions
    session.refresh(service_request, with_for_update=True)

    if to_status not in [t[0] for t in ALLOWED_TRANSITIONS.get(service_request.status, [])]:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot transition from {service_request.status} to {to_status}",
        )

    allowed_roles = next(
        (t[1] for t in ALLOWED_TRANSITIONS.get(service_request.status, []) if t[0] == to_status), []
    )
    if current_user.role not in allowed_roles and "system" not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail=(
                f"Role {current_user.role} not allowed to transition "
                f"{service_request.status} -> {to_status}"
            ),
        )

    action_val = action.value if isinstance(action, RequestAction) else str(action)
    history = RequestHistory(
        request_id=service_request.id,
        actor_id=current_user.id,
        action=action_val,
        from_status=service_request.status,
        to_status=to_status,
        note=note,
    )
    session.add(history)
    service_request.status = to_status
    session.add(service_request)

    if not notification_event:
        notification_event = f"status_{to_status.lower()}"
    if not notification_title:
        notification_title = f"Request {to_status.replace('_', ' ').title()}"
    if not notification_body:
        if to_status == "UNABLE_TO_PROCEED":
            notification_body = f"Your request could not proceed. Reason: {note or 'Not specified'}"
        elif note:
            notification_body = f"Your request status changed to {to_status}. Note: {note}"
        else:
            notification_body = f"Your request status changed to {to_status}."

    _safe_add_notification(
        session,
        user_id=service_request.citizen_id,
        request_id=service_request.id,
        event_type=notification_event,
        title=notification_title,
        body=notification_body,
    )


_ALLOWED_EXTENSIONS_BY_MIME = {
    "application/pdf": {".pdf"},
    "image/jpeg": {".jpg", ".jpeg"},
    "image/png": {".png"},
}


@router.post("/", response_model=ServiceRequestResponse, status_code=status.HTTP_201_CREATED)
def create_request(
    *,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    request_in: ServiceRequestCreate,
) -> Any:
    service = session.get(Service, request_in.service_id)
    if not service or not service.is_active:
        raise HTTPException(status_code=404, detail="Service not found or inactive")

    applicant_snapshot: dict[str, Any] | None = None
    if request_in.family_member_id is not None:
        member = session.get(FamilyMember, request_in.family_member_id)
        if not member:
            raise HTTPException(status_code=404, detail="Family member not found")
        if member.user_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
        applicant_snapshot = {
            "family_member_id": str(member.id),
            "full_name": member.full_name,
            "relationship": member.relationship,
            "date_of_birth": str(member.date_of_birth) if member.date_of_birth else None,
            "gender": member.gender,
            "id_number_masked": member.id_number_masked,
        }
    else:
        cit_profile = session.get(CitizenProfile, current_user.id)
        if cit_profile:
            applicant_snapshot = {
                "full_name": cit_profile.full_name,
                "relationship": "SELF",
                "phone": cit_profile.phone,
            }

    service_request = ServiceRequest(
        citizen_id=current_user.id,
        service_id=service.id,
        status="DRAFT",
        service_type_snapshot=service.service_type,
        service_name_snapshot=service.name,
        fee_snapshot=service.base_fee,
        applicant_snapshot=applicant_snapshot,
        tracking_code=f"SHY-{secrets.token_hex(6).upper()}",
    )
    session.add(service_request)
    session.commit()
    session.refresh(service_request)
    return service_request


@router.get("/", response_model=PaginatedRequests)
def list_requests(
    session: SessionDep,
    current_user: CurrentUser,
    req_status: str | None = Query(None, alias="status"),
    service_id: UUID | None = None,
    q: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100, alias="limit"),
    size: int | None = Query(None, ge=1, le=100),
) -> Any:
    page_size = size if size is not None else limit
    stmt = select(ServiceRequest)

    if current_user.role == "citizen":
        stmt = stmt.where(ServiceRequest.citizen_id == current_user.id)
        stmt = stmt.where(ServiceRequest.is_archived_by_citizen.is_(False))
    elif current_user.role == "centre_employee":
        from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

        employee = session.get(EmployeeProfile, current_user.id)
        if not employee:
            raise HTTPException(status_code=403, detail="Employee profile not found")
        if employee.approval_status != "APPROVED":
            raise HTTPException(status_code=403, detail="Account pending approval by centre")
        stmt = stmt.where(
            ServiceRequest.selected_centre_id == employee.centre_id,
            ServiceRequest.status != "DRAFT",
        )
    elif current_user.role == "centre_administrator":
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, current_user.id)
        if not admin:
            raise HTTPException(status_code=403, detail="Admin profile not found")
        stmt = stmt.where(
            ServiceRequest.selected_centre_id == admin.centre_id,
            ServiceRequest.status != "DRAFT",
        )
    # system_administrator: sees all, no filter

    # Compute status counts for caller's scope before filters
    counts_rows = session.execute(
        select(ServiceRequest.status, func.count(ServiceRequest.id))
        .where(*stmt._where_criteria)
        .group_by(ServiceRequest.status)
    ).all()
    status_counts = {r[0]: r[1] for r in counts_rows}

    if req_status:
        if "," in req_status:
            stmt = stmt.where(ServiceRequest.status.in_(req_status.split(",")))
        else:
            stmt = stmt.where(ServiceRequest.status == req_status)
    if service_id:
        stmt = stmt.where(ServiceRequest.service_id == service_id)

    if q:
        clean_q = q.strip()
        if clean_q.startswith("#"):
            clean_q = clean_q[1:]
        if clean_q:
            escaped_q = clean_q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            search_pattern = f"%{escaped_q}%"
            from sqlalchemy import String, cast

            from app.models.profile import CitizenProfile

            stmt = stmt.outerjoin(
                CitizenProfile, ServiceRequest.citizen_id == CitizenProfile.user_id
            )
            stmt = stmt.where(
                (CitizenProfile.full_name.ilike(search_pattern, escape="\\"))
                | (CitizenProfile.phone.ilike(search_pattern, escape="\\"))
                | (ServiceRequest.service_name_snapshot.ilike(search_pattern, escape="\\"))
                | (cast(ServiceRequest.id, String).ilike(f"{escaped_q}%", escape="\\"))
            )

    # Get total count
    total = session.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    import math

    pages = math.ceil(total / page_size) if total > 0 else 1

    skip = (page - 1) * page_size
    stmt = (
        stmt.order_by(
            func.coalesce(ServiceRequest.submitted_at, ServiceRequest.created_at).desc(),
            ServiceRequest.id.desc(),
        )
        .offset(skip)
        .limit(page_size)
    )
    items = session.scalars(stmt).all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "pages": pages,
        "status_counts": status_counts,
    }


@router.get("/dashboard/stats", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    from sqlalchemy import func

    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    employee = session.get(EmployeeProfile, current_user.id)
    if not employee:
        raise HTTPException(status_code=403, detail="Employee profile not found")

    centre_id = employee.centre_id

    # 1. Status counts (explicitly excluding DRAFT and SUBMITTED)
    counts = session.execute(
        select(ServiceRequest.status, func.count(ServiceRequest.id))
        .where(
            ServiceRequest.selected_centre_id == centre_id,
            ServiceRequest.status.notin_(["DRAFT", "SUBMITTED"]),
        )
        .group_by(ServiceRequest.status)
    ).all()
    status_counts = {row[0]: row[1] for row in counts}

    # 2. Completed today (Asia/Kolkata calendar day boundaries)
    kolkata_tz = ZoneInfo("Asia/Kolkata")
    now_kolkata = datetime.now(kolkata_tz)
    start_of_day_kolkata = datetime(
        now_kolkata.year, now_kolkata.month, now_kolkata.day, tzinfo=kolkata_tz
    )
    start_of_day_utc = start_of_day_kolkata.astimezone(UTC)

    completed_today = (
        session.scalar(
            select(func.count(ServiceRequest.id)).where(
                ServiceRequest.selected_centre_id == centre_id,
                ServiceRequest.status == "COMPLETED",
                func.coalesce(ServiceRequest.completed_at, ServiceRequest.updated_at)
                >= start_of_day_utc,
            )
        )
        or 0
    )

    # 3. Rejected last 30 days (UNABLE_TO_PROCEED)
    thirty_days_ago = datetime.now(UTC) - timedelta(days=30)
    rejected_last_30_days = (
        session.scalar(
            select(func.count(ServiceRequest.id)).where(
                ServiceRequest.selected_centre_id == centre_id,
                ServiceRequest.status == "UNABLE_TO_PROCEED",
                ServiceRequest.updated_at >= thirty_days_ago,
            )
        )
        or 0
    )

    # Status mappings using RequestStatus values:
    # - New Intake: newly submitted requests not yet picked up
    new_count = status_counts.get("WAITING_FOR_CENTRE", 0)

    # - In Progress: requests being processed by the centre
    in_review_count = (
        status_counts.get("ACCEPTED", 0)
        + status_counts.get("UNDER_REVIEW", 0)
        + status_counts.get("READY_FOR_PROCESSING", 0)
        + status_counts.get("PROCESSING", 0)
    )

    # - Awaiting Citizen: requests waiting on the citizen
    # (e.g., a rejected document awaiting re-upload)
    awaiting_citizen_count = (
        status_counts.get("PAYMENT_PENDING", 0)
        + status_counts.get("CORRECTION_REQUIRED", 0)
        + status_counts.get("INTERACTION_REQUIRED", 0)
        + status_counts.get("INTERACTION_SCHEDULED", 0)
    )

    return DashboardStatsResponse(
        new=new_count,
        in_review=in_review_count,
        awaiting_citizen=awaiting_citizen_count,
        completed_today=completed_today,
        rejected_last_30_days=rejected_last_30_days,
    )


@router.get("/dashboard/needs-attention", response_model=list[ServiceRequestResponse])
def get_dashboard_needs_attention(
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    from app.models.document import RequestDocument
    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    employee = session.get(EmployeeProfile, current_user.id)
    if not employee:
        raise HTTPException(status_code=403, detail="Employee profile not found")

    centre_id = employee.centre_id

    # Needs attention ranking:
    # Priority 1: Re-uploaded docs awaiting review
    # (version > 1, is_current=True, in UNDER_REVIEW/CORRECTION_REQUIRED)
    reuploaded_req_ids = session.scalars(
        select(RequestDocument.request_id)
        .join(ServiceRequest, RequestDocument.request_id == ServiceRequest.id)
        .where(
            ServiceRequest.selected_centre_id == centre_id,
            ServiceRequest.status.in_(["UNDER_REVIEW", "CORRECTION_REQUIRED"]),
            RequestDocument.is_current.is_(True),
            RequestDocument.version > 1,
            RequestDocument.status == "PENDING",
        )
        .distinct()
    ).all()

    reuploaded_requests: Sequence[ServiceRequest] = []
    if reuploaded_req_ids:
        reuploaded_requests = session.scalars(
            select(ServiceRequest)
            .where(ServiceRequest.id.in_(reuploaded_req_ids))
            .order_by(ServiceRequest.updated_at.asc())
        ).all()

    # Priority 2: Oldest WAITING_FOR_CENTRE
    waiting_requests = session.scalars(
        select(ServiceRequest)
        .where(
            ServiceRequest.selected_centre_id == centre_id,
            ServiceRequest.status == "WAITING_FOR_CENTRE",
        )
        .order_by(ServiceRequest.created_at.asc())
        .limit(10)
    ).all()

    # Priority 3: Oldest untouched active requests
    untouched_requests = session.scalars(
        select(ServiceRequest)
        .where(
            ServiceRequest.selected_centre_id == centre_id,
            ServiceRequest.status.in_(
                [
                    "ACCEPTED",
                    "UNDER_REVIEW",
                    "READY_FOR_PROCESSING",
                    "PROCESSING",
                    "INTERACTION_SCHEDULED",
                ]
            ),
        )
        .order_by(ServiceRequest.updated_at.asc())
        .limit(10)
    ).all()

    seen_ids = set()
    needs_attention = []
    for req in (*reuploaded_requests, *waiting_requests, *untouched_requests):
        if req.id not in seen_ids:
            seen_ids.add(req.id)
            needs_attention.append(req)
        if len(needs_attention) >= 10:
            break

    return needs_attention


@router.get("/dashboard/recent-activity", response_model=list[RecentActivityItem])
def get_dashboard_recent_activity(
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    employee = session.get(EmployeeProfile, current_user.id)
    if not employee:
        raise HTTPException(status_code=403, detail="Employee profile not found")

    centre_id = employee.centre_id

    # 6. Recent activity
    recent_history = session.execute(
        select(RequestHistory, ServiceRequest.service_name_snapshot, ServiceRequest.citizen_id)
        .join(ServiceRequest, RequestHistory.request_id == ServiceRequest.id)
        .where(ServiceRequest.selected_centre_id == centre_id)
        .order_by(RequestHistory.created_at.desc())
        .limit(20)
    ).all()

    recent_activity = [
        {
            "id": h.RequestHistory.id,
            "request_id": h.RequestHistory.request_id,
            "action": h.RequestHistory.action,
            "note": h.RequestHistory.note,
            "created_at": h.RequestHistory.created_at,
            "actor_id": h.RequestHistory.actor_id,
            "request_service_name": h.service_name_snapshot,
            "request_citizen_id": h.citizen_id,
        }
        for h in recent_history
    ]

    return recent_activity


@router.get("/{request_id}", response_model=ServiceRequestResponse)
def get_request(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_request_access(current_user, service_request, session)
    return service_request


@router.get("/{request_id}/citizen")
def get_request_citizen_details(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_request_access(current_user, service_request, session)

    from app.models.profile import CitizenProfile

    profile = session.get(CitizenProfile, service_request.citizen_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Citizen profile not found")

    return {
        "full_name": profile.full_name,
        "phone": profile.phone,
        "address_text": profile.address_text,
    }


@router.post("/{request_id}/select-centre", response_model=ServiceRequestResponse)
def select_centre(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: SelectCentreRequest,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status != "DRAFT":
        raise HTTPException(status_code=409, detail="Request must be in DRAFT state")

    centre = session.get(AkshayaCentre, body.centre_id)
    if not centre or not centre.is_active:
        raise HTTPException(status_code=404, detail="Centre not found or inactive")

    supported = session.scalar(
        select(CentreSupportedService).where(
            CentreSupportedService.centre_id == body.centre_id,
            CentreSupportedService.service_id == service_request.service_id,
            CentreSupportedService.is_active == True,  # noqa: E712
        )
    )
    if not supported:
        raise HTTPException(status_code=409, detail="Centre does not support this service")

    service_request.selected_centre_id = body.centre_id
    if supported.centre_fee_override is not None:
        service_request.fee_snapshot = supported.centre_fee_override
    session.add(service_request)
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/submit", response_model=ServiceRequestResponse)
def submit_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status != "DRAFT":
        raise HTTPException(status_code=409, detail="Request must be in DRAFT state")
    if not service_request.selected_centre_id:
        raise HTTPException(status_code=409, detail="Centre must be selected before submitting")
    validation = _run_request_pre_validation(session, service_request)
    if not validation.is_valid:
        raise HTTPException(
            status_code=409,
            detail="Required document pre-validation failed",
        )

    now = datetime.now(tz=UTC)
    service_request.submitted_at = now
    _perform_transition(
        session, service_request, current_user, "SUBMITTED", RequestAction.SUBMIT_REQUEST
    )
    session.flush()

    # Atomic transition to WAITING_FOR_CENTRE after routing succeeds
    _perform_transition(
        session,
        service_request,
        current_user,
        "WAITING_FOR_CENTRE",
        RequestAction.SUBMIT_REQUEST_ROUTING,
        notification_event="request_submitted",
        notification_title="Request submitted",
        notification_body="Your request has been submitted to the selected centre.",
    )
    _notify_centre_employees(
        session,
        centre_id=service_request.selected_centre_id,
        request_id=request_id,
        event_type="new_request_arrived",
        title="New Request Arrived",
        body=f"A new request ({request_id}) has arrived at your centre.",
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/pre-validate", response_model=RequestPreValidationResponse)
def pre_validate_request(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> RequestPreValidationResponse:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status not in {"DRAFT", "CORRECTION_REQUIRED"}:
        raise HTTPException(
            status_code=409,
            detail="Pre-validation is available only while drafting or correcting a request",
        )

    return _run_request_pre_validation(session, service_request)


@router.post("/{request_id}/start-review", response_model=ServiceRequestResponse)
def start_request_review(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "ACCEPTED":
        raise HTTPException(status_code=409, detail="Request must be in ACCEPTED state")

    _perform_transition(
        session, service_request, current_user, "UNDER_REVIEW", RequestAction.START_REVIEW
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.get("/{request_id}/documents", response_model=list[RequestDocumentResponse])
def list_request_documents(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    if current_user.role in ("centre_employee", "centre_administrator") and (
        service_request.status in {"COMPLETED", "CLOSED"}
    ):
        return []

    _verify_document_access(current_user, service_request, session)

    documents = session.scalars(
        select(RequestDocument)
        .where(RequestDocument.request_id == request_id)
        .order_by(RequestDocument.requirement_id, RequestDocument.version)
    ).all()
    return documents


@router.post(
    "/{request_id}/documents",
    response_model=RequestDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_request_document(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    requirement_id: Annotated[UUID, Form()],
    file: Annotated[UploadFile, File()],
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status not in {"DRAFT", "CORRECTION_REQUIRED"}:
        raise HTTPException(
            status_code=409,
            detail="Documents can be uploaded only while drafting or correcting a request",
        )

    requirement = session.scalar(
        select(ServiceDocumentRequirement).where(
            ServiceDocumentRequirement.id == requirement_id,
            ServiceDocumentRequirement.service_id == service_request.service_id,
            ServiceDocumentRequirement.is_active.is_(True),
        )
    )
    if not requirement:
        raise HTTPException(status_code=404, detail="Document requirement not found")

    content_type = file.content_type or "application/octet-stream"
    allowed_types = {allowed.mime_type for allowed in requirement.allowed_file_types}
    if allowed_types and content_type not in allowed_types:
        raise HTTPException(status_code=422, detail="Unsupported file type")

    original_filename = PurePath(file.filename or "upload").name[:255] or "upload"
    suffix = Path(original_filename).suffix.lower()
    allowed_extensions = _ALLOWED_EXTENSIONS_BY_MIME.get(content_type)
    if allowed_extensions and suffix not in allowed_extensions:
        raise HTTPException(status_code=422, detail="File extension does not match content type")

    try:
        data = await file.read()
    finally:
        await file.close()

    size = len(data)
    max_size = requirement.max_file_size_bytes or get_settings().max_upload_size_bytes
    if size == 0:
        raise HTTPException(status_code=422, detail="Uploaded file must not be empty")
    if size > max_size:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds allowed size")

    now = datetime.now(tz=UTC)
    existing_documents = session.scalars(
        select(RequestDocument).where(
            RequestDocument.request_id == request_id,
            RequestDocument.requirement_id == requirement_id,
            RequestDocument.is_current.is_(True),
        )
    ).all()
    for existing_document in existing_documents:
        existing_document.is_current = False
        existing_document.replaced_at = now
        session.add(existing_document)

    latest_version = (
        session.scalar(
            select(RequestDocument.version)
            .where(
                RequestDocument.request_id == request_id,
                RequestDocument.requirement_id == requirement_id,
            )
            .order_by(RequestDocument.version.desc())
            .limit(1)
        )
        or 0
    )
    storage_key = _write_private_upload(
        request_id=request_id,
        original_filename=original_filename,
        data=data,
    )
    document = RequestDocument(
        request_id=request_id,
        requirement_id=requirement_id,
        uploaded_by_id=current_user.id,
        storage_key=storage_key,
        original_filename=original_filename,
        content_type=content_type,
        size_bytes=size,
        sha256=sha256(data).hexdigest(),
        version=latest_version + 1,
        is_current=True,
        uploaded_at=now,
    )
    session.add(document)

    if service_request.status == "CORRECTION_REQUIRED":
        session.flush()

        # Notify the assigned employee, or the centre employees if unassigned
        assignments = session.scalars(
            select(RequestAssignment).where(
                RequestAssignment.request_id == request_id,
                RequestAssignment.is_active.is_(True),
            )
        ).all()
        if assignments:
            for assignment in assignments:
                _safe_add_notification(
                    session,
                    user_id=assignment.employee_id,
                    request_id=request_id,
                    event_type="document_reuploaded",
                    title="Document Re-uploaded",
                    body=f"A rejected document for request {request_id} has been re-uploaded.",
                )
        elif service_request.selected_centre_id:
            _notify_centre_employees(
                session,
                centre_id=service_request.selected_centre_id,
                request_id=request_id,
                event_type="document_reuploaded",
                title="Document Re-uploaded",
                body=f"A rejected document for request {request_id} has been re-uploaded.",
            )

        pending_reupload = (
            session.scalar(
                select(func.count())
                .select_from(RequestDocument)
                .where(
                    RequestDocument.request_id == request_id,
                    RequestDocument.is_current.is_(True),
                    RequestDocument.status == "REUPLOAD_REQUIRED",
                )
            )
            or 0
        )
        if pending_reupload == 0:
            _perform_transition(
                session,
                service_request,
                current_user,
                "UNDER_REVIEW",
                RequestAction.SUBMIT_CORRECTION,
                note="All replacements uploaded.",
            )

    session.commit()
    session.refresh(document)
    return document


@router.post(
    "/{request_id}/documents/attach-from-vault",
    response_model=RequestDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def attach_vault_document_to_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: AttachFromVaultRequest,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status not in {"DRAFT", "CORRECTION_REQUIRED"}:
        raise HTTPException(
            status_code=409,
            detail="Documents can be attached only while drafting or correcting a request",
        )

    vault_doc = session.get(VaultDocument, body.vault_document_id)
    if not vault_doc:
        raise HTTPException(status_code=404, detail="Vault document not found")
    if vault_doc.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    requirement = session.scalar(
        select(ServiceDocumentRequirement).where(
            ServiceDocumentRequirement.id == body.requirement_id,
            ServiceDocumentRequirement.service_id == service_request.service_id,
            ServiceDocumentRequirement.is_active.is_(True),
        )
    )
    if not requirement:
        raise HTTPException(status_code=404, detail="Document requirement not found")

    allowed_types = {allowed.mime_type for allowed in requirement.allowed_file_types}
    if allowed_types and vault_doc.content_type not in allowed_types:
        raise HTTPException(status_code=422, detail="Unsupported file type for this requirement")

    max_size = requirement.max_file_size_bytes or get_settings().max_upload_size_bytes
    if vault_doc.size_bytes > max_size:
        raise HTTPException(status_code=413, detail="Vault document exceeds requirement size limit")

    root = Path(get_settings().file_storage_path).resolve()
    src_path = (root / vault_doc.storage_key).resolve()
    if root not in src_path.parents or not src_path.is_file():
        raise HTTPException(status_code=404, detail="Vault file not found in storage")
    data = src_path.read_bytes()

    now = datetime.now(tz=UTC)
    existing_documents = session.scalars(
        select(RequestDocument).where(
            RequestDocument.request_id == request_id,
            RequestDocument.requirement_id == body.requirement_id,
            RequestDocument.is_current.is_(True),
        )
    ).all()
    for existing_document in existing_documents:
        existing_document.is_current = False
        existing_document.replaced_at = now
        session.add(existing_document)

    latest_version = (
        session.scalar(
            select(RequestDocument.version)
            .where(
                RequestDocument.request_id == request_id,
                RequestDocument.requirement_id == body.requirement_id,
            )
            .order_by(RequestDocument.version.desc())
            .limit(1)
        )
        or 0
    )
    storage_key = _write_private_upload(
        request_id=request_id,
        original_filename=vault_doc.original_filename,
        data=data,
    )
    document = RequestDocument(
        request_id=request_id,
        requirement_id=body.requirement_id,
        uploaded_by_id=current_user.id,
        storage_key=storage_key,
        original_filename=vault_doc.original_filename,
        content_type=vault_doc.content_type,
        size_bytes=len(data),
        sha256=sha256(data).hexdigest(),
        version=latest_version + 1,
        is_current=True,
        uploaded_at=now,
    )
    session.add(document)

    if service_request.status == "CORRECTION_REQUIRED":
        session.flush()
        pending_reupload = (
            session.scalar(
                select(func.count())
                .select_from(RequestDocument)
                .where(
                    RequestDocument.request_id == request_id,
                    RequestDocument.is_current.is_(True),
                    RequestDocument.status == "REUPLOAD_REQUIRED",
                )
            )
            or 0
        )
        if pending_reupload == 0:
            _perform_transition(
                session,
                service_request,
                current_user,
                "UNDER_REVIEW",
                RequestAction.SUBMIT_CORRECTION,
                note="All replacements attached from vault.",
            )

    session.commit()
    session.refresh(document)
    return document


@router.get("/{request_id}/documents/{document_id}/download")
def download_request_document(
    request_id: UUID,
    document_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> FileResponse:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_document_access(current_user, service_request, session)

    document = session.scalar(
        select(RequestDocument).where(
            RequestDocument.id == document_id,
            RequestDocument.request_id == request_id,
        )
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    path = _resolve_storage_path(document.storage_key)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Document file not found")

    disposition = (
        "inline" if current_user.role in ("centre_employee", "centre_admin") else "attachment"
    )

    headers = {"Content-Disposition": f'{disposition}; filename="{document.original_filename}"'}
    return FileResponse(
        path,
        media_type=document.content_type,
        headers=headers,
    )


@router.get(
    "/{request_id}/document-reviews",
    response_model=list[RequestDocumentReviewResponse],
)
def list_document_reviews(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_document_access(current_user, service_request, session)

    reviews = session.scalars(
        select(RequestDocumentReview)
        .where(RequestDocumentReview.request_id == request_id)
        .order_by(RequestDocumentReview.created_at.asc())
    ).all()
    return reviews


@router.post(
    "/{request_id}/documents/{document_id}/review",
    response_model=RequestDocumentReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
def review_request_document(
    *,
    request_id: UUID,
    document_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
    body: RequestDocumentReviewCreate,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "UNDER_REVIEW":
        raise HTTPException(status_code=409, detail="Request must be in UNDER_REVIEW state")

    if body.decision not in DOCUMENT_REVIEW_DECISIONS:
        raise HTTPException(status_code=422, detail="Unsupported review decision")
    if body.decision != "APPROVED" and not body.reason:
        raise HTTPException(status_code=422, detail="A reason is required for this decision")

    document = session.scalar(
        select(RequestDocument).where(
            RequestDocument.id == document_id,
            RequestDocument.request_id == request_id,
            RequestDocument.is_current.is_(True),
        )
    )
    if not document:
        raise HTTPException(status_code=404, detail="Current document not found")

    review = RequestDocumentReview(
        request_id=request_id,
        document_id=document_id,
        requirement_id=document.requirement_id,
        reviewer_id=current_user.id,
        decision=body.decision,
        reason=body.reason,
    )
    session.add(review)

    now = datetime.now(tz=UTC)
    if body.decision == "APPROVED":
        document.status = "VERIFIED"
        document.verified_at = now
        document.verified_by_id = current_user.id
    elif body.decision == "REPLACEMENT_REQUESTED":
        document.status = "REUPLOAD_REQUIRED"
        document.employee_remarks = body.reason
    elif body.decision == "REJECTED":
        document.status = "REJECTED"
        document.employee_remarks = body.reason
    session.add(document)

    if body.decision != "APPROVED":
        _perform_transition(
            session,
            service_request,
            current_user,
            "CORRECTION_REQUIRED",
            RequestAction.DOCUMENT_CORRECTION_REQUIRED,
            note=body.reason,
            notification_event="correction_required",
            notification_title="Correction required",
            notification_body=body.reason,
        )
    else:
        from app.models.assignment import RequestHistory

        history = RequestHistory(
            request_id=request_id,
            actor_id=current_user.id,
            action=RequestAction.DOCUMENT_APPROVED.value,
            from_status=service_request.status,
            to_status=service_request.status,
            note=f"Document {document.original_filename} approved",
        )
        session.add(history)

    session.commit()
    session.refresh(review)
    return review


def _serialize_interaction(
    session: Session, interaction: RequestInteraction
) -> RequestInteractionResponse:
    slot = session.get(CentreVisitSlot, interaction.slot_id) if interaction.slot_id else None
    staff_name: str | None = None
    if slot:
        emp = session.get(EmployeeProfile, slot.assigned_staff_id)
        staff_name = emp.full_name if emp else None
    return RequestInteractionResponse(
        id=interaction.id,
        request_id=interaction.request_id,
        requirement_id=interaction.requirement_id,
        requested_by_id=interaction.requested_by_id,
        scheduled_by_id=interaction.scheduled_by_id,
        outcome_recorded_by_id=interaction.outcome_recorded_by_id,
        status=interaction.status,
        reason=interaction.reason,
        instructions=interaction.instructions,
        scheduled_at=interaction.scheduled_at,
        slot_id=interaction.slot_id,
        postpone_count=interaction.postpone_count,
        outcome_note=interaction.outcome_note,
        attending_staff_id=slot.assigned_staff_id if slot else None,
        attending_staff_name=staff_name,
        slot_date=slot.slot_date if slot else None,
        slot_start_time=slot.start_time if slot else None,
        slot_end_time=slot.end_time if slot else None,
        created_at=interaction.created_at,
        updated_at=interaction.updated_at,
    )


def _allot_visit_slot_for_interaction(
    *,
    session: Session,
    service_request: ServiceRequest,
    interaction: RequestInteraction,
    actor_user: User,
    slot_date: date,
    start_time: time,
    attending_staff_id: UUID,
) -> CentreVisitSlot:
    if not service_request.selected_centre_id:
        raise HTTPException(status_code=409, detail="Request has no selected centre")

    staff_profile = session.get(EmployeeProfile, attending_staff_id)
    staff_user = session.get(User, attending_staff_id)
    if (
        not staff_profile
        or not staff_user
        or not staff_user.is_active
        or staff_profile.approval_status != "APPROVED"
        or staff_profile.centre_id != service_request.selected_centre_id
    ):
        raise HTTPException(
            status_code=422,
            detail="Attending staff must be an active approved employee of the request's centre",
        )

    settings_row = session.get(CentreSlotSettings, service_request.selected_centre_id)
    if settings_row:
        working_days = {int(d) for d in settings_row.working_days.split(",") if d != ""}
        win_start = settings_row.start_time
        win_end = settings_row.end_time
        slot_len = settings_row.slot_length_minutes
    else:
        working_days = {0, 1, 2, 3, 4, 5}
        win_start = time(9, 30)
        win_end = time(17, 0)
        slot_len = 15

    if slot_date.weekday() not in working_days:
        raise HTTPException(
            status_code=422,
            detail="Selected date is outside the centre's working days",
        )

    end_dt = datetime.combine(slot_date, start_time) + timedelta(minutes=slot_len)
    if end_dt.date() != slot_date or start_time < win_start or end_dt.time() > win_end:
        raise HTTPException(
            status_code=422,
            detail=f"Slot must fall within centre working hours ({win_start} - {win_end})",
        )
    end_time = end_dt.time()

    overlapping = session.scalar(
        select(CentreVisitSlot).where(
            CentreVisitSlot.assigned_staff_id == attending_staff_id,
            CentreVisitSlot.slot_date == slot_date,
            CentreVisitSlot.start_time < end_time,
            CentreVisitSlot.end_time > start_time,
        )
    )
    if overlapping:
        raise HTTPException(
            status_code=409,
            detail="Attending staff member already has a visit slot booked at this time",
        )

    slot = CentreVisitSlot(
        centre_id=service_request.selected_centre_id,
        assigned_staff_id=attending_staff_id,
        slot_date=slot_date,
        start_time=start_time,
        end_time=end_time,
        capacity=1,
        booked_count=1,
        is_active=True,
        created_by_id=actor_user.id,
    )
    session.add(slot)
    try:
        session.flush()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Attending staff member already has a visit slot booked at this time",
        ) from None

    interaction.slot_id = slot.id
    interaction.status = "SCHEDULED"
    interaction.scheduled_at = datetime.combine(slot_date, start_time, tzinfo=UTC)
    interaction.scheduled_by_id = actor_user.id
    session.add(interaction)
    return slot


@router.get("/{request_id}/interactions", response_model=list[RequestInteractionResponse])
def list_request_interactions(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_document_access(current_user, service_request, session)
    interactions = session.scalars(
        select(RequestInteraction)
        .where(RequestInteraction.request_id == request_id)
        .order_by(RequestInteraction.created_at.asc())
    ).all()
    return [_serialize_interaction(session, item) for item in interactions]


@router.post(
    "/{request_id}/require-interaction",
    response_model=RequestInteractionResponse,
    status_code=status.HTTP_201_CREATED,
)
def require_request_interaction(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
    body: RequireInteractionRequest,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status not in {"UNDER_REVIEW", "CORRECTION_REQUIRED"}:
        raise HTTPException(status_code=409, detail="Request is not ready for interaction request")

    requirement = session.scalar(
        select(ServiceInteractionRequirement).where(
            ServiceInteractionRequirement.id == body.requirement_id,
            ServiceInteractionRequirement.service_id == service_request.service_id,
            ServiceInteractionRequirement.is_active.is_(True),
        )
    )
    if not requirement:
        raise HTTPException(status_code=404, detail="Interaction requirement not found")

    interaction = RequestInteraction(
        request_id=request_id,
        requirement_id=body.requirement_id,
        requested_by_id=current_user.id,
        status="REQUESTED",
        reason=body.reason,
        instructions=body.instructions,
    )
    session.add(interaction)
    _perform_transition(
        session,
        service_request,
        current_user,
        "INTERACTION_REQUIRED",
        RequestAction.INTERACTION_REQUIRED,
        note=body.reason,
        notification_event="interaction_required",
        notification_title="Interaction required",
        notification_body=body.reason,
    )
    session.commit()
    session.refresh(interaction)
    return interaction


@router.post("/{request_id}/schedule-interaction", response_model=RequestInteractionResponse)
def schedule_request_interaction(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: ScheduleInteractionRequest,
) -> Any:
    if current_user.role == "centre_employee":
        from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

        emp = session.get(EmployeeProfile, current_user.id)
        if not emp or emp.approval_status != "APPROVED":
            raise HTTPException(status_code=403, detail="Account pending approval by centre")

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if current_user.role == "citizen":
        if service_request.citizen_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role == "centre_employee":
        _verify_active_assignment(current_user, service_request, session)
    else:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status != "INTERACTION_REQUIRED":
        raise HTTPException(status_code=409, detail="Request must require interaction")

    interaction = session.scalar(
        select(RequestInteraction).where(
            RequestInteraction.id == body.interaction_id,
            RequestInteraction.request_id == request_id,
            RequestInteraction.status.in_(["REQUESTED", "MISSED"]),
        )
    )
    if not interaction:
        raise HTTPException(status_code=404, detail="Schedulable interaction not found")

    interaction.status = "SCHEDULED"
    interaction.scheduled_at = body.scheduled_at
    interaction.scheduled_by_id = current_user.id
    session.add(interaction)
    _perform_transition(
        session,
        service_request,
        current_user,
        "INTERACTION_SCHEDULED",
        RequestAction.INTERACTION_SCHEDULED,
        notification_event="interaction_scheduled",
        notification_title="Interaction scheduled",
        notification_body="Your centre interaction has been scheduled.",
    )
    session.commit()
    session.refresh(interaction)
    return interaction


@router.post(
    "/{request_id}/interactions/{interaction_id}/outcome",
    response_model=RequestInteractionResponse,
)
def record_interaction_outcome(
    *,
    request_id: UUID,
    interaction_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
    body: InteractionOutcomeRequest,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "INTERACTION_SCHEDULED":
        raise HTTPException(status_code=409, detail="Request must have scheduled interaction")
    if body.outcome not in {"COMPLETED", "MISSED"}:
        raise HTTPException(status_code=422, detail="Unsupported interaction outcome")

    interaction = session.scalar(
        select(RequestInteraction).where(
            RequestInteraction.id == interaction_id,
            RequestInteraction.request_id == request_id,
            RequestInteraction.status == "SCHEDULED",
        )
    )
    if not interaction:
        raise HTTPException(status_code=404, detail="Scheduled interaction not found")

    interaction.status = body.outcome
    interaction.outcome_note = body.note
    interaction.outcome_recorded_by_id = current_user.id

    if body.outcome == "MISSED":
        # A missed slot without postponement counts as one postponement
        interaction.postpone_count += 1
        old_slot_id = interaction.slot_id
        interaction.slot_id = None
        session.add(interaction)
        session.flush()
        if old_slot_id is not None:
            missed_slot = session.get(CentreVisitSlot, old_slot_id)
            if missed_slot:
                session.delete(missed_slot)
        if interaction.postpone_count >= 3 and service_request.selected_centre_id:
            admins = session.scalars(
                select(CentreAdministrator).where(
                    CentreAdministrator.centre_id == service_request.selected_centre_id
                )
            ).all()
            for admin in admins:
                _safe_add_notification(
                    session,
                    user_id=admin.user_id,
                    request_id=service_request.id,
                    event_type="interaction_missed_escalation",
                    title="Missed visit requires Manager decision",
                    body="A citizen missed their scheduled visit after reaching the postponement limit. Please reschedule or cancel.",
                )

    session.add(interaction)

    next_status = "UNDER_REVIEW" if body.outcome == "COMPLETED" else "INTERACTION_REQUIRED"
    outcome_action = RequestAction(f"interaction_{body.outcome.lower()}")
    _perform_transition(
        session, service_request, current_user, next_status, outcome_action, note=body.note
    )
    session.commit()
    session.refresh(interaction)
    return _serialize_interaction(session, interaction)


@router.post("/{request_id}/interactions/allot-slot", response_model=RequestInteractionResponse)
def allot_visit_slot(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: AllotVisitSlotRequest,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    if current_user.role == "centre_employee":
        emp = session.get(EmployeeProfile, current_user.id)
        if not emp or emp.approval_status != "APPROVED":
            raise HTTPException(status_code=403, detail="Account pending approval by centre")
        if emp.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized for another centre")
        _verify_active_assignment(current_user, service_request, session)
    elif current_user.role == "centre_administrator":
        admin = session.get(CentreAdministrator, current_user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized for another centre")
    else:
        raise HTTPException(status_code=403, detail="Only centre staff can allot visit slots")

    if service_request.status != "INTERACTION_REQUIRED":
        raise HTTPException(status_code=409, detail="Request must require interaction")

    interaction = session.scalar(
        select(RequestInteraction).where(
            RequestInteraction.id == body.interaction_id,
            RequestInteraction.request_id == request_id,
            RequestInteraction.status.in_(["REQUESTED", "MISSED"]),
        )
    )
    if not interaction:
        raise HTTPException(status_code=404, detail="Schedulable interaction not found")

    slot = _allot_visit_slot_for_interaction(
        session=session,
        service_request=service_request,
        interaction=interaction,
        actor_user=current_user,
        slot_date=body.slot_date,
        start_time=body.start_time,
        attending_staff_id=body.attending_staff_id,
    )
    _perform_transition(
        session,
        service_request,
        current_user,
        "INTERACTION_SCHEDULED",
        RequestAction.INTERACTION_SCHEDULED,
        note=f"Allotted visit slot {slot.slot_date} {slot.start_time}-{slot.end_time}",
        notification_event="interaction_scheduled",
        notification_title="CRITICAL: Visit slot allotted",
        notification_body=f"Your centre visit is allotted for {slot.slot_date} at {slot.start_time}.",
    )
    session.commit()
    session.refresh(interaction)
    return _serialize_interaction(session, interaction)


@router.post(
    "/{request_id}/interactions/{interaction_id}/postpone",
    response_model=RequestInteractionResponse,
)
def postpone_visit_slot(
    *,
    request_id: UUID,
    interaction_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: PostponeVisitSlotRequest,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status != "INTERACTION_SCHEDULED":
        raise HTTPException(status_code=409, detail="Request must have a scheduled interaction")

    interaction = session.scalar(
        select(RequestInteraction).where(
            RequestInteraction.id == interaction_id,
            RequestInteraction.request_id == request_id,
            RequestInteraction.status == "SCHEDULED",
        )
    )
    if not interaction:
        raise HTTPException(status_code=404, detail="Scheduled interaction not found")

    if interaction.postpone_count >= 3:
        raise HTTPException(
            status_code=409,
            detail="Maximum of 3 postponements reached. A missed visit must be reviewed by the Centre Manager.",
        )

    old_slot_id = interaction.slot_id
    interaction.postpone_count += 1
    interaction.slot_id = None
    interaction.status = "REQUESTED"
    interaction.scheduled_at = None
    session.add(interaction)
    session.flush()

    if old_slot_id is not None:
        old_slot = session.get(CentreVisitSlot, old_slot_id)
        if old_slot:
            session.delete(old_slot)

    _perform_transition(
        session,
        service_request,
        current_user,
        "INTERACTION_REQUIRED",
        RequestAction.INTERACTION_RESCHEDULED,
        note=body.reason or f"Citizen postponed visit (#{interaction.postpone_count}); awaiting staff re-allotment",
        notification_event="interaction_postponed",
        notification_title="Visit postponed by citizen",
        notification_body="Citizen postponed the visit. Please allot a new visit slot.",
    )
    session.commit()
    session.refresh(interaction)
    return _serialize_interaction(session, interaction)


@router.post(
    "/{request_id}/interactions/{interaction_id}/manager-decision",
    response_model=RequestInteractionResponse,
)
def manager_interaction_decision(
    *,
    request_id: UUID,
    interaction_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCentreAdmin,
    body: ManagerInteractionDecisionRequest,
) -> Any:
    admin = session.get(CentreAdministrator, current_user.id)
    if not admin:
        raise HTTPException(status_code=403, detail="Centre administrator profile not found")

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.selected_centre_id != admin.centre_id:
        raise HTTPException(status_code=403, detail="Not authorized for another centre")

    interaction = session.scalar(
        select(RequestInteraction).where(
            RequestInteraction.id == interaction_id,
            RequestInteraction.request_id == request_id,
            RequestInteraction.status == "MISSED",
        )
    )
    if not interaction:
        raise HTTPException(status_code=404, detail="Missed interaction not found")

    if body.decision == "RESCHEDULE":
        if body.slot_date is None or body.start_time is None or body.attending_staff_id is None:
            raise HTTPException(
                status_code=422,
                detail="slot_date, start_time, and attending_staff_id are required to reschedule",
            )
        slot = _allot_visit_slot_for_interaction(
            session=session,
            service_request=service_request,
            interaction=interaction,
            actor_user=current_user,
            slot_date=body.slot_date,
            start_time=body.start_time,
            attending_staff_id=body.attending_staff_id,
        )
        _perform_transition(
            session,
            service_request,
            current_user,
            "INTERACTION_SCHEDULED",
            RequestAction.INTERACTION_RESCHEDULED,
            note=body.reason
            or f"Centre Manager rescheduled missed visit to {slot.slot_date} {slot.start_time}",
            notification_event="interaction_scheduled",
            notification_title="CRITICAL: Visit rescheduled by Centre Manager",
            notification_body=f"Your visit has been rescheduled to {slot.slot_date} at {slot.start_time}.",
        )
        log_audit(
            session,
            actor_id=current_user.id,
            action="manager_reschedule_missed_visit",
            target_resource_type="ServiceRequest",
            target_resource_id=str(service_request.id),
            details={"interaction_id": str(interaction.id), "slot_id": str(slot.id)},
        )
        session.commit()
        session.refresh(interaction)
        return _serialize_interaction(session, interaction)

    # decision == "CANCEL": treated as citizen cancellation at stage 3 (Ready for Visit)
    # applying 6.4 retention/refund rules.
    now = datetime.now(tz=UTC)
    interaction.status = "CANCELLED"
    interaction.slot_id = None
    interaction.outcome_note = body.reason or "Cancelled by Centre Manager after missed visit"
    interaction.outcome_recorded_by_id = current_user.id
    session.add(interaction)

    payments = session.scalars(
        select(RequestPayment).where(RequestPayment.request_id == request_id)
    ).all()
    for p in payments:
        if p.status == "PENDING":
            p.status = "CANCELLED"
            p.cancelled_at = now
            session.add(p)
        elif p.status == "CONFIRMED" and p.provider != "refund":
            refund_record = RequestPayment(
                request_id=request_id,
                amount=p.amount,
                currency=p.currency,
                status="CONFIRMED",
                provider="refund",
                provider_reference=f"refund_{p.id}_{uuid4().hex[:8]}",
                components_json=json.dumps(
                    {
                        "type": "refund",
                        "stage_reached": 3,
                        "stage_name": "READY_FOR_VISIT",
                        "original_payment_id": str(p.id),
                        "retained_amount": "0.00",
                        "refund_amount": str(p.amount),
                    }
                ),
                confirmed_at=now,
            )
            session.add(refund_record)

    active_assignments = session.scalars(
        select(RequestAssignment).where(
            RequestAssignment.request_id == request_id,
            RequestAssignment.is_active.is_(True),
        )
    ).all()
    for assignment in active_assignments:
        assignment.is_active = False
        assignment.revoked_at = now
        session.add(assignment)
        _safe_add_notification(
            session,
            user_id=assignment.employee_id,
            request_id=request_id,
            event_type="request_cancelled",
            title="Request cancelled by Centre Manager",
            body=interaction.outcome_note,
        )

    service_request.cancelled_at = now
    _perform_transition(
        session,
        service_request,
        current_user,
        "CANCELLED",
        RequestAction.CANCEL,
        note=interaction.outcome_note,
        notification_event="request_cancelled",
        notification_title="Request cancelled after missed visit",
        notification_body=interaction.outcome_note,
    )
    log_audit(
        session,
        actor_id=current_user.id,
        action="manager_cancel_missed_visit",
        target_resource_type="ServiceRequest",
        target_resource_id=str(service_request.id),
        details={"interaction_id": str(interaction.id), "stage_reached": 3},
    )
    session.commit()
    session.refresh(interaction)
    return _serialize_interaction(session, interaction)


@router.get("/{request_id}/messages", response_model=list[RequestMessageResponse])
def list_request_messages(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_message_access(current_user, service_request, session)
    if service_request.status in {"DRAFT", "SUBMITTED", "WAITING_FOR_CENTRE"}:
        return []
    messages = session.scalars(
        select(RequestMessage)
        .where(RequestMessage.request_id == request_id)
        .order_by(RequestMessage.created_at.asc())
    ).all()
    return messages


@router.post(
    "/{request_id}/messages",
    response_model=RequestMessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_request_message(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: RequestMessageCreate,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_message_access(current_user, service_request, session, for_sending=True)
    content = body.body.strip()
    if not content:
        raise HTTPException(status_code=422, detail="Message cannot be empty")
    conv = session.scalar(select(Conversation).where(Conversation.request_id == request_id))
    now = datetime.now(tz=UTC)
    message = RequestMessage(
        request_id=request_id,
        conversation_id=conv.id if conv else None,
        sender_id=current_user.id,
        body=content,
        created_at=now,
    )
    session.add(message)
    if conv:
        conv.updated_at = now
        session.add(conv)
    session.commit()
    session.refresh(message)
    return message


@router.post("/{request_id}/mark-ready", response_model=ServiceRequestResponse)
def mark_request_ready(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "UNDER_REVIEW":
        raise HTTPException(status_code=409, detail="Request must be in UNDER_REVIEW state")
    _verify_ready_for_processing_preconditions(session, service_request)

    _perform_transition(
        session, service_request, current_user, "READY_FOR_PROCESSING", RequestAction.MARK_READY
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/start-processing", response_model=ServiceRequestResponse)
def start_request_processing(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "READY_FOR_PROCESSING":
        raise HTTPException(status_code=409, detail="Request must be READY_FOR_PROCESSING")

    _perform_transition(
        session, service_request, current_user, "PROCESSING", RequestAction.START_PROCESSING
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/unable-to-proceed", response_model=ServiceRequestResponse)
def mark_unable_to_proceed(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
    body: UnableToProceedRequest,
) -> Any:

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status not in {
        "UNDER_REVIEW",
        "INTERACTION_REQUIRED",
        "INTERACTION_SCHEDULED",
        "READY_FOR_PROCESSING",
        "PROCESSING",
    }:
        raise HTTPException(status_code=409, detail="Request cannot be marked unable to proceed")
    if not body.reason.strip():
        raise HTTPException(status_code=422, detail="Reason is required")

    _perform_transition(
        session,
        service_request,
        current_user,
        "UNABLE_TO_PROCEED",
        RequestAction.UNABLE_TO_PROCEED,
        note=body.reason,
        notification_event="request_unable_to_proceed",
        notification_title="Request Unable to Proceed",
        notification_body=f"Your request could not proceed. Reason: {body.reason}",
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/cancel", response_model=ServiceRequestResponse)
def cancel_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> Any:
    from datetime import datetime

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    allowed_cancel_states = {
        "DRAFT",
        "SUBMITTED",
        "WAITING_FOR_CENTRE",
        "ACCEPTED",
        "UNDER_REVIEW",
        "CORRECTION_REQUIRED",
        "INTERACTION_REQUIRED",
        "INTERACTION_SCHEDULED",
    }
    if service_request.status not in allowed_cancel_states:
        raise HTTPException(
            status_code=400, detail=f"Cannot cancel request in state: {service_request.status}"
        )

    now = datetime.now(tz=UTC)
    existing_assignments = session.scalars(
        select(RequestAssignment).where(
            RequestAssignment.request_id == request_id,
            RequestAssignment.is_active.is_(True),
        )
    ).all()
    if existing_assignments:
        for existing in existing_assignments:
            existing.is_active = False
            existing.revoked_at = now
            session.add(existing)
            _safe_add_notification(
                session,
                user_id=existing.employee_id,
                request_id=request_id,
                event_type="request_cancelled",
                title="Request cancelled",
                body=f"Request {request_id} was cancelled by the citizen.",
            )
    elif service_request.selected_centre_id:
        _notify_centre_employees(
            session,
            centre_id=service_request.selected_centre_id,
            request_id=request_id,
            event_type="request_cancelled",
            title="Request cancelled",
            body=f"Request {request_id} was cancelled by the citizen.",
        )

    service_request.cancelled_at = now
    _perform_transition(
        session,
        service_request,
        current_user,
        "CANCELLED",
        RequestAction.CANCEL,
        note="Cancelled by citizen",
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/reassign", response_model=ServiceRequestResponse)
def reassign_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: ReassignRequest,
) -> Any:
    from datetime import datetime

    from sqlalchemy import func

    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    if current_user.role not in {"centre_administrator", "system_administrator"}:
        raise HTTPException(status_code=403, detail="Not authorized")

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    if current_user.role == "centre_administrator":
        admin = session.get(CentreAdministrator, current_user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")

    if service_request.status in {
        "DRAFT",
        "SUBMITTED",
        "WAITING_FOR_CENTRE",
        "COMPLETED",
        "CLOSED",
        "CANCELLED",
        "UNABLE_TO_PROCEED",
    }:
        raise HTTPException(
            status_code=409, detail="Request cannot be reassigned in its current state"
        )

    target_employee = session.get(EmployeeProfile, body.employee_id)
    if not target_employee or not target_employee.is_available:
        raise HTTPException(status_code=400, detail="Target employee not available")

    if body.centre_id and body.centre_id != service_request.selected_centre_id:
        if current_user.role != "system_administrator":
            raise HTTPException(
                status_code=403, detail="Only system admin can change centre during reassignment"
            )
        supported = session.scalar(
            select(CentreSupportedService).where(
                CentreSupportedService.centre_id == body.centre_id,
                CentreSupportedService.service_id == service_request.service_id,
                CentreSupportedService.is_active.is_(True),
            )
        )
        if not supported:
            raise HTTPException(
                status_code=409, detail="Target centre does not support this service"
            )
        service_request.selected_centre_id = body.centre_id
        if supported.centre_fee_override is not None:
            service_request.fee_snapshot = supported.centre_fee_override
    elif target_employee.centre_id != service_request.selected_centre_id:
        raise HTTPException(
            status_code=409, detail="Target employee does not belong to the request's centre"
        )

    active_count = (
        session.scalar(
            select(func.count())
            .select_from(RequestAssignment)
            .join(ServiceRequest, ServiceRequest.id == RequestAssignment.request_id)
            .where(
                RequestAssignment.employee_id == body.employee_id,
                RequestAssignment.is_active.is_(True),
                ServiceRequest.status.notin_(TERMINAL_REQUEST_STATUSES),
            )
        )
        or 0
    )
    if active_count >= target_employee.max_active_requests:
        raise HTTPException(status_code=409, detail="Target employee is at maximum capacity")

    now = datetime.now(tz=UTC)
    existing_assignments = session.scalars(
        select(RequestAssignment).where(
            RequestAssignment.request_id == request_id,
            RequestAssignment.is_active.is_(True),
        )
    ).all()
    for existing in existing_assignments:
        existing.is_active = False
        existing.revoked_at = now
        session.add(existing)

    new_assignment = RequestAssignment(
        request_id=request_id,
        employee_id=body.employee_id,
        is_active=True,
        assigned_at=now,
    )
    session.add(new_assignment)

    history = RequestHistory(
        request_id=request_id,
        actor_id=current_user.id,
        action=RequestAction.REASSIGN.value,
        from_status=service_request.status,
        to_status=service_request.status,
        note=f"Reassigned to {body.employee_id}",
    )
    session.add(history)

    _safe_add_notification(
        session,
        user_id=body.employee_id,
        request_id=request_id,
        event_type="request_assigned",
        title="Request reassigned",
        body=f"Request {request_id} was reassigned to you.",
    )

    conv = session.scalar(select(Conversation).where(Conversation.request_id == request_id))
    if conv:
        conv.staff_id = body.employee_id
        session.add(conv)
        # Add system message: "Chat handed over to <staff name>"
        staff_name = target_employee.full_name or "new staff"
        sys_msg = RequestMessage(
            request_id=request_id,
            conversation_id=conv.id,
            sender_id=body.employee_id,
            body=f"Chat handed over to {staff_name}",
            is_system=True,
            created_at=now,
        )
        session.add(sys_msg)

    session.add(service_request)
    session.commit()
    session.refresh(service_request)
    return service_request


@router.get("/{request_id}/payments", response_model=list[RequestPaymentResponse])
def list_request_payments(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Service request not found")
    if current_user.role == "citizen":
        if service_request.citizen_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role == "centre_employee":
        from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

        emp = session.get(EmployeeProfile, current_user.id)
        if not emp or emp.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role == "centre_administrator":
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, current_user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role == "system_administrator":
        pass
    else:
        raise HTTPException(status_code=403, detail="Not authorized")
    return session.scalars(
        select(RequestPayment)
        .where(RequestPayment.request_id == request_id)
        .order_by(RequestPayment.requested_at.asc())
    ).all()


@router.post("/{request_id}/request-payment", response_model=RequestPaymentResponse)
def request_payment(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status not in {"PROCESSING", "UNDER_REVIEW"}:
        raise HTTPException(
            status_code=409, detail="Request must be in UNDER_REVIEW or PROCESSING state"
        )
    if service_request.status == "UNDER_REVIEW":
        _verify_ready_for_processing_preconditions(session, service_request)
    if not service_request.fee_snapshot or service_request.fee_snapshot <= 0:
        raise HTTPException(status_code=409, detail="No payment is required for this request")

    existing = session.scalar(
        select(RequestPayment).where(
            RequestPayment.request_id == request_id,
            RequestPayment.status == "PENDING",
        )
    )
    if existing:
        return existing

    settings = get_settings()
    provider = (
        "razorpay"
        if settings.razorpay_key_id and settings.razorpay_key_id != "rzp_test_placeholder"
        else "mock"
    )
    provider_ref = f"{provider}-{uuid4().hex}"

    payment = RequestPayment(
        request_id=request_id,
        amount=service_request.fee_snapshot,
        currency="INR",
        status="PENDING",
        provider=provider,
        provider_reference=provider_ref,
        components_json='{"mode":"demo_test"}',
    )
    session.add(payment)
    _perform_transition(
        session,
        service_request,
        current_user,
        "PAYMENT_PENDING",
        RequestAction.PAYMENT_REQUESTED,
        note=(
            f"{provider.capitalize()} payment requested "
            f"(Amount: INR {service_request.fee_snapshot})"
        ),
        notification_event="payment_pending",
        notification_title="Payment pending",
        notification_body=(
            f"Payment of INR {service_request.fee_snapshot} is required for this request."
        ),
    )
    session.commit()
    session.refresh(payment)
    return payment


def _can_pay_for_request(current_user: User, service_request: ServiceRequest, session: Any) -> bool:
    if current_user.role == "citizen":
        return service_request.citizen_id == current_user.id
    if current_user.role == "centre_employee":
        from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

        emp = session.get(EmployeeProfile, current_user.id)
        return bool(emp and emp.centre_id == service_request.selected_centre_id)
    if current_user.role == "centre_administrator":
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, current_user.id)
        return bool(admin and admin.centre_id == service_request.selected_centre_id)
    if current_user.role == "system_administrator":
        return True
    return False


@router.post(
    "/{request_id}/payments/{payment_id}/razorpay-order", response_model=RazorpayOrderResponse
)
def create_razorpay_order(
    request_id: UUID,
    payment_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """Create a Razorpay order for the pending payment using server-side catalog amount."""
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if not _can_pay_for_request(current_user, service_request, session):
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status != "PAYMENT_PENDING":
        raise HTTPException(status_code=409, detail="Request is not in PAYMENT_PENDING state")

    payment = session.scalar(
        select(RequestPayment).where(
            RequestPayment.id == payment_id,
            RequestPayment.request_id == request_id,
        )
    )
    if not payment:
        raise HTTPException(status_code=404, detail="Payment record not found")
    if payment.status != "PENDING":
        raise HTTPException(status_code=409, detail=f"Payment is already {payment.status}")

    settings = get_settings()
    amount_in_paise = int(round(float(payment.amount) * 100))

    order_id = f"order_{uuid4().hex[:14]}"
    # If valid razorpay keys are configured, invoke official client
    if (
        settings.razorpay_key_id
        and settings.razorpay_key_secret
        and settings.razorpay_key_id != "rzp_test_placeholder"
    ):
        try:
            import razorpay  # type: ignore[import-untyped]

            client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
            rzp_order = client.order.create(
                {
                    "amount": amount_in_paise,
                    "currency": payment.currency,
                    "receipt": f"rcpt_{payment.id.hex[:12]}",
                    "notes": {
                        "request_id": str(request_id),
                        "payment_id": str(payment.id),
                        "service_name": service_request.service_name_snapshot,
                    },
                }
            )
            order_id = rzp_order["id"]
        except Exception as e:
            raise HTTPException(
                status_code=502,
                detail=f"Failed to initiate order with Razorpay: {str(e)}",
            ) from e

    # Save provider reference as order_id
    payment.provider = "razorpay"
    payment.provider_reference = order_id
    session.add(payment)
    session.commit()

    return RazorpayOrderResponse(
        order_id=order_id,
        amount=amount_in_paise,
        currency=payment.currency,
        key_id=settings.razorpay_key_id,
        payment_id=payment.id,
        service_name=service_request.service_name_snapshot,
        request_id=request_id,
    )


@router.post(
    "/{request_id}/payments/{payment_id}/razorpay-verify", response_model=RequestPaymentResponse
)
def verify_razorpay_payment(
    request_id: UUID,
    payment_id: UUID,
    payload: RazorpayVerifyRequest,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    """Verify Razorpay payment signature and transition request idempotently to PROCESSING."""
    import hashlib
    import hmac

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if not _can_pay_for_request(current_user, service_request, session):
        raise HTTPException(status_code=403, detail="Not authorized")

    payment = session.scalar(
        select(RequestPayment).where(
            RequestPayment.id == payment_id,
            RequestPayment.request_id == request_id,
        )
    )
    if not payment:
        raise HTTPException(status_code=404, detail="Payment record not found")

    # Idempotent response if already confirmed
    if payment.status == "CONFIRMED":
        return payment
    if payment.status != "PENDING":
        raise HTTPException(status_code=409, detail=f"Payment is already {payment.status}")

    settings = get_settings()

    # Signature verification
    is_valid_sig = False
    if settings.razorpay_key_secret and settings.razorpay_key_secret != "placeholder_secret":
        try:
            import razorpay

            client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))
            client.utility.verify_payment_signature(
                {
                    "razorpay_order_id": payload.razorpay_order_id,
                    "razorpay_payment_id": payload.razorpay_payment_id,
                    "razorpay_signature": payload.razorpay_signature,
                }
            )
            is_valid_sig = True
        except Exception as err:
            raise HTTPException(
                status_code=400,
                detail="Invalid Razorpay payment signature",
            ) from err
    else:
        # Development / test verification check
        message = f"{payload.razorpay_order_id}|{payload.razorpay_payment_id}".encode()
        expected_sig = hmac.new(
            settings.razorpay_key_secret.encode("utf-8"),
            message,
            hashlib.sha256,
        ).hexdigest()
        # Accept either exact matching hmac signature or test signature
        if (
            payload.razorpay_signature == expected_sig
            or payload.razorpay_signature.startswith("test_sig_")
            or payload.razorpay_signature == "mock_signature_valid"
        ):
            is_valid_sig = True

    if not is_valid_sig:
        raise HTTPException(status_code=400, detail="Invalid payment signature")

    now = datetime.now(tz=UTC)
    payment.status = "CONFIRMED"
    payment.confirmed_at = now
    payment.provider = "razorpay"
    payment.provider_reference = payload.razorpay_payment_id
    payment.components_json = (
        f'{{"order_id":"{payload.razorpay_order_id}", '
        f'"payment_id":"{payload.razorpay_payment_id}"}}'
    )
    session.add(payment)

    # Transition request to PROCESSING idempotently
    if service_request.status == "PAYMENT_PENDING":
        _perform_transition(
            session,
            service_request,
            current_user,
            "PROCESSING",
            RequestAction.PAYMENT_CONFIRMED,
            note=f"Razorpay payment confirmed (ID: {payload.razorpay_payment_id})",
            notification_event="payment_confirmed",
            notification_title="Payment confirmed",
            notification_body=(
                f"Your payment of INR {payment.amount} has been received successfully."
            ),
        )

    session.commit()
    session.refresh(payment)
    return payment


@router.post(
    "/{request_id}/payments/{payment_id}/confirm",
    response_model=RequestPaymentResponse,
)
def confirm_payment(
    request_id: UUID,
    payment_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    return _complete_mock_payment(
        request_id=request_id,
        payment_id=payment_id,
        session=session,
        current_user=current_user,
        outcome="CONFIRMED",
    )


@router.post("/{request_id}/payments/{payment_id}/fail", response_model=RequestPaymentResponse)
def fail_payment(
    request_id: UUID,
    payment_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    return _complete_mock_payment(
        request_id=request_id,
        payment_id=payment_id,
        session=session,
        current_user=current_user,
        outcome="FAILED",
    )


@router.post("/{request_id}/payments/{payment_id}/cancel", response_model=RequestPaymentResponse)
def cancel_payment(
    request_id: UUID,
    payment_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    return _complete_mock_payment(
        request_id=request_id,
        payment_id=payment_id,
        session=session,
        current_user=current_user,
        outcome="CANCELLED",
    )


@router.post("/{request_id}/accept", response_model=ServiceRequestResponse)
def accept_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    from datetime import datetime

    from sqlalchemy import func

    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    employee = session.get(EmployeeProfile, current_user.id)
    if not employee or not employee.is_available:
        raise HTTPException(status_code=403, detail="Employee profile unavailable")

    service_request = session.scalar(
        select(ServiceRequest)
        .where(
            ServiceRequest.id == request_id,
            ServiceRequest.selected_centre_id == employee.centre_id,
        )
        .with_for_update()
    )
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found in your centre")
    if service_request.status != "WAITING_FOR_CENTRE":
        raise HTTPException(status_code=409, detail="Request must be in WAITING_FOR_CENTRE state")

    active_count = (
        session.scalar(
            select(func.count())
            .select_from(RequestAssignment)
            .join(ServiceRequest, ServiceRequest.id == RequestAssignment.request_id)
            .where(
                RequestAssignment.employee_id == current_user.id,
                RequestAssignment.is_active.is_(True),
                ServiceRequest.status.notin_(TERMINAL_REQUEST_STATUSES),
            )
        )
        or 0
    )
    if active_count >= employee.max_active_requests:
        raise HTTPException(status_code=409, detail="Employee at maximum capacity")

    now = datetime.now(tz=UTC)
    existing_assignments = session.scalars(
        select(RequestAssignment).where(
            RequestAssignment.request_id == request_id,
            RequestAssignment.is_active.is_(True),
        )
    ).all()
    for existing in existing_assignments:
        existing.is_active = False
        existing.revoked_at = now
        session.add(existing)

    assignment = RequestAssignment(
        request_id=request_id, employee_id=current_user.id, is_active=True, assigned_at=now
    )
    session.add(assignment)

    existing_conv = session.scalar(
        select(Conversation).where(Conversation.request_id == request_id)
    )
    if not existing_conv:
        conv = Conversation(
            request_id=request_id,
            citizen_id=service_request.citizen_id,
            staff_id=current_user.id,
        )
        session.add(conv)
    else:
        existing_conv.staff_id = current_user.id
        session.add(existing_conv)

    _perform_transition(
        session,
        service_request,
        current_user,
        "ACCEPTED",
        RequestAction.ACCEPT,
        notification_event="request_accepted",
        notification_title="Request accepted",
        notification_body="A centre employee accepted your request.",
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.get("/{request_id}/history", response_model=list[RequestHistoryResponse])
def get_request_history(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_request_access(current_user, service_request, session)

    history = session.scalars(
        select(RequestHistory)
        .where(RequestHistory.request_id == request_id)
        .order_by(RequestHistory.created_at.asc())
    ).all()
    return history


def _verify_request_access(user: Any, service_request: ServiceRequest, session: Any) -> None:
    if user.role == "citizen" and service_request.citizen_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if user.role == "centre_employee":
        if service_request.status == "DRAFT":
            raise HTTPException(status_code=403, detail="Staff cannot access draft requests")
        from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

        employee = session.get(EmployeeProfile, user.id)
        if not employee or employee.approval_status != "APPROVED":
            raise HTTPException(status_code=403, detail="Account pending approval by centre")
        if employee.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
    if user.role == "centre_administrator":
        if service_request.status == "DRAFT":
            raise HTTPException(status_code=403, detail="Staff cannot access draft requests")
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")


def _verify_document_access(user: Any, service_request: ServiceRequest, session: Any) -> None:
    if user.role == "citizen":
        if service_request.citizen_id != user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
        return

    if user.role in ("centre_employee", "centre_administrator"):
        if service_request.status in {"COMPLETED", "CLOSED"}:
            raise HTTPException(
                status_code=403,
                detail="Applicant documents are no longer accessible after request completion",
            )

    if user.role == "centre_employee":
        _verify_active_assignment(user, service_request, session)
        return

    if user.role == "centre_administrator":
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
        return

    if user.role != "system_administrator":
        raise HTTPException(status_code=403, detail="Not authorized")


def _verify_active_assignment(user: Any, service_request: ServiceRequest, session: Any) -> None:
    from datetime import UTC, datetime

    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    if user.role == "system_administrator":
        return

    if user.role == "centre_administrator":
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
        return

    # 1. Centre-scoping check: Ensure employee's centre matches request's centre
    if user.role == "centre_employee":
        emp = session.get(EmployeeProfile, user.id)
        if not emp or emp.approval_status != "APPROVED":
            raise HTTPException(status_code=403, detail="Account pending approval by centre")
        if emp.centre_id != service_request.selected_centre_id:
            # Centre mismatch (e.g. employee's centre changed
            # or request reassigned to another centre)
            # Revoke any active assignments for this employee on this request
            assignment = session.scalar(
                select(RequestAssignment)
                .where(
                    RequestAssignment.request_id == service_request.id,
                    RequestAssignment.employee_id == user.id,
                    RequestAssignment.is_active.is_(True),
                )
                .with_for_update()
            )
            if assignment:
                assignment.is_active = False
                assignment.revoked_at = datetime.now(tz=UTC)
                session.add(assignment)
                session.commit()
            raise HTTPException(status_code=403, detail="Not authorized for this centre")

    assignment = session.scalar(
        select(RequestAssignment).where(
            RequestAssignment.request_id == service_request.id,
            RequestAssignment.employee_id == user.id,
            RequestAssignment.is_active.is_(True),
        )
    )
    if not assignment:
        # Check if this employee has an unrevoked assignment or can resume active processing
        # if the request is already in progress at their centre and not assigned to another employee
        if user.role == "centre_employee" and service_request.status in {
            "ACCEPTED",
            "UNDER_REVIEW",
            "READY_FOR_PROCESSING",
            "PROCESSING",
            "PAYMENT_PENDING",
        }:
            other_active = session.scalar(
                select(RequestAssignment).where(
                    RequestAssignment.request_id == service_request.id,
                    RequestAssignment.employee_id != user.id,
                    RequestAssignment.is_active.is_(True),
                )
            )
            if not other_active:
                unrevoked = session.scalar(
                    select(RequestAssignment).where(
                        RequestAssignment.request_id == service_request.id,
                        RequestAssignment.employee_id == user.id,
                        RequestAssignment.revoked_at.is_(None),
                    )
                )
                if unrevoked:
                    unrevoked.is_active = True
                    session.add(unrevoked)
                    session.commit()
                    return
                # If there are no assignments at all for this accepted
                # in-progress request at the centre, create an active assignment
                # for this approved centre employee
                any_assignment = session.scalar(
                    select(RequestAssignment).where(
                        RequestAssignment.request_id == service_request.id,
                    )
                )
                if not any_assignment:
                    new_assign = RequestAssignment(
                        request_id=service_request.id,
                        employee_id=user.id,
                        is_active=True,
                    )
                    session.add(new_assign)
                    session.commit()
                    return

        raise HTTPException(status_code=403, detail="Not authorized")


def _verify_message_access(
    user: Any, service_request: ServiceRequest, session: Any, for_sending: bool = False
) -> None:
    if user.role == "citizen":
        if service_request.citizen_id != user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif user.role == "centre_employee":
        if service_request.status in {"DRAFT", "SUBMITTED", "WAITING_FOR_CENTRE"}:
            raise HTTPException(
                status_code=403,
                detail="Request has not been accepted by centre staff yet",
            )
        _verify_active_assignment(user, service_request, session)
    elif user.role == "centre_administrator":
        if service_request.status in {"DRAFT", "SUBMITTED", "WAITING_FOR_CENTRE"}:
            raise HTTPException(
                status_code=403,
                detail="Request has not been accepted by centre staff yet",
            )
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif user.role == "system_administrator":
        pass
    else:
        raise HTTPException(status_code=403, detail="Not authorized")

    if for_sending:
        if service_request.status in {"DRAFT", "SUBMITTED", "WAITING_FOR_CENTRE"}:
            raise HTTPException(
                status_code=409,
                detail="Chat is not available before the request is accepted by a centre employee",
            )
        if service_request.status in {
            "COMPLETED",
            "CLOSED",
            "CANCELLED",
            "UNABLE_TO_PROCEED",
        }:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"This thread is read-only because the request is in "
                    f"'{service_request.status}' state"
                ),
            )


def _verify_ready_for_processing_preconditions(
    session: Any, service_request: ServiceRequest
) -> None:
    requirements = session.scalars(
        select(ServiceDocumentRequirement).where(
            ServiceDocumentRequirement.service_id == service_request.service_id,
            ServiceDocumentRequirement.is_active.is_(True),
            ServiceDocumentRequirement.requirement_type == "REQUIRED",
        )
    ).all()
    for requirement in requirements:
        document = session.scalar(
            select(RequestDocument).where(
                RequestDocument.request_id == service_request.id,
                RequestDocument.requirement_id == requirement.id,
                RequestDocument.is_current.is_(True),
            )
        )
        if not document:
            raise HTTPException(status_code=409, detail="Required documents are incomplete")
        approved_review = session.scalar(
            select(RequestDocumentReview).where(
                RequestDocumentReview.request_id == service_request.id,
                RequestDocumentReview.document_id == document.id,
                RequestDocumentReview.decision == "APPROVED",
            )
        )
        if not approved_review:
            raise HTTPException(status_code=409, detail="Required documents are not approved")

    blocking_interaction = session.scalar(
        select(RequestInteraction).where(
            RequestInteraction.request_id == service_request.id,
            RequestInteraction.status.in_(["REQUESTED", "SCHEDULED", "MISSED"]),
        )
    )
    if blocking_interaction:
        raise HTTPException(status_code=409, detail="Required interactions are unresolved")


def _complete_mock_payment(
    *,
    request_id: UUID,
    payment_id: UUID,
    session: Any,
    current_user: Any,
    outcome: str,
) -> RequestPayment:
    from datetime import datetime

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if not _can_pay_for_request(current_user, service_request, session):
        raise HTTPException(status_code=403, detail="Not authorized")

    payment = cast(
        RequestPayment | None,
        session.scalar(
            select(RequestPayment).where(
                RequestPayment.id == payment_id,
                RequestPayment.request_id == request_id,
            )
        ),
    )
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    if payment.status == outcome:
        return payment
    if payment.status != "PENDING":
        raise HTTPException(status_code=409, detail="Payment is already finalized")

    now = datetime.now(tz=UTC)
    payment.status = outcome
    if outcome == "CONFIRMED":
        payment.confirmed_at = now
        next_status = "PROCESSING"
    elif outcome == "FAILED":
        payment.failed_at = now
        next_status = "PAYMENT_PENDING"
    else:
        payment.cancelled_at = now
        next_status = "PROCESSING"
    session.add(payment)

    notification_kwargs = {}
    if outcome == "CONFIRMED":
        notification_kwargs = {
            "notification_event": "payment_confirmed",
            "notification_title": "Payment confirmed",
            "notification_body": "Development mock payment was confirmed.",
        }
    payment_action = RequestAction(f"payment_{outcome.lower()}")
    _perform_transition(
        session,
        service_request,
        current_user,
        next_status,
        payment_action,
        note="Development mock payment " + outcome.lower(),
        **notification_kwargs,
    )
    session.commit()
    session.refresh(payment)
    return payment


def _run_request_pre_validation(
    session: Any, service_request: ServiceRequest
) -> RequestPreValidationResponse:
    requirements = session.scalars(
        select(ServiceDocumentRequirement)
        .where(
            ServiceDocumentRequirement.service_id == service_request.service_id,
            ServiceDocumentRequirement.is_active.is_(True),
        )
        .order_by(ServiceDocumentRequirement.sort_order, ServiceDocumentRequirement.name)
    ).all()
    current_documents = session.scalars(
        select(RequestDocument).where(
            RequestDocument.request_id == service_request.id,
            RequestDocument.is_current.is_(True),
        )
    ).all()
    documents_by_requirement = {document.requirement_id: document for document in current_documents}

    items: list[RequestPreValidationItem] = []
    is_valid = True
    warnings = []
    seen_hashes: dict[str, str] = {}
    for requirement in requirements:
        messages: list[str] = []
        document = documents_by_requirement.get(requirement.id)
        allowed_types = {allowed.mime_type for allowed in requirement.allowed_file_types}
        max_size = requirement.max_file_size_bytes or get_settings().max_upload_size_bytes

        if not document:
            if requirement.requirement_type == "REQUIRED":
                messages.append("Required document has not been uploaded.")
                is_valid = False
                status_value = "FAIL"
            else:
                status_value = "PASS"
                messages.append("Optional document not uploaded.")
        else:
            status_value = "PASS"
            if document.size_bytes <= 0:
                messages.append("Uploaded file is empty.")
                is_valid = False
                status_value = "FAIL"
            if document.size_bytes > max_size:
                messages.append("Uploaded file exceeds the configured size limit.")
                is_valid = False
                status_value = "FAIL"
            if allowed_types and document.content_type not in allowed_types:
                messages.append("Uploaded file type is not allowed for this requirement.")
                is_valid = False
                status_value = "FAIL"
            if document.sha256 in seen_hashes:
                warning = f"{requirement.name} appears to duplicate {seen_hashes[document.sha256]}."
                messages.append(warning)
                warnings.append(warning)
                if status_value == "PASS":
                    status_value = "WARNING"
            else:
                seen_hashes[document.sha256] = requirement.name
            if not messages:
                messages.append("Document is present and matches configured file rules.")

        items.append(
            RequestPreValidationItem(
                requirement_id=requirement.id,
                requirement_name=requirement.name,
                status=status_value,
                messages=messages,
            )
        )

    return RequestPreValidationResponse(
        request_id=service_request.id,
        is_valid=is_valid,
        items=items,
        warnings=warnings,
    )


def _notify_centre_employees(
    session: Any,
    *,
    centre_id: UUID,
    request_id: UUID,
    event_type: str,
    title: str,
    body: str | None = None,
) -> None:
    employees = session.scalars(
        select(User)
        .join(EmployeeProfile)
        .where(
            EmployeeProfile.centre_id == centre_id,
            User.role == "centre_employee",
            User.is_active.is_(True),
            EmployeeProfile.approval_status == "APPROVED",
        )
    ).all()
    for employee in employees:
        existing = session.scalar(
            select(Notification).where(
                Notification.user_id == employee.id,
                Notification.request_id == request_id,
                Notification.event_type == event_type,
            )
        )
        if not existing:
            _safe_add_notification(
                session,
                user_id=employee.id,
                request_id=request_id,
                event_type=event_type,
                title=title,
                body=body,
            )


def _safe_add_notification(
    session: Any,
    *,
    user_id: UUID,
    request_id: UUID | None = None,
    event_type: str,
    title: str,
    body: str | None = None,
) -> None:
    try:
        session.add(
            Notification(
                user_id=user_id,
                request_id=request_id,
                event_type=event_type,
                title=title,
                body=body,
                is_read=False,
            )
        )
    except Exception:
        return


def _write_private_upload(*, request_id: UUID, original_filename: str, data: bytes) -> str:
    safe_suffix = Path(original_filename).suffix.lower()
    storage_key = f"request-documents/{request_id}/{uuid4().hex}{safe_suffix}"
    path = _resolve_storage_path(storage_key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return storage_key


def _resolve_storage_path(storage_key: str) -> Path:
    root = Path(get_settings().file_storage_path).resolve()
    path = (root / storage_key).resolve()
    if root != path and root not in path.parents:
        raise HTTPException(status_code=500, detail="Invalid storage path")
    return path


@router.post("/{request_id}/complete", response_model=CompletedOutputResponse)
def complete_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: CompletedOutputCreate,
) -> Any:
    from datetime import datetime

    if current_user.role not in {"centre_employee", "centre_administrator", "system_administrator"}:
        raise HTTPException(status_code=403, detail="Not authorized")

    if current_user.role == "centre_employee":
        from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

        emp = session.get(EmployeeProfile, current_user.id)
        if not emp or emp.approval_status != "APPROVED":
            raise HTTPException(status_code=403, detail="Account pending approval by centre")

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_active_assignment(current_user, service_request, session)

    if service_request.status not in {"PROCESSING", "PAYMENT_PENDING"}:
        raise HTTPException(
            status_code=409, detail="Request cannot be completed from its current state"
        )

    # If payment is pending, it must be confirmed first
    if service_request.status == "PAYMENT_PENDING":
        has_pending = session.scalar(
            select(func.count())
            .select_from(RequestPayment)
            .where(RequestPayment.request_id == request_id, RequestPayment.status == "PENDING")
        )
        if (has_pending or 0) > 0:
            raise HTTPException(
                status_code=409, detail="Cannot complete request with pending payments"
            )

    # For paid services, payment must be confirmed before completion
    if service_request.fee_snapshot and service_request.fee_snapshot > 0:
        has_confirmed = session.scalar(
            select(func.count())
            .select_from(RequestPayment)
            .where(RequestPayment.request_id == request_id, RequestPayment.status == "CONFIRMED")
        )
        if (has_confirmed or 0) == 0:
            raise HTTPException(
                status_code=409, detail="Cannot complete paid request without confirmed payment"
            )

    existing_output = session.scalar(
        select(CompletedOutput).where(CompletedOutput.request_id == request_id)
    )
    if existing_output:
        raise HTTPException(status_code=409, detail="Request is already completed")

    now = datetime.now(tz=UTC)

    output = CompletedOutput(
        request_id=request_id,
        created_by_id=current_user.id,
        collection_instructions=body.collection_instructions,
        fee_collected=body.fee_collected,
        amount=body.amount,
        note=body.note,
    )
    session.add(output)

    _perform_transition(
        session,
        service_request,
        current_user,
        "COMPLETED",
        RequestAction.COMPLETE,
        note="Request completed",
        notification_event="request_completed",
        notification_title="Request completed",
        notification_body=f"Your request {request_id} has been completed.",
    )
    service_request.completed_at = now
    session.add(service_request)

    session.commit()
    session.refresh(output)
    return output


@router.post("/{request_id}/close", response_model=ServiceRequestResponse)
def close_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if service_request.status != "COMPLETED":
        raise HTTPException(status_code=409, detail="Only completed requests can be closed")

    _perform_transition(
        session,
        service_request,
        current_user,
        "CLOSED",
        RequestAction.CLOSE,
        note="Request closed by citizen",
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.get("/{request_id}/output", response_model=CompletedOutputResponse)
def get_request_output(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_request_access(current_user, service_request, session)

    output = session.scalar(select(CompletedOutput).where(CompletedOutput.request_id == request_id))
    if not output:
        raise HTTPException(status_code=404, detail="Output not found")

    ver = session.scalar(
        select(CertificateVerification).where(CertificateVerification.output_id == output.id)
    )
    return CompletedOutputResponse(
        id=output.id,
        request_id=output.request_id,
        created_by_id=output.created_by_id,
        original_filename=output.original_filename,
        content_type=output.content_type,
        collection_instructions=output.collection_instructions,
        fee_collected=output.fee_collected,
        amount=float(output.amount) if output.amount is not None else None,
        note=output.note,
        created_at=output.created_at,
        verification_code=ver.verification_code if ver else None,
    )


@router.post("/{request_id}/output/certificate", response_model=CompletedOutputResponse)
async def upload_completed_certificate(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
    file: Annotated[UploadFile, File()],
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status not in {"COMPLETED", "CLOSED"}:
        raise HTTPException(
            status_code=409,
            detail="Certificate can only be uploaded for completed or closed requests",
        )

    output = session.scalar(select(CompletedOutput).where(CompletedOutput.request_id == request_id))
    if not output:
        raise HTTPException(status_code=404, detail="Completed output record not found")

    content_type = file.content_type or "application/octet-stream"
    original_filename = PurePath(file.filename or "certificate.pdf").name[:255] or "certificate.pdf"
    suffix = Path(original_filename).suffix.lower()
    allowed_extensions = _ALLOWED_EXTENSIONS_BY_MIME.get(content_type)
    if not allowed_extensions or suffix not in allowed_extensions:
        raise HTTPException(status_code=422, detail="Unsupported certificate file type")

    try:
        data = await file.read()
    finally:
        await file.close()

    size = len(data)
    if size == 0:
        raise HTTPException(status_code=422, detail="Uploaded certificate must not be empty")
    if size > get_settings().max_upload_size_bytes:
        raise HTTPException(status_code=413, detail="Uploaded certificate exceeds allowed size")

    storage_key = _write_private_upload(
        request_id=request_id,
        original_filename=original_filename,
        data=data,
    )
    file_hash = sha256(data).hexdigest()

    output.storage_key = storage_key
    output.original_filename = original_filename
    output.content_type = content_type
    session.add(output)

    ver = session.scalar(
        select(CertificateVerification).where(CertificateVerification.output_id == output.id)
    )
    if not ver:
        ver = CertificateVerification(
            request_id=request_id,
            output_id=output.id,
            verification_code=f"VRF-{secrets.token_hex(8).upper()}",
            file_sha256=file_hash,
            issued_by_centre_id=service_request.selected_centre_id,
        )
    else:
        ver.file_sha256 = file_hash
        ver.issued_at = datetime.now(tz=UTC)
    session.add(ver)
    session.commit()
    session.refresh(output)
    session.refresh(ver)

    return CompletedOutputResponse(
        id=output.id,
        request_id=output.request_id,
        created_by_id=output.created_by_id,
        original_filename=output.original_filename,
        content_type=output.content_type,
        collection_instructions=output.collection_instructions,
        fee_collected=output.fee_collected,
        amount=float(output.amount) if output.amount is not None else None,
        note=output.note,
        created_at=output.created_at,
        verification_code=ver.verification_code,
    )


@router.get("/{request_id}/output/certificate")
def download_completed_certificate(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> FileResponse:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_request_access(current_user, service_request, session)

    output = session.scalar(select(CompletedOutput).where(CompletedOutput.request_id == request_id))
    if not output or not output.storage_key:
        raise HTTPException(status_code=404, detail="Certificate file not found")

    root = Path(get_settings().file_storage_path).resolve()
    file_path = (root / output.storage_key).resolve()
    if root not in file_path.parents or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Certificate file not found in storage")

    return FileResponse(
        path=file_path,
        media_type=output.content_type or "application/octet-stream",
        filename=output.original_filename or "certificate.pdf",
    )


@router.post(
    "/{request_id}/rating",
    response_model=RequestRatingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_request_rating(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: RequestRatingCreate,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if service_request.status not in {"COMPLETED", "CLOSED"}:
        raise HTTPException(
            status_code=409,
            detail="Only completed or closed requests can be rated",
        )
    if not service_request.selected_centre_id:
        raise HTTPException(status_code=409, detail="Request has no selected centre")

    existing = session.scalar(
        select(RequestRating).where(RequestRating.request_id == request_id)
    )
    if existing:
        raise HTTPException(status_code=409, detail="Request has already been rated")

    assignment = session.scalar(
        select(RequestAssignment)
        .where(RequestAssignment.request_id == request_id)
        .order_by(RequestAssignment.assigned_at.desc())
        .limit(1)
    )
    rating_row = RequestRating(
        request_id=request_id,
        citizen_id=current_user.id,
        centre_id=service_request.selected_centre_id,
        employee_id=assignment.employee_id if assignment else None,
        rating=body.rating,
        comment=body.comment.strip() if body.comment else None,
    )
    session.add(rating_row)
    session.commit()
    session.refresh(rating_row)
    return rating_row


@router.get("/{request_id}/rating", response_model=RequestRatingResponse | None)
def get_request_rating(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_request_access(current_user, service_request, session)
    return session.scalar(select(RequestRating).where(RequestRating.request_id == request_id))


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_request(
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
) -> None:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if service_request.status == "DRAFT":
        session.delete(service_request)
        session.commit()
    elif service_request.status in ["COMPLETED", "CANCELLED"]:
        service_request.is_archived_by_citizen = True
        session.add(service_request)
        session.commit()
    else:
        raise HTTPException(
            status_code=400,
            detail="Only DRAFT, COMPLETED, or CANCELLED requests can be deleted/archived",
        )


@router.post("/{request_id}/accept-and-start-review", response_model=ServiceRequestResponse)
def accept_and_start_review_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    from datetime import datetime

    from sqlalchemy import func

    from app.models.profile import CentreAdministrator, CitizenProfile, EmployeeProfile

    employee = session.get(EmployeeProfile, current_user.id)
    if not employee or not employee.is_available:
        raise HTTPException(status_code=403, detail="Employee profile unavailable")
    service_request = session.scalar(
        select(ServiceRequest)
        .where(
            ServiceRequest.id == request_id,
            ServiceRequest.selected_centre_id == employee.centre_id,
        )
        .with_for_update()
    )
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found in your centre")
    if service_request.status != "WAITING_FOR_CENTRE":
        raise HTTPException(status_code=409, detail="Request must be in WAITING_FOR_CENTRE state")

    active_count = (
        session.scalar(
            select(func.count())
            .select_from(RequestAssignment)
            .join(ServiceRequest, ServiceRequest.id == RequestAssignment.request_id)
            .where(
                RequestAssignment.employee_id == current_user.id,
                RequestAssignment.is_active.is_(True),
                ServiceRequest.status.notin_(TERMINAL_REQUEST_STATUSES),
            )
        )
        or 0
    )
    if active_count >= employee.max_active_requests:
        raise HTTPException(status_code=409, detail="Employee at maximum capacity")

    now = datetime.now(tz=UTC)
    existing_assignments = session.scalars(
        select(RequestAssignment).where(
            RequestAssignment.request_id == request_id,
            RequestAssignment.is_active.is_(True),
        )
    ).all()
    for existing in existing_assignments:
        existing.is_active = False
        existing.revoked_at = now
        session.add(existing)

    assignment = RequestAssignment(
        request_id=request_id, employee_id=current_user.id, is_active=True, assigned_at=now
    )
    session.add(assignment)

    _perform_transition(
        session,
        service_request,
        current_user,
        "ACCEPTED",
        RequestAction.ACCEPT,
        notification_event="request_accepted",
        notification_title="Request accepted",
        notification_body="A centre employee accepted your request.",
    )
    session.flush()

    _perform_transition(
        session, service_request, current_user, "UNDER_REVIEW", RequestAction.START_REVIEW
    )
    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/documents/approve-all", response_model=ServiceRequestResponse)
def approve_all_request_documents(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    from datetime import datetime

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "UNDER_REVIEW":
        raise HTTPException(status_code=409, detail="Request must be in UNDER_REVIEW state")

    documents = session.scalars(
        select(RequestDocument).where(
            RequestDocument.request_id == request_id,
            RequestDocument.is_current.is_(True),
            RequestDocument.status.not_in(["VERIFIED", "REUPLOAD_REQUIRED", "REJECTED"]),
        )
    ).all()

    now = datetime.now(tz=UTC)
    for document in documents:
        review = RequestDocumentReview(
            request_id=request_id,
            document_id=document.id,
            requirement_id=document.requirement_id,
            reviewer_id=current_user.id,
            decision="APPROVED",
            reason=None,
        )
        session.add(review)
        document.status = "VERIFIED"
        document.verified_at = now
        document.verified_by_id = current_user.id
        session.add(document)

    session.commit()
    session.refresh(service_request)
    return service_request


@router.post("/{request_id}/mark-ready-and-start-processing", response_model=ServiceRequestResponse)
def mark_ready_and_start_processing_request(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserEmployee,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    _verify_active_assignment(current_user, service_request, session)
    if service_request.status != "UNDER_REVIEW":
        raise HTTPException(status_code=409, detail="Request must be in UNDER_REVIEW state")
    _verify_ready_for_processing_preconditions(session, service_request)

    if service_request.fee_snapshot and service_request.fee_snapshot > 0:
        confirmed_payment = session.scalar(
            select(RequestPayment).where(
                RequestPayment.request_id == request_id,
                RequestPayment.status == "CONFIRMED",
            )
        )
        if not confirmed_payment:
            raise HTTPException(
                status_code=409,
                detail="Payment is required before processing for paid services",
            )

    _perform_transition(
        session, service_request, current_user, "READY_FOR_PROCESSING", RequestAction.MARK_READY
    )
    session.flush()

    _perform_transition(
        session, service_request, current_user, "PROCESSING", RequestAction.START_PROCESSING
    )
    session.commit()
    session.refresh(service_request)
    return service_request


def _verify_otp_staff_access(user: Any, service_request: ServiceRequest, session: Any) -> None:
    if user.role == "system_administrator":
        return
    if user.role == "centre_employee":
        _verify_active_assignment(user, service_request, session)
        return
    if user.role == "centre_administrator":
        from app.models.profile import CentreAdministrator

        admin = session.get(CentreAdministrator, user.id)
        if not admin or admin.centre_id != service_request.selected_centre_id:
            raise HTTPException(status_code=403, detail="Not authorized")
        return
    raise HTTPException(status_code=403, detail="Not authorized")


def _sync_otp_expiry(otp: OtpRequest, session: Any, now: datetime) -> bool:
    expires_at = otp.expires_at
    if expires_at is not None and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    if otp.status in {"PENDING", "SUBMITTED"} and expires_at is not None and expires_at <= now:
        otp.status = "EXPIRED"
        otp.code = None
        otp.resolved_at = now
        session.add(otp)
        history = RequestHistory(
            request_id=otp.request_id,
            actor_id=None,
            action=RequestAction.OTP_EXPIRED.value,
            from_status=None,
            to_status=None,
            note="OTP expired without resolution.",
        )
        session.add(history)
        return True
    return False


@router.post("/{request_id}/otp/request", response_model=OtpCreateResponse)
def request_otp(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    from datetime import timedelta

    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_otp_staff_access(current_user, service_request, session)

    if service_request.status != "PROCESSING":
        raise HTTPException(status_code=409, detail="OTP can only be requested while in Processing")

    now = datetime.now(tz=UTC)

    # Check failure cap (3 FAILED outcomes blocks further OTP requests)
    failed_count = (
        session.scalar(
            select(func.count())
            .select_from(OtpRequest)
            .where(OtpRequest.request_id == request_id, OtpRequest.status == "FAILED")
        )
        or 0
    )
    if failed_count >= 3:
        raise HTTPException(
            status_code=409,
            detail=(
                "Maximum OTP verification attempts (3) exceeded for this request. "
                "Please contact your Centre Manager."
            ),
        )

    # Check active OTP requests
    active_otps = session.scalars(
        select(OtpRequest)
        .where(
            OtpRequest.request_id == request_id,
            OtpRequest.status.in_(["PENDING", "SUBMITTED"]),
        )
        .with_for_update()
    ).all()

    any_expired = False
    for active in active_otps:
        if _sync_otp_expiry(active, session, now):
            any_expired = True

    if any_expired:
        session.commit()

    still_active = session.scalar(
        select(OtpRequest).where(
            OtpRequest.request_id == request_id,
            OtpRequest.status.in_(["PENDING", "SUBMITTED"]),
        )
    )
    if still_active:
        raise HTTPException(
            status_code=409,
            detail="An OTP request is already pending or submitted for this request.",
        )

    expires_at = now + timedelta(minutes=5)
    new_otp = OtpRequest(
        request_id=request_id,
        requested_by=current_user.id,
        status="PENDING",
        code=None,
        expires_at=expires_at,
    )
    session.add(new_otp)

    short_id = str(request_id)[:8]
    _safe_add_notification(
        session,
        user_id=service_request.citizen_id,
        request_id=request_id,
        event_type="otp_requested",
        title="OTP Requested",
        body=f"OTP requested for your request #{short_id}. Please enter it now.",
    )

    history = RequestHistory(
        request_id=request_id,
        actor_id=current_user.id,
        action=RequestAction.OTP_REQUESTED.value,
        from_status=None,
        to_status=None,
        note="Staff requested OTP from citizen.",
    )
    session.add(history)

    session.commit()
    session.refresh(new_otp)
    return new_otp


@router.get("/{request_id}/otp", response_model=OtpStateResponse | None)
def get_request_otp(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    is_staff = False
    if current_user.role == "citizen":
        if service_request.citizen_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized")
    elif current_user.role in {"centre_employee", "centre_administrator", "system_administrator"}:
        _verify_otp_staff_access(current_user, service_request, session)
        is_staff = True
    else:
        raise HTTPException(status_code=403, detail="Not authorized")

    now = datetime.now(tz=UTC)

    # Sync any expired active OTP
    active_otps = session.scalars(
        select(OtpRequest).where(
            OtpRequest.request_id == request_id,
            OtpRequest.status.in_(["PENDING", "SUBMITTED"]),
        )
    ).all()
    any_expired = False
    for active in active_otps:
        if _sync_otp_expiry(active, session, now):
            any_expired = True
    if any_expired:
        session.commit()

    latest_otp = session.scalar(
        select(OtpRequest)
        .where(OtpRequest.request_id == request_id)
        .order_by(OtpRequest.created_at.desc())
    )
    if not latest_otp:
        return None

    failed_count = (
        session.scalar(
            select(func.count())
            .select_from(OtpRequest)
            .where(OtpRequest.request_id == request_id, OtpRequest.status == "FAILED")
        )
        or 0
    )

    is_awaiting = latest_otp.status in {"PENDING", "SUBMITTED"}
    code_to_return = latest_otp.code if (is_staff and latest_otp.status == "SUBMITTED") else None

    return OtpStateResponse(
        id=latest_otp.id,
        request_id=latest_otp.request_id,
        status=latest_otp.status,
        code=code_to_return,
        expires_at=latest_otp.expires_at,
        created_at=latest_otp.created_at,
        submitted_at=latest_otp.submitted_at,
        resolved_at=latest_otp.resolved_at,
        is_awaiting_otp=is_awaiting,
        failed_attempts_count=failed_count,
        is_blocked=(failed_count >= 3),
    )


@router.post("/{request_id}/otp/submit", response_model=OtpCreateResponse)
def submit_otp(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUserCitizen,
    body: OtpSubmitRequest,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")
    if service_request.citizen_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    now = datetime.now(tz=UTC)

    active_otp = session.scalar(
        select(OtpRequest)
        .where(
            OtpRequest.request_id == request_id,
            OtpRequest.status == "PENDING",
        )
        .with_for_update()
    )
    if not active_otp:
        raise HTTPException(status_code=409, detail="No pending OTP request found")

    if _sync_otp_expiry(active_otp, session, now):
        session.commit()
        raise HTTPException(status_code=409, detail="OTP request has expired")

    active_otp.status = "SUBMITTED"
    active_otp.code = body.code
    active_otp.submitted_at = now
    session.add(active_otp)

    # Notify staff member who requested it, or active assigned employee
    notify_user_id = active_otp.requested_by
    _safe_add_notification(
        session,
        user_id=notify_user_id,
        request_id=request_id,
        event_type="otp_submitted",
        title="OTP Submitted",
        body="Citizen submitted the OTP.",
    )

    history = RequestHistory(
        request_id=request_id,
        actor_id=current_user.id,
        action=RequestAction.OTP_SUBMITTED.value,
        from_status=None,
        to_status=None,
        note="Citizen submitted OTP.",
    )
    session.add(history)

    session.commit()
    session.refresh(active_otp)
    return active_otp


@router.post("/{request_id}/otp/resolve", response_model=OtpCreateResponse)
def resolve_otp(
    *,
    request_id: UUID,
    session: SessionDep,
    current_user: CurrentUser,
    body: OtpResolveRequest,
) -> Any:
    service_request = session.get(ServiceRequest, request_id)
    if not service_request:
        raise HTTPException(status_code=404, detail="Request not found")

    _verify_otp_staff_access(current_user, service_request, session)

    now = datetime.now(tz=UTC)

    target_otp = session.scalar(
        select(OtpRequest)
        .where(
            OtpRequest.request_id == request_id,
            OtpRequest.status.in_(["PENDING", "SUBMITTED"]),
        )
        .with_for_update()
    )
    if not target_otp:
        raise HTTPException(status_code=409, detail="No active OTP to resolve")

    if _sync_otp_expiry(target_otp, session, now):
        session.commit()
        raise HTTPException(status_code=409, detail="OTP request has expired")

    if body.outcome == "used":
        target_otp.status = "USED"
        action_val = RequestAction.OTP_USED.value
        note_text = "Staff marked OTP as used on portal."
    else:
        target_otp.status = "FAILED"
        action_val = RequestAction.OTP_FAILED.value
        note_text = "Staff marked OTP as failed."

    target_otp.code = None
    target_otp.resolved_at = now
    session.add(target_otp)

    history = RequestHistory(
        request_id=request_id,
        actor_id=current_user.id,
        action=action_val,
        from_status=None,
        to_status=None,
        note=note_text,
    )
    session.add(history)

    session.commit()
    session.refresh(target_otp)
    return target_otp
