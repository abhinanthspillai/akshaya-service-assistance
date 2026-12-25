"""add_reminders_and_request_ratings

Revision ID: f2a9c4e7b1d3
Revises: e5f8a3c1b9d2
Create Date: 2026-12-20 07:30:00.000000+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "f2a9c4e7b1d3"
down_revision: str | None = "e5f8a3c1b9d2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "reminder_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column("reminder_type", sa.String(length=40), nullable=False),
        sa.Column("reference_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reminder_date", sa.Date(), nullable=False),
        sa.Column(
            "sent_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.UniqueConstraint(
            "user_id",
            "reminder_type",
            "reference_id",
            "reminder_date",
            name="uq_reminder_daily",
        ),
    )
    op.create_index("ix_reminder_logs_user_date", "reminder_logs", ["user_id", "reminder_date"])

    op.create_table(
        "request_ratings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "request_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("service_requests.id"),
            unique=True,
            nullable=False,
        ),
        sa.Column(
            "citizen_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column(
            "centre_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("akshaya_centres.id"),
            nullable=False,
        ),
        sa.Column(
            "employee_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("rating >= 1 AND rating <= 5", name="chk_request_rating_range"),
    )
    op.create_index("ix_request_ratings_centre_id", "request_ratings", ["centre_id"])
    op.create_index("ix_request_ratings_employee_id", "request_ratings", ["employee_id"])


def downgrade() -> None:
    op.drop_index("ix_request_ratings_employee_id", table_name="request_ratings")
    op.drop_index("ix_request_ratings_centre_id", table_name="request_ratings")
    op.drop_table("request_ratings")
    op.drop_index("ix_reminder_logs_user_date", table_name="reminder_logs")
    op.drop_table("reminder_logs")
