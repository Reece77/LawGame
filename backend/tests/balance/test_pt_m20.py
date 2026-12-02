"""PT-M20's acceptance runs (run with -s to see the printed readings).

T11 extended to Europe: every European rival's revenue within +-15% of its sourced path in
December 2009, 2015, 2020 and 2025 (the points sourced that year, the firms alive then in
history), on seeds 1-40 (CLAUDE.md 12.1; printed; nightly: `check`'s T11 in test_pt_m5.py
checks every pinned rival, these included).
"""

from __future__ import annotations

import pytest

from ptk.balance.seeds import SEEDS
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.cities import rival_region
from tests.balance.test_pt_m5 import CHECK_YEARS, _pinned
from tests.rivals_support import play_until, start, turn_of

REGIONS = ("france", "germany", "benelux")  # one region a country market


def europe_t11(seed: int, data: GameData, balance: Balance) -> tuple[int, float, list[str]]:
    band = balance.rivals.pin.band
    europe = {f.key for f in data.rivals.firms.firms if rival_region(data, f.hq) in REGIONS}
    state = start(data, balance, seed)
    state, _ = play_until(state, data, balance, turn_of(state, CHECK_YEARS[-1] + 1, 1), seed)
    worst, misses, checked = 0.0, [], 0
    for year in CHECK_YEARS:
        for key, revenue in _pinned(data, year).items():
            if key not in europe:
                continue
            firm = state.rivals.by_key(key)
            assert firm is not None
            record = next((h for h in firm.history if h.year == year), None)
            if record is None:
                misses.append(f"{key} {year}: gone")
                continue
            checked += 1
            gap = record.revenue_cents / revenue - 1
            worst = max(worst, abs(gap))
            if abs(gap) > band:
                misses.append(f"{key} {year}: {gap:+.0%}")
    return checked, worst, misses


@pytest.mark.nightly
@pytest.mark.parametrize("seed", SEEDS)
def test_t11_european_rivals_hold_history(seed: int, data: GameData, balance: Balance) -> None:
    checked, worst, misses = europe_t11(seed, data, balance)
    print(f"\nT11 (Europe) seed {seed}: {checked} points, worst gap {worst:.1%}, misses {misses}")
    assert checked >= 20  # tunable-exempt: most European rivals have sourced 2009-2025 points
    assert not misses
