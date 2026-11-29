"""PT-M19's T19 readings (the product manager's decision, 2026-11-29; docs/balance-targets.md
T19): sterling's falls in 2008 and 2016 move a London firm's US-dollar PEP by about London's
share of profit times the pound's move (docs/research/world-framework.md s3).

`fx_run(seed)` plays PT-M11's `london-lift` (steady, and a ten-lawyer London team lifted in
January 2007) to June 2017 and keeps, each month, the firm's profit in US dollars, the London
office's profit in sterling (its income and expense lines' own amounts) and in dollars.

For each episode (the pound's fall from July 2008, from July 2016):

- `share`: London's share of the firm's dollar profit over the twelve months before;
- `effect`: the pound's effect on the firm's dollar profit over the twelve months from the
  start: London's sterling profit at each month's rate less the same at the month before the
  episode's rate, over the firm's dollar profit in those months (the translation effect PEP
  takes, partners being unchanged);
- `expected`: `share` times the pound's average change over the same twelve months against
  the month before the episode (`fx_history.yaml`), so effect and expected compare like with
  like;
- `ratio`: `effect / expected`.

The band (on seeds 1-40, each episode): the effect is negative on at least 90% of the seeds
read; the median ratio is 0.8-1.2; London's median share of profit before the episode is
printed and must be at least 20% (a London-heavy firm).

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
EPISODES: Final = {"2008": (2008, 7), "2016": (2016, 7)}  # the pound's falls, dossier s1.2
NEGATIVE_SHARE: Final = 0.90  # T19: the effect is negative on at least this share of seeds
RATIO_BAND: Final = (0.8, 1.2)  # T19: the median of effect / expected
HEAVY_SHARE: Final = 0.20  # T19: London's median share of profit before the episode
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
    history = data.fx  # fx_history.yaml's months (2008 and 2016 are history in every save)
    by = {m.ym: m for m in months}
    out: list[Reading] = []
    for name, start in EPISODES.items():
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
        base = history.average(CURRENCY, ym(s - 1))
        change = (
            sum(
                (history.average(CURRENCY, ym(k)) / base - 1 for k in range(s, s + WINDOW)),
                Fraction(0),
            )
            / WINDOW
        )
        out.append(Reading(seed, name, share, float(moved) / firm_after, share * float(change)))
    return out


def _one(seed: int) -> list[Reading]:
    return readings(seed, fx_run(seed))


def run(seeds: Iterable[int], workers: int | None = None) -> list[Reading]:
    with ProcessPoolExecutor(workers) as pool:
        return [r for rs in pool.map(_one, list(seeds)) for r in rs]


@dataclass(frozen=True, slots=True)
class Verdict:
    episode: str
    seeds: int
    negative: int
    median_share: float
    median_ratio: float
    pound_change: float  # the pound's average change over the window

    @property
    def passes(self) -> bool:
        lo, hi = RATIO_BAND
        return (
            self.seeds > 0
            and self.negative >= NEGATIVE_SHARE * self.seeds
            and lo <= self.median_ratio <= hi
            and self.median_share >= HEAVY_SHARE
        )


def verdicts(rs: list[Reading]) -> list[Verdict]:
    data, _ = loaded()
    out: list[Verdict] = []
    for name, start in EPISODES.items():
        mine = [r for r in rs if r.episode == name]
        ratios = [r.ratio for r in mine if r.ratio is not None]
        s = start[0] * 12 + start[1] - 1
        base = data.fx.average(CURRENCY, ((s - 1) // 12, (s - 1) % 12 + 1))
        change = (
            sum(
                (
                    data.fx.average(CURRENCY, (k // 12, k % 12 + 1)) / base - 1
                    for k in range(s, s + WINDOW)
                ),
                Fraction(0),
            )
            / WINDOW
        )
        out.append(
            Verdict(
                name,
                len(mine),
                sum(1 for r in mine if r.effect < 0),
                statistics.median(r.share for r in mine) if mine else 0.0,
                statistics.median(ratios) if ratios else float("nan"),
                float(change),
            )
        )
    return out


def report(rs: list[Reading]) -> str:
    lines = ["seed  episode  share   effect   expected  ratio"]
    for r in sorted(rs, key=lambda r: (r.episode, r.seed)):
        ratio = f"{r.ratio:5.2f}" if r.ratio is not None else "  -  "
        lines.append(
            f"{r.seed:4d}  {r.episode:7s}  {r.share:6.1%}  {r.effect:7.2%}  {r.expected:7.2%}"
            f"  {ratio}"
        )
    lo, hi = RATIO_BAND
    for v in verdicts(rs):
        lines.append(
            f"T19.{v.episode}: pound {v.pound_change:+.1%} on average over the window; seeds "
            f"{v.seeds}, effect negative on {v.negative} ({v.negative / max(v.seeds, 1):.0%}, "
            f"band >= {NEGATIVE_SHARE:.0%}); median ratio {v.median_ratio:.2f} (band "
            f"{lo}-{hi}); London's median share before {v.median_share:.1%} (>= "
            f"{HEAVY_SHARE:.0%}): {'PASS' if v.passes else 'MISS'}"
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
