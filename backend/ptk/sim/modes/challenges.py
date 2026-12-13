"""Challenges (PT-M29 sub-task 4): a start with a goal, limits and a score.

Ported from backend/tst/sim/modes/challenges.py @ 9b79e27 (Tech Startup Tycoon): each limit is
enforced as a refusal with the challenge named (`check_limits`, run before every action through
`ptk.sim.action_checks`: the player's, an automated area's approval and a delegate's hiring
request), and the result's score. Changed: the rules are data (scenarios.yaml `challenges`,
`ptk.sim.modes.config.LimitSpec`), one challenge a game; the score is base plus months to spare,
times the difficulty's multiplier (balance `challenges.score`). TST's `hard_rivals` quality
rule and its scenario difficulty from wins are not ported. TST's `check` is `check_limits` here
(sim-core 1.1's lifted `simcore.talks` defines a `check`).

A game without a challenge has none of this: `check_limits` returns at once.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from simcore.kernel.calendar import ym_to_turn

from ptk.sim import action_checks
from ptk.sim.errors import ChallengeRefusedError, InvalidModeError

if TYPE_CHECKING:
    from ptk.sim.data_models import Balance, GameData, Scenario
    from ptk.sim.modes.config import ChallengeDef
    from ptk.sim.modes.models import GameMode
    from ptk.sim.state import GameState

TERMS_KIND = "propose_terms"  # the partnership's agreement terms (ptk.sim.partnership.actions)


def challenge_of(state: GameState, data: GameData) -> ChallengeDef | None:
    """The game's challenge, while it is being played (None once judged, or without one)."""
    mode = state.modes.mode
    if mode is None or mode.challenge is None or mode.result is not None:
        return None
    return data.challenge(mode.challenge)


def check_limits(state: GameState, kind: str, action: object, data: GameData) -> None:
    """Raise ChallengeRefusedError when the game's challenge forbids an action of `kind`."""
    mode = state.modes.mode
    if mode is None or mode.challenge is None:
        return
    found = challenge_of(state, data)
    if found is None:
        return
    for limit in found.limits:
        if limit.until_ym is not None and state.turn >= ym_to_turn(
            *limit.until_ym, state.save_meta.start_ym
        ):
            continue
        refused = kind in limit.kinds
        if limit.term is not None and kind == TERMS_KIND:
            term = getattr(action, "term", None)
            value = getattr(action, "value", None)
            refused = refused or (term == limit.term and str(value) not in limit.allowed)
        if refused:
            raise ChallengeRefusedError(f"Refused by the {found.name} challenge: {limit.reason}.")


action_checks.register(check_limits)


def validate(challenge_id: str, scenario: Scenario, difficulty: str, data: GameData) -> None:
    """A challenge the game offers, on a start it allows; InvalidModeError otherwise."""
    found = data.challenge(challenge_id)
    if found is None:
        raise InvalidModeError(f"unknown challenge {challenge_id!r}")
    if found.starts and scenario.id not in found.starts:
        raise InvalidModeError(f"the {found.name} challenge is not played from {scenario.name}")
    if found.ironman_only and difficulty != "ironman":
        raise InvalidModeError(f"the {found.name} challenge is played on ironman only")


def deadline_turn(found: ChallengeDef, start_ym: tuple[int, int]) -> int:
    """The deadline's month: the challenge is judged at its month end either way."""
    return ym_to_turn(*found.deadline_ym, start_ym)


def score(
    mode: GameMode, found: ChallengeDef, turn: int, start_ym: tuple[int, int], difficulty: str,
    balance: Balance,
) -> int:  # fmt: skip
    """A met goal's score: base, plus up to `early` for the months to spare (linear in the
    share of the challenge's months left), times the difficulty's multiplier."""
    cfg = balance.challenges.score
    deadline = deadline_turn(found, start_ym)
    span = max(1, deadline - mode.start_turn)
    spare = max(0, deadline - turn) / span
    return round((cfg.base + cfg.early * spare) * cfg.mult.get(difficulty, 1.0))
