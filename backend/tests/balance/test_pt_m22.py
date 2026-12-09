"""PT-M22's acceptance readings (run with -s to see them printed).

1. Demand (sub-task 3): the 2009 Dubai World standstill and the 2014-16 oil crash show in Gulf
   demand against the dossier (docs/research/gulf.md s5.2-s5.3), on seeds 1-40: each episode's
   direction holds in the seeds' mean (`ptk.balance.gulf.EPISODES`, printed), and on each seed
   for the two acceptance episodes' restructuring spikes.
2. Rivals (sub-task 4): T11 for the Gulf's champions. Their revenue is derived (gulf.md s6.1),
   so no point is `rev S` and test_pt_m5's T11 reads none; here every path point to 2025 is
   held to T11's band (`rivals.pin.band`, +-15%), on seeds 1-40 (seed 1 in `check`, the rest
   nightly; printed).
"""

from __future__ import annotations

from functools import cache

import pytest
from simcore.kernel.money import Cents

from ptk.balance.gulf import (
    DUBAI_YM,
    EPISODES,
    RIYADH_YM,
    Table,
    demand_reading,
    episodes,
    gulf_run,
    seed_demand,
)
from ptk.balance.seeds import SEEDS
from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.geo.cities import rival_region
from ptk.sim.ledger import CASH, PARTNERS_CAPITAL, BalanceKey, apply_entries
from ptk.sim.player_actions import apply_action
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn
from tests.balance.test_pt_m5 import (
    T12_CAPITAL,
    T12_LAST_YEAR,
    T12_LAWYERS,
    T12_YEAR,
    t12_gate,
    t12_ms,
)
from tests.matters_support import grown_firm, top_up
from tests.rivals_support import play_until, rivals_month, start, turn_of


@cache
def _reading() -> Table:
    years = sorted({y for e in EPISODES for y in (e.before, e.after)})
    return demand_reading(SEEDS, years)


def test_the_standstill_and_the_oil_crash_show_in_gulf_demand() -> None:
    rows = episodes(_reading())
    print(f"\nGulf demand episodes, mean of seeds {SEEDS[0]}-{SEEDS[-1]} ($m a year):")
    for e, before, after, ok in rows:
        print(f"  {e.label}: {e.city} {e.before} {before:.1f} -> {e.after} {after:.1f} {ok}")
    assert all(ok for *_, ok in rows), [e.label for e, *_, ok in rows if not ok]


def test_each_seed_shows_the_restructuring_spikes() -> None:
    """Every seed's Dubai restructuring demand rises from 2008 to 2010 (the standstill) and
    from 2014 to 2016 (the oil crash): the seeded noise never hides them."""
    for seed in SEEDS:
        t = seed_demand(seed, (2008, 2010, 2014, 2016))["dubai"]["restructuring"]
        assert t[2010] > t[2008] and t[2016] > t[2014], (seed, t)


GULF_REGIONS = frozenset({"uae", "saudi", "qatar"})  # regions.yaml, one a country
GULF_T11_TO = 2025  # tunable-exempt: ADR PT-0008 2's pin runs to December 2025


def gulf_points(data: GameData) -> dict[tuple[str, int], int]:
    """(firm key, year) -> the path's revenue for each Gulf rival, 2005 to 2025."""
    out = {}
    for f in data.rivals.firms.firms:
        if rival_region(data, f.hq) not in GULF_REGIONS:
            continue
        points = [f.fy2005, *f.path] if f.fy2005 is not None else list(f.path)
        for p in points:
            if p is not None and p.revenue_cents and p.year <= GULF_T11_TO:
                out[(f.key, p.year)] = p.revenue_cents
    return out


@pytest.mark.parametrize(
    "seed", [pytest.param(s, marks=pytest.mark.nightly) if s != 1 else s for s in SEEDS]
)
def test_t11_gulf_rivals_hold_history(seed: int, data: GameData, balance: Balance) -> None:
    band = balance.rivals.pin.band
    points = gulf_points(data)
    assert len({k for k, _ in points}) == 6  # the six champions (brief, decision 9)
    state = start(data, balance, seed)
    state, _ = play_until(state, data, balance, turn_of(state, GULF_T11_TO + 1, 1), seed)
    worst, misses = 0.0, []
    for (key, year), revenue in sorted(points.items()):
        firm = state.rivals.by_key(key)
        assert firm is not None
        record = next((h for h in firm.history if h.year == year), None)
        if record is None:
            misses.append(f"{key} {year}: gone")
            continue
        gap = record.revenue_cents / revenue - 1
        worst = max(worst, abs(gap))
        if abs(gap) > band:
            misses.append(f"{key} {year}: {gap:+.0%}")
    print(f"\nT11 (Gulf) seed {seed}: {len(points)} points, worst gap {worst:.1%}, misses {misses}")
    assert not misses


# 3. The `gulf` strategy (sub-task 5): steady, Dubai in the DIFC in 2008 and Riyadh through an
#    association in 2017 (`ptk.balance.gulf`), on seeds 1-40 (nightly; printed). On every seed
#    whose firm is alive and whose founder is on staff then (no one else acts for it: seed 30's
#    founder has left by 2017 and every action is refused), each office opens in its year, and
#    an association still open in December 2023 is converted to the licence in January 2024 by
#    the data's orders. T1-T19 are
#    read by the nightly's balance runner with the strategy registered (the brief, decision 13).
@pytest.mark.nightly
@pytest.mark.parametrize("seed", SEEDS)
def test_the_gulf_strategy(seed: int) -> None:
    run = gulf_run(seed)
    years = {
        city: {y: round(v / 100 / 1000) for y, v in sorted(p.items())}
        for city, p in run.profit.items()
    }
    print(
        f"\ngulf seed {seed}: Dubai {run.dubai_opened}, Riyadh {run.riyadh_opened}, "
        f"converted {run.converted}, Saudi share Jan 2024 {run.saudi_share}, "
        f"dissolved {run.dissolved}, founder left {run.founder_left}; profit $k {years}"
    )

    def acting(ym: tuple[int, int]) -> bool:
        """The firm is alive and its founder on staff (who opens offices) in the month."""
        alive = run.dissolved is None or run.dissolved > ym
        return alive and (run.founder_left is None or run.founder_left > ym)

    if acting(DUBAI_YM):
        assert run.dubai_opened is not None and run.dubai_opened[0] == DUBAI_YM[0]
    if acting(RIYADH_YM):
        assert run.riyadh_opened is not None and run.riyadh_opened[0] == RIYADH_YM[0]
    if run.riyadh_opened is not None and (run.dissolved is None or run.dissolved > (2024, 1)):
        assert run.converted == (2024, 1)


# 4. T12 with a Dubai office (the brief's acceptance criterion): a firm of steady's size (T12's
#    150 lawyers) with 12 of them in a DIFC office lifted from Al Tamimi, its turns of December
#    2025 and of December 2034, run alone (`make check-timing`). The gate is T12's (the minimum
#    of five runs' median turns, at most 250 ms); the brief's criterion (the median of five, at
#    most 200 ms in 2025 and 250 ms in 2034) is printed. PT-M23a: the gate is the case's ratio
#    to the reference, at most its cap (`t12_gate`).
DUBAI_LIFT = (3, 9)  # tunable-exempt: partners and associates (PT-M11's London lift's size)


@pytest.mark.timing
@pytest.mark.parametrize("year", [T12_YEAR, T12_LAST_YEAR])
def test_t12_turn_time_with_a_dubai_office(
    data: GameData, balance: Balance, year: int, t12_reference: float
) -> None:
    partners, associates = DUBAI_LIFT
    state = grown_firm(data, balance, T12_LAWYERS - partners - associates, 1)
    rng = RngFactory(1)
    first = turn_of(state, year, 1)
    while state.turn < first:
        state = rivals_month(state, rng, data, balance)
    founder = state.founder_of(state.player.id)
    assert founder is not None
    state = apply_action(
        state,
        OpenOffice(
            actor_id=founder, city="dubai", seats=25, how="team_lift",
            practice="banking_finance", rival_key="al_tamimi", partners=partners,
            associates=associates, jurisdiction="ae_difc",
        ),
        seq=1, rng=RngFactory(1), balance=balance, data=data, ledger_balances={},
    ).state  # fmt: skip
    office = state.geo.firm_offices(1)[0]
    assert (office.city, office.jurisdiction) == ("dubai", "ae_difc")
    lawyers = sum(
        1 for pid in state.staff_ids(1) if data.role(state.person(pid).role).kind == "lawyer"
    )
    assert lawyers == T12_LAWYERS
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
    ms = t12_ms(turns, rng, data, balance)
    t12_gate(f"dubai_{year}", ms, t12_reference, balance)  # PT-M23a
