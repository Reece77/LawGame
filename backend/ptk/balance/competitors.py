"""PT-M25's balance module (lane B): PT-M25 switched off, for the identity check (ADR PT-0027 1).

`off` empties data/competitors.yaml's data and drops balance.yaml's `competitors` section: every
hook PT-M25 added is then an exact no-op, so a game plays exactly as on `main` before PT-M25
(tests/fixtures/pt_m25_off_hashes.json: the state cache as recorded there).
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

from ptk.balance.game import PLAYER as PLAYER_ID
from ptk.balance.game import Game, start_game
from ptk.balance.seeds import at_most
from ptk.sim.competitors.config import CompetitorsData
from ptk.sim.data_models import Balance, GameData
from ptk.sim.state import GameState

if TYPE_CHECKING:
    from ptk.balance.report import Row, RunResult

OFF_FILE: Final = (
    Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "pt_m25_off_hashes.json"
)


def off(data: GameData, balance: Balance) -> tuple[GameData, Balance]:
    return (
        data.model_copy(update={"competitors": CompetitorsData()}),
        balance.model_copy(update={"competitors": None}),
    )


def off_hashes(job: tuple[str, int], turns: int | None = None) -> list[str]:
    """As `state_cache.run_hashes`, with PT-M25 off. PT-M30 (2026-12-13) is off too: its
    careers change every seed's results, and with both off the game is `main`'s before PT-M25
    exactly, so the fixture is never re-recorded (as the US-only guard, the product manager's
    decision for PT-M30)."""
    from ptk.balance import state_cache as m30
    from ptk.balance.careers import off as careers_off
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats

    name, seed = job
    turns = m30.TURNS if turns is None else turns
    data, balance = off(*careers_off(*m30.loaded()))
    game = start_game(data, balance, seed, SCENARIO)
    script = m30.strategy(name)
    digester = m30.Digester()
    out: list[str] = []
    while game.state.turn < turns and not game.state.ended:
        if name != "do_nothing":
            fill_seats(game)
        script(game)
        game.turn()
        out.append(m30.month_digest(digester, game))
    return out


def off_recorded() -> dict[str, list[str]]:
    recorded: dict[str, list[str]] = json.loads(Path(OFF_FILE).read_text())
    return recorded


# --- The `centre` and `outsource` strategies (PT-M25 sub-task 5) -------------------------------

CENTRE_YM: Final = (2011, 1)  # the brief: steady builds its own low-cost centre in 2011
CENTRE_CITY: Final = "belfast"  # Allen & Overy's Belfast centre opened in 2011 (dossier s3.6)
OUTSOURCE_TO: Final = "epiq"  # an ALSP taking document review from the same year
MIN_EXPOSED: Final = 0.3  # a matter goes out when this share of its kind's tasks is exposed


def _send_out(g: Game, provider: str) -> None:
    """Send each open matter whose kind is mostly exposed work to the provider (the first
    refusal, a full centre, ends the month's sending)."""
    from ptk.sim.competitors.actions import OutsourceMatter
    from ptk.sim.competitors.outsourcing import exposed_share, exposed_tasks
    from ptk.sim.interfaces import kind_task_mix

    exposed = exposed_tasks(g.data, g.balance)
    for m in g.state.market.open_matters(PLAYER_ID):
        if m.pro_bono or m.provider is not None or not m.team:
            continue
        if exposed_share(kind_task_mix(m.kind, g.data), exposed) < MIN_EXPOSED:
            continue
        if not g.act(OutsourceMatter(g.founder_id, m.id, provider)):
            return


def centre(g: Game) -> None:
    """steady, building its own centre in Belfast from January 2011 (once the bank is quiet)
    and sending its exposed matters there while the centre has room."""
    from ptk.balance import moves as mv
    from ptk.balance.strategies import steady
    from ptk.sim.competitors.actions import OpenCentre
    from ptk.sim.competitors.outsourcing import CENTRE

    if g.ym >= CENTRE_YM and g.state.competitors.centre(PLAYER_ID) is None and mv.bank_quiet(g):
        g.act(OpenCentre(g.founder_id, CENTRE_CITY))
    if g.state.competitors.centre(PLAYER_ID) is not None:
        _send_out(g, CENTRE)
    steady(g)


def outsource(g: Game) -> None:
    """steady, sending its exposed matters to an ALSP from January 2011."""
    from ptk.balance.strategies import steady

    if g.ym >= CENTRE_YM:
        _send_out(g, OUTSOURCE_TO)
    steady(g)


def europe_2025(g: Game) -> None:
    """PT-M20's `europe` script played to December 2025: T23's Big Four reading in 2020 and
    2025 needs a firm with European clients after 2015 (the 30-year runs are US firms)."""
    from ptk.balance.europe import europe

    europe(g)


# --- Readings (T23; PT-M25's criteria) ---------------------------------------------------------

EUROPE: Final = ("uk", "france", "germany", "benelux")  # tunable-exempt: T23's European regions
READ_YEARS: Final = (2015, 2020, 2025)  # tunable-exempt: T23's years (2015, 2025) and between
EUROPE_LONG: Final = "europe-2025"  # T23's Big Four reading after 2015 (report.run_all)
EUROPE_LONG_TURNS: Final = 252  # tunable-exempt: January 2005 to December 2025
# The nightly's PT-M25 runs (report.VARIANT_RUNS and run_all); none of them enters T8's pool,
# which reads every other standard run (main's measure)
PT_M25_RUNS: Final = ("outsource", "centre", EUROPE_LONG)
COMPETITOR_VARIANTS: Final = {"centre": centre, "outsource": outsource, EUROPE_LONG: europe_2025}


@dataclass(frozen=True, slots=True)
class CompetitorReading:
    year: int
    big_four_europe: float | None  # the arms' share of European clients' business-law fees
    alsp: float  # ALSPs' share of clients' outside spend in the market
    outsourced_tenths: int  # exposed hours providers and the own centre did in December
    outsourced_cents: int  # what they cost (the centre: its billed fees) in December
    junior_rate: float  # the firm's junior rate, cents an hour, for comparison


def big_four_europe(state: GameState, data: GameData, balance: Balance) -> float | None:
    """The arms' share of the European clients' fees (every practice, wallet-weighted): e^A
    over the panel's sum, with the law firms' live appeals; None without a European client."""
    from simcore.kernel import dmath

    from ptk.sim.competitors import bigfour
    from ptk.sim.matters.market import rival_appeal, wallets

    clients = [
        c for c in state.market.clients if c.city and bigfour.client_region(c, data) in EUROPE
    ]
    if not clients or not bigfour.arms_on(data, balance):
        return None
    shares = wallets(state.market.clients, data, balance)
    appeals = dict(state.rivals.appeals)
    ym = bigfour.ym_of(state)
    arms_fees = total = 0.0
    for c in clients:
        demand = state.geo.city_demand(c.city)
        if demand is None:
            continue
        arms = bigfour.allowed_seats(state, c, data)
        for i, p in enumerate(data.practice_keys):
            w = shares.wallet(c.id, i, demand)
            if w <= 0:
                continue
            law = sum(
                dmath.exp(appeals[k][i] if k in appeals else rival_appeal(k, p, data, balance))
                for k in c.panel
            )
            mine = sum(dmath.exp(bigfour.arm_appeal(a, p, ym, balance)) for a in arms)
            if law + mine > 0:
                arms_fees += w * mine / (law + mine)
                total += w
    return arms_fees / total if total > 0 else None


def reading(game: Game, year_read: int) -> CompetitorReading:
    from ptk.sim.competitors.market import alsp_take, year_frac
    from ptk.sim.competitors.outsourcing import junior_rate

    state, data, balance = game.state, game.data, game.balance
    year = year_frac(state)
    total = sum(p.demand_cents for p in data.practices)
    alsp = (
        sum(alsp_take(p.key, year, data, balance) * p.demand_cents for p in data.practices) / total
        if data.competitors.on
        else 0.0
    )
    out = state.competitors.outsourced
    return CompetitorReading(
        year=year_read,
        big_four_europe=big_four_europe(state, data, balance),
        alsp=alsp,
        outsourced_tenths=sum(o.tenths for o in out),
        outsourced_cents=sum(o.cost_cents for o in out),
        junior_rate=junior_rate(state, PLAYER_ID, data),
    )


def record(game: Game, readings: list[CompetitorReading]) -> list[CompetitorReading]:
    """December of each READ_YEARS year played."""
    if not game.months or game.months[-1].ym[1] != 12:  # tunable-exempt: December
        return readings
    year = game.months[-1].ym[0]
    if year not in READ_YEARS or any(r.year == year for r in readings):
        return readings
    return [*readings, reading(game, year)]


ALSP_BAND: Final = {2015: (0.015, 0.04), 2025: (0.04, 0.09)}  # T23 (approved 2026-12-08)
BIG_FOUR_BAND: Final = (0.03, 0.06)  # T23: the Big Four's share of business-law fees in Europe
CENTRE_SHARE: Final = 0.6  # the brief: `centre` best on no more than 60% of seeds
TRIAD: Final = ("steady", "outsource", "centre")  # the field `centre` is judged in


def competitor_rows(results: Sequence[RunResult]) -> list[Row]:
    """PT-M25's readings: T23 (ALSPs in 2015 and 2025; the Big Four in Europe in 2015, 2020 and
    2025, over the runs with European clients; each the median of runs, as T20 and T21 are),
    `centre` against steady and outsource (best on at most 60% of seeds, a gate), and the cost
    of exposed work (printed)."""
    from ptk.balance import report as rp

    rows: list[Row] = []
    readings = [(r, c) for r in results if r.difficulty == "standard" for c in r.competitors]
    for year, (lo, hi) in ALSP_BAND.items():
        vals = [c.alsp for _, c in readings if c.year == year]
        if not vals:
            continue
        mid = rp._med(vals)
        assert mid is not None
        rows.append(
            rp.Row(
                f"T23.alsp.{year}",
                f"ALSPs' share of outside spend, {year} (median)",
                f"{mid:.1%}" if mid is not None else "-",
                f"{lo:.1%}-{hi:.1%}",
                all(lo <= v <= hi for v in vals),
                gate=True,
                score=mid,
            )
        )
    lo, hi = BIG_FOUR_BAND
    for year in READ_YEARS:
        b4 = [c.big_four_europe for _, c in readings if c.year == year and c.big_four_europe]
        if not b4:
            continue
        mid = rp._med(b4)
        assert mid is not None
        rows.append(
            rp.Row(
                f"T23.big_four.{year}",
                f"Big Four's share of business-law fees in Europe, {year} (median of runs)",
                f"{mid:.1%} (runs {min(b4):.1%}-{max(b4):.1%}, {len(b4)})",
                f"{lo:.0%}-{hi:.0%}",
                lo <= mid <= hi,
                gate=True,
                score=mid,
            )
        )
    field = [r for r in results if r.difficulty == "standard" and r.strategy in TRIAD]
    if any(r.strategy == "centre" for r in field):
        wins: Counter[str] = Counter()
        seeds = sorted({r.seed for r in field})
        for seed in seeds:
            ranked = sorted((r for r in field if r.seed == seed), key=lambda r: -r.score)
            if len(ranked) > 1 and ranked[0].score > ranked[1].score:
                wins[ranked[0].strategy] += 1
        limit = at_most(CENTRE_SHARE, len(seeds))
        rows.append(
            rp.Row(
                "PT-M25.centre",
                "centre best among steady, outsource, centre (seeds)",
                ", ".join(f"{s} {k}" for s, k in wins.most_common()) or "-",
                f"centre <= {limit}/{len(seeds)}",
                wins["centre"] <= limit,
                gate=True,
            )
        )
    for name in ("outsource", "centre"):
        cost = [c for r, c in readings if r.strategy == name and c.outsourced_tenths > 0]
        if cost:
            per_hour = [
                c.outsourced_cents / (c.outsourced_tenths / 10) / c.junior_rate for c in cost
            ]
            rows.append(
                rp.Row(
                    f"PT-M25.cost.{name}",
                    f"{name}: exposed work's price an hour / the junior rate (median)",
                    f"{rp._med(per_hour):.0%}",
                    "printed (below 100%: cheaper)",
                    None,
                )
            )
    return rows
