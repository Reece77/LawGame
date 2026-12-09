"""PT-M24 sub-tasks 3-4 (ADR PT-0026 14-21): private equity, the listing, the market, a
take-private, the outside share of an ABS's profit, an MSO's fee, vetoes, earn-outs, lock-ins,
shareholder pressure and share grants."""

from __future__ import annotations

from dataclasses import replace

import pytest

from ptk.sim.capital import people
from ptk.sim.capital.deals import AnswerOffer, ListShares, PlaceShares
from ptk.sim.capital.hook import CapitalHook
from ptk.sim.capital.models import Entity, Investor, with_entity, with_investor
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.geo.models import Office
from ptk.sim.ledger import MANAGEMENT_FEE, OUTSIDE_EQUITY, OUTSIDE_SHARE, PROFESSIONAL_FEES
from ptk.sim.partnership.governance import open_vote
from tests.partnership_support import Game, depart, start
from tests.unit.test_pt_m24_conversion import _at, _convert, _pass_open_votes


def _tuned(balance: Balance, **pe: object) -> Balance:
    cap = balance.capital
    return balance.model_copy(
        update={
            "capital": cap.model_copy(
                update={"private_equity": cap.private_equity.model_copy(update=pe)}
            )
        }
    )


def _company(data: GameData, balance: Balance, seed: int = 2) -> Game:
    g = start(data, balance, seed=seed, scenario="biglaw_spinout")
    g.advance(13)
    _at(g, 2014, home="london")
    _convert(g, "company", "ew")
    g.advance(1)
    g.advance(g.state.capital.entities[0].effective_turn - g.state.turn + 1)
    return g


def _with_history(g: Game, months: int = 24) -> Entity:
    e = g.state.capital.entities[0]
    e = replace(e, revenue=(5_000_000_00,) * months, profit=(1_000_000_00,) * months)
    g.state = replace(g.state, capital=with_entity(g.state.capital, e))
    return e


def _until_offer(g: Game, kind: str = "stake", months: int = 6) -> int:
    for _ in range(months):
        g.advance(1)
        found = [o for o in g.state.capital.offers if o.kind == kind]
        if found:
            return found[0].id
    raise AssertionError("no offer came")


def test_private_equity_offers_a_stake_and_the_deal_closes(
    data: GameData, balance: Balance
) -> None:
    balance = _tuned(balance, offer_chance_bp=10_000)
    g = _company(data, balance)
    g.balance = balance
    _with_history(g)
    oid = _until_offer(g)
    offer = g.state.capital.offer(oid)
    assert offer is not None and offer.shares > 0 and offer.price_cents > 0
    equity_before = g.bal(OUTSIDE_EQUITY)
    g.act(AnswerOffer(actor_id=g.founder, offer_id=oid, accept=True))
    _pass_open_votes(g)
    g.advance(2)  # the vote counts, then phase 1 closes the deal
    (inv,) = g.state.capital.investors
    e = g.state.capital.entities[0]
    assert e.held("investor", inv.id) == offer.shares
    assert g.bal(OUTSIDE_EQUITY) - equity_before == -offer.price_cents * offer.shares
    assert g.state.capital.earn_outs and e.lock_until_turn > g.state.turn
    assert CapitalHook().leave_multiplier(g.state, g.founder) < 1.0


def test_a_listing_floats_shares_and_the_price_moves(data: GameData, balance: Balance) -> None:
    g = _company(data, balance)
    _with_history(g)
    fees_before = g.bal(PROFESSIONAL_FEES)
    e = g.state.capital.entities[0]
    g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))
    _pass_open_votes(g)
    g.advance(2)
    e = g.state.capital.entities[0]
    assert e.quote is not None and e.held_by("public") > 0
    assert 2_900 <= e.outside_bp <= 3_100
    assert g.bal(PROFESSIONAL_FEES) - fees_before >= balance.capital.listing.prospectus_cents
    g.advance(3)
    q = g.state.capital.entities[0].quote
    assert q is not None and len(q.history) >= 4 and min(q.history) >= 1
    before = g.state.capital.entities[0].total_shares
    g.act(PlaceShares(actor_id=g.founder, entity_id=e.id, share_bp=500))
    assert g.state.capital.entities[0].total_shares == before + before * 500 // 10_000


def test_a_long_slump_invites_a_take_private(data: GameData, balance: Balance) -> None:
    lc = balance.capital.listing.model_copy(update={"bid_chance_bp": 10_000})
    balance = balance.model_copy(
        update={"capital": balance.capital.model_copy(update={"listing": lc})}
    )
    g = _company(data, balance)
    g.balance = balance
    _with_history(g)
    e = g.state.capital.entities[0]
    g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))
    _pass_open_votes(g)
    g.advance(2)
    e = g.state.capital.entities[0]
    assert e.quote is not None
    slump = replace(e.quote, history=(1,) * 12, price_cents=1, sentiment=0.4)
    g.state = replace(g.state, capital=with_entity(g.state.capital, replace(e, quote=slump)))
    oid = _until_offer(g, "take_private", months=2)
    g.act(AnswerOffer(actor_id=g.founder, offer_id=oid, accept=True))
    _pass_open_votes(g)
    g.advance(2)
    e = g.state.capital.entities[0]
    assert e.quote is None and e.held_by("public") == 0 and e.delisted_turn is not None


def _abs(data: GameData, balance: Balance) -> Game:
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
    e = g.state.capital.entities[0]
    g.state = replace(g.state, turn=e.effective_turn)
    return g


def test_an_abs_outside_share_comes_out_of_the_partners_pool(
    data: GameData, balance: Balance
) -> None:
    g = _abs(data, balance)
    g.advance(1)
    e = _with_history(g, 12)
    inv = Investor(1, e.id, "Halden Bridge Capital", g.state.turn, 0, 1, False, 0, 10_000)
    e = replace(e, holdings=(*e.holdings,))
    from simcore.markets.register import issue

    from ptk.sim.capital.models import RANKS

    e = replace(e, holdings=issue(e.holdings, "investor", 1, e.total_shares // 3, RANKS))
    cs = with_investor(with_entity(g.state.capital, e), inv)
    g.state = replace(g.state, capital=replace(cs, next_investor_id=2))
    share = CapitalHook().year_end_entries(g.state, g.state.player.id, g.balances)
    assert len(share) == 1 and share[0].lines[0].account == OUTSIDE_SHARE
    assert share[0].lines[0].amount == 12 * 1_000_000_00 * e.outside_shares // e.total_shares


def test_an_mso_charges_its_outside_holders_a_fee(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=2, scenario="biglaw_spinout")
    g.advance(2)
    _at(g, 2024)
    _convert(g, "mso", "us_ny")
    g.advance(1)
    e = g.state.capital.entities[0]
    assert e.route == "mso" and e.active  # an MSO needs no licence months
    from simcore.markets.register import issue

    from ptk.sim.capital.models import RANKS

    e = replace(e, holdings=issue(e.holdings, "investor", 1, e.total_shares // 2, RANKS))
    g.state = replace(g.state, capital=with_entity(g.state.capital, e))
    g.advance(2)
    assert g.bal(MANAGEMENT_FEE) > 0


def test_an_investors_veto_blocks_a_merger_vote(data: GameData, balance: Balance) -> None:
    g = _company(data, balance)
    e = g.state.capital.entities[0]
    inv = Investor(1, e.id, "Ashcombe Equity", g.state.turn, 0, 2, True, 0, 10_000)
    g.state = replace(g.state, capital=with_investor(g.state.capital, inv))
    state, vote = open_vote(g.state, g.state.player.id, "merger", None, {})
    assert CapitalHook().veto(state, vote) is not None
    state, other = open_vote(g.state, g.state.player.id, "capital_call", None, {"amount": 1})
    assert CapitalHook().veto(state, other) is None


def test_earn_outs_vest_and_a_leaver_forfeits(data: GameData, balance: Balance) -> None:
    g = _company(data, balance)
    e = g.state.capital.entities[0]
    g.state = people.grant_earn_outs(g.state, e, 48_000_000_00, balance.capital.people)
    leaver = next(p.person_id for p in g.fp.equity_partners if p.person_id != g.founder)
    owed = CapitalHook().retention_cents(g.state, leaver)
    assert owed > 0
    g.advance(2)
    assert CapitalHook().retention_cents(g.state, leaver) < owed
    depart(g, leaver)
    assert CapitalHook().retention_cents(g.state, leaver) == 0
    assert any(eo.forfeited for eo in g.state.capital.earn_outs if eo.person_id == leaver)


def test_pressure_and_lock_ins_scale_the_chance_to_leave(data: GameData, balance: Balance) -> None:
    g = _company(data, balance)
    e = g.state.capital.entities[0]
    cfg = balance.capital.people
    inv = Investor(1, e.id, "Wexmoor Capital", g.state.turn, 0, 2, False, 9_999, 10_000)
    inv = replace(inv, below_target_months=cfg.pressure_months)
    e = replace(e, lock_until_turn=g.state.turn + 12)
    cs = with_investor(with_entity(g.state.capital, e), inv)
    g.state = people.refresh_leave(replace(g.state, capital=cs), cfg)
    mult = CapitalHook().leave_multiplier(g.state, g.founder)
    assert mult == cfg.lock_leave_bp * cfg.pressure_leave_bp // 10_000 / 10_000


def test_partners_leave_more_once_a_lock_ends(data: GameData, balance: Balance) -> None:
    g = _company(data, balance)
    g.state = replace(g.state, turn=g.state.turn + 120)  # a lock set at least once (turn > 0)
    cfg = balance.capital.people
    for ends, want in (
        (g.state.turn - 1, cfg.release_leave_bp),
        (g.state.turn - cfg.release_months + 1, cfg.release_leave_bp),
        (g.state.turn - cfg.release_months, 10_000),
        (g.state.turn + 1, cfg.lock_leave_bp),
    ):
        e = replace(g.state.capital.entities[0], lock_until_turn=ends)
        state = replace(g.state, capital=with_entity(g.state.capital, e))
        state = people.refresh_leave(state, cfg)
        assert CapitalHook().leave_multiplier(state, g.founder) == want / 10_000


def test_a_partner_admitted_to_a_company_is_granted_shares(
    data: GameData, balance: Balance
) -> None:
    from tests.partnership_support import add_partner

    g = _company(data, balance)
    before = g.state.capital.entities[0].total_shares
    practice = g.data.practices[0].key
    pid = add_partner(g, practice, 2_000_000_00)
    g.advance(1)
    e = g.state.capital.entities[0]
    assert e.held("person", pid) == before * balance.capital.people.grant_bp // 10_000
    assert e.salary(pid) > 0


def test_a_thin_margin_cannot_list(data: GameData, balance: Balance) -> None:
    g = _company(data, balance)
    e = g.state.capital.entities[0]
    thin = replace(e, revenue=(5_000_000_00,) * 24, profit=(400_000_00,) * 24)  # 8%
    g.state = replace(g.state, capital=with_entity(g.state.capital, thin))
    with pytest.raises(InvalidActionError, match="margin"):
        g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))
    young = replace(e, revenue=(5_000_000_00,) * 6, profit=(1_000_000_00,) * 6)
    g.state = replace(g.state, capital=with_entity(g.state.capital, young))
    with pytest.raises(InvalidActionError, match="two years of results"):
        g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))


def test_a_sponsor_refuses_a_shrinking_firm_a_one_off_year_or_a_shut_window(
    data: GameData, balance: Balance
) -> None:
    g = _company(data, balance)
    e = g.state.capital.entities[0]
    shrinking = replace(
        e,
        revenue=(5_000_000_00,) * 12 + (4_000_000_00,) * 12,
        profit=(1_000_000_00,) * 24,
    )
    g.state = replace(g.state, capital=with_entity(g.state.capital, shrinking))
    with pytest.raises(InvalidActionError, match="fell"):
        g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))
    spike = replace(
        e,
        revenue=(2_000_000_00,) * 12 + (5_000_000_00,) * 12,
        profit=(1_000_000_00,) * 24,
    )
    g.state = replace(g.state, capital=with_entity(g.state.capital, spike))
    with pytest.raises(InvalidActionError, match="one-off"):
        g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))
    _with_history(g)
    lc = balance.capital.listing
    shut = balance.model_copy(
        update={
            "capital": balance.capital.model_copy(
                update={"listing": lc.model_copy(update={"min_issuance": 9.0})}
            )
        }
    )
    g.balance = shut
    with pytest.raises(InvalidActionError, match="window"):
        g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))
    g.balance = balance
    g.act(ListShares(actor_id=g.founder, entity_id=e.id, float_bp=3_000))  # steady: proposed


def test_the_multiple_reads_capped_growth_and_bounds_after_the_climate(
    data: GameData, balance: Balance
) -> None:
    from simcore.markets import formulas as mf

    from ptk.sim.capital.market import _quoted, results

    e = Entity(1, 1, "abs", "ew", "ew", 0, 0)
    one = replace(e, revenue=(100,) * 12 + (300,) * 12, profit=(0,) * 12 + (60,) * 12)
    assert results(one).growth == 2.0
    assert results(one, 0.3).growth == 0.3
    assert results(replace(e, revenue=(300,) * 18, profit=(60,) * 18)).growth == 0.0  # < 2 years
    mb = balance.capital.listing.multiple
    for v in (0.6, 1.0, 1.6):
        for margin in (-0.2, 0.1, 0.5):
            m = mf.multiple(0.0, margin, 3.0, v, _quoted(mb, v))
            assert mb.bounds.lo - 1e-9 <= m <= mb.bounds.hi + 1e-9
