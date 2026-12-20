from datetime import date, datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.service import Service


ANSWER_TYPE_VALUES = ("BOOLEAN", "NUMBER", "TEXT", "SELECT")
RULE_OPERATOR_VALUES = ("EQ", "NEQ", "LTE", "GTE", "LT", "GT", "IN")


class Scheme(Base):
    __tablename__ = "schemes"
    __table_args__ = (
        Index("ix_schemes_category", "category"),
        Index("ix_schemes_department", "department"),
        Index("ix_schemes_is_active_demo", "is_active", "is_demo"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_ml: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_ml: Mapped[str | None] = mapped_column(Text, nullable=True)
    department: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(120), nullable=False)
    official_source_url: Mapped[str] = mapped_column(String(512), nullable=False)
    last_verified_at: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class EligibilityRule(Base):
    __tablename__ = "eligibility_rules"
    __table_args__ = (
        CheckConstraint(
            "service_id IS NOT NULL OR scheme_id IS NOT NULL",
            name="chk_eligibility_rule_target",
        ),
        CheckConstraint(
            "answer_type IN ('BOOLEAN', 'NUMBER', 'TEXT', 'SELECT')",
            name="chk_eligibility_answer_type",
        ),
        CheckConstraint(
            "rule_operator IN ('EQ', 'NEQ', 'LTE', 'GTE', 'LT', 'GT', 'IN')",
            name="chk_eligibility_rule_operator",
        ),
        Index("ix_eligibility_rules_service_id", "service_id"),
        Index("ix_eligibility_rules_scheme_id", "scheme_id"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    service_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("services.id", ondelete="CASCADE"), nullable=True
    )
    scheme_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("schemes.id", ondelete="CASCADE"), nullable=True
    )
    question_key: Mapped[str] = mapped_column(String(80), nullable=False)
    question_text_en: Mapped[str] = mapped_column(Text, nullable=False)
    question_text_ml: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_type: Mapped[str] = mapped_column(String(20), nullable=False, default="BOOLEAN")
    rule_operator: Mapped[str] = mapped_column(String(20), nullable=False, default="EQ")
    expected_value: Mapped[str] = mapped_column(String(255), nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    service: Mapped["Service | None"] = relationship("Service", foreign_keys=[service_id])
    scheme: Mapped["Scheme | None"] = relationship("Scheme", foreign_keys=[scheme_id])
