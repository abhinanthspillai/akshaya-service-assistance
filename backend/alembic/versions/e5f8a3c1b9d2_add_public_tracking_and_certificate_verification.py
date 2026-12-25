"""add_public_tracking_and_certificate_verification

Revision ID: e5f8a3c1b9d2
Revises: d9e4b7a2c1f8
Create Date: 2026-12-20 07:00:00.000000+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "e5f8a3c1b9d2"
down_revision: str | None = "d9e4b7a2c1f8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "service_requests",
        sa.Column("tracking_code", sa.String(length=32), nullable=True),
    )
    op.create_index(
        "ix_service_requests_tracking_code",
        "service_requests",
        ["tracking_code"],
        unique=True,
    )

    op.create_table(
        "certificate_verifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "request_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("service_requests.id"),
            nullable=False,
        ),
        sa.Column(
            "output_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("completed_outputs.id"),
            unique=True,
            nullable=False,
        ),
        sa.Column("verification_code", sa.String(length=40), unique=True, nullable=False),
        sa.Column("file_sha256", sa.String(length=64), nullable=False),
        sa.Column(
            "issued_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "issued_by_centre_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("akshaya_centres.id"),
            nullable=True,
        ),
    )
    op.create_index(
        "ix_certificate_verifications_code",
        "certificate_verifications",
        ["verification_code"],
    )
    op.create_index(
        "ix_certificate_verifications_request_id",
        "certificate_verifications",
        ["request_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_certificate_verifications_request_id", table_name="certificate_verifications")
    op.drop_index("ix_certificate_verifications_code", table_name="certificate_verifications")
    op.drop_table("certificate_verifications")
    op.drop_index("ix_service_requests_tracking_code", table_name="service_requests")
    op.drop_column("service_requests", "tracking_code")
