"""PT-M25 (ADR PT-0027): the Big Four's arms, ALSPs, outsourcing, own centres, keep-back."""

from __future__ import annotations

from dataclasses import replace
from functools import cache

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from ptk.balance.game import Game, start_game
from ptk.balance.report import SCENARIO
from ptk.config import get_settings
from ptk.loader import load_balance, load_game_data
from ptk.sim.competitors import bigfour, market
from ptk.sim.competitors.actions import CloseCentre, OpenCentre, OutsourceMatter, RecallMatter
from ptk.sim.competitors.config import InHouse
from ptk.sim.competitors.models import Audit, CompetitorsState, Seat, competitor_key
from ptk.sim.competitors.outsourcing import CENTRE, matter_view, provider_tenths
from ptk.sim.data_models import Balance, GameData
from ptk.sim.interfaces import tech_hours
from ptk.sim.matters.market import player_share
from ptk.sim.rivals.models import Rfp
from ptk.sim.streams import RngFactory

REGIONS = (
    "us",
    "uk",
    "france",
    "germany",
    "benelux",
    "uae",
    "saudi",
    "qatar",
    "hk",
    "cn",
    "sg",
    "jp",
    "au",
)


@cache
def _loaded() -> tuple[GameData, Balance]:
    d = get_settings().data_dir
    return load_game_data(d), load_balance(d)


@cache
def _game_at(months: int) -> Game:
    data, balance = _loaded()
    g = start_game(data, balance, 1, SCENARIO)
    for _ in range(months):
        g.turn()
    return g


def _copy(g: Game) -> Game:
    return replace(g, balances=dict(g.balances), months=list(g.months))


# --- The Big Four ------------------------------------------------------------------------------


@settings(max_examples=300, deadline=None)
@given(
    arm=st.integers(0, 3),
    region=st.sampled_from(REGIONS),
    year=st.integers(2005, 2034),
    month=st.integers(1, 12),
    auditor=st.sampled_from(("", "pwc_legal", "deloitte_legal", "ey_law", "kpmg_law")),
)
def test_no_arm_practises_where_barred_or_for_its_audit_client(
    arm: int, region: str, year: int, month: int, auditor: str
) -> None:
    data, _ = _loaded()
    a = data.competitors.big_four[arm]
    ym = (year, month)
    ok = bigfour.allowed(a, region, ym, auditor, data)
    if ok:
        assert bigfour.present(a, region, ym)
        assert not bigfour.barred(a.key, region, ym, data)
        assert auditor != a.key
    if region == "us" or (region == "cn" and ym >= (2022, 7)) or auditor == a.key:
        assert not ok


def test_the_us_bar_holds_throughout_and_kpmg_law_us_is_history_only() -> None:
    data, _ = _loaded()
    for a in data.competitors.big_four:
        assert not any(p.region == "us" for p in a.presence)
    kpmg = data.competitors.arm("kpmg_law")
    assert any("Arizona" in h for h in kpmg.history)


@settings(max_examples=60, deadline=None)
@given(
    seats=st.lists(st.tuples(st.integers(0, 3), st.booleans()), max_size=4),
    auditor=st.integers(-1, 3),
    months=st.sampled_from((0, 30, 130, 230)),
)
def test_a_clients_weight_counts_only_allowed_arms(
    seats: list[tuple[int, bool]], auditor: int, months: int
) -> None:
    data, balance = _loaded()
    g = _game_at(0)
    client = g.state.market.clients[0]
    arms = data.competitors.big_four
    cs = CompetitorsState(
        audits=(Audit(client.id, arms[auditor].key if auditor >= 0 else ""),),
        seats=tuple(
            sorted({Seat(client.id, arms[i].key, 0) for i, _ in seats}, key=lambda s: s.arm)
        ),
    )
    for city in ("", "london", "paris", "beijing"):
        c = replace(client, city=city)
        state = replace(g.state, competitors=cs, turn=months)
        w = bigfour.others_weight(state, c, "tax", data, balance)
        allowed = bigfour.allowed_seats(state, c, data)
        for a in allowed:
            assert a.key != cs.auditor(client.id)
            assert bigfour.allowed(
                a, bigfour.client_region(c, data), bigfour.ym_of(state), cs.auditor(client.id), data
            )
        if not allowed:
            assert w == 0.0
        if city == "":
            assert w == 0.0  # New York: the US bar


def test_an_award_never_lets_a_barred_or_auditing_arm_compete() -> None:
    data, balance = _loaded()
    g = _game_at(0)
    rng = RngFactory(1)
    client = replace(g.state.market.clients[0], city="paris")
    market_ = replace(g.state.market, clients=(client, *g.state.market.clients[1:]))
    for auditor in ("pwc_legal", "ey_law"):
        cs = CompetitorsState(audits=(Audit(client.id, auditor),))
        state = replace(g.state, market=market_, competitors=cs, turn=120)
        for rid in range(40):
            rfp = Rfp(
                id=rid,
                client_id=client.id,
                kind="panel",
                practices=("tax",),
                opened_turn=110,
                award_turn=120,
                seats=4,
                incumbents=(),
                bidders=(),
                player_invited=False,
            )
            keys = {k for _, k in bigfour.contenders(state, rfp, rng, data, balance)}
            assert competitor_key(auditor) not in keys
        ny = replace(state, market=g.state.market)
        rfp = Rfp(
            id=1,
            client_id=g.state.market.clients[0].id,
            kind="panel",
            practices=("tax",),
            opened_turn=110,
            award_turn=120,
            seats=4,
            incumbents=(),
            bidders=(),
            player_invited=False,
        )
        assert bigfour.contenders(ny, rfp, rng, data, balance) == []


def test_arms_join_the_share_denominator_and_lower_the_players_share() -> None:
    data, balance = _loaded()
    g = _game_at(0)
    client = g.state.market.clients[0]
    rel = (
        next(r for r in g.state.market.relationships if r.client_id == client.id)
        if any(r.client_id == client.id for r in g.state.market.relationships)
        else None
    )
    if rel is None:
        return
    p = rel.practices[0]
    base = player_share(client, rel, p, 0.5, False, data, balance)
    assert player_share(client, rel, p, 0.5, False, data, balance, others=0.0) == base
    assert player_share(client, rel, p, 0.5, False, data, balance, others=3.0) < base


def test_seats_and_audits_are_seeded() -> None:
    data, balance = _loaded()
    a = start_game(data, balance, 7, SCENARIO)
    b = start_game(data, balance, 7, SCENARIO)
    for _ in range(14):
        a.turn()
        b.turn()
    assert a.state.competitors == b.state.competitors
    assert len(a.state.competitors.audits) == len(a.state.market.clients)


# --- Outsourcing and the own centre ------------------------------------------------------------


def _open_matter(g: Game) -> int:
    return next(m.id for m in g.state.market.open_matters(1) if not m.pro_bono and m.team)


def test_outsourcing_cuts_the_firms_exposed_hours_and_posts_a_disbursement() -> None:
    g = _copy(_game_at(14))
    data, balance = g.data, g.balance
    mid = _open_matter(g)
    matter = g.state.market.matter(mid)
    assert matter is not None
    view = tech_hours(g.state, 1, data, balance)
    assert matter_view(g.state, matter, view, data, balance) is view  # not outsourced
    assert g.act(OutsourceMatter(g.founder_id, mid, "epiq"))
    assert not g.act(OutsourceMatter(g.founder_id, mid, "axiom"))  # once
    matter = g.state.market.matter(mid)
    assert matter is not None and matter.provider == "epiq"
    for _ in range(4):
        g.turn()
        # the books: 1300 holds exactly the disbursements and fees awaiting recovery
        pending = sum(r.cents for r in g.state.competitors.recoveries if r.firm_id == 1)
        assert g.bal("1300_disbursements") == pending
        m = g.state.market.matter(mid)
        if m is None or m.status != "open":
            return  # it ended before the provider's work could be read
    m = g.state.market.matter(mid)
    assert m is not None
    tasks = {"review": 0.6, "research": 0.2, "management": 0.2}
    after = matter_view(g.state, m, tech_hours(g.state, 1, data, balance), data, balance)
    assert after.factor(tasks) < tech_hours(g.state, 1, data, balance).factor(tasks)
    o = g.state.competitors.outsourcing(mid)
    assert o is not None
    if o.tenths > 0:
        assert o.cost_cents > 0
    assert g.act(RecallMatter(g.founder_id, mid))
    assert g.state.competitors.outsourcing(mid) is None


def test_provider_hours_follow_the_firms_split() -> None:
    assert provider_tenths(0, 0.6, 0.15) == 0
    assert provider_tenths(100, 0.0, 0.15) == 0
    # 0.4 + 0.6 x 0.15 = 0.49 firm hours per base hour; the provider does 0.6 x 0.85 = 0.51
    assert provider_tenths(490, 0.6, 0.15) == 510


def test_an_own_centre_costs_capex_then_takes_exposed_work() -> None:
    g = _copy(_game_at(14))
    cash = g.cash
    assert g.act(OpenCentre(g.founder_id, "belfast"))
    assert g.cash < cash and g.bal("1500_ppe") > 0
    assert not g.act(OpenCentre(g.founder_id, "manchester"))  # one at a time
    mid = _open_matter(g)
    assert g.act(OutsourceMatter(g.founder_id, mid, CENTRE))
    for _ in range(8):
        g.turn()
    centre = g.state.competitors.centre(1)
    assert centre is not None
    assert g.act(CloseCentre(g.founder_id))
    assert all(o.provider != CENTRE for o in g.state.competitors.outsourced)


# --- In-house keep-back ------------------------------------------------------------------------


_GROWING = ((2005, 0.38), (2015, 0.46), (2025, 0.53))  # competitors.yaml's commented technology
_FLAT = ((2005, 0.30), (2015, 0.33), (2025, 0.36))  # ... and real estate (rows for PT-M27)


def _with_in_house(data: GameData, sector: str) -> GameData:
    """The shipped data has no in-house rows (deferred to PT-M27); the engine is tested on
    the dossier's rows for two sectors and the client's."""
    rows = {"technology": _GROWING, "real_estate": _FLAT, sector: _GROWING}
    cd = data.competitors.model_copy(
        update={"in_house": tuple(InHouse(sector=k, points=v) for k, v in sorted(rows.items()))}
    )
    return data.model_copy(update={"competitors": cd})


def test_shipped_data_keeps_work_back_from_2005() -> None:
    """PT-M27 turns PT-M25's rows on: eleven sectors, none kept back in 2005, and a firm without
    the client's panel status loses work by 2025 while one with it sees history exactly
    (`competitors.in_house.panel_share` 1.0)."""
    data, balance = _loaded()
    g = _game_at(0)
    client = g.state.market.clients[0]
    assert len(data.competitors.in_house) == 11
    assert balance.competitors is not None
    assert balance.competitors.in_house.panel_share == 1.0
    assert market.fee_factor(g.state, 1, client, "tax", data, balance) == 1.0
    later = replace(g.state, turn=240)
    off = market.fee_factor(later, 1, client, "tax", data, balance)
    on_panel = replace(later, competitors=CompetitorsState(panel_status=(client.id,)))
    assert off < 1.0
    assert market.fee_factor(on_panel, 1, client, "tax", data, balance) == pytest.approx(1.0)


def test_keep_back_is_zero_in_2005_keeps_history_and_panel_status_loses_less() -> None:
    loaded, balance = _loaded()
    g = _game_at(0)
    client = g.state.market.clients[0]
    data = _with_in_house(loaded, client.sector)
    cd = data.competitors
    assert market.keep_back(cd, "technology", 2005, 2005) == 0.0
    assert market.keep_back(cd, "technology", 2025, 2005) > market.keep_back(
        cd, "real_estate", 2025, 2005
    )
    # PT-M25's reading (panel_share 0.0; M2): without panel status the sector's history,
    # exactly, and panel status loses less (PT-M27 ships 1.0: test above)
    assert balance.competitors is not None
    ih = balance.competitors.in_house.model_copy(update={"panel_share": 0.0})
    balance = balance.model_copy(
        update={"competitors": balance.competitors.model_copy(update={"in_house": ih})}
    )
    state = replace(g.state, turn=240)
    off = market.fee_factor(state, 1, client, "tax", data, balance)
    assert off == 1.0
    on_panel = replace(state, competitors=CompetitorsState(panel_status=(client.id,)))
    assert market.fee_factor(on_panel, 1, client, "tax", data, balance) > off
    assert market.fee_factor(replace(g.state, turn=0), 1, client, "tax", data, balance) == 1.0


def test_alsps_follow_the_t23_band() -> None:
    data, _ = _loaded()
    cd = data.competitors
    assert 0.015 <= cd.alsp_level(2015) <= 0.04
    assert 0.04 <= cd.alsp_level(2025) <= 0.09
