"""The tutorial's save-level row (schema v26, PT-M29 sub-task 5; design note Part D): on or off,
skipped, and the steps ticked so far, as JSON. It lives outside `GameState`: the turn never
reads it, golden snapshots and the state cache never see it, and turning it on or off changes
no result. A save without a row has the tutorial off.

Ticking runs after a turn's or an action's own transaction (`tick`), in one of its own: it reads
the state and the player's action kinds in the decision log (`ptk.sim.modes.tutorial`).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.models import DecisionLogRow, SaveMetaRow, TutorialRow
from ptk.db.modes_io import load_modes
from ptk.db.state_io import META_ID
from ptk.sim.data_models import GameData
from ptk.sim.modes.models import start_turn
from ptk.sim.modes.tutorial import StepView, progress, recorded
from ptk.sim.state import GameState

ROW_ID = 1  # the one row


@dataclass(frozen=True, slots=True)
class Tutorial:
    on: bool = False
    skipped: bool = False  # the player skipped the rest; `on` stays true so the screen can say so
    done: tuple[str, ...] = ()  # step keys ticked, in tutorial.yaml order

    @property
    def active(self) -> bool:
        return self.on and not self.skipped


OFF = Tutorial()


def load_tutorial(session: Session) -> Tutorial:
    row = session.get(TutorialRow, ROW_ID)
    if row is None:
        return OFF
    raw = json.loads(row.data_json)
    return Tutorial(on=raw["on"], skipped=raw["skipped"], done=tuple(raw["done"]))


def write_tutorial(session: Session, tutorial: Tutorial) -> None:
    text = json.dumps(asdict(tutorial), sort_keys=True)
    row = session.get(TutorialRow, ROW_ID)
    if row is None:
        session.add(TutorialRow(id=ROW_ID, data_json=text))
    elif row.data_json != text:
        row.data_json = text


def player_actions(session: Session) -> frozenset[str]:
    """The kinds of action the player has taken (the decision log's player rows)."""
    payloads = session.scalars(
        select(DecisionLogRow.payload_json).where(DecisionLogRow.source == "player")
    )
    return frozenset(str(json.loads(p).get("kind", "")) for p in payloads)


def views(session: Session, state: GameState, data: GameData) -> list[StepView]:
    tutorial = load_tutorial(session)
    return progress(data.tutorial, state, player_actions(session), tutorial.done)


def saved_views(session: Session, data: GameData) -> list[StepView]:
    """The steps as last ticked (after the last turn or action), in the firm's month now, read
    from the save's small rows only (never the whole state: every screen asks for this)."""
    meta = session.get(SaveMetaRow, META_ID)
    turn = meta.current_turn if meta is not None else 0
    month = turn - start_turn(load_modes(session).mode) + 1
    return recorded(data.tutorial, month, load_tutorial(session).done)


def ticked(session: Session, state: GameState, data: GameData) -> Tutorial:
    """The row with every step ticked now added (steps stay ticked)."""
    tutorial = load_tutorial(session)
    done = {v.step.key for v in views(session, state, data) if v.done}
    keys = tuple(s.key for s in data.tutorial.steps if s.key in done)
    return tutorial if keys == tutorial.done else Tutorial(tutorial.on, tutorial.skipped, keys)


def tick(path: Path, state: GameState, data: GameData) -> None:
    """After a turn or an action: record newly ticked steps while the tutorial runs."""
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        tutorial = load_tutorial(session)
        if tutorial.active:
            write_tutorial(session, ticked(session, state, data))
