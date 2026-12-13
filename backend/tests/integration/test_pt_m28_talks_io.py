"""PT-M28 (schema v24, ADR PT-0029): held conversations survive a save and a load, and a save
that never held one has no `talks` row."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import select

from ptk.db import saves
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.models import TalksRow
from ptk.db.talks_io import write_talks
from ptk.sim.data_models import Balance, GameData
from ptk.sim.talks.models import EMPTY_TALKS, HeldTalk, TalksState


def test_held_conversations_round_trip(save_dir: Path, data: GameData, balance: Balance) -> None:
    saves.create_save(
        save_dir, "talks", firm_name="Talks LLP", scenario_id="biglaw_spinout",
        difficulty="standard", data=data, balance=balance, seed=4,
    )  # fmt: skip
    path = saves.open_save(save_dir, "talks")
    state, _ = saves.read_state(path)
    assert state.talks == EMPTY_TALKS
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session:
        assert session.scalar(select(TalksRow)) is None
    held = TalksState(
        held=(
            HeldTalk(1, 1, "pitch", 3, 0, (("fee_cut", 0.05), ("score", 0.31)), ("listen",)),
            HeldTalk(2, 1, "lateral", 9, 0, (("accept", -0.2),), (), delegated=True),
        ),
        next_id=3,
    )
    with sessions() as session, session.begin():
        write_talks(session, held)
    assert saves.read_state(path)[0].talks == held
