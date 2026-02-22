"""Initial schema — screening_runs and entity_screenings tables.

Revision ID: 001
Revises: None
Create Date: 2026-02-22
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "screening_runs",
        sa.Column("screening_id", sa.String(36), primary_key=True),
        sa.Column("flow_run_id", sa.String(36), nullable=True, index=True),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default="SUBMITTED",
        ),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column("metrics", sa.JSON, nullable=True),
        mysql_engine="InnoDB",
    )

    op.create_table(
        "entity_screenings",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("entity_id", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
        sa.Column(
            "screening_id",
            sa.String(36),
            sa.ForeignKey("screening_runs.screening_id"),
            nullable=False,
        ),
        sa.Column("risk_status", sa.Boolean, nullable=False, server_default=sa.text("0")),
        sa.Column("hits", sa.JSON, nullable=True),
        mysql_engine="InnoDB",
    )

    op.create_index(
        "ix_entity_created",
        "entity_screenings",
        ["entity_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_entity_created", table_name="entity_screenings")
    op.drop_table("entity_screenings")
    op.drop_table("screening_runs")
