"""Schema v22 (PT-M25): competitors that are not law firms.

One `competitors` row holding the audits, the Big Four's panel seats, panel status,
outsourcing, own centres and disbursement recoveries as JSON (`ptk.db.competitors_io`).

Revision ID: 0022_competitors
Revises: 0021_capital
Create Date: 2026-12-09
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0022_competitors"
down_revision = "0021_capital"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "competitors",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("competitors")
