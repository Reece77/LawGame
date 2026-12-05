"""PT-M23's world readings (`uv run python -m ptk.balance.world <reading> --seeds 1-40`).

**Offices** (`offices`): an office strategy (`london-lift`, `europe`, `asia`, `gulf`) played to
December of a year, each office's profit by calendar year (`ptk.sim.geo.offices.office_pnl`: its
clients' fees less its people, lease and fit-out), the month it opened and whether the firm
dissolved. London's viability (item 4) reads `london-lift` to 2016: the London office's profit
over 2014-2015 on the seeds where it opened before 2012. The region strategies (item 6) read
`europe`, `asia` and `gulf` to 2025: the firm alive in December 2025, and its first foreign
office's profit in its fifth year (months 49-60 from opening).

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
from ptk.balance.offices import OfficeGame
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


@dataclass(frozen=True, slots=True)
class OfficeYears:
    """One office of a run: where, when it opened, and its profit each calendar month."""

    city: str
    opened: tuple[int, int]  # the first month played with it open
    monthly: tuple[int, ...]  # its profit each month from opening, cents

    def year(self, year: int) -> int:
        y, m = self.opened
        return sum(
            v
            for k, v in enumerate(self.monthly)
            if y + (m - 1 + k) // 12 == year  # tunable-exempt: months a year
        )

    def fifth_year(self) -> int | None:
        """Its profit over months 49-60 from opening (None: not played that long)."""
        if len(self.monthly) < 60:  # tunable-exempt: five years
            return None
        return sum(self.monthly[48:60])


@dataclass(frozen=True, slots=True)
class StrategyRun:
    strategy: str
    seed: int
    until: int
    dissolved: tuple[int, int] | None
    offices: tuple[OfficeYears, ...]  # in the order they opened

    @property
    def alive(self) -> bool:
        return self.dissolved is None


def strategy_run(strategy: str, seed: int, until: int, data_dir: str = "data") -> StrategyRun:
    """Play an office strategy on a seed to December `until`, reading every office monthly."""
    from dataclasses import fields as dc_fields

    from ptk.balance.strategies import PLAYABLE
    from ptk.sim.geo.offices import office_pnl

    data, balance = _loaded(data_dir)
    base = start_game(data, balance, seed, SCENARIO)
    g = OfficeGame(**{f.name: getattr(base, f.name) for f in dc_fields(Game)})
    script = PLAYABLE[strategy]
    opened: dict[int, tuple[str, tuple[int, int]]] = {}
    monthly: dict[int, list[int]] = {}
    while g.ym[0] <= until and not g.state.ended:
        fill_seats(g)
        script(g)
        g.entries = [e for e in g.entries if e.turn == g.state.turn]
        ym = g.ym
        g.turn()
        pnl = office_pnl(g.entries, 1, g.data)
        g.entries = []
        for o in g.state.geo.firm_offices(1):
            if o.id not in opened and o.is_open:
                opened[o.id] = (o.city, ym)
                monthly[o.id] = []
            if o.id in monthly and (o.is_open or o.id in pnl):
                monthly[o.id].append(pnl.get(o.id, 0))
    return StrategyRun(
        strategy,
        seed,
        until,
        g.ym if g.state.ended else None,
        tuple(
            OfficeYears(city, ym, tuple(monthly[oid]))
            for oid, (city, ym) in sorted(opened.items(), key=lambda kv: (kv[1][1], kv[0]))
        ),
    )


def _strategy_run(args: tuple[str, int, int]) -> StrategyRun:
    return strategy_run(*args)


def strategy_runs(
    strategy: str, seeds: Sequence[int], until: int, workers: int = 4
) -> list[StrategyRun]:
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(_strategy_run, [(strategy, s, until) for s in seeds]))


LONDON_OPENED_BY: Final = (2012, 1)  # the brief: seeds where the office opened before 2012
LONDON_YEARS: Final = (2014, 2015)
LONDON_SHARE: Final = 0.70  # the product manager's threshold (2026-12-03)
REGION_STRATEGIES: Final = ("europe", "asia", "gulf")
REGION_UNTIL: Final = 2025
SURVIVE_SHARE: Final = 0.75  # the brief: alive in December 2025
FIFTH_SHARE: Final = 0.60  # the brief: the first foreign office profitable in its fifth year


def london_share(runs: Sequence[StrategyRun]) -> tuple[int, int]:
    """(profitable, read): seeds whose London office opened before 2012, and of them those
    whose office's profit over 2014-2015 is positive. A firm that dissolved before 2016 reads
    as not profitable (its office earned nothing those years)."""
    read = profitable = 0
    for run in runs:
        office = next((o for o in run.offices if o.city == "london"), None)
        if office is None or office.opened >= LONDON_OPENED_BY:
            continue
        read += 1
        alive = run.dissolved is None or run.dissolved[0] > LONDON_YEARS[-1]
        profitable += alive and sum(office.year(y) for y in LONDON_YEARS) > 0
    return profitable, read


def region_shares(runs: Sequence[StrategyRun]) -> tuple[int, int, int, int]:
    """(alive, seeds, fifth-year profitable, opened): the firm alive in December
    `REGION_UNTIL`, and its first office's profit over months 49-60 from opening positive (a
    firm that dissolved before then, or an office closed, reads as not profitable)."""
    alive = sum(r.alive for r in runs)
    opened = [r for r in runs if r.offices]
    fifth = sum(1 for r in opened if (r.offices[0].fifth_year() or 0) > 0)
    return alive, len(runs), fifth, len(opened)


def _seeds(text: str) -> list[int]:
    lo, _, hi = text.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("reading", choices=["local", "offices"])
    parser.add_argument("--seeds", default=f"{SEEDS[0]}-{SEEDS[-1]}")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--strategy", default="london-lift")
    parser.add_argument("--until", type=int, default=2016)
    args = parser.parse_args()
    if args.reading == "local":
        print_local(local_work(_seeds(args.seeds), args.workers))
        return
    for run in strategy_runs(args.strategy, _seeds(args.seeds), args.until, args.workers):
        years = range(run.offices[0].opened[0], args.until + 1) if run.offices else range(0)
        print(
            f"seed {run.seed:2d} dissolved {run.dissolved}; "
            + "; ".join(
                f"{o.city} {o.opened}: fifth {_mm(o.fifth_year())} "
                + " ".join(f"{y % 100:02d}:{_mm(o.year(y))}" for y in years)
                for o in run.offices
            )
        )


def _mm(cents: int | None) -> str:
    return "-" if cents is None else f"{cents / 100_000_000:+.1f}"


if __name__ == "__main__":
    main()
