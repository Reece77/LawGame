"""Funders screen merit (PT-M30a sub-task 4; ADR PT-0032 4; dossier C s1-s2).

A funder estimates the case's chance at trial from its own diligence (`merit.funder_p`: the
merit with its error, `views.funder_sd`, drawn once per case from stream `case_funder`). It funds
only at `funders.min_p_bp` or better, and its terms improve with its estimate up to
`funders.full_p_bp`: the price (a single case's multiple) falls from the top of its range to the
bottom, and the budget (a single case's advance share, a portfolio case's budget) rises from
`budget_floor_bp` of the full amount to all of it. With `cases` off, or for a case without a file,
every screen returns None and funders fund as PT-M12 and PT-M26 made them.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ptk.sim.cases.merit import cases_cfg, funder_p

if TYPE_CHECKING:
    from ptk.sim.data_models import Balance
    from ptk.sim.state import GameState

BP = 10_000  # tunable-exempt: basis points


def estimate(state: GameState, matter_id: int, b: Balance) -> float | None:
    """A funder's estimate of the case's chance at trial, or None (merit off, no case file)."""
    if cases_cfg(b) is None:
        return None
    f = state.cases.file(matter_id)
    m = state.market.matter(matter_id)
    if f is None or m is None:
        return None
    return funder_p(m, f, b)


def strength(p: float, b: Balance) -> float | None:
    """0-1 from `min_p_bp` to `full_p_bp`, or None below `min_p_bp` (declined)."""
    cfg = cases_cfg(b)
    assert cfg is not None
    lo, hi = cfg.funders.min_p_bp / BP, cfg.funders.full_p_bp / BP
    if p < lo:
        return None
    return min(1.0, (p - lo) / (hi - lo))


def budget_share(s: float, b: Balance) -> float:
    """The share of the full budget a funder commits at strength `s`."""
    cfg = cases_cfg(b)
    assert cfg is not None
    floor = cfg.funders.budget_floor_bp / BP
    return floor + (1.0 - floor) * s


def accepts(state: GameState, matter_id: int, b: Balance) -> bool:
    """Whether a funder would take the case (always, with merit off)."""
    p = estimate(state, matter_id, b)
    return p is None or strength(p, b) is not None


def portfolio_budget(state: GameState, matter_id: int, full_cents: int, b: Balance) -> int:
    """A portfolio funder's budget for one case: the full budget x its screen's share."""
    p = estimate(state, matter_id, b)
    if p is None:
        return full_cents
    s = strength(p, b)
    return 0 if s is None else round(full_cents * budget_share(s, b))


@dataclass(frozen=True, slots=True)
class Screen:
    """A funder's screen of one case: declined, or its strength and budget share."""

    declined: bool
    strength: float = 0.0
    budget: float = 1.0


def screen(state: GameState, matter_id: int, b: Balance) -> Screen | None:
    """The single-case funder's screen, or None (merit off, no file: PT-M12's terms)."""
    p = estimate(state, matter_id, b)
    if p is None:
        return None
    s = strength(p, b)
    if s is None:
        return Screen(declined=True)
    return Screen(declined=False, strength=s, budget=budget_share(s, b))
