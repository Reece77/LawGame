"""PT-M24's acceptance readings (sub-task 6; run with -s to see them printed).

On seeds 1-40 (CLAUDE.md 12.1), `capital` (London to an ABS in 2014, listed in 2017) and
`capital-pe` (the same ABS, a private-equity stake from 2026) against their base script
`london-lift`, each to December 2034 (`ptk.balance.capital`):

- the brief's trade: `capital` grows faster than its base, loses more equity partners, and is
  the better of the two on no more than 60% of seeds (gated);
- T22 (docs/balance-targets.md, 2026-12-08): every game listing at 1.3-3.0x trailing revenue
  and 7-18x trailing profit; history plus game, 30-70% of listed firms below their offer or
  gone five years on (gated).

The runs share one process pool (one test, so the gate can read every seed).
"""

from __future__ import annotations

import os

import pytest

from ptk.balance.capital import readings, run_all
from ptk.balance.seeds import SEEDS


@pytest.mark.nightly
def test_capital_is_a_trade_and_listings_hold_t22() -> None:
    runs = run_all(SEEDS, jobs=max(1, os.cpu_count() or 1))
    for r in sorted(runs, key=lambda r: (r.script, r.seed)):
        listing = r.listing
        print(
            f"\n{r.script} seed {r.seed}: converted {r.converted_ym}, invested {r.invested_ym}, "
            f"listed {listing and listing.listed_ym} "
            f"({listing and listing.revenue_multiple}x rev, "
            f"{listing and listing.earnings_multiple}x profit, "
            f"five years {listing and listing.five_year()}), leavers {r.leavers_in()}, "
            f"growth {r.growth()}, dissolved {r.dissolved}"
        )
    rows = readings(runs)
    print()
    for row in rows:
        print(f"{row.label}: {row.value} [{row.band}] {row.ok}")
    misses = [row.label for row in rows if row.ok is False]
    assert not misses, misses
