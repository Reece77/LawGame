"""PT-M26 (ADR PT-0028): funding exists only where and when its rules allow; PACCAR's effect is
dated and its reversal seeded; the revolver's hook is inert without a facility; an owned arm
needs an entity that may hold one and never funds the firm's own cases."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace

import pytest
from simcore.kernel.calendar import ym_to_turn

from ptk.sim.capital.models import Entity
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import FinanceActionError
from ptk.sim.finance import arm as am
from ptk.sim.finance import rules as ru
from ptk.sim.finance.actions import CloseArm, OpenArm, OpenFacility, apply_finance_action
from ptk.sim.finance.facility import Collateral, pledged_cents, pledged_split
from ptk.sim.finance.models import Facility, Portfolio
from ptk.sim.finance.portfolio import active_funders, share_binds
from ptk.sim.partnership.phase import financing
from ptk.sim.streams import RngFactory
from tests.partnership_support import start


def _ew(data: GameData) -> ru.FundingRule:
    rule = ru.rule_of(data, "ew")
    assert rule is not None
    return rule


def test_dbas_from_april_2013_and_their_caps(data: GameData) -> None:
    ew = _ew(data)
    assert ru.contingency_terms(ew, (2013, 3)) == "cfa"
    assert ru.contingency_terms(ew, (2013, 4)) == "dba"
    assert ru.contingency_cap_bp(ew, "employment") == 3500
    assert ru.contingency_cap_bp(ew, "commercial_litigation") == 5000
    us = ru.rule_of(data, "us")
    assert ru.contingency_terms(us, (2005, 1)) == "open"
    assert ru.contingency_cap_bp(us, "employment") is None
    assert ru.contingency_terms(None, (2005, 1)) == "open"  # no rule: unchanged


def test_funding_exists_only_from_its_dates(data: GameData) -> None:
    ew, us = _ew(data), ru.rule_of(data, "us")
    assert not ru.portfolio_allowed(us, (2009, 12)) and ru.portfolio_allowed(us, (2010, 1))
    assert not ru.portfolio_allowed(ew, (2011, 10)) and ru.portfolio_allowed(ew, (2011, 11))
    assert not ru.portfolio_allowed(None, (2030, 1))  # no rule, no portfolio deals
    assert ru.ate_recoverable(ew, (2013, 3)) and not ru.ate_recoverable(ew, (2013, 4))
    # funders write deals only while they are in the market
    keys = {f.key for f in active_funders(data, "us", (2014, 1))}
    assert "juridica" in keys and "burford" in keys
    assert "juridica" not in {f.key for f in active_funders(data, "us", (2016, 1))}
    assert not active_funders(data, "us", (2007, 12))


def test_paccar_voids_share_terms_until_a_forward_only_reversal(data: GameData) -> None:
    ew = _ew(data)
    reversal = (2028, 6)
    signed = (2019, 1)
    assert ru.share_enforceable(ew, signed, (2023, 6), reversal)
    assert not ru.share_enforceable(ew, signed, (2023, 7), reversal)
    assert not ru.share_enforceable(ew, signed, (2030, 1), reversal)  # forward-only
    assert ru.share_enforceable(ew, (2028, 6), (2028, 6), reversal)
    assert not ru.share_terms_offered(ew, (2025, 1), reversal)
    assert ru.share_terms_offered(ew, (2029, 1), reversal)
    assert not ru.share_terms_offered(ru.rule_of(data, "us"), (2015, 1), reversal)  # US: multiples


def test_paccars_reversal_is_seeded(balance: Balance) -> None:
    cfg = balance.finance
    draws = [ru.paccar_reversal(RngFactory(seed), cfg) for seed in range(1, 401)]
    assert draws == [ru.paccar_reversal(RngFactory(seed), cfg) for seed in range(1, 401)]
    never = sum(1 for d in draws if d == ru.NEVER)
    assert 20 <= never <= 70  # about 10% never pass
    passed = [d for d in draws if d != ru.NEVER]
    assert all(cfg.paccar.reversal_from <= d <= cfg.paccar.reversal_to for d in passed)
    years = Counter(d[0] for d in passed)
    assert set(years) == {2027, 2028, 2029}


def test_a_portfolios_share_binds_by_paccar(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=4)
    p = Portfolio(
        id=1,
        firm_id=1,
        jurisdiction="ew",
        funder="harbour",
        funded_bp=6000,
        return_bp=20000,
        share_bp=2000,
        signed_turn=ym_to_turn(2015, 1, (2005, 1)),
        window_end_turn=0,
    )
    before = replace(g.state, turn=ym_to_turn(2023, 6, (2005, 1)))
    after = replace(g.state, turn=ym_to_turn(2023, 7, (2005, 1)))
    assert share_binds(p, before, g.rng, balance.finance, data)
    assert not share_binds(p, after, g.rng, balance.finance, data)
    assert not share_binds(replace(p, renegotiated=True), before, g.rng, balance.finance, data)


def test_pledged_collateral_backs_the_drawn_balance() -> None:
    f = Facility(
        id=1,
        firm_id=1,
        opened_turn=0,
        limit_cents=10**9,
        receivables_bp=7500,
        wip_bp=2000,
        spread_bp=400,
    )
    c = Collateral(receivables_cents=1_000_000, wip_cents=2_000_000)
    assert pledged_split(f, c) == (0, 0)  # nothing drawn: nothing pledged
    ar, wip = pledged_split(replace(f, drawn_cents=300_000), c)
    assert (ar, wip) == (400_000, 0)  # receivables first, at the advance rate
    ar, wip = pledged_split(replace(f, drawn_cents=900_000), c)
    assert ar == 1_000_000 and wip == 750_000  # then WIP: (900k - 750k) / 20%
    assert pledged_split(replace(f, drawn_cents=10**9), c) == (1_000_000, 2_000_000)


def test_the_revolvers_hook_is_inert_without_a_drawn_facility(
    data: GameData, balance: Balance
) -> None:
    g = start(data, balance, seed=3, scenario="biglaw_spinout")
    g.advance(14)
    plain = financing(g.state, g.balances, balance, data)
    g.act(OpenFacility(g.founder))
    assert pledged_cents(g.state, 1, balance) == (0, 0)
    opened = financing(g.state, g.balances, balance, data)
    assert plain.entries == opened.entries
    # once drawn, the pledged collateral leaves the bank's base
    f = g.state.finance.facility_of(1)
    assert f is not None
    drawn = replace(f, drawn_cents=f.limit_cents)
    state = replace(g.state, finance=replace(g.state.finance, facilities=(drawn,)))
    ar, wip = pledged_cents(state, 1, balance)
    assert ar > 0 or wip > 0


def _with_entity(g: object, bar: str = "ew", route: str = "abs", status: str = "active") -> object:
    state = g.state  # type: ignore[attr-defined]
    e = Entity(
        id=1,
        firm_id=1,
        route=route,
        bar=bar,
        jurisdiction=bar,
        proposed_turn=0,  # type: ignore[arg-type]
        effective_turn=0,
        status=status,
    )  # type: ignore[arg-type]
    return replace(state, capital=replace(state.capital, entities=(e,)))


def test_an_arm_needs_an_entity_that_may_hold_one(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(2)
    with pytest.raises(FinanceActionError):  # no entity
        apply_finance_action(g.state, OpenArm(g.founder, 10**8), g.rng, balance, data, g.balances)
    ew = _with_entity(g)
    e = ew.capital.entities[0]  # type: ignore[attr-defined]
    assert am.arm_rule(data, e, (2011, 12)) is None  # England and Wales from January 2012
    assert am.arm_rule(data, e, (2012, 1)) is not None
    assert am.arm_rule(data, replace(e, status="licensing"), (2015, 1)) is None
    assert am.arm_rule(data, replace(e, route="mso"), (2015, 1)) is None


def test_an_arm_buys_others_cases_and_runs_off(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(1)
    g.state = replace(_with_entity(g), turn=ym_to_turn(2012, 3, g.state.save_meta.start_ym))  # type: ignore[assignment]
    capital = 10**12
    with pytest.raises(FinanceActionError):
        g.act(OpenArm(g.founder, 1))  # below the minimum
    g.balances = {**g.balances}
    from ptk.sim.ledger import PARTNERS_CAPITAL, LedgerEntry, LedgerLine

    cash = LedgerLine("1000_cash", capital)
    paid_in = LedgerEntry(
        turn=g.state.turn,
        firm_id=1,
        memo="capital",
        lines=(cash, LedgerLine(PARTNERS_CAPITAL, -capital)),
    )
    g.post([paid_in])
    g.act(OpenArm(g.founder, 10**9))
    arm = g.state.finance.arm_of(1)
    assert arm is not None and arm.entity_id == 1
    g.advance(60)
    tranches = [t for t in g.state.finance.tranches if t.arm_id == arm.id]
    assert tranches, "the arm bought no tranche"
    assert all(t.cost_cents > 0 for t in tranches)
    outstanding = sum(t.cost_cents for t in tranches if t.status == "open")
    assert outstanding <= arm.commitment_cents
    assert any(t.status != "open" for t in tranches)  # some matured
    g.act(CloseArm(g.founder))
    n = len(g.state.finance.tranches)
    g.advance(12)
    assert len(g.state.finance.tranches) == n  # closed: it buys nothing more


def test_a_portfolio_funder_budgets_by_the_claim() -> None:
    from ptk.sim.finance.portfolio import budget_cents, capped_advance

    # stakes $10m, 60% recovered on a win, a 30% fee: $1.8m; a 30% budget is $540k
    assert budget_cents(1_000_000_000, 3_000, 6_000, 3_000) == 54_000_000
    assert capped_advance(10_000_000, 50_000_000, 54_000_000) == 4_000_000
    assert capped_advance(10_000_000, 54_000_000, 54_000_000) == 0
    assert capped_advance(10_000_000, 0, 54_000_000) == 10_000_000


def test_an_ate_case_closes_through_the_client_book(data: GameData, balance: Balance) -> None:
    """A won contingency case under ATE (after LASPO) pays the premium out of the client's
    damages in the client book, the client gets the rest, and the client account balances.
    (Regression: the close once added a month total that does not exist.)"""
    from ptk.sim.billing import books as bk
    from ptk.sim.billing.phase import billing_month
    from ptk.sim.ledger import CLIENT_BANK, OWED_TO_CLIENTS
    from ptk.sim.matters.intake import with_matter
    from tests.billing_support import played
    from tests.unit.test_billing import _close, _open_matter, _with_engagement

    rules = tuple(
        r.model_copy(update={"ate": True, "ate_recoverable_to": None})
        if r.jurisdiction == "us"
        else r
        for r in data.finance.rules
    )
    ate = data.model_copy(update={"finance": data.finance.model_copy(update={"rules": rules})})
    game = played(ate, balance, 24, 4, seed=3)
    mid = _open_matter(game.state)
    e = game.state.billing.engagement(mid)
    m = game.state.market.matter(mid)
    assert e is not None and m is not None
    state = replace(
        game.state, market=with_matter(game.state.market, replace(m, stakes_cents=10_000_000))
    )
    state = _with_engagement(
        state, replace(e, model="contingency", share_bp=3000, wip_cents=1_000_000)
    )
    month = billing_month(_close(state, mid, "won"), RngFactory(3), ate, balance)
    cfg = balance.finance.ate
    expected = 10_000_000 * cfg.adverse_costs_bp // 10_000 * cfg.premium_bp // 10_000
    paid = sum(
        ln.amount
        for x in month.book
        if x.memo == bk.ATE_PREMIUMS
        for ln in x.lines
        if ln.account == CLIENT_BANK
    )
    assert -paid == expected > 0
    book = [ln for x in month.book for ln in x.lines if ln.client_id == m.client_id]
    bank = sum(ln.amount for ln in book if ln.account == CLIENT_BANK)
    owed = sum(ln.amount for ln in book if ln.account == OWED_TO_CLIENTS)
    assert bank == -owed == month.state.billing.funds_of(m.client_id, 1)


def test_a_conditional_fee_before_dbas_keeps_no_win_no_fee_terms(
    data: GameData, balance: Balance
) -> None:
    """Before April 2013 an England and Wales contingency case is a conditional fee: it keeps
    PT-M12's contingency model (nothing billed on a loss) with no cap; from April 2013 it is a
    DBA within its caps. (Regression: it once became the `success` model, which bills monthly
    win or lose, and cost London's office its profit; ADR PT-0028 4.)"""
    from ptk.sim.finance import hooks
    from tests.billing_support import played
    from tests.unit.test_billing import _open_matter

    ew = _ew(data)
    rules = tuple(
        r.model_copy(update={"contingency_cap_bp": ew.contingency_cap_bp, "dba_from": ew.dba_from})
        if r.jurisdiction == "us"
        else r
        for r in data.finance.rules
    )
    capped = data.model_copy(update={"finance": data.finance.model_copy(update={"rules": rules})})
    game = played(capped, balance, 24, 4, seed=3)
    mid = _open_matter(game.state)
    before = hooks.case_terms(game.state, capped, mid, "employment", "contingency", (2013, 3))
    after = hooks.case_terms(game.state, capped, mid, "employment", "contingency", (2013, 4))
    assert before == ("contingency", None)
    assert after == ("contingency", 3500)
    hourly = hooks.case_terms(game.state, capped, mid, "employment", "hourly", (2013, 4))
    assert hourly == ("hourly", None)
