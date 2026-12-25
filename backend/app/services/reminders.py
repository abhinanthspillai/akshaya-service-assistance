from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.engagement import ReminderLog
from app.models.interaction import RequestInteraction
from app.models.notification import Notification
from app.models.request import ServiceRequest
from app.models.vault import VaultDocument


def _send_reminder_once(
    session: Session,
    *,
    user_id: UUID,
    reminder_type: str,
    reference_id: UUID,
    reminder_date: date,
    request_id: UUID | None,
    title: str,
    body: str,
) -> bool:
    exists = session.scalar(
        select(ReminderLog.id).where(
            ReminderLog.user_id == user_id,
            ReminderLog.reminder_type == reminder_type,
            ReminderLog.reference_id == reference_id,
            ReminderLog.reminder_date == reminder_date,
        )
    )
    if exists is not None:
        return False

    session.add(
        ReminderLog(
            user_id=user_id,
            reminder_type=reminder_type,
            reference_id=reference_id,
            reminder_date=reminder_date,
        )
    )
    session.add(
        Notification(
            user_id=user_id,
            request_id=request_id,
            event_type=f"reminder_{reminder_type.lower()}",
            title=title,
            body=body,
        )
    )
    return True


def run_daily_reminders(session: Session, now: datetime | None = None) -> dict[str, int]:
    """Send in-app reminders idempotently (at most once per user/type/reference/day)."""
    current = now or datetime.now(tz=UTC)
    today = current.date()
    sent_counts = {
        "VISIT_UPCOMING": 0,
        "PAYMENT_PENDING": 0,
        "CITIZEN_ACTION_PENDING": 0,
        "DOCUMENT_EXPIRING": 0,
    }

    # 1. Upcoming visits within 24 hours
    visit_cutoff = current + timedelta(hours=24)
    upcoming_visits = session.scalars(
        select(RequestInteraction).where(
            RequestInteraction.status == "SCHEDULED",
            RequestInteraction.scheduled_at.is_not(None),
            RequestInteraction.scheduled_at >= current,
            RequestInteraction.scheduled_at <= visit_cutoff,
        )
    ).all()
    for interaction in upcoming_visits:
        req = session.get(ServiceRequest, interaction.request_id)
        if not req:
            continue
        if _send_reminder_once(
            session,
            user_id=req.citizen_id,
            reminder_type="VISIT_UPCOMING",
            reference_id=interaction.id,
            reminder_date=today,
            request_id=req.id,
            title="Reminder: Upcoming Akshaya Centre Visit",
            body=f"Your visit for {req.service_name_snapshot} is scheduled within 24 hours.",
        ):
            sent_counts["VISIT_UPCOMING"] += 1

    # 2. Pending payments
    pending_pay_reqs = session.scalars(
        select(ServiceRequest).where(ServiceRequest.status == "PAYMENT_PENDING")
    ).all()
    for req in pending_pay_reqs:
        if _send_reminder_once(
            session,
            user_id=req.citizen_id,
            reminder_type="PAYMENT_PENDING",
            reference_id=req.id,
            reminder_date=today,
            request_id=req.id,
            title="Reminder: Payment Pending",
            body=f"Complete your payment for {req.service_name_snapshot} to continue processing.",
        ):
            sent_counts["PAYMENT_PENDING"] += 1

    # 3. Pending citizen actions (CORRECTION_REQUIRED / INTERACTION_REQUIRED)
    action_reqs = session.scalars(
        select(ServiceRequest).where(
            ServiceRequest.status.in_(["CORRECTION_REQUIRED", "INTERACTION_REQUIRED"])
        )
    ).all()
    for req in action_reqs:
        if _send_reminder_once(
            session,
            user_id=req.citizen_id,
            reminder_type="CITIZEN_ACTION_PENDING",
            reference_id=req.id,
            reminder_date=today,
            request_id=req.id,
            title="Reminder: Action Required on Request",
            body=f"Your request for {req.service_name_snapshot} requires your attention ({req.status}).",
        ):
            sent_counts["CITIZEN_ACTION_PENDING"] += 1

    # 4. Expiring vault documents within 30 days
    exp_cutoff = today + timedelta(days=30)
    expiring_docs = session.scalars(
        select(VaultDocument).where(
            VaultDocument.expiry_date.is_not(None),
            VaultDocument.expiry_date >= today,
            VaultDocument.expiry_date <= exp_cutoff,
        )
    ).all()
    for doc in expiring_docs:
        if _send_reminder_once(
            session,
            user_id=doc.user_id,
            reminder_type="DOCUMENT_EXPIRING",
            reference_id=doc.id,
            reminder_date=today,
            request_id=None,
            title="Reminder: Vault Document Expiring Soon",
            body=f"Your {doc.document_type} ({doc.original_filename}) expires on {doc.expiry_date}.",
        ):
            sent_counts["DOCUMENT_EXPIRING"] += 1

    session.commit()
    return sent_counts
