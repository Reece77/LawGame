"""Load and write the game's mode (schema v26, PT-M29): one row holding the `ModesState` as JSON
(a later start's first month, a challenge and its verdict), as `ptk.db.finance_io` does. A save
without a row is a 2005 campaign without a challenge.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import ModesRow
from ptk.sim.modes import models as mm
from ptk.sim.modes.models import EMPTY_MODES, ModesState

ROW_ID = 1  # the one row


def load_modes(session: Session) -> ModesState:
    row = session.scalar(select(ModesRow).where(ModesRow.id == ROW_ID))
    if row is None:
        return EMPTY_MODES
    return decode_with(ModesState, json.loads(row.data_json), vars(mm))


def write_modes(session: Session, modes: ModesState) -> None:
    text = json.dumps(asdict(modes), sort_keys=True)
    row = session.get(ModesRow, ROW_ID)
    if row is None:
        if modes != EMPTY_MODES:
            session.add(ModesRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
