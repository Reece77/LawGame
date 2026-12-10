"""PT-M26's calls from the billing phase (ADR PT-0028 2, 4): a case's terms by its
jurisdiction's rules, ATE's premium out of the damages, and a month's portfolio book.

Each returns PT-M12's behaviour unchanged where no rule applies (a jurisdiction with no row in
`data/finance.yaml`, or a US case), so only England and Wales's cases and portfolio deals move.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from simcore.kernel.fastcopy import replace
from simcore.kernel.money import pct_of

from ptk.sim.finance import portfolio as pf
from ptk.sim.finance import rules as ru
from ptk.sim.finance.config import YM
from ptk.sim.finance.models import Portfolio

if TYPE_CHECKING:
    from ptk.sim.billing.models import BillingModel, Engagement
    from ptk.sim.data_models import Balance, GameData
    from ptk.sim.state import GameState
    from ptk.sim.streams import RngFactory


def case_terms(
    state: GameState, data: GameData, matter_id: int, practice: str, model: BillingModel, ym: YM
) -> tuple[BillingModel, int | None]:
    """A new case's billing model and its contingency cap (bp of the recovery) under its
    jurisdiction's rules: in England and Wales a contingency fee is a damages-based agreement
    from April 2013, within its caps; before that it is a conditional fee, no win, no fee, read
    as PT-M12's contingency terms, uncapped. Elsewhere: unchanged, no cap. The model never
    changes (a CFA bills nothing on a loss, so it is not the `success` model, which bills
    monthly win or lose)."""
    if model != "contingency" or not data.finance.rules:
        return model, None
    m = state.market.matter(matter_id)
    if m is None:
        return model, None
    rule = ru.rule_of(data, ru.matter_jurisdiction(state, m, data))
    if rule is None:
        return model, None
    if ru.contingency_terms(rule, ym) != "dba":
        return model, None
    return model, ru.contingency_cap_bp(rule, practice)


def ate_premium_cents(
    state: GameState,
    data: GameData,
    balance: Balance,
    matter_id: int,
    stakes_cents: int,
    room_cents: int,
    ym: YM,
) -> int:
    """ATE's premium on a won or settled case, paid out of the client's damages in the client
    book (after LASPO); before April 2013 the loser paid it, so it moves nothing. Deferred and
    contingent: nothing is paid on a loss, when the insurer meets the adverse costs. Capped at
    the client's share of the recovery (`room_cents`)."""
    if not data.finance.rules or room_cents <= 0:
        return 0
    m = state.market.matter(matter_id)
    if m is None:
        return 0
    rule = ru.rule_of(data, ru.matter_jurisdiction(state, m, data))
    if not ru.ate_applies(rule) or ru.ate_recoverable(rule, ym):
        return 0
    cfg = balance.finance.ate
    premium = pct_of(pct_of(max(0, stakes_cents), cfg.adverse_costs_bp), cfg.premium_bp)
    return min(premium, room_cents)


class PortfolioBook:
    """The month's portfolios as the billing phase moves them: advances on their cases' WIP,
    and each close's share of the waterfall."""

    def __init__(self, state: GameState, rng: RngFactory, balance: Balance, data: GameData) -> None:
        self.state = state
        self.rng = rng
        self.balance = balance
        self.data = data
        self.items: dict[int, Portfolio] = {p.id: p for p in state.finance.portfolios}
        self.changed = False

    def capped(self, e: Engagement, cents: int) -> int:
        """A month's advance on a case: a portfolio case's within its funder's budget."""
        if e.portfolio_id is None:
            return cents
        from ptk.sim.finance.actions import case_budget

        return pf.capped_advance(cents, e.advances_cents, case_budget(self.state, e, self.balance))

    def advance(self, e: Engagement, cents: int) -> None:
        if e.portfolio_id is None or cents <= 0:
            return
        p = self.items[e.portfolio_id]
        self.items[p.id] = replace(p, advanced_cents=p.advanced_cents + cents)
        self.changed = True

    def close(self, e: Engagement, fee: int, recovery: int) -> pf.CaseClose:
        assert e.portfolio_id is not None
        p = self.items[e.portfolio_id]
        binds = pf.share_binds(p, self.state, self.rng, self.balance.finance, self.data)
        p, close = pf.close_case(p, fee, recovery, binds)
        self.items[p.id] = p
        self.changed = True
        return close

    def finance_state(self, state: GameState) -> GameState:
        """`state` (the run's latest) with the month's portfolios."""
        if not self.changed:
            return state
        portfolios = tuple(sorted(self.items.values(), key=lambda p: p.id))
        return replace(state, finance=replace(state.finance, portfolios=portfolios))
