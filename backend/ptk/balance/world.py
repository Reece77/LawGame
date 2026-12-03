"""PT-M23's world readings (`uv run python -m ptk.balance.world <reading> --seeds 1-40`).

**Local work** (the brief's first criterion): steady is played to the opening month; then, on a
copy of the game for each city, a team of one partner and two associates in the city's leading
practice is lifted from the city's champion into a new office, and steady plays on for 24
months. A seed passes a city when a named matter in that practice opens for a client of the
city within the 24 months.
"""

from __future__ import annotations

import argparse
import copy
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from typing import Final

from ptk.balance.game import Game, start_game
from ptk.balance.report import SCENARIO, _loaded
from ptk.balance.seats import fill_seats
from ptk.balance.seeds import SEEDS
from ptk.balance.strategies import steady
from ptk.sim.geo.actions import OpenOffice


@dataclass(frozen=True, slots=True)
class LocalCase:
    city: str
    practice: str  # the city's leading practice (cities.yaml mix)
    rival: str  # the champion the team leaves
    jurisdiction: str | None  # None: the city's default


LOCAL_CASES: Final[tuple[LocalCase, ...]] = (
    LocalCase("brussels", "antitrust", "stibbe", "eu"),
    LocalCase("dubai", "commercial_litigation", "al_tamimi", "ae_difc"),
    LocalCase("hong_kong", "capital_markets", "deacons", None),
)
LOCAL_SHARE: Final = 0.8  # the brief's criterion: at least 80% of seeds
OPEN_YM: Final = (2010, 1)  # the opening month: after the crash, as a player would
MONTHS: Final = 24
SEATS: Final = 10


@dataclass(frozen=True, slots=True)
class LocalReading:
    seed: int
    city: str
    opened: bool
    alive: bool  # the firm played the 24 months (not dissolved)
    first_month: int | None  # months from opening to the first matter in the practice
    matters: int  # named matters in the practice for the city's clients in 24 months
    other: int  # the office's other named matters


def _play(g: Game) -> None:
    fill_seats(g)
    steady(g)
    g.turn()


def local_seed(seed: int, data_dir: str = "data") -> list[LocalReading]:
    data, balance = _loaded(data_dir)
    g = start_game(data, balance, seed, SCENARIO)
    while g.ym < OPEN_YM and not g.state.ended:
        _play(g)
    out = []
    for case in LOCAL_CASES:
        h = copy.deepcopy(g)
        start = h.state.turn
        ok = not h.state.ended and h.act(
            OpenOffice(
                actor_id=h.founder_id,
                city=case.city,
                seats=SEATS,
                how="team_lift",
                practice=case.practice,
                rival_key=case.rival,
                partners=1,
                associates=2,
                jurisdiction=case.jurisdiction,
            )
        )
        for _ in range(MONTHS):
            if h.state.ended:
                break
            _play(h)
        mine = [
            m
            for m in h.state.market.matters
            if m.firm_id == h.state.player.id
            and m.opened_turn >= start
            and h.state.market.client(m.client_id).city == case.city
        ]
        hits = sorted(m.opened_turn - start for m in mine if m.practice == case.practice)
        out.append(
            LocalReading(
                seed,
                case.city,
                ok,
                not h.state.ended,
                hits[0] if hits else None,
                len(hits),
                len(mine) - len(hits),
            )
        )
    return out


def local_work(seeds: Sequence[int], workers: int = 4) -> list[LocalReading]:
    with ProcessPoolExecutor(workers) as pool:
        return [r for rows in pool.map(local_seed, seeds) for r in rows]


def print_local(rows: Sequence[LocalReading]) -> dict[str, float]:
    """The share of seeds read (the office opened and the firm played the 24 months) with a
    matter in the practice; the gate is at least `LOCAL_SHARE`."""
    shares = {}
    for case in LOCAL_CASES:
        mine = [r for r in rows if r.city == case.city]
        read = [r for r in mine if r.opened and r.alive]
        hit = sum(1 for r in read if r.matters > 0)
        shares[case.city] = hit / len(read) if read else 0.0
        print(
            f"{case.city:10s} {case.practice:22s} {hit}/{len(read)} seeds read "
            f"({shares[case.city]:.0%}); of {len(mine)}: opened {sum(r.opened for r in mine)}, "
            f"dissolved in the 24 months {sum(r.opened and not r.alive for r in mine)}; "
            f"matters {[r.matters for r in mine]}; other {[r.other for r in mine]}"
        )
    return shares


def _seeds(text: str) -> list[int]:
    lo, _, hi = text.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("reading", choices=["local"])
    parser.add_argument("--seeds", default=f"{SEEDS[0]}-{SEEDS[-1]}")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    print_local(local_work(_seeds(args.seeds), args.workers))


if __name__ == "__main__":
    main()
