from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base


class CertificateVerification(Base):
    __tablename__ = "certificate_verifications"
    __table_args__ = (
        Index("ix_certificate_verifications_code", "verification_code"),
        Index("ix_certificate_verifications_request_id", "request_id"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    request_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("service_requests.id"), nullable=False
    )
    output_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("completed_outputs.id"), unique=True, nullable=False
    )
    verification_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    file_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    issued_by_centre_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("akshaya_centres.id"), nullable=True
    )
