"""How a save plays (PT-M29; ADR PT-0030): its mode, held in the `modes` sub-state.

Ported from backend/tst/sim/modes/models.py @ 9b79e27 (Tech Startup Tycoon): `GameMode` (the
mode a save plays, its first month and a challenge's verdict). Changed: Partner Track's kinds
(a campaign, or a campaign under a challenge: TST's Sandbox, eras, rivals and dynasty options
are not ported); `start_turn` counts from January 2005, the world's turn 0 (ADR PT-0030 2), so
it is never negative; the challenge's score is kept with its verdict. TST's `CompanyScore`,
`Ranking`, `QuarterMark` and `Venture` are not ported (Partner Track's lists are
`ptk.sim.rankings`, PT-M16).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

type ModeKind = Literal["campaign", "challenge"]
type Verdict = Literal["success", "failure"]


@dataclass(frozen=True, slots=True)
class GameMode:
    """A save's mode. A save without one is a standard campaign founded at turn 0."""

    kind: ModeKind = "campaign"
    start_turn: int = 0  # the save's first played month (60: January 2010; ADR PT-0030 2)
    challenge: str | None = None  # scenarios.yaml `challenges` id
    result: Verdict | None = None  # the challenge's verdict, once judged
    result_turn: int | None = None  # the month it was judged
    score: int = 0  # the challenge's score (0 until a success)


@dataclass(frozen=True, slots=True)
class ModesState:
    mode: GameMode | None = None  # None: a 2005 campaign without a challenge


EMPTY_MODES = ModesState()


def start_turn(mode: GameMode | None) -> int:
    """The save's first played month: 0 for a game founded with the world."""
    return 0 if mode is None else mode.start_turn
