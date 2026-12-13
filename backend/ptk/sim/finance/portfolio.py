"""Portfolio funding (PT-M26 sub-task 2; ADR PT-0028 2).

A funder finances a set of one firm's contingency cases in one jurisdiction: it advances
`funded_bp` of each case's WIP at standard value (to date at signing, then monthly, as PT-M12's
single cases), and new contingency cases in the jurisdiction join it for `window_months`. It is
owed `return_bp` of everything it has advanced (in England and Wales, the greater of that and
`share_bp` of the gross recoveries while share terms bind), paid first from the fee of each case
that recovers, whichever case it is (cross-collateralised): a loss releases nothing while other
cases may still pay. When its last case has closed and the window has ended, the advances it has
not recovered it bears (released to 4400, non-recourse).

Pure arithmetic and the offer's draw; the billing phase posts the closes, the finance phase the
signing, joining cases and the end.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from simcore.kernel.money import pct_of

from ptk.sim.finance.config import YM, FinanceBalance, Funder
from ptk.sim.finance.models import Portfolio, PortfolioOffer
from ptk.sim.finance.rules import (
    paccar_reversal,
    portfolio_allowed,
    rule_of,
    share_enforceable,
    share_terms_offered,
    ym_of,
)

if TYPE_CHECKING:
    from ptk.sim.billing.models import Engagement
    from ptk.sim.data_models import Balance, GameData
    from ptk.sim.state import GameState
    from ptk.sim.streams import RngFactory


@dataclass(frozen=True, slots=True)
class CaseClose:
    """What a portfolio case's close moves (cents, each >= 0)."""

    repaid_cents: int  # advances repaid (debit 2800, credit cash)
    cost_cents: int  # the funder's return above its advances (debit 6750, credit cash)

    @property
    def paid_cents(self) -> int:
        return self.repaid_cents + self.cost_cents


def due_cents(p: Portfolio, share_binds: bool) -> int:
    """What the funder is owed in all, at this point (before what it has been paid)."""
    multiple = pct_of(p.advanced_cents, p.return_bp)
    share = pct_of(p.recoveries_cents, p.share_bp) if share_binds and p.share_bp > 0 else 0
    return max(multiple, share)


def close_case(
    p: Portfolio, fee_cents: int, recovery_cents: int, share_binds: bool
) -> tuple[Portfolio, CaseClose]:
    """One of the portfolio's cases closes with `fee_cents` to the firm (0 on a loss): the
    funder takes what it is still owed, up to the fee; advances are repaid before its return."""
    p = replace(
        p,
        fees_cents=p.fees_cents + max(0, fee_cents),
        recoveries_cents=p.recoveries_cents + max(0, recovery_cents),
    )
    owed = max(0, due_cents(p, share_binds) - p.paid_cents)
    pay = min(max(0, fee_cents), owed)
    repaid = min(pay, p.outstanding_cents)
    p = replace(p, paid_cents=p.paid_cents + pay, repaid_cents=p.repaid_cents + repaid)
    return p, CaseClose(repaid_cents=repaid, cost_cents=pay - repaid)


def budget_cents(stakes_cents: int, share_bp: int, recovery_bp: int, budget_bp: int) -> int:
    """The most a portfolio funder advances on one case: `budget_bp` of the fee the case would
    pay if won (its stakes, the share of stakes a won case recovers, the firm's fee share)."""
    return pct_of(pct_of(pct_of(max(0, stakes_cents), recovery_bp), share_bp), budget_bp)


def capped_advance(want_cents: int, advanced_cents: int, budget: int) -> int:
    """A portfolio case's advance this month: what its WIP asks, within what the budget leaves."""
    return max(0, min(want_cents, budget - advanced_cents))


def eligible_cases(
    state: GameState,
    firm_id: int,
    jurisdiction: str,
    data: GameData,
    balance: Balance | None = None,
) -> tuple[Engagement, ...]:
    """Open contingency cases of the firm in the jurisdiction with no funder of their own and in
    no portfolio, by matter id. With `balance` and merit on (PT-M30a, ADR PT-0032 4), only those
    the funder's own screen takes (`ptk.sim.cases.funders.accepts`)."""
    from ptk.sim.cases.funders import accepts
    from ptk.sim.finance.rules import matter_jurisdiction

    out = []
    for e in state.billing.engagements:
        if e.firm_id != firm_id or e.closed or e.model != "contingency":
            continue
        if e.funded_turn is not None or e.portfolio_id is not None:
            continue
        m = state.market.matter(e.matter_id)
        if m is None or matter_jurisdiction(state, m, data) != jurisdiction:
            continue
        if balance is not None and not accepts(state, e.matter_id, balance):
            continue
        out.append(e)
    return tuple(sorted(out, key=lambda e: e.matter_id))


def active_funders(data: GameData, jurisdiction: str, ym: YM) -> tuple[Funder, ...]:
    return tuple(
        f
        for f in data.finance.funders
        if jurisdiction in f.jurisdictions
        and ym >= f.from_ym
        and (f.to_ym is None or ym <= f.to_ym)
    )


def draw_offer(
    state: GameState,
    firm_id: int,
    jurisdiction: str,
    rng: RngFactory,
    cfg: FinanceBalance,
    data: GameData,
    offer_id: int,
    balance: Balance | None = None,
) -> PortfolioOffer | None:
    """A funder's portfolio terms for the firm's cases in a jurisdiction this month, or None
    (no rule allows it yet, no funder deals there, or too few eligible cases). Stream
    `portfolio` (320), keyed (firm_id, jurisdiction's index in the data's rules): the terms the
    managing partner asks for in one month do not depend on how often they ask."""
    ym = ym_of(state, state.turn)
    rule = rule_of(data, jurisdiction)
    if not portfolio_allowed(rule, ym):
        return None
    cases = eligible_cases(state, firm_id, jurisdiction, data, balance)  # PT-M30a: screened
    if len(cases) < cfg.portfolio.min_cases:
        return None
    funders = active_funders(data, jurisdiction, ym)
    if not funders:
        return None
    index = next(i for i, r in enumerate(data.finance.rules) if r.jurisdiction == jurisdiction)
    gen = rng.stream(state.turn, "portfolio", firm_id, index)
    u_who, u_fund, u_ret, u_share = (float(x) for x in gen.random(4))
    pc = cfg.portfolio
    share = 0
    if share_terms_offered(rule, ym, paccar_reversal(rng, cfg)):
        share = _between(pc.share_bp, u_share)
    return PortfolioOffer(
        id=offer_id,
        firm_id=firm_id,
        jurisdiction=jurisdiction,
        funder=funders[min(len(funders) - 1, int(u_who * len(funders)))].key,
        funded_bp=_between(pc.funded_bp, u_fund),
        return_bp=_between(pc.return_bp, u_ret),
        share_bp=share,
        matter_ids=tuple(e.matter_id for e in cases),
        made_turn=state.turn,
        expires_turn=state.turn + pc.offer_months,
    )


def share_binds(
    p: Portfolio, state: GameState, rng: RngFactory, cfg: FinanceBalance, data: GameData
) -> bool:
    """Whether a portfolio's share terms bind this month (PACCAR, ADR PT-0028 6)."""
    if p.share_bp <= 0 or p.renegotiated:
        return False
    return share_enforceable(
        rule_of(data, p.jurisdiction),
        ym_of(state, p.signed_turn),
        ym_of(state, state.turn),
        paccar_reversal(rng, cfg),
    )


def _between(bounds: tuple[int, int], u: float) -> int:
    lo, hi = bounds
    return round(lo + (hi - lo) * u)
