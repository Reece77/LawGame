"""Load and write held conversations (schema v24, PT-M28; ADR PT-0029): one row holding the
`TalksState` as JSON (rewritten when it changes), as `ptk.db.finance_io` does. A save from
before PT-M28 has no row: no conversation was held."""

from __future__ import annotations

import json
from dataclasses import asdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.automation_io import decode_with
from ptk.db.models import TalksRow
from ptk.sim.talks import models as tm
from ptk.sim.talks.models import EMPTY_TALKS, TalksState

ROW_ID = 1  # the one row


def load_talks(session: Session) -> TalksState:
    row = session.scalar(select(TalksRow).where(TalksRow.id == ROW_ID))
    if row is None:
        return EMPTY_TALKS
    return decode_with(TalksState, json.loads(row.data_json), vars(tm))


def write_talks(session: Session, talks: TalksState) -> None:
    text = json.dumps(asdict(talks), sort_keys=True)
    row = session.get(TalksRow, ROW_ID)
    if row is None:
        if talks != EMPTY_TALKS:
            session.add(TalksRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text
