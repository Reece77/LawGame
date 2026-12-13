"""The tutorial (PT-M29 sub-task 5; design note Part D): a guided first six months for any
start, which the player can skip at any step and which changes no rule and no result.

Pure and read-only: each step is ticked by reading what the player can see (the state, and the
kinds of action the player has taken, from the decision log), as TST's `step_done` does
(`backend/tst/sim/modes/tutorial.py` @ 9b79e27, pattern only: TST's tutorial is five chapters
of scenario games; Partner Track's is one guided start). It issues no action and draws on no
stream; its on, off and skipped state is a save-level row outside `GameState`
(`ptk.db.tutorial_io`). The coach's lines are written text in `tutorial.yaml`, never the LLM.
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass

from simcore.kernel.calendar import turn_to_ym

from ptk.sim.modes.config import TutorialData, TutorialStep
from ptk.sim.modes.models import start_turn
from ptk.sim.state import GameState

DECEMBER = 12  # tunable-exempt: calendar
STAFFING = frozenset({"assign_to_matter", "set_matter_lead"})  # the staffing board's actions
PITCHING = frozenset({"pitch_rfp"})  # the Market screen's pitch form


@dataclass(frozen=True, slots=True)
class StepView:
    step: TutorialStep
    done: bool
    month: int  # the firm's month now (1 = its first)
    offered: bool  # the step's months include this month, or it is past them and not done


def firm_month(state: GameState) -> int:
    """The firm's month now, 1 in its founding month (a 2010 start's first month is 1)."""
    return state.turn - start_turn(state.modes.mode) + 1


def first_december_turn(state: GameState) -> int:
    """The turn of the firm's first December (the founding month's year, or the next year's
    when it was founded in December)."""
    first = start_turn(state.modes.mode)
    _, month = turn_to_ym(first, state.save_meta.start_ym)
    return first + (DECEMBER - month)


def step_done(step: TutorialStep, state: GameState, actions: Collection[str]) -> bool:
    """Whether a step is ticked. `actions`: the kinds of player action in the decision log."""
    first = start_turn(state.modes.mode)
    player = state.player.id
    kind = step.check
    if kind == "month_played":
        return state.turn > first
    if kind == "hired":
        return any(e.entity_id == player and e.start_turn > first for e in state.employments)
    if kind == "staffed":
        return bool(STAFFING & set(actions))
    if kind == "pitched":
        return bool(PITCHING & set(actions))
    if kind == "bill_paid":
        return any(
            m.firm_id == player and m.turn >= first and m.collected_cents > 0
            for m in state.billing.months
        )
    if kind == "first_december":
        return state.turn > first_december_turn(state)
    raise AssertionError(f"unknown tutorial check {kind!r}")  # the data's Literal forbids it


def progress(
    tutorial: TutorialData, state: GameState, actions: Collection[str], done: Collection[str]
) -> list[StepView]:
    """Every step with whether it is ticked (`done`: steps ticked before, kept once ticked)."""
    ticked = set(done) | {s.key for s in tutorial.steps if step_done(s, state, actions)}
    return recorded(tutorial, firm_month(state), ticked)


def recorded(tutorial: TutorialData, month: int, done: Collection[str]) -> list[StepView]:
    """Every step as ticked so far (`done`), in the firm's `month`: no state is read."""
    return [StepView(s, s.key in done, month, month >= s.months[0]) for s in tutorial.steps]


def current(views: list[StepView]) -> StepView | None:
    """The first offered step not yet done; None when every step is done."""
    return next((v for v in views if not v.done and v.offered), None)
