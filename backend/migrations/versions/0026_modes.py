"""Schema v26 (PT-M29): modes and the tutorial.

One `modes` row holding the game's mode as JSON (`ptk.db.modes_io`): a later start's first month,
a challenge and its verdict. One `tutorial` row holding the tutorial's progress as JSON
(`ptk.db.tutorial_io`), kept outside the game's state. A save from before PT-M29 has neither row:
a 2005 campaign without a challenge, and no tutorial.

Revision ID: 0026_modes
Revises: 0025_careers
Create Date: 2026-12-13
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0026_modes"
down_revision = "0025_careers"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "modes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )
    op.create_table(
        "tutorial",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("data_json", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("tutorial")
    op.drop_table("modes")
