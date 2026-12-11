"""PT-M26 (ADR PT-0028): every funding deal balances in the books, recourse follows its terms,
and client money from recoveries passes through the client book first.

- The portfolio waterfall (Hypothesis over a deal's closes): the funder is paid at most the
  fees, never more than it is owed, repays advances before taking a return, and bears exactly
  what it did not recover when the deal ends.
- A played firm whose every case is on contingency, with a portfolio deal over its cases: each
  month, 2800 equals the single cases' advances plus the open portfolios' outstanding
  advances; the client book's bank equals what is owed to clients; an ended portfolio has
  nothing outstanding (Hypothesis over seeds).
- A facility against WIP and receivables: 2810 equals what is drawn every month; a draw above
  the base is refused; a balance above the base is paid down or called (recourse).
"""

from __future__ import annotations

from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st
from simcore.kernel.money import pct_of

from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import FinanceActionError
from ptk.sim.finance import facility as fc
from ptk.sim.finance.actions import (
    AnswerPortfolio,
    DrawAdvance,
    OpenFacility,
    SeekPortfolio,
    apply_finance_action,
)
from ptk.sim.finance.models import Portfolio
from ptk.sim.finance.portfolio import close_case, due_cents
from ptk.sim.ledger import (
    CLIENT_BANK,
    FUNDER_ADVANCES,
    MONETISATION,
    OWED_TO_CLIENTS,
    apply_entries,
)
from ptk.sim.streams import RngFactory
from tests.billing_support import Played
from tests.matters_support import grown_firm, solvent

PROPERTY = settings(
    max_examples=3, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture]
)


def _portfolio(advanced: int, ret: int, share: int) -> Portfolio:
    return Portfolio(
        id=1,
        firm_id=1,
        jurisdiction="ew",
        funder="burford",
        funded_bp=6000,
        return_bp=ret,
        share_bp=share,
        signed_turn=0,
        window_end_turn=0,
        advanced_cents=advanced,
    )


@given(
    advanced=st.integers(0, 10**10),
    ret=st.integers(15_000, 30_000),
    share=st.integers(0, 3_000),
    closes=st.lists(st.tuples(st.integers(0, 10**10), st.integers(0, 10**11)), max_size=8),
    binds=st.booleans(),
)
def test_the_portfolio_waterfall_balances(
    advanced: int, ret: int, share: int, closes: list[tuple[int, int]], binds: bool
) -> None:
    p = _portfolio(advanced, ret, share)
    fees = 0
    for fee, extra in closes:
        before = p.paid_cents
        p, c = close_case(p, fee, fee + extra, binds)
        fees += fee
        assert 0 <= c.paid_cents <= fee  # paid only from this case's fee
        assert c.repaid_cents >= 0 and c.cost_cents >= 0
        assert p.paid_cents == before + c.paid_cents
        assert c.cost_cents == 0 or p.repaid_cents == p.advanced_cents  # advances first
    assert p.paid_cents <= fees
    assert p.paid_cents <= due_cents(p, binds)
    assert 0 <= p.repaid_cents <= p.advanced_cents
    # what the funder bears at the end is exactly what it did not recover of its advances
    assert p.outstanding_cents == p.advanced_cents - p.repaid_cents >= 0
    if fees >= due_cents(p, binds):
        assert p.outstanding_cents == 0


def _world(data: GameData, balance: Balance) -> tuple[GameData, Balance]:
    """Every case on contingency; US portfolio deals from the start."""
    models = {**balance.billing.models, "case": {"contingency": 1.0}}
    billing = balance.billing.model_copy(update={"models": models})
    pc = balance.finance.portfolio.model_copy(update={"min_cases": 2})
    finance = balance.finance.model_copy(update={"portfolio": pc})
    balance = solvent(balance.model_copy(update={"billing": billing, "finance": finance}))
    rules = tuple(
        r.model_copy(update={"portfolio_from": (2005, 1)}) if r.jurisdiction == "us" else r
        for r in data.finance.rules
    )
    funders = tuple(f.model_copy(update={"from_ym": (2005, 1)}) for f in data.finance.funders)
    fd = data.finance.model_copy(update={"rules": rules, "funders": funders})
    return data.model_copy(update={"finance": fd}), balance


def _founder(state: object) -> int:
    return next(p.id for p in state.people if p.is_founder)  # type: ignore[attr-defined]


def _act(game: Played, action: object, data: GameData, balance: Balance) -> bool:
    rng = RngFactory(game.seed)
    try:
        out = apply_finance_action(game.state, action, rng, balance, data, game.balances)  # type: ignore[arg-type]
    except FinanceActionError:
        return False
    game.state = out.state
    game.balances = apply_entries(game.balances, out.entries)
    game.entries += out.entries
    return True


def _sign(game: Played, data: GameData, balance: Balance) -> bool:
    founder = _founder(game.state)
    if not _act(game, SeekPortfolio(founder, "us"), data, balance):
        return False
    offer = game.state.finance.offers[-1]
    return _act(game, AnswerPortfolio(founder, offer.id, True), data, balance)


@PROPERTY
@given(seed=st.integers(1, 10_000))
def test_portfolio_deals_reconcile(data: GameData, balance: Balance, seed: int) -> None:
    # a seed whose firm never held enough unfunded contingency cases proves nothing here (its
    # cases may all be single-funded); the deals' reconciliation is the property
    assume(check_portfolio(data, balance, seed))


def test_a_seeded_firm_signs_a_portfolio_and_reconciles(data: GameData, balance: Balance) -> None:
    assert check_portfolio(data, balance, 1), "the firm never signed a portfolio deal"


def check_portfolio(data: GameData, balance: Balance, seed: int, months: int = 60) -> bool:
    data, balance = _world(data, balance)
    game = Played(state=grown_firm(data, balance, 16, seed), seed=seed)
    signed = False
    for _ in range(months):
        if not signed:
            signed = _sign(game, data, balance)
        game.advance(data, balance)
        state = game.state
        fs = state.finance
        single = sum(
            e.advances_cents
            for e in state.billing.engagements
            if e.firm_id == 1 and not e.closed and e.portfolio_id is None
        )
        held = sum(p.outstanding_cents for p in fs.portfolios if p.is_open)
        assert -game.balance_of(FUNDER_ADVANCES) == single + held
        for p in fs.portfolios:
            assert 0 <= p.repaid_cents <= p.advanced_cents
            assert p.paid_cents <= p.fees_cents
            if not p.is_open:
                assert p.outstanding_cents == 0
        # client money: the client bank equals what is owed to clients
        bank = sum(
            line.amount
            for entry in game.book
            for line in entry.lines
            if line.account == CLIENT_BANK
        )
        owed = -sum(
            line.amount
            for entry in game.book
            for line in entry.lines
            if line.account == OWED_TO_CLIENTS
        )
        assert bank == owed
    return signed


@PROPERTY
@given(seed=st.integers(1, 10_000), share=st.integers(1, 10_000))
def test_a_facility_is_recourse_and_balances(
    data: GameData, balance: Balance, seed: int, share: int
) -> None:
    balance = solvent(balance)
    game = Played(state=grown_firm(data, balance, 16, seed), seed=seed)
    for _ in range(13):
        game.advance(data, balance)
    founder = _founder(game.state)
    assert _act(game, OpenFacility(founder), data, balance)
    cfg = balance.finance.facility
    for month in range(24):
        f = game.state.finance.facility_of(1)
        if f is not None and f.status == "open":
            c = fc.collateral(game.state.billing, 1, game.state.turn, cfg)
            room = fc.available_cents(f, c) - f.drawn_cents
            if room > 0 and month % 6 == 0:
                assert _act(game, DrawAdvance(founder, max(1, pct_of(room, share))), data, balance)
            assert not _act(game, DrawAdvance(founder, max(1, room) + 1), data, balance)
        drawn_before = sum(x.drawn_cents for x in game.state.finance.facilities if x.firm_id == 1)
        game.advance(data, balance)
        f = next(x for x in game.state.finance.facilities if x.firm_id == 1)
        assert -game.balance_of(MONETISATION) == f.drawn_cents >= 0
        # recourse: the month's phase judges the base at its own month (bills age out at the
        # turn's end, so the base read here can be the next month's); an open facility is
        # never over it beyond its cure months, and a called one only pays down
        if f.status == "open":
            assert f.over_months <= cfg.cure_months
        if f.status == "called":
            assert f.drawn_cents <= drawn_before
