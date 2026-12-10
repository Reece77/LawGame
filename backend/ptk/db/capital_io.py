"""Load and write outside capital (schema v21, PT-M24): one row holding the `CapitalState` as
JSON (entities, share registers, salaries, results; rewritten when it changes), as
`ptk.db.mergers_io` does. A save from before PT-M24 has no row: no firm has converted.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import CapitalRow
from ptk.sim.capital import models as cm
from ptk.sim.capital.models import EMPTY_CAPITAL, CapitalState

ROW_ID = 1  # the one row


def load_capital(session: Session) -> CapitalState:
    row = session.scalar(select(CapitalRow).where(CapitalRow.id == ROW_ID))
    if row is None:
        return EMPTY_CAPITAL
    return decode_with(CapitalState, json.loads(row.data_json), vars(cm))


def write_capital(session: Session, capital: CapitalState) -> None:
    text = json.dumps(asdict(capital), sort_keys=True)
    row = session.get(CapitalRow, ROW_ID)
    if row is None:
        if capital != EMPTY_CAPITAL:
            session.add(CapitalRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
