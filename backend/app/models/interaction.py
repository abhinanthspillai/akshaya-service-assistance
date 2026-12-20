from datetime import date, datetime, time
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Time,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.centre import AkshayaCentre
    from app.models.request import ServiceRequest
    from app.models.service import ServiceInteractionRequirement
    from app.models.user import User


INTERACTION_STATUS_VALUES = ("REQUESTED", "SCHEDULED", "COMPLETED", "MISSED", "CANCELLED")
_STATUS_CHECK = "status IN (" + ", ".join("'" + s + "'" for s in INTERACTION_STATUS_VALUES) + ")"


class CentreSlotSettings(Base):
    __tablename__ = "centre_slot_settings"
    __table_args__ = (
        CheckConstraint(
            "slot_length_minutes >= 5 AND slot_length_minutes <= 240",
            name="chk_slot_settings_length",
        ),
    )

    centre_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("akshaya_centres.id"), primary_key=True
    )
    working_days: Mapped[str] = mapped_column(String(32), nullable=False, default="0,1,2,3,4,5")
    start_time: Mapped[time] = mapped_column(Time, nullable=False, default=time(9, 30))
    end_time: Mapped[time] = mapped_column(Time, nullable=False, default=time(17, 0))
    slot_length_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    updated_by_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    centre: Mapped["AkshayaCentre"] = relationship("AkshayaCentre", foreign_keys=[centre_id])


class CentreVisitSlot(Base):
    __tablename__ = "centre_visit_slots"
    __table_args__ = (
        CheckConstraint("capacity = 1", name="chk_visit_slot_capacity_one"),
        CheckConstraint("booked_count >= 0", name="chk_visit_slot_booked_non_negative"),
        CheckConstraint("booked_count <= capacity", name="chk_visit_slot_booked_le_capacity"),
        UniqueConstraint(
            "assigned_staff_id",
            "slot_date",
            "start_time",
            name="uq_visit_slot_staff_date_time",
        ),
        Index("ix_centre_visit_slots_centre_date", "centre_id", "slot_date"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    centre_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("akshaya_centres.id"), nullable=False
    )
    assigned_staff_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    slot_date: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    booked_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    centre: Mapped["AkshayaCentre"] = relationship("AkshayaCentre", foreign_keys=[centre_id])
    assigned_staff: Mapped["User"] = relationship("User", foreign_keys=[assigned_staff_id])
    created_by: Mapped["User | None"] = relationship("User", foreign_keys=[created_by_id])

    @property
    def available_spots(self) -> int:
        return max(0, self.capacity - self.booked_count)


class RequestInteraction(Base):
    __tablename__ = "request_interactions"
    __table_args__ = (
        CheckConstraint(_STATUS_CHECK, name="chk_request_interaction_status"),
        Index("ix_request_interactions_request_id", "request_id"),
        Index("ix_request_interactions_requirement_id", "requirement_id"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("service_requests.id"), nullable=False
    )
    requirement_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("service_interaction_requirements.id"), nullable=False
    )
    requested_by_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    scheduled_by_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    outcome_recorded_by_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="REQUESTED")
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    slot_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("centre_visit_slots.id"), nullable=True
    )
    postpone_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    outcome_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    request: Mapped["ServiceRequest"] = relationship("ServiceRequest", foreign_keys=[request_id])
    requirement: Mapped["ServiceInteractionRequirement"] = relationship(
        "ServiceInteractionRequirement", foreign_keys=[requirement_id]
    )
    slot: Mapped["CentreVisitSlot | None"] = relationship("CentreVisitSlot", foreign_keys=[slot_id])
    requested_by: Mapped["User"] = relationship("User", foreign_keys=[requested_by_id])
    scheduled_by: Mapped["User | None"] = relationship("User", foreign_keys=[scheduled_by_id])
    outcome_recorded_by: Mapped["User | None"] = relationship(
        "User", foreign_keys=[outcome_recorded_by_id]
    )
