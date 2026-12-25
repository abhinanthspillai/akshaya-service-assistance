"""align_visit_slots_section_10

Revision ID: b4c8e2a1d9f0
Revises: 9b2d1e4f6a8c
Create Date: 2026-12-20 05:30:00.000000+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "b4c8e2a1d9f0"
down_revision: str | None = "9b2d1e4f6a8c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "centre_slot_settings",
        sa.Column(
            "centre_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("akshaya_centres.id"),
            primary_key=True,
        ),
        sa.Column("working_days", sa.String(length=32), nullable=False, server_default="0,1,2,3,4,5"),
        sa.Column("start_time", sa.Time(), nullable=False, server_default="09:30:00"),
        sa.Column("end_time", sa.Time(), nullable=False, server_default="17:00:00"),
        sa.Column("slot_length_minutes", sa.Integer(), nullable=False, server_default="15"),
        sa.Column(
            "updated_by_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "slot_length_minutes >= 5 AND slot_length_minutes <= 240",
            name="chk_slot_settings_length",
        ),
    )

    # Safely clear legacy multi-capacity / un-staffed slot rows before enforcing Section 10 constraints
    op.execute("UPDATE request_interactions SET slot_id = NULL WHERE slot_id IS NOT NULL")
    op.execute("DELETE FROM centre_visit_slots")

    op.add_column(
        "centre_visit_slots",
        sa.Column(
            "assigned_staff_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
    )
    op.drop_constraint("chk_visit_slot_capacity_positive", "centre_visit_slots", type_="check")
    op.create_check_constraint(
        "chk_visit_slot_capacity_one",
        "centre_visit_slots",
        "capacity = 1",
    )
    op.create_unique_constraint(
        "uq_visit_slot_staff_date_time",
        "centre_visit_slots",
        ["assigned_staff_id", "slot_date", "start_time"],
    )


def downgrade() -> None:
    op.drop_constraint("uq_visit_slot_staff_date_time", "centre_visit_slots", type_="unique")
    op.drop_constraint("chk_visit_slot_capacity_one", "centre_visit_slots", type_="check")
    op.create_check_constraint(
        "chk_visit_slot_capacity_positive",
        "centre_visit_slots",
        "capacity >= 1",
    )
    op.drop_column("centre_visit_slots", "assigned_staff_id")
    op.drop_table("centre_slot_settings")
