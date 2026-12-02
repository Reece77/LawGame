"""The player's answer to an event (ADR-0014): an immediate action, logged in decision_log.

Ported from the choose_event action of backend/tst/sim/actions/events.py @ 02fba2aa (Tech
Startup Tycoon); changed: Partner Track's effects (ptk.sim.firmevents.effects), answered by
sim-core's resolver (PT-M19e)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from ptk.sim.data_models import Balance, GameData
from ptk.sim.firmevents.content import CONTENT
from ptk.sim.firmevents.effects import resolver
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState


@dataclass(frozen=True, slots=True)
class ChooseEvent:
    event_id: int
    choice: str  # "A", "B" or "C"
    kind: Literal["choose_event"] = "choose_event"


EVENT_ACTION_TYPES: dict[str, type[ChooseEvent]] = {"choose_event": ChooseEvent}


def apply_event_action(
    state: GameState, action: ChooseEvent, balance: Balance, data: GameData
) -> Outcome:
    new, entries, logs = resolver(balance, data).choose(
        state,
        state.player.id,
        action.event_id,
        action.choice,
        state.turn,
        content=CONTENT.bind(state),
    )
    return Outcome(new, entries, logs)
