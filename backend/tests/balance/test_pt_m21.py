"""PT-M21's acceptance runs (run with -s to see the printed readings).

1. No foreign firm does PRC-law work in any month to December 2034: a property over 30-year
   runs of a firm with a Beijing representative office (2006) and a Hong Kong office (2007);
   the same runs hold the Hong Kong dollar inside its peg's band every seeded month (2026-2034,
   as PT-M19's test; history is the Fed's H.10 averages, three of whose months sit 0.0001-0.0003
   below the band's 7.75: October and November 2009, October 2015), and the Hong Kong office
   keeps its books in it (PT-M19's peg test, extended to the region's offices' books).
2. T11 for the region's rivals: every sourced point to 2025 within +-15% of history, on seeds
   1-40 (nightly; `check`'s T11 in test_pt_m5.py checks every pinned rival, these included).
3. The `asia` strategy (Hong Kong 2007, Singapore 2010) on seeds 1-40 to December 2015, beside
   steady: the seeds alive, and the Hong Kong office's profit since opening (printed).
4. T12 with a Hong Kong office: the median turn is at most 200 ms in December 2025 and 250 ms
   in December 2034, run alone (`make check-timing`).
"""

from __future__ import annotations

import statistics
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields
from fractions import Fraction

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from simcore.kernel.money import Cents

from ptk.balance.asia import asia
from ptk.balance.game import Game, start_game
from ptk.balance.offices import OfficeGame
from ptk.balance.report import SCENARIO, fill_seats
from ptk.balance.seeds import SEEDS
from ptk.balance.strategies import steady
from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.geo.cities import matter_office_id, rival_region
from ptk.sim.geo.jurisdictions import of_office
from ptk.sim.geo.offices import office_pnl
from ptk.sim.ledger import CASH, PARTNERS_CAPITAL, BalanceKey, apply_entries
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn
from tests.balance.test_pt_m5 import T12_CAPITAL, T12_LAWYERS, T12_MS, t12_ms
from tests.geo_support import open_london
from tests.matters_support import grown_firm, top_up
from tests.rivals_support import play_until, rivals_month, start, turn_of

REGIONS = ("hk", "cn", "sg", "jp", "au")
PRC_PROVIDER = "prc_rules"
T12_LATE_MS = 250  # tunable-exempt: the brief's December 2034 budget
HK_LAWYERS = 6  # tunable-exempt: T12's Hong Kong team lift (2 partners, 4 associates)


def _beijing_then_asia(g: Game) -> None:
    """A representative office in Beijing from January 2006 (an organic start), then asia."""
    if (2006, 1) <= g.ym <= (2006, 12) and not any(
        o.city == "beijing" for o in g.state.geo.firm_offices(1)
    ):
        partners = sorted(
            (
                p
                for p in g.lawyers()
                if p.level == "equity_partner"
                and p.id != g.founder_id
                and (e := g.state.employment_of(p.id)) is not None
                and e.status == "active"
            ),
            key=lambda p: (p.book_cents, p.id),
        )
        if partners:
            g.act(
                OpenOffice(
                    actor_id=g.founder_id,
                    city="beijing",
                    seats=5,
                    how="organic",
                    partner_id=partners[0].id,
                    presence="representative_office",
                )
            )
    asia(g)


def _prc_laws(data: GameData) -> frozenset[str]:
    return frozenset(j.key for j in data.world.jurisdictions if j.provider == PRC_PROVIDER)


@pytest.mark.nightly  # three 30-year runs
@settings(
    max_examples=3,
    deadline=None,
    derandomize=True,
    suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow],
)
@given(seed=st.integers(min_value=1, max_value=10_000))
def test_no_prc_law_work_and_the_hkd_peg_hold_to_2034(
    seed: int, data: GameData, balance: Balance
) -> None:
    g = start_game(data, balance, seed, SCENARIO)
    prc = _prc_laws(g.data)
    hkd = next(c for c in g.data.fx.currencies if c.code == "HKD")
    assert hkd.peg is not None
    lo, hi = 1 / Fraction(repr(hkd.peg.band[1])), 1 / Fraction(repr(hkd.peg.band[0]))
    beijing = hk_books = False
    for _ in range(360):
        if g.state.ended:
            break
        fill_seats(g)
        _beijing_then_asia(g)
        g.turn()
        if g.ym >= (2026, 1):  # as PT-M19's test: history is the Fed's own series (below)
            assert lo <= g.data.fx.average("HKD", g.ym) <= hi, g.ym
        for m in g.state.market.matters:
            if m.firm_id != 1:
                continue
            assert m.law not in prc, (seed, g.ym, m.id)
            office = g.state.geo.office(matter_office_id(g.state, m))
            if office is not None and of_office(g.data, office).provider == PRC_PROVIDER:
                assert m.law, (seed, g.ym, m.id)  # a PRC office's matters are foreign law
        beijing = beijing or any(o.city == "beijing" for o in g.state.geo.firm_offices(1))
        # the books are localised into each office's currency as they post (PT-M19)
        hk_books = hk_books or any(k[-1] == "HKD" for k in g.balances)
    print(f"\nseed {seed}: to {g.ym}, Beijing office {beijing}, HKD books {hk_books}")
    assert beijing
    if any(o.city == "hong_kong" for o in g.state.geo.firm_offices(1)):
        assert hk_books


@pytest.mark.nightly
@pytest.mark.parametrize("seed", SEEDS)
def test_t11_region_rivals_hold_history(seed: int, data: GameData, balance: Balance) -> None:
    band = balance.rivals.pin.band
    region = [f for f in data.rivals.firms.firms if rival_region(data, f.hq) in REGIONS]
    state = start(data, balance, seed)
    state, _ = play_until(state, data, balance, turn_of(state, 2026, 1), seed)
    worst, misses, checked = 0.0, [], 0
    for f in region:
        firm = state.rivals.by_key(f.key)
        assert firm is not None
        for p in f.path:
            if not p.revenue_cents or not p.src.startswith("rev S"):
                continue
            record = next((h for h in firm.history if h.year == p.year), None)
            if record is None:
                continue  # merged before the point's year
            checked += 1
            gap = record.revenue_cents / p.revenue_cents - 1
            worst = max(worst, abs(gap))
            if abs(gap) > band:
                misses.append(f"{f.key} {p.year}: {gap:+.0%}")
    print(f"\nT11 (Asia-Pacific) seed {seed}: {checked} points, worst {worst:.1%}, {misses}")
    assert checked >= 20  # tunable-exempt: the region's sourced points
    assert not misses


def _asia_run(args: tuple[int, str]) -> tuple[int, str, bool, int | None, int]:
    """(seed, strategy, alive in December 2015, Hong Kong's profit since opening in cents,
    its lawyers)."""
    from ptk.loader import load_balance, load_game_data
    from tests.conftest import DATA_DIR

    seed, name = args
    base = start_game(load_game_data(DATA_DIR), load_balance(DATA_DIR), seed, SCENARIO)
    g = OfficeGame(**{f.name: getattr(base, f.name) for f in fields(Game)})
    script = asia if name == "asia" else steady
    profit: int | None = None
    for _ in range(132):  # to December 2015
        if g.state.ended:
            break
        fill_seats(g)
        script(g)
        g.entries = [e for e in g.entries if e.turn == g.state.turn]
        g.turn()
        hk = next((o for o in g.state.geo.firm_offices(1) if o.city == "hong_kong"), None)
        if hk is not None:
            profit = (profit or 0) + office_pnl(g.entries, 1, g.data).get(hk.id, 0)
        g.entries = []
    lawyers = sum(1 for p in g.lawyers() if p.city == "hong_kong")
    return seed, name, not g.state.ended, profit, lawyers


@pytest.mark.nightly
def test_the_asia_strategy_on_seeds_1_to_40() -> None:
    jobs = [(s, n) for n in ("asia", "steady") for s in SEEDS]
    with ProcessPoolExecutor() as pool:
        runs = list(pool.map(_asia_run, jobs))
    asia_runs = [r for r in runs if r[1] == "asia"]
    alive = {n: sum(1 for r in runs if r[1] == n and r[2]) for n in ("asia", "steady")}
    opened = [r for r in asia_runs if r[3] is not None]
    paid = [r for r in opened if r[3] is not None and r[3] > 0]
    median = statistics.median(r[3] or 0 for r in opened) if opened else 0
    print(
        f"\nasia: alive in December 2015 on {alive['asia']} of {len(SEEDS)} seeds "
        f"(steady {alive['steady']}); Hong Kong opened on {len(opened)}, in profit since "
        f"opening on {len(paid)}, median ${median / 100 / 1e6:.1f}m, "
        f"median lawyers {statistics.median(r[4] for r in opened) if opened else 0}"
    )
    assert opened  # the strategy opens Hong Kong


def _hk_turns(
    data: GameData, balance: Balance, year: int
) -> list[tuple[GameState, dict[BalanceKey, Cents]]]:
    state = grown_firm(data, balance, T12_LAWYERS - HK_LAWYERS, 1)
    rng = RngFactory(1)
    first = turn_of(state, year, 1)
    while state.turn < first:
        state = rivals_month(state, rng, data, balance)
    state = open_london(
        state, data, balance, city="hong_kong", rival="deacons", partners=2, associates=4
    ).state
    assert len(state.geo.firm_offices(1)) == 1
    balances: dict[BalanceKey, Cents] = {
        (1, CASH, "USD"): T12_CAPITAL,
        (1, PARTNERS_CAPITAL, "USD"): -T12_CAPITAL,
    }
    turns: list[tuple[GameState, dict[BalanceKey, Cents]]] = []
    end = turn_of(state, year + 1, 1)
    while state.turn < end and not state.ended:
        before = state
        turns.append((state, dict(balances)))
        result = advance_turn(state, Decisions(), rng, balance, data, balances)
        balances = dict(apply_entries(balances, result.ledger_entries))
        state = top_up(result.new_state, data, balance, before)
    return turns


@pytest.mark.timing
@pytest.mark.parametrize(("year", "budget"), [(2025, T12_MS), (2034, T12_LATE_MS)])
def test_t12_with_a_hong_kong_office(
    data: GameData, balance: Balance, year: int, budget: int
) -> None:
    turns = _hk_turns(data, balance, year)
    median = t12_ms(turns, RngFactory(1), data, balance)  # type: ignore[arg-type]
    print(f"\nT12 (a Hong Kong office): median turn {median:.0f} ms at December {year}")
    assert median <= budget
