"""Schema v24 (PT-M28): conversations.

One `talks` row holding the held conversations as JSON (`ptk.db.talks_io`; ADR PT-0029). A save
from before PT-M28 has no row: no conversation was held.

Revision ID: 0024_talks
Revises: 0023_finance
Create Date: 2026-12-13
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0024_talks"
down_revision = "0023_finance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "talks",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("talks")
