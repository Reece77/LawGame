"""Load and write seats, authority, pitches and seat decisions (schema v13, PT-M8): one row
holding the `LeadershipState` as JSON (current state, rewritten when it changes).

The codec rebuilds the frozen dataclasses of `simcore.org.seat_models` from their type hints,
as `ptk.db.partnership_io` does for the partnership. sim-core 0.4 renamed some fields
(`entity_id`, `committee_*`, `entities`); the stored JSON keeps PT's keys (`firm_id`, `exco_*`,
`firms`), so no migration is needed (`STORED`).
"""

from __future__ import annotations

import dataclasses
import json
import types
import typing
from functools import cache
from typing import Any

from simcore.org import seat_models as sm
from simcore.org.seat_models import (
    EMPTY_LEADERSHIP,
    EntityLeadership,
    LeadershipState,
    Pitch,
    SeatAuthority,
    SeatDecision,
    SeatHolder,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.models import LeadershipRow

ROW_ID = 1  # the one row
_ENTITY: dict[str, str] = {"entity_id": "firm_id"}
# Each class's renamed fields: sim-core's name -> the stored JSON key.
STORED: dict[type, dict[str, str]] = {
    SeatHolder: _ENTITY,
    SeatAuthority: _ENTITY,
    SeatDecision: _ENTITY,
    Pitch: _ENTITY,
    EntityLeadership: {
        "entity_id": "firm_id",
        "committee_elected": "exco_elected",
        "committee_proposed": "exco_proposed",
    },
    LeadershipState: {"entities": "firms"},
}


@cache
def _hints(cls: type) -> dict[str, Any]:
    return typing.get_type_hints(cls, vars(sm))


def _decode(tp: Any, value: Any) -> Any:
    if value is None:
        return None
    origin = typing.get_origin(tp)
    if origin is typing.Union or origin is types.UnionType:
        opts = [a for a in typing.get_args(tp) if a is not type(None)]
        return _decode(opts[0], value) if len(opts) == 1 else value
    if isinstance(tp, typing.TypeAliasType):
        return _decode(tp.__value__, value)
    if origin is tuple:
        args = typing.get_args(tp)
        if len(args) == 2 and args[1] is Ellipsis:
            return tuple(_decode(args[0], v) for v in value)
        return tuple(_decode(a, v) for a, v in zip(args, value, strict=True))
    if dataclasses.is_dataclass(tp) and isinstance(tp, type):
        return from_dict(tp, value)
    return value


def from_dict[T](cls: type[T], data: dict[str, Any]) -> T:
    hints = _hints(cls)  # type: ignore[arg-type]
    named = {stored: field for field, stored in STORED.get(cls, {}).items()}
    fields = {named.get(k, k): v for k, v in data.items()}
    return cls(**{k: _decode(hints[k], v) for k, v in fields.items() if k in hints})


def to_dict(value: Any) -> Any:
    """`asdict` with each renamed field under its stored key."""
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        keys = STORED.get(type(value), {})
        return {
            keys.get(f.name, f.name): to_dict(getattr(value, f.name))
            for f in dataclasses.fields(value)
        }
    if isinstance(value, tuple | list):
        return [to_dict(v) for v in value]
    return value


def load_leadership(session: Session) -> LeadershipState:
    row = session.scalar(select(LeadershipRow).where(LeadershipRow.id == ROW_ID))
    if row is None:
        return EMPTY_LEADERSHIP
    return from_dict(LeadershipState, json.loads(row.data_json))


def write_leadership(session: Session, ls: LeadershipState) -> None:
    text = json.dumps(to_dict(ls), sort_keys=True)
    row = session.get(LeadershipRow, ROW_ID)
    if row is None:
        if ls != EMPTY_LEADERSHIP:
            session.add(LeadershipRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text


def write_seat_decisions(session: Session, turn: int, decisions: tuple[SeatDecision, ...]) -> None:
    """Seat holders' actions go to the decision log for history (ADR-0015 5); replay
    recomputes them from the state."""
    from ptk.db.org_io import log_decision

    for d in decisions:
        log_decision(session, turn, "seat", json.dumps(to_dict(d), sort_keys=True))
