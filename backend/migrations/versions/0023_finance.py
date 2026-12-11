"""Schema v23 (PT-M26): litigation finance.

One `finance` row holding portfolio offers and deals, facilities against WIP and receivables,
an owned arm and its tranches as JSON (`ptk.db.finance_io`). A save from before PT-M26 has no
row: no deal was made.

Revision ID: 0023_finance
Revises: 0022_competitors
Create Date: 2026-12-09
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0023_finance"
down_revision = "0022_competitors"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "finance",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("finance")
