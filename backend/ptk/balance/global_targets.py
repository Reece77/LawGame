"""PT-M23's global targets, T20 and T21 (docs/research/global-targets.md; the product
manager's approval, 2026-12-03).

Read in December 2015 and December 2025 over the modelled firms: every active rival but the
boutiques, and the player's firm (its last twelve months' fees, and its PEP as the balance run
reads it). A firm is **global** when its headquarters' region is not the US; the player's is
its home city's.

- **T20**, global reach costs PEP: among the firms with `T20_BAND` revenue, the median PEP of
  global firms over the median PEP of US firms (None when either side is empty).
- **T21**, the non-US share: among the `T21_TOP` firms with the most revenue, global firms'
  share of their revenue.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median
from typing import Final

from ptk.sim.data_models import GameData
from ptk.sim.geo.cities import region_of_city, rival_region
from ptk.sim.state import GameState

YEARS: Final = (2015, 2025)  # the readings' Decembers (T21's two years; T20 gates 2015)
T20_BAND: Final = (100_000_000_000, 300_000_000_000)  # $1-3bn a year, cents (the dossier's)
T20_RATIO: Final = (0.45, 0.80)  # the product manager's band (2026-12-03)
T21_TOP: Final = 100  # the top 100 firms by revenue
T21_SHARE: Final = (0.15, 0.30)  # the product manager's band (2026-12-03)
US: Final = "us"


@dataclass(frozen=True, slots=True)
class WorldReading:
    year: int
    non_us_share: float  # T21
    pep_ratio: float | None  # T20


def world_reading(
    state: GameState, data: GameData, year: int, player_revenue: int, player_pep: int | None
) -> WorldReading:
    """The December reading: (global?, revenue, PEP) per modelled firm, then T20 and T21."""
    firms: list[tuple[bool, int, float]] = []
    for f in state.rivals.active:
        if f.kind == "boutique" or f.revenue_12m <= 0:
            continue
        pep = f.profit_12m / max(f.equity_partners, 1.0)
        firms.append((rival_region(data, f.hq) != US, f.revenue_12m, pep))
    if player_revenue > 0 and player_pep is not None:
        home = region_of_city(data, state.player.home_city) != US
        firms.append((home, player_revenue, float(player_pep)))
    top = sorted(firms, key=lambda x: -x[1])[:T21_TOP]
    total = sum(x[1] for x in top)
    share = sum(x[1] for x in top if x[0]) / total if total else 0.0
    lo, hi = T20_BAND
    band = [x for x in firms if lo <= x[1] <= hi]
    abroad = [x[2] for x in band if x[0]]
    home_pep = [x[2] for x in band if not x[0]]
    ratio = None
    if abroad and home_pep and median(home_pep) > 0:
        ratio = median(abroad) / median(home_pep)
    return WorldReading(year, share, ratio)
