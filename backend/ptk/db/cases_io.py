"""Load and write case files (schema v24, PT-M30a): one row holding the `CasesState` as JSON
(merit's views, offers, experts and trial weeks; rewritten when it changes), as
`ptk.db.finance_io` does. A save from before PT-M30a, or with merit off, has no row.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import CasesRow
from ptk.sim.cases import models as cm
from ptk.sim.cases.models import EMPTY_CASES, CasesState

ROW_ID = 1  # the one row


def load_cases(session: Session) -> CasesState:
    row = session.scalar(select(CasesRow).where(CasesRow.id == ROW_ID))
    if row is None:
        return EMPTY_CASES
    return decode_with(CasesState, json.loads(row.data_json), vars(cm))


def write_cases(session: Session, cases: CasesState) -> None:
    text = json.dumps(asdict(cases), sort_keys=True)
    row = session.get(CasesRow, ROW_ID)
    if row is None:
        if cases != EMPTY_CASES:
            session.add(CasesRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
