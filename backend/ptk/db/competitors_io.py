"""Load and write PT-M25's competitors (schema v21): one row holding the `CompetitorsState` as
JSON (audits, the Big Four's seats, panel status, outsourcing, own centres, recoveries), as
`ptk.db.mergers_io` does. A save from before PT-M25, or one with PT-M25 off, has no row.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import CompetitorsRow
from ptk.sim.competitors import models as cm
from ptk.sim.competitors.models import EMPTY_COMPETITORS, CompetitorsState

ROW_ID = 1  # the one row


def load_competitors(session: Session) -> CompetitorsState:
    row = session.scalar(select(CompetitorsRow).where(CompetitorsRow.id == ROW_ID))
    if row is None:
        return EMPTY_COMPETITORS
    return decode_with(CompetitorsState, json.loads(row.data_json), vars(cm))


def write_competitors(session: Session, competitors: CompetitorsState) -> None:
    text = json.dumps(asdict(competitors), sort_keys=True)
    row = session.get(CompetitorsRow, ROW_ID)
    if row is None:
        if competitors != EMPTY_COMPETITORS:
            session.add(CompetitorsRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
