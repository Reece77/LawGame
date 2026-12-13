"""A challenge's goal judged each month (PT-M29 sub-task 4).

Ported from backend/tst/sim/modes/scenarios.py @ 9b79e27 (Tech Startup Tycoon), `reached` and
`judge`: a goal that holds ends the challenge a success at once; at the deadline's month end it
is judged either way; a game that ends before then fails it. Changed: Partner Track's goals,
each read from a figure the game already publishes (the December year record
`standing.rankings.years`, the revenue table built as the spring tables build it, the firm's
books, offices and managing partner); `keep` goals fail the challenge at once when they break;
the game is not ended by a verdict (the campaign plays on, and the verdict and its score are
kept in the mode).
"""

from __future__ import annotations

from dataclasses import replace

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.regions import city_region
from ptk.sim.modes.challenges import deadline_turn, score
from ptk.sim.modes.config import ChallengeDef, GoalSpec
from ptk.sim.modes.models import GameMode, ModesState
from ptk.sim.rankings.lists import rivals_now, tables
from ptk.sim.state import GameState


def _year(state: GameState, year: int) -> tuple[int, int, int, int] | None:
    """The player's fiscal year record (year, revenue, lawyers, PEP), once its December ends."""
    return next((y for y in state.standing.rankings.years if y[0] == year), None)


def revenue_place(state: GameState, year: int, balance: Balance, data: GameData) -> int | None:
    """The player's place in the revenue table for fiscal `year` (None: not in it, or the
    year not yet recorded), built from the same figures the spring tables publish."""
    if _year(state, year) is None:
        return None
    rows = tables(state, year, rivals_now(state, data), balance)
    pid = state.player.id
    return next((r.place for r in rows if r.kind == "revenue" and r.firm_id == pid), None)


def cities(state: GameState) -> frozenset[str]:
    """The cities the firm practises in: its home city and its open offices'."""
    pid = state.player.id
    open_ = {o.city for o in state.geo.offices if o.firm_id == pid and o.status == "open"}
    return frozenset({state.player.home_city, *open_})


def holds(goal: GoalSpec, state: GameState, balance: Balance, data: GameData) -> bool:
    pid = state.player.id
    if goal.kind == "lawyers":
        return len(state.staff_ids(pid)) >= goal.value
    if goal.kind == "founder_mp":
        fp = state.partnership.of(pid)
        founder = state.founder_of(pid)
        return fp is not None and founder is not None and fp.mp_id == founder
    if goal.kind == "offices":
        here = cities(state)
        regions = {city_region(data, c).key for c in here}
        return len(here) >= goal.value and len(regions) >= goal.regions
    assert goal.year is not None  # checked at load (GoalSpec)
    if goal.kind == "revenue_place":
        place = revenue_place(state, goal.year, balance, data)
        return place is not None and place <= goal.value
    record = _year(state, goal.year)
    if record is None:
        return False
    return (record[1] if goal.kind == "revenue" else record[3]) >= goal.value


def reached(found: ChallengeDef, state: GameState, balance: Balance, data: GameData) -> bool:
    return all(holds(g, state, balance, data) for g in found.goals)


def judge(state: GameState, balance: Balance, data: GameData) -> GameState:
    """At each month end (`state` is the next month's; the month judged is `state.turn - 1`):
    the challenge's verdict. Success as soon as every goal holds; failure as soon as a `keep`
    goal breaks or the game ends; at the deadline's month end, success or failure."""
    mode = state.modes.mode
    if mode is None or mode.challenge is None or mode.result is not None:
        return state
    found = data.challenge(mode.challenge)
    if found is None:
        return state
    month = state.turn - 1
    start = state.save_meta.start_ym
    lost = state.ended and state.save_meta.game_state != "campaign_complete"
    if lost or not all(holds(g, state, balance, data) for g in found.keep):
        return _verdict(state, mode, "failure", month, 0)
    if reached(found, state, balance, data):
        points = score(mode, found, month, start, state.save_meta.difficulty, balance)
        return _verdict(state, mode, "success", month, points)
    if state.ended or month >= deadline_turn(found, start):
        return _verdict(state, mode, "failure", month, 0)
    return state


def _verdict(state: GameState, mode: GameMode, result: str, month: int, points: int) -> GameState:
    done = replace(mode, result=result, result_turn=month, score=points)  # type: ignore[arg-type]
    return replace(state, modes=ModesState(mode=done))
