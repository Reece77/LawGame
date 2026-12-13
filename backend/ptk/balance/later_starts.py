"""PT-M29's readings for the starts after 2005 (`uv run python -m ptk.balance.later_starts
<reading> --seeds 1-40`; ADR PT-0030).

**Survival** (`survival`; sub-task 3): the `steady` script plays a later start from its founding
month on standard difficulty, and the start passes when the firm has not dissolved by its 36th
month (December 2012 for a January 2010 founding) on 80-95% of seeds 1-40 (T5's measure from
the founding month). Each start is built as `create_save` builds it.

**The world** (`world`; acceptance criterion 1): a later start's world in its founding month
against a 2005 game's in the same month on the same seed (every real rival's trailing revenue,
status and history records, and the macro indices), then T11's measure (`report.rival_check`) on
the later start played by `steady` to December 2025 (2009, 2015, 2020 and 2025; top 10 at 2025).
"""

from __future__ import annotations

import argparse
import time
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from typing import Final

from simcore.kernel.calendar import turn_to_ym, ym_to_turn

from ptk.balance.game import Game, is_associate, start_game
from ptk.balance.report import T11_LONG_YEARS, RivalCheck, _loaded, rival_check
from ptk.balance.seats import fill_seats
from ptk.balance.seeds import SEEDS, at_least, at_most
from ptk.balance.strategies import steady
from ptk.sim.data_models import Balance, GameData
from ptk.sim.ledger import apply_entries
from ptk.sim.macro import level
from ptk.sim.macro_seed import world_data
from ptk.sim.modes.world import ModeSpec
from ptk.sim.modes.world import start_game as start_game_in_mode
from ptk.sim.state import GameState

START: Final = "ny_2010_boutique"
SURVIVE_MONTHS: Final = 36  # T5's three years, from the founding month (the brief)
SURVIVE_BAND: Final = (0.80, 0.95)  # the brief: survives on 80-95% of seeds 1-40
WORLD_UNTIL: Final = (2025, 12)  # T11's history to 2025 (the brief's printout)


def start_later(
    data: GameData,
    balance: Balance,
    seed: int,
    scenario: str = START,
    difficulty: str = "standard",
) -> Game:
    """A later start as `create_save` makes it (`modes.world.start_game`), held in memory."""
    made = start_game_in_mode(
        name="balance",
        firm_name="Balance LLP",
        master_seed=seed,
        spec=ModeSpec(scenario),
        difficulty=difficulty,
        data=data,
        balance=balance,
    )
    game = Game(
        world_data(data, balance, seed),
        balance,
        made.state,
        dict(apply_entries({}, made.ledger_entries)),
    )
    game._associates = frozenset(p.id for p in game.lawyers() if is_associate(p.level))
    return game


def _steady(g: Game) -> None:
    fill_seats(g)
    steady(g)
    g.turn()


@dataclass(frozen=True, slots=True)
class Survival:
    seed: int
    difficulty: str
    alive: bool  # not dissolved by the founding's 36th month end
    months: int  # months played
    lawyers: int  # at the end
    cash_cents: int
    revolver_cents: int
    revenue_12m_cents: int
    seconds: float


def survival_seed(
    seed: int, scenario: str = START, difficulty: str = "standard", data_dir: str = "data"
) -> Survival:
    started = time.perf_counter()
    data, balance = _loaded(data_dir)
    g = start_later(data, balance, seed, scenario, difficulty)
    until = g.state.turn + SURVIVE_MONTHS
    while g.state.turn < until and not g.state.ended:
        _steady(g)
    last = g.months[-1] if g.months else None
    return Survival(
        seed=seed,
        difficulty=difficulty,
        alive=g.state.save_meta.game_state != "dissolved",
        months=len(g.months),
        lawyers=len(g.lawyers()),
        cash_cents=g.cash,
        revolver_cents=last.revolver_cents if last else 0,
        revenue_12m_cents=last.revenue_12m_cents if last else 0,
        seconds=time.perf_counter() - started,
    )


def survival(
    seeds: Sequence[int] = SEEDS,
    scenario: str = START,
    difficulty: str = "standard",
    workers: int = 4,
) -> list[Survival]:
    with ProcessPoolExecutor(workers) as pool:
        futures = [pool.submit(survival_seed, s, scenario, difficulty) for s in seeds]
        return [f.result() for f in futures]


def survival_gate(rows: Sequence[Survival]) -> tuple[int, int, int]:
    """(alive, the band's lowest, its highest) in seeds."""
    n = len(rows)
    return (
        sum(r.alive for r in rows),
        at_least(SURVIVE_BAND[0], n),
        at_most(SURVIVE_BAND[1], n),
    )


def print_survival(rows: Sequence[Survival], scenario: str = START) -> bool:
    alive, lo, hi = survival_gate(rows)
    n = len(rows)
    print(
        f"{scenario}: {alive} of {n} seeds alive at month {SURVIVE_MONTHS} "
        f"({alive / n:.0%}; band {lo}-{hi} seeds, {SURVIVE_BAND[0]:.0%}-{SURVIVE_BAND[1]:.0%})"
    )
    dead = [r.seed for r in rows if not r.alive]
    print(f"  dissolved: seeds {dead}")
    alive_rows = [r for r in rows if r.alive]
    if alive_rows:
        lawyers = sorted(r.lawyers for r in alive_rows)
        revenue = sorted(r.revenue_12m_cents for r in alive_rows)
        print(
            f"  alive: median lawyers {lawyers[len(lawyers) // 2]}, median trailing revenue "
            f"${revenue[len(revenue) // 2] / 1e8:.1f}M"
        )
    return lo <= alive <= hi


# --- The world against a 2005 game (acceptance criterion 1) ---------------------------------


@dataclass(frozen=True, slots=True)
class WorldCompare:
    seed: int
    rivals: int  # real rivals compared
    worst_gap: float  # largest relative difference in trailing revenue at the founding
    status_diffs: int  # rivals whose status differs
    history_diffs: int  # rivals whose year records to 2009 differ
    macro_equal: bool  # the macro indices in the founding month are the same
    t11: RivalCheck | None  # T11 on the later start played to December 2025


def _rivals(state: GameState) -> dict[str, tuple[int, str, tuple[tuple[int, int], ...]]]:
    """Each real rival's trailing 12 months' fees, status and year records."""
    return {
        f.key: (sum(f.revenue), f.status, tuple((h.year, h.revenue_cents) for h in f.history))
        for f in state.rivals.firms
        if f.kind == "real"
    }


def _macro(data: GameData, ym: tuple[int, int]) -> tuple[tuple[str, float], ...]:
    series = sorted({k for p in data.macro.points for k in p.values})
    return tuple((s, level(data.macro, s, ym)) for s in series)


def world_seed(seed: int, played: bool = True, data_dir: str = "data") -> WorldCompare:
    data, balance = _loaded(data_dir)
    later = start_later(data, balance, seed)
    turn = later.state.turn
    game = start_game(data, balance, seed)
    while game.state.turn < turn and not game.state.ended:
        _steady(game)
    mine, theirs = _rivals(later.state), _rivals(game.state)
    keys = sorted(set(mine) & set(theirs))
    gaps = [abs(mine[k][0] / theirs[k][0] - 1) for k in keys if theirs[k][0]]
    start = later.state.save_meta.start_ym
    months = [turn_to_ym(t, start) for t in range(turn + 1)]  # the macro history to the founding
    macro = all(_macro(later.data, m) == _macro(game.data, m) for m in months)
    t11 = None
    if played:
        until = ym_to_turn(*WORLD_UNTIL, start) + 1
        while later.state.turn < until and not later.state.ended:
            _steady(later)
        if later.state.turn >= until:
            t11 = rival_check(later.state, data, balance, T11_LONG_YEARS)
    return WorldCompare(
        seed=seed,
        rivals=len(keys),
        worst_gap=max(gaps, default=0.0),
        status_diffs=sum(mine[k][1] != theirs[k][1] for k in keys),
        history_diffs=sum(mine[k][2] != theirs[k][2] for k in keys),
        macro_equal=macro and set(mine) == set(theirs),
        t11=t11,
    )


def world(
    seeds: Sequence[int] = SEEDS, played: bool = True, workers: int = 4
) -> list[WorldCompare]:
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(world_seed, seeds, [played] * len(seeds)))


def print_world(rows: Sequence[WorldCompare]) -> None:
    print("The 2010 start's world in January 2010 against a 2005 game's (steady), same seed:")
    for r in rows:
        t11 = (
            "-"
            if r.t11 is None
            else f"worst {r.t11.worst_gap:.1%}, misses {r.t11.misses}, top-10 kept {r.t11.kept}"
        )
        print(
            f"  seed {r.seed:2d}: {r.rivals} real rivals, worst revenue gap {r.worst_gap:.2%}, "
            f"status diffs {r.status_diffs}, history diffs {r.history_diffs}, "
            f"macro equal {r.macro_equal}; T11 to 2025: {t11}"
        )


def _seeds(text: str) -> list[int]:
    lo, _, hi = text.partition("-")
    return list(range(int(lo), int(hi or lo) + 1))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reading", choices=("survival", "world"))
    parser.add_argument("--seeds", default="1-40")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--difficulty", default="standard")
    parser.add_argument("--no-play", action="store_true", help="world: skip T11 to 2025")
    args = parser.parse_args()
    seeds = _seeds(args.seeds)
    if args.reading == "survival":
        print_survival(survival(seeds, START, args.difficulty, args.workers))
    else:
        print_world(world(seeds, not args.no_play, args.workers))


if __name__ == "__main__":
    main()
