"""PT-M22's acceptance readings (run with -s to see them printed).

1. Demand (sub-task 3): the 2009 Dubai World standstill and the 2014-16 oil crash show in Gulf
   demand against the dossier (docs/research/gulf.md s5.2-s5.3), on seeds 1-40: each episode's
   direction holds in the seeds' mean (`ptk.balance.gulf.EPISODES`, printed), and on each seed
   for the two acceptance episodes' restructuring spikes.
"""

from __future__ import annotations

from functools import cache

from ptk.balance.gulf import EPISODES, Table, demand_reading, episodes, seed_demand
from ptk.balance.seeds import SEEDS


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
