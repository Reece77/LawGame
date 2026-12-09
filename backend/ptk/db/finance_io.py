"""Load and write litigation finance (schema v22, PT-M26): one row holding the `FinanceState` as
JSON (portfolio offers and deals, facilities, an owned arm and its tranches; rewritten when it
changes), as `ptk.db.capital_io` does. A save from before PT-M26 has no row: no deal was made.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import FinanceRow
from ptk.sim.finance import models as fm
from ptk.sim.finance.models import EMPTY_FINANCE, FinanceState

ROW_ID = 1  # the one row


def load_finance(session: Session) -> FinanceState:
    row = session.scalar(select(FinanceRow).where(FinanceRow.id == ROW_ID))
    if row is None:
        return EMPTY_FINANCE
    return decode_with(FinanceState, json.loads(row.data_json), vars(fm))


def write_finance(session: Session, finance: FinanceState) -> None:
    text = json.dumps(asdict(finance), sort_keys=True)
    row = session.get(FinanceRow, ROW_ID)
    if row is None:
        if finance != EMPTY_FINANCE:
            session.add(FinanceRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
