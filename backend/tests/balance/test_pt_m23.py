"""PT-M23's acceptance readings (run with -s to see them printed).

1. Local work (item 1): a new office opened by a team lift of one partner in its city's leading
   practice draws a matter in that practice within 24 months on at least 80% of the seeds read
   (the office opened and the firm played the 24 months), per city: Brussels in competition,
   Dubai in litigation, Hong Kong in capital markets (`ptk.balance.world`, printed).
"""

from __future__ import annotations

import pytest

from ptk.balance.seeds import SEEDS
from ptk.balance.world import LOCAL_CASES, LOCAL_SHARE, local_work, print_local


@pytest.mark.nightly
def test_a_new_office_draws_its_city_s_work() -> None:
    rows = local_work(SEEDS)
    print(f"\nLocal work, seeds {SEEDS[0]}-{SEEDS[-1]}, an office opened January 2010:")
    shares = print_local(rows)
    for case in LOCAL_CASES:
        assert shares[case.city] >= LOCAL_SHARE, case.city
