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

from ptk.balance.gulf import EPISODES, Table, demand_reading, episodes, seed_demand
from ptk.balance.seeds import SEEDS
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.cities import rival_region
from tests.rivals_support import play_until, start, turn_of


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
