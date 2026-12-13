"""Schema v24 (PT-M30a): case files.

One `cases` row holding the player's case files as JSON (`ptk.db.cases_io`): merit's views,
offers and counter-offers, experts and trial weeks. A save from before PT-M30a, or with merit
off, has no row.

Revision ID: 0024_cases
Revises: 0023_finance
Create Date: 2026-12-13
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0024_cases"
down_revision = "0023_finance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cases",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("cases")
