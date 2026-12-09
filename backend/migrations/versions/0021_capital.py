"""Schema v21 (PT-M24): outside capital.

One `capital` row holding the entities (ABS, company, MSO), their share registers, salaries
and results as JSON (`ptk.db.capital_io`). A save from before PT-M24 has no row: no firm has
converted.

Revision ID: 0021_capital
Revises: 0020_currencies
Create Date: 2026-12-09
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0021_capital"
down_revision = "0020_currencies"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "capital",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("capital")
