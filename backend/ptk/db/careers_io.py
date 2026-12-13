"""Load and write PT-M30's careers (schema v24): one row holding the `CareersState` as JSON
(alumni, referrals, government posts, appointments, the founder's offers, secondments, the
programme), as `ptk.db.mergers_io` does. A save from before PT-M30, or one with PT-M30 off,
has no row. A government post's return (a hidden value) is stored here and never served.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import CareersRow
from ptk.sim.careers import models as cm
from ptk.sim.careers.models import EMPTY_CAREERS, CareersState

ROW_ID = 1  # the one row


def load_careers(session: Session) -> CareersState:
    row = session.scalar(select(CareersRow).where(CareersRow.id == ROW_ID))
    if row is None:
        return EMPTY_CAREERS
    return decode_with(CareersState, json.loads(row.data_json), vars(cm))


def write_careers(session: Session, careers: CareersState) -> None:
    text = json.dumps(asdict(careers), sort_keys=True)
    row = session.get(CareersRow, ROW_ID)
    if row is None:
        if careers != EMPTY_CAREERS:
            session.add(CareersRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
