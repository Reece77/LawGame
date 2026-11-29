"""Schema v20 (PT-M19): currencies in the books (ADR PT-0021).

Each ledger line names its currency (US dollars for every line before PT-M19) and, when it is
not in dollars, its value in US cents at the month's average rate. The geography row's JSON
gains the translation history (`GeoState.fx`, empty for an older save).

Revision ID: 0020_currencies
Revises: 0019_risk
Create Date: 2026-11-28
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0020_currencies"
down_revision = "0019_risk"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("ledger_line") as batch:
        batch.add_column(
            sa.Column("currency", sa.String(3), nullable=False, server_default="USD")
        )
        batch.add_column(sa.Column("reporting_cents", sa.BigInteger, nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("ledger_line") as batch:
        batch.drop_column("reporting_cents")
        batch.drop_column("currency")
