"""Schema v24 (PT-M30): careers after the firm.

One `careers` row holding alumni, their referrals, government posts, appointments to the bench,
the founder's offers, secondments and the alumni programme as JSON (`ptk.db.careers_io`). A
save from before PT-M30, or one with PT-M30 off, has no row. The `judge` table gains the firm
and person an appointed judge came from (null for every other judge): appointed judges join
the table during play (`ptk.db.market_io.write_new_judges`).

Revision ID: 0024_careers
Revises: 0023_finance
Create Date: 2026-12-13
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0024_careers"
down_revision = "0023_finance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "careers",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )
    with op.batch_alter_table("judge") as batch:
        batch.add_column(sa.Column("firm_id", sa.Integer, nullable=True))
        batch.add_column(sa.Column("person_id", sa.Integer, nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("judge") as batch:
        batch.drop_column("person_id")
        batch.drop_column("firm_id")
    op.drop_table("careers")
