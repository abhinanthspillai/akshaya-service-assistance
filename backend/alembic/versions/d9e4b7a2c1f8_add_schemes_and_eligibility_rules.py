"""add_schemes_and_eligibility_rules

Revision ID: d9e4b7a2c1f8
Revises: c7a1f3e9b2d4
Create Date: 2026-12-20 06:30:00.000000+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "d9e4b7a2c1f8"
down_revision: str | None = "c7a1f3e9b2d4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "schemes",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("title_en", sa.String(length=200), nullable=False),
        sa.Column("title_ml", sa.String(length=200), nullable=True),
        sa.Column("description_en", sa.Text(), nullable=False),
        sa.Column("description_ml", sa.Text(), nullable=True),
        sa.Column("department", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=120), nullable=False),
        sa.Column("official_source_url", sa.String(length=512), nullable=False),
        sa.Column("last_verified_at", sa.Date(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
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
    )
    op.create_index("ix_schemes_category", "schemes", ["category"])
    op.create_index("ix_schemes_department", "schemes", ["department"])
    op.create_index("ix_schemes_is_active_demo", "schemes", ["is_active", "is_demo"])

    op.create_table(
        "eligibility_rules",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "service_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("services.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "scheme_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("schemes.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("question_key", sa.String(length=80), nullable=False),
        sa.Column("question_text_en", sa.Text(), nullable=False),
        sa.Column("question_text_ml", sa.Text(), nullable=True),
        sa.Column("answer_type", sa.String(length=20), nullable=False, server_default="BOOLEAN"),
        sa.Column("rule_operator", sa.String(length=20), nullable=False, server_default="EQ"),
        sa.Column("expected_value", sa.String(length=255), nullable=False),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "service_id IS NOT NULL OR scheme_id IS NOT NULL",
            name="chk_eligibility_rule_target",
        ),
        sa.CheckConstraint(
            "answer_type IN ('BOOLEAN', 'NUMBER', 'TEXT', 'SELECT')",
            name="chk_eligibility_answer_type",
        ),
        sa.CheckConstraint(
            "rule_operator IN ('EQ', 'NEQ', 'LTE', 'GTE', 'LT', 'GT', 'IN')",
            name="chk_eligibility_rule_operator",
        ),
    )
    op.create_index("ix_eligibility_rules_service_id", "eligibility_rules", ["service_id"])
    op.create_index("ix_eligibility_rules_scheme_id", "eligibility_rules", ["scheme_id"])


def downgrade() -> None:
    op.drop_index("ix_eligibility_rules_scheme_id", table_name="eligibility_rules")
    op.drop_index("ix_eligibility_rules_service_id", table_name="eligibility_rules")
    op.drop_table("eligibility_rules")
    op.drop_index("ix_schemes_is_active_demo", table_name="schemes")
    op.drop_index("ix_schemes_department", table_name="schemes")
    op.drop_index("ix_schemes_category", table_name="schemes")
    op.drop_table("schemes")
