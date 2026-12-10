"""PT-M24 sub-task 2 (ADR PT-0026 8-11): conversion to an ABS, a company or an MSO.

The scenarios all start in New York, whose rules allow no outside owner before 2024 (an MSO
then). Tests that need another place or date move the firm's home city or the clock on the
state directly (`_at`), which the turn's other systems tolerate for the months a test runs.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from ptk.sim.capital.conversion import ProposeConversion
from ptk.sim.capital.models import EMPTY_CAPITAL, with_entity
from ptk.sim.capital.phase import _dividends
from ptk.sim.capital.rules import refusal
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.founder.models import DIVIDENDS, SALARY
from ptk.sim.ledger import (
    PARTNERS_CAPITAL,
    SHARE_CAPITAL,
    SHAREHOLDER_SALARIES,
)
from ptk.sim.partnership.common import put
from ptk.sim.partnership.models import with_vote
from tests.partnership_support import Game, depart, start


def _at(g: Game, year: int, home: str | None = None) -> None:
    """Move the clock to January of `year` (and the firm's home city)."""
    sy, sm = g.state.save_meta.start_ym
    turn = (year - sy) * 12 + (1 - sm)
    firms = g.state.firms
    if home is not None:
        firms = tuple(replace(f, home_city=home) if f.id == g.state.player.id else f for f in firms)
    g.state = replace(g.state, turn=turn, firms=firms)


def _pass_open_votes(g: Game) -> None:
    """Make every open conversion vote unanimous (the vote itself is the partnership's)."""
    fp = g.fp
    for v in fp.votes:
        if v.kind in ("conversion", "investment") and v.status == "open":
            fp = with_vote(fp, replace(v, threshold_bp=0))
    g.state = put(g.state, fp)


def _convert(g: Game, route: str, bar: str) -> None:
    g.act(ProposeConversion(actor_id=g.founder, route=route, bar=bar))  # type: ignore[arg-type]
    _pass_open_votes(g)


def test_new_york_refuses_outside_capital_before_2024(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    firm = g.state.player.id
    for route, bar in (("company", "us_ny"), ("mso", "us_ny"), ("abs", "ew")):
        assert refusal(g.state, data, firm, route, bar, (2010, 1)) is not None  # type: ignore[arg-type]
    with pytest.raises(InvalidActionError):
        g.act(ProposeConversion(actor_id=g.founder, route="company", bar="us_ny"))
    assert refusal(g.state, data, firm, "mso", "us_ny", (2024, 1)) is None
    # an Arizona ABS needs a Phoenix office (the product manager, 2026-12-08)
    assert refusal(g.state, data, firm, "abs", "us_az", (2022, 1)) is not None


def test_a_london_company_converts_and_pays_salaries_and_dividends(
    data: GameData, balance: Balance
) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(13)  # a December allocation, capital paid in
    _at(g, 2014, home="london")
    capital_before = sum(p.capital_cents for p in g.fp.equity_partners)
    _convert(g, "company", "ew")
    g.advance(1)  # the vote counts: licensed after six months, from the next January
    (e,) = g.state.capital.entities
    assert e.status == "licensing" and e.route == "company"
    g.advance(e.effective_turn - g.state.turn + 1)
    e = g.state.capital.entities[0]
    assert e.active
    assert {h.kind for h in e.holdings} == {"person"}
    assert e.total_shares == balance.capital.conversion.shares_issued
    assert all(p.capital_cents == 0 for p in g.fp.equity_partners)
    assert g.bal(PARTNERS_CAPITAL) == 0 or capital_before == 0
    assert g.bal(SHARE_CAPITAL) <= 0  # a credit balance
    assert g.bal(SHAREHOLDER_SALARIES) > 0
    assert not any(en.memo == "Partner draws" and en.turn >= e.effective_turn for en in g.entries)
    g.advance(12)
    assert any(en.memo == "Corporation tax on profit" for en in g.entries)
    book = g.state.founder_life.books[0]
    assert book.bal(SALARY) < 0  # income: a credit balance
    # comp for flight is salary plus dividend (none here: the year lost money after salaries)
    p = g.fp.equity_partners[0]
    assert p.comp_last_cents >= e.salary(p.person_id) * 12
    # a profitable year pays dividends by shares, which reach the founder's book
    e = g.state.capital.entities[0]
    e = replace(e, profit=(10_000_000_00,) * 12)
    g.state = replace(g.state, capital=with_entity(g.state.capital, e))
    state, e, paid, _ = _dividends(g.state, e, g.balances, balance)
    pool = sum(en.lines[0].amount for en in paid)
    assert 0 < pool <= 12 * 10_000_000_00 * balance.capital.conversion.payout_bp // 10_000
    founder_cut = e.paid_to(g.founder)[1]
    exact_cut = pool * e.held("person", g.founder) // e.total_shares
    assert exact_cut <= founder_cut <= exact_cut + 1  # the remainder goes to the largest
    g.state = replace(state, capital=with_entity(state.capital, e))
    g.post(paid)
    g.advance(1)
    assert g.state.founder_life.books[0].bal(DIVIDENDS) == -founder_cut


def test_a_company_buys_back_a_leavers_shares(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(13)
    _at(g, 2014, home="london")
    _convert(g, "company", "ew")
    g.advance(1)
    g.advance(g.state.capital.entities[0].effective_turn - g.state.turn + 1)
    e = g.state.capital.entities[0]
    leaver = next(
        h.holder_id for h in e.holdings if h.kind == "person" and h.holder_id != g.founder
    )
    depart(g, leaver)
    e2 = g.state.capital.entities[0]
    assert e2.held("person", leaver) == 0
    assert dict(e2.bought_back)[leaver] >= 0
    assert e2.nominal_cents <= e.nominal_cents


def test_no_conversion_leaves_capital_empty(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(3)
    assert g.state.capital == EMPTY_CAPITAL


def test_a_london_abs_holds_the_london_office_and_pays_corporation_tax(
    data: GameData, balance: Balance
) -> None:
    from ptk.sim.geo.consolidation import local_tax_entries
    from ptk.sim.geo.models import Office
    from ptk.sim.ledger import CASH, FEES, LedgerEntry, LedgerLine

    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(2)
    _at(g, 2014)
    office = Office(
        id=7,
        firm_id=g.state.player.id,
        city="london",
        seats=10,
        opened_turn=0,
        how="organic",
        term_months=60,
        rent_cents=0,
        fit_out_cents=0,
        lease_start_turn=0,
    )
    g.state = replace(g.state, geo=replace(g.state.geo, offices=(office,)))
    _convert(g, "abs", "ew")
    g.advance(1)
    (e,) = g.state.capital.entities
    assert e.route == "abs" and e.held("firm", 0) == balance.capital.conversion.shares_issued
    assert any(en.memo == "Licence to convert" for en in g.entries)
    g.state = replace(g.state, turn=e.effective_turn)
    from ptk.sim.capital.phase import phase_one

    g.state, _, _ = phase_one(g.state, g.rng, balance, data)
    e = g.state.capital.entities[0]
    assert e.active and e.cities == ("london",) and e.tax_bp == 2100  # 21% from April 2014
    fee = LedgerEntry(
        turn=g.state.turn,
        firm_id=g.state.player.id,
        memo="London fees",
        lines=(LedgerLine(CASH, 1_000_000, office_id=7), LedgerLine(FEES, -1_000_000, office_id=7)),
    )
    (tax,) = local_tax_entries(g.state, [fee], data)
    assert tax.lines[0].amount == 210_000
