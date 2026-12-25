"""add_centre_visit_slots

Revision ID: 9b2d1e4f6a8c
Revises: 7c8a91b2c3d4
Create Date: 2026-12-18 07:00:00.000000+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9b2d1e4f6a8c"
down_revision: str | None = "7c8a91b2c3d4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "centre_visit_slots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "centre_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("akshaya_centres.id"),
            nullable=False,
        ),
        sa.Column("slot_date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("booked_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_by_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("capacity >= 1", name="chk_visit_slot_capacity_positive"),
        sa.CheckConstraint("booked_count >= 0", name="chk_visit_slot_booked_non_negative"),
        sa.CheckConstraint("booked_count <= capacity", name="chk_visit_slot_booked_le_capacity"),
    )
    op.create_index(
        "ix_centre_visit_slots_centre_date",
        "centre_visit_slots",
        ["centre_id", "slot_date"],
    )

    op.add_column(
        "request_interactions",
        sa.Column(
            "slot_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("centre_visit_slots.id"),
            nullable=True,
        ),
    )
    op.add_column(
        "request_interactions",
        sa.Column("postpone_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.drop_constraint("chk_request_interaction_status", "request_interactions", type_="check")
    op.create_check_constraint(
        "chk_request_interaction_status",
        "request_interactions",
        "status IN ('REQUESTED', 'SCHEDULED', 'COMPLETED', 'MISSED', 'CANCELLED')",
    )


def downgrade() -> None:
    op.drop_constraint("chk_request_interaction_status", "request_interactions", type_="check")
    op.create_check_constraint(
        "chk_request_interaction_status",
        "request_interactions",
        "status IN ('REQUESTED', 'SCHEDULED', 'COMPLETED', 'MISSED')",
    )
    op.drop_column("request_interactions", "postpone_count")
    op.drop_column("request_interactions", "slot_id")
    op.drop_index("ix_centre_visit_slots_centre_date", table_name="centre_visit_slots")
    op.drop_table("centre_visit_slots")
