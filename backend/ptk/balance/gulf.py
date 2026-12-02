"""PT-M22's balance module: the Gulf's demand reading (sub-task 3) and the `gulf` strategy
(sub-task 5; registered in `ptk.balance.strategies.VARIANTS` with one line).

**Demand.** `demand_reading(seeds)` reads each Gulf city's demand by practice in the seeded
world of every seed (`ptk.sim.geo.markets.city_demand`: the home market's base and indices,
the city's size and mix, its region's or own series, its seeded noise) and averages it over the
seeds, a year at a time. `episodes(...)` compares the dossier's episodes (docs/research/gulf.md
s5.2-s5.3): the 2009 Dubai World standstill (restructuring up and real estate down from the
2008 peak to 2010) and the 2014-16 oil crash (deal work down and disputes up from 2014 to
2016). Printed by `uv run python -m ptk.balance.gulf demand --seeds 1-40`.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import cache
from typing import Final

from simcore.kernel.calendar import MONTHS_PER_YEAR, ym_to_turn

from ptk.balance.game import start_game
from ptk.balance.report import SCENARIO
from ptk.balance.state_cache import loaded
from ptk.sim.geo.markets import city_demand
from ptk.sim.macro_seed import world_data
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

CITIES: Final = ("dubai", "abu_dhabi", "riyadh", "doha")
YEARS: Final = tuple(range(2005, 2035))
SHOWN: Final = (
    "corporate_ma",
    "private_equity",
    "banking_finance",
    "capital_markets",
    "real_estate",
    "restructuring",
    "commercial_litigation",
    "international_arbitration",
    "energy",
)


@dataclass(frozen=True, slots=True)
class Episode:
    """A dossier episode: a practice's demand in a city from one year to another moves in
    the stated direction."""

    label: str
    city: str
    practice: str
    before: int
    after: int
    rises: bool


# docs/research/gulf.md s5.2-s5.3: the shapes the acceptance check reads (yearly means)
EPISODES: Final = (
    Episode("2009 standstill: restructuring up", "dubai", "restructuring", 2008, 2010, True),
    Episode("2009 standstill: real estate down", "dubai", "real_estate", 2008, 2010, False),
    Episode("2009 standstill: lending down", "dubai", "banking_finance", 2008, 2010, False),
    Episode("2014-16 oil crash: M&A down", "dubai", "corporate_ma", 2014, 2016, False),
    Episode("2014-16 oil crash: lending down", "abu_dhabi", "banking_finance", 2014, 2016, False),
    Episode("2014-16 oil crash: restructuring up", "dubai", "restructuring", 2014, 2016, True),
    Episode(
        "2014-16 oil crash: arbitration up", "dubai", "international_arbitration", 2014, 2016, True
    ),
    Episode("Riyadh's 2021-25 surge: M&A up", "riyadh", "corporate_ma", 2020, 2025, True),
    Episode("Doha's blockade: M&A down", "doha", "corporate_ma", 2016, 2019, False),
)

type Table = dict[str, dict[str, dict[int, float]]]  # city -> practice -> year -> $m a year


@cache
def _state() -> GameState:
    """A started game's state: `city_demand` reads only its start month (January 2005)."""
    data, balance = loaded()
    return start_game(data, balance, 1, SCENARIO).state


def parse_seeds(text: str) -> tuple[int, ...]:
    """ "1-40" or "1,2,5" or "3"."""
    out: list[int] = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    return tuple(out)


def seed_demand(seed: int, years: Iterable[int] = YEARS) -> Table:
    """One seed's yearly demand by city and practice, in $m (2005 standard values)."""
    data, balance = loaded()
    world = world_data(data, balance, seed)
    state = _state()
    rng = RngFactory(seed)
    keys = [p.key for p in data.practices]
    out: Table = {c: {k: {} for k in keys} for c in CITIES}
    for year in years:
        for city in CITIES:
            sums = [0] * len(keys)
            for month in range(1, MONTHS_PER_YEAR + 1):
                turn = ym_to_turn(year, month, state.save_meta.start_ym)
                for i, v in enumerate(city_demand(rng, turn, state, city, world, balance)):
                    sums[i] += v
            for i, k in enumerate(keys):
                out[city][k][year] = sums[i] / 100 / 1e6
    return out


def demand_reading(seeds: Sequence[int], years: Iterable[int] = YEARS) -> Table:
    """The seeds' mean yearly demand by city and practice, in $m."""
    years = tuple(years)
    tables = [seed_demand(s, years) for s in seeds]
    first = tables[0]
    return {
        city: {
            k: {y: sum(t[city][k][y] for t in tables) / len(tables) for y in years}
            for k in first[city]
        }
        for city in first
    }


def episodes(table: Table) -> list[tuple[Episode, float, float, bool]]:
    """Each episode with its before and after readings and whether it holds."""
    out = []
    for e in EPISODES:
        before, after = table[e.city][e.practice][e.before], table[e.city][e.practice][e.after]
        out.append((e, before, after, (after > before) == e.rises))
    return out


def _print(table: Table, seeds: Sequence[int]) -> None:
    print(f"Gulf demand, $m a year (2005 standard values), mean of {len(seeds)} seeds")
    for city in CITIES:
        print(f"\n{city}: " + " ".join(f"{k[:12]:>12}" for k in SHOWN))
        for year in YEARS:
            row = " ".join(f"{table[city][k][year]:12.1f}" for k in SHOWN)
            print(f"  {year}  {row}")
    print("\nEpisodes (docs/research/gulf.md s5.2-s5.3):")
    for e, before, after, ok in episodes(table):
        mark = "holds" if ok else "MISSES"
        print(f"  {e.label}: {e.city} {e.before} {before:.1f} -> {e.after} {after:.1f}  {mark}")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ptk.balance.gulf")
    parser.add_argument("what", choices=("demand",))
    parser.add_argument("--seeds", default="1-40")
    args = parser.parse_args(argv)
    seeds = parse_seeds(args.seeds)
    _print(demand_reading(seeds), seeds)


if __name__ == "__main__":
    main()
