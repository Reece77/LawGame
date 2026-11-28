"""PT-M19's T19 readings (proposed for the product manager's approval): sterling's falls in
2008 and 2016 move a London firm's US-dollar PEP in the direction and rough size the dossier
gives (docs/research/world-framework.md s3: about the London share of profit times the
pound's fall).

`fx_run(seed)` plays PT-M11's `london-lift` (steady, and a ten-lawyer London team lifted in
January 2007) to June 2017 and keeps, each month, the firm's profit in US dollars, the London
office's profit in sterling (its income and expense lines' own amounts) and in dollars.

For each episode (the pound's fall from July 2008, from July 2016):

- `share`: London's share of the firm's dollar profit over the twelve months before;
- `effect`: the pound's effect on the firm's dollar profit over the twelve months from the
  start: London's sterling profit at each month's rate less the same at the month before the
  episode's rate, over the firm's dollar profit in those months (the translation effect PEP
  takes, partners being unchanged);
- `expected`: `share` times the dossier's fall (-28.8% in 2008, -15.1% in 2016);
- `ratio`: `effect / expected`.

`python -m ptk.balance.fx_target --seeds 1-40` prints every seed and the medians.
"""

from __future__ import annotations

import argparse
import statistics
from collections.abc import Iterable, Mapping
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, fields
from fractions import Fraction
from typing import Final

from ptk.balance.game import Game, start_game
from ptk.balance.offices import CITY, OfficeGame, london_lift
from ptk.balance.state_cache import loaded
from ptk.sim.geo.offices import firm_profit, office_pnl
from ptk.sim.ledger import LedgerEntry, line_office
from ptk.sim.macro_seed import world_data

UNTIL: Final = (2017, 6)
EPISODES: Final = {"2008": ((2008, 7), -0.288), "2016": ((2016, 7), -0.151)}  # dossier s1.2
WINDOW: Final = 12  # months before (the share) and from the start (the effect)
CURRENCY: Final = "GBP"


@dataclass(frozen=True, slots=True)
class FxMonth:
    ym: tuple[int, int]
    firm_cents: int  # the firm's profit, US dollars as posted
    london_cents: int  # the London office's profit, US dollars as posted
    london_local: int  # the London office's profit, pence


@dataclass(frozen=True, slots=True)
class Reading:
    seed: int
    episode: str
    share: float
    effect: float
    expected: float

    @property
    def ratio(self) -> float | None:
        return self.effect / self.expected if self.expected else None


def _local(entries: Iterable[LedgerEntry], office_id: int, types: Mapping[str, str]) -> int:
    return -sum(
        ln.amount
        for e in entries
        if e.entity_id == 1
        for ln in e.lines
        if ln.currency == CURRENCY
        and line_office(ln) == office_id
        and types.get(ln.account) in ("income", "expense")
    )


def fx_run(seed: int) -> list[FxMonth]:
    data, balance = loaded()
    base = start_game(data, balance, seed)
    g = OfficeGame(**{f.name: getattr(base, f.name) for f in fields(Game)})
    types = {a.code: a.type for a in data.accounts}
    months: list[FxMonth] = []
    while not g.state.ended and g.ym <= UNTIL:
        london_lift(g)
        g.entries = [e for e in g.entries if e.turn == g.state.turn]
        ym = g.ym
        g.turn()
        oid = next((o.id for o in g.state.geo.firm_offices(1) if o.city == CITY), None)
        months.append(
            FxMonth(
                ym,
                firm_profit(g.entries, 1, g.data),
                office_pnl(g.entries, 1, g.data).get(oid, 0) if oid else 0,
                _local(g.entries, oid, types) if oid else 0,
            )
        )
        g.entries = []
    return months


def readings(seed: int, months: list[FxMonth]) -> list[Reading]:
    data, balance = loaded()
    fx = world_data(data, balance, seed).fx
    by = {m.ym: m for m in months}
    out: list[Reading] = []
    for name, (start, fall) in EPISODES.items():
        s = start[0] * 12 + start[1] - 1

        def ym(k: int) -> tuple[int, int]:
            return (k // 12, k % 12 + 1)

        before = [by.get(ym(k)) for k in range(s - WINDOW, s)]
        after = [by.get(ym(k)) for k in range(s, s + WINDOW)]
        if any(m is None for m in before + after):
            continue  # the firm did not play the window (dissolved)
        firm_before = sum(m.firm_cents for m in before if m)
        firm_after = sum(m.firm_cents for m in after if m)
        if firm_before <= 0 or firm_after <= 0:
            continue
        share = sum(m.london_cents for m in before if m) / firm_before
        pre = fx.average(CURRENCY, ym(s - 1))
        moved = sum(
            Fraction(m.london_local) * (fx.average(CURRENCY, m.ym) - pre) for m in after if m
        )
        out.append(Reading(seed, name, share, float(moved) / firm_after, share * fall))
    return out


def _one(seed: int) -> list[Reading]:
    return readings(seed, fx_run(seed))


def run(seeds: Iterable[int], workers: int | None = None) -> list[Reading]:
    with ProcessPoolExecutor(workers) as pool:
        return [r for rs in pool.map(_one, list(seeds)) for r in rs]


def report(rs: list[Reading]) -> str:
    lines = ["seed  episode  share   effect   expected  ratio"]
    for r in sorted(rs, key=lambda r: (r.episode, r.seed)):
        ratio = f"{r.ratio:5.2f}" if r.ratio is not None else "  -  "
        lines.append(
            f"{r.seed:4d}  {r.episode:7s}  {r.share:6.1%}  {r.effect:7.2%}  {r.expected:7.2%}"
            f"  {ratio}"
        )
    for name in EPISODES:
        mine = [r for r in rs if r.episode == name]
        ratios = [r.ratio for r in mine if r.ratio is not None]
        if not mine:
            continue
        down = sum(1 for r in mine if r.effect < 0)
        lines.append(
            f"T19.{name}: seeds {len(mine)}, effect negative on {down}, median share "
            f"{statistics.median(r.share for r in mine):.1%}, median effect "
            f"{statistics.median(r.effect for r in mine):.2%}, median ratio "
            f"{statistics.median(ratios) if ratios else float('nan'):.2f}"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", default="1-40")
    args = parser.parse_args()
    lo, _, hi = args.seeds.partition("-")
    seeds = range(int(lo), int(hi or lo) + 1)
    print(report(run(seeds)))


if __name__ == "__main__":
    main()
