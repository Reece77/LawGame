"""The Matter screen's Case view (PT-M30a sub-task 6; ADR PT-0032 7): kept apart from the
trial endpoints so `ptk.api.matters` can embed it in `MatterOut`.

From revealed values only: the side, the stage, the firm's range as a chance at trial (opposing
counsel assumed of the usual quality, as the firm's own view is), offers in money. Never the
merit, a side's error or the other side's ceiling; never an offer as a share of the stakes.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel
from simcore.kernel.calendar import format_turn

from ptk.sim.cases.hooks import court_case
from ptk.sim.cases.merit import case_kind, cases_cfg, craft_now, p_of
from ptk.sim.cases.models import CaseFile
from ptk.sim.data_models import Balance, GameData
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState

BP = 10_000  # tunable-exempt: basis points


class CaseOfferOut(BaseModel):
    month_label: str
    stage: str
    by: Literal["other_side", "firm"]
    amount_cents: int
    result: str
    answered_by: Literal["client", "firm"] | None


class CaseViewOut(BaseModel):
    side: Literal["claimant", "defendant"]
    stage: str
    chance_lo_pct: int | None  # the firm's range as a chance at trial (revealed only)
    chance_hi_pct: int | None
    offers: list[CaseOfferOut]
    can_counter: bool
    counters_left: int
    expert: bool
    expert_fee_cents: int
    can_instruct_expert: bool
    trial: Literal["listed", "verdict", "settled", "ended"] | None


def _stage(m: Matter, f: CaseFile, data: GameData) -> str:
    if f.trial is not None:
        return "trial"
    phases = data.market.kinds[m.kind].phases
    return phases[min(m.phase_index, len(phases) - 1)].key


def case_out(state: GameState, m: Matter, data: GameData, b: Balance) -> CaseViewOut | None:
    """The Matter screen's Case view, for a matter with a case file (merit on)."""
    cfg = cases_cfg(b)
    f = state.cases.file(m.id)
    if cfg is None or f is None:
        return None
    start = state.save_meta.start_ym
    lo = hi = None
    a = m.assessment
    if a is not None:
        base = b.outcomes.case_k * (craft_now(m, b) - b.outcomes.opposing_mean)
        lo, hi = round(p_of(base + a.lo) * 100), round(p_of(base + a.hi) * 100)
    live = m.is_open and m.settlement is not None and state.turn <= m.settlement.expires_turn
    open_offer = f.open_offer is not None and live
    court = court_case(data.market.kinds[m.kind]) and case_kind(m, data) is not None
    return CaseViewOut(
        side=f.side,
        stage=_stage(m, f, data),
        chance_lo_pct=lo,
        chance_hi_pct=hi,
        offers=[
            CaseOfferOut(
                month_label=format_turn(o.turn, start),
                stage=o.stage,
                by=o.by,
                amount_cents=m.stakes_cents * o.fraction_bp // BP,
                result=o.result if o.result != "open" or live else "expired",
                answered_by=o.answered_by,
            )
            for o in f.offers
        ],
        can_counter=open_offer and f.counters < cfg.offers.counter_max,
        counters_left=max(0, cfg.offers.counter_max - f.counters) if open_offer else 0,
        expert=f.expert_turn is not None,
        expert_fee_cents=f.expert_cents,
        can_instruct_expert=m.is_open
        and court
        and f.expert_turn is None
        and not (f.trial is not None and f.trial.steps),
        trial=None if f.trial is None else f.trial.status,
    )
