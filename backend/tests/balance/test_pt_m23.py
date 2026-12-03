"""PT-M23's acceptance readings (run with -s to see them printed).

1. Local work (item 1): a new office opened by a team lift of one partner in its city's leading
   practice draws a matter in that practice within 24 months on at least 80% of the seeds read
   (the office opened and the firm played the 24 months), per city: Brussels in competition,
   Dubai in litigation, Hong Kong in capital markets (`ptk.balance.world`, printed).
2. London in the 2010s (item 4): `london-lift`'s office profitable over 2014-2015.
3. The region strategies (item 6): europe, asia and gulf alive in December 2025, and their
   first foreign office profitable in its fifth year.
"""

from __future__ import annotations

import pytest

from ptk.balance.seeds import SEEDS
from ptk.balance.world import (
    FIFTH_SHARE,
    LOCAL_CASES,
    LOCAL_SHARE,
    LONDON_SHARE,
    LONDON_YEARS,
    REGION_STRATEGIES,
    REGION_UNTIL,
    SURVIVE_SHARE,
    local_work,
    london_share,
    print_local,
    region_shares,
    strategy_runs,
)


@pytest.mark.nightly
def test_a_new_office_draws_its_city_s_work() -> None:
    rows = local_work(SEEDS)
    print(f"\nLocal work, seeds {SEEDS[0]}-{SEEDS[-1]}, an office opened January 2010:")
    shares = print_local(rows)
    for case in LOCAL_CASES:
        assert shares[case.city] >= LOCAL_SHARE, case.city


@pytest.mark.nightly
def test_london_earns_its_keep_in_the_2010s() -> None:
    """Item 4: `london-lift` to 2016; the London office profitable over 2014-2015 on at least
    70% of the seeds where it opened before 2012 (a firm dissolved by then counts as a miss)."""
    runs = strategy_runs("london-lift", SEEDS, LONDON_YEARS[-1] + 1)
    profitable, read = london_share(runs)
    print(f"\nLondon profitable 2014-2015: {profitable} of {read} seeds (>= {LONDON_SHARE:.0%})")
    assert read and profitable >= LONDON_SHARE * read


@pytest.mark.nightly
@pytest.mark.parametrize("strategy", REGION_STRATEGIES)
def test_each_region_strategy_is_a_believable_path(strategy: str) -> None:
    """Item 6: the strategy alive in December 2025 on at least 75% of seeds, and its first
    foreign office profitable in its fifth year on at least 60% of the seeds that opened it."""
    runs = strategy_runs(strategy, SEEDS, REGION_UNTIL)
    alive, seeds, fifth, opened = region_shares(runs)
    print(
        f"\n{strategy}: alive Dec {REGION_UNTIL} {alive}/{seeds} (>= {SURVIVE_SHARE:.0%}); "
        f"first office profitable in its fifth year {fifth}/{opened} (>= {FIFTH_SHARE:.0%})"
    )
    assert alive >= SURVIVE_SHARE * seeds
    assert opened and fifth >= FIFTH_SHARE * opened
