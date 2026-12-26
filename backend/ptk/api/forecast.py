"""PT-M30f (issue 70, D-2, A-12, B-2): the vote forecast the player is shown.

PT-M4's `governance.predicted` counts every partner within `votes.predict_k` of indifference as
either way, so an ordinary motion in an eighteen-partner firm read "1-18 of 18 votes likely
yes". This reads each partner as a chance instead: the motion's utility at the middle of the
partner's *shown* confidence range (never the true value) against the vote's own noise
(`votes.noise_sd`), and gives the range the count falls in about four times in five. It is
display only: the engine counts votes exactly as before.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, replace
from typing import Final, Literal

from pydantic import BaseModel

from ptk.sim.data_models import Balance, GameData
from ptk.sim.partnership.governance import base_utility, confidence_band, voters
from ptk.sim.partnership.models import FirmPartnership, Vote
from ptk.sim.state import GameState

FOUR_IN_FIVE: Final = 1.2816  # tunable-exempt: the normal's 10th and 90th percentiles

type Verdict = Literal["likely to pass", "too close to call", "likely to fail"]


class VoteForecastOut(BaseModel):
    yes_lo: float
    yes_hi: float
    total: float
    needed: float
    verdict: Verdict


@dataclass(frozen=True, slots=True)
class Chance:
    weight: float
    p_yes: float


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def chance(weight: float, utility: float, noise_sd: float, sure: bool = False) -> Chance:
    """A voter's chance of a yes: their utility against the vote's noise (certain: `sure`)."""
    if sure:
        return Chance(weight, 1.0)
    return Chance(weight, _phi(utility / noise_sd) if noise_sd > 0 else float(utility > 0))


def combine(chances: Iterable[Chance], threshold_share: float) -> VoteForecastOut:
    """The four-in-five range of the weight in favour. With one vote each, whole votes."""
    rows = list(chances)
    total = sum(c.weight for c in rows)
    mean = sum(c.weight * c.p_yes for c in rows)
    spread = FOUR_IN_FIVE * math.sqrt(sum(c.weight**2 * c.p_yes * (1 - c.p_yes) for c in rows))
    whole = all(c.weight == 1.0 for c in rows)
    sure = sum(c.weight for c in rows if c.p_yes >= 1.0)
    lo, hi = max(sure, mean - spread), min(total, mean + spread)
    if whole:
        lo, hi = float(round(lo)), float(round(hi))
    else:
        lo, hi = round(lo, 1), round(hi, 1)
    needed = total * threshold_share
    verdict: Verdict = (
        "likely to pass"
        if lo >= needed
        else "likely to fail"
        if hi < needed
        else "too close to call"
    )
    return VoteForecastOut(yes_lo=lo, yes_hi=hi, total=total, needed=needed, verdict=verdict)


def forecast(
    state: GameState, fp: FirmPartnership, vote: Vote, balance: Balance, data: GameData
) -> VoteForecastOut:
    """The forecast of one motion at the partners' shown confidence (module docstring)."""
    sd = balance.partnership.votes.noise_sd
    rows = []
    for p in voters(fp):
        weight = p.points if fp.agreement.voting == "points" else 1.0
        if p.person_id == fp.mp_id:  # the managing partner votes for their own proposals
            rows.append(chance(weight, 0.0, sd, sure=True))
            continue
        lo, hi = confidence_band(p, balance)
        u = base_utility(state, fp, vote, replace(p, confidence=(lo + hi) / 2), balance, data)
        rows.append(chance(weight, u, sd))
    return combine(rows, vote.threshold_bp / 10_000)
