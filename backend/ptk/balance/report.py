"""Playing the strategies and checking docs/balance-targets.md (PT-M7).

Ported from backend/tst/balance/report.py @ 121d318a (Tech Startup Tycoon) as a framework:
`play` runs one strategy on one seed and keeps only plain numbers (`RunResult`), so runs can go
to worker processes; `evaluate` turns a set of results into one row per target; `table` prints
them with TST's verdicts and known misses. Changed: Partner Track's targets T1-T12 and their
measures (each defined in docs/balance-targets.md's "Measures"), its strategies and variants.
"""

from __future__ import annotations

import time
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from functools import cache
from pathlib import Path
from statistics import median
from typing import Final

from simcore.kernel.calendar import ym_to_turn

from ptk.balance.ai_era import AI_ERA, AiEraReading, read_seed
from ptk.balance.capital import SCRIPTS as CAPITAL_SCRIPTS
from ptk.balance.capital import CapitalRun, capital_rows, capital_run
from ptk.balance.careers import LONG_RUN as CAREERS_LONG_RUN
from ptk.balance.careers import PROGRAMME_FROM_TURN, NewWork, t25_gated, t25_rows, t25_score
from ptk.balance.careers import PROGRAMME_RUN as CAREERS_PROGRAMME_RUN
from ptk.balance.careers import Reading as CareerReading
from ptk.balance.careers import reading_of as careers_reading
from ptk.balance.cases import CasesRun, read_cases
from ptk.balance.cases import report_rows as case_report_rows
from ptk.balance.competitors import (
    EUROPE_LONG,
    EUROPE_LONG_TURNS,
    PT_M25_RUNS,
    CompetitorReading,
    competitor_rows,
)
from ptk.balance.competitors import record as record_competitors
from ptk.balance.europe import europe_rows
from ptk.balance.funded import SCRIPTS as FUNDED_SCRIPTS
from ptk.balance.funded import FundedRun, funded_rows, funded_run
from ptk.balance.game import PLAYER, Game, Month, start_game
from ptk.balance.global_targets import T20_RATIO, T21_SHARE, WorldReading, world_reading
from ptk.balance.global_targets import YEARS as WORLD_YEARS
from ptk.balance.known_misses import known_miss, verdict
from ptk.balance.seats import fill_seats
from ptk.balance.seeds import SEEDS, at_least, at_most
from ptk.balance.strategies import PLAYABLE, STRATEGIES
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData
from ptk.sim.state import GameState

# SEEDS: ptk.balance.seeds (PT-M18: seeds 1-40, thresholds as shares of seeds)
TURNS: Final = 132  # January 2005 to December 2015
SCENARIO: Final = "biglaw_spinout"
FINAL_YEAR: Final = 2015  # "year 11"
YEAR_5: Final = 2009
DIFFICULTY_RUNS: Final = (("steady", "easy"), ("steady", "hard"))  # T5
# T9, T8; PT-M12: the specialist and full-service strategies (ptk/balance/practices.py)
VARIANT_RUNS: Final = (
    "lateral-rocket-heeded",
    "restructuring",
    "specialist",
    "full-service",
    "europe",  # PT-M20: Brussels in 2008, Paris in 2012 (ptk/balance/europe.py)
    "outsource",  # PT-M25: T23's field and the centre gate (ptk/balance/competitors.py)
    "centre",
)
# PT-M10: steady played to December 2034 (360 turns): T11 at 2020 and 2025, the 2020 shock,
# and the 30-year steady run printed for information (PT-M18 sets 30-year targets)
LONG_RUN: Final = "steady-30y"
LONG_TURNS: Final = 360
# PT-M18 (T17): every strategy to December 2034, judged as T2 at year 30
LONG_STRATEGIES: Final = tuple(f"{s}-30y" for s in STRATEGIES)
T15_YEARS: Final = (2025, 2034)  # T15: rivals' growth after history's pin
T15_EACH: Final = (-0.004, 0.183)  # tunable-exempt: history's 10-year range, 2005-2025 paths
T15_MEDIAN: Final = (0.036, 0.092)  # tunable-exempt: history's 20-year p10-p90 (43 firms)
T16_MEDIAN: Final = (0.0, 4.0)  # tunable-exempt: collapses a decade (history: 4 of 43, 0 of 38)
T16_ANY_SHARE: Final = 0.2  # tunable-exempt: at least one collapse on 20% of seeds
T17_SHARE: Final = 0.6  # tunable-exempt: T2's share, at year 30
T18_SAVING: Final = (0.40, 0.70)  # tunable-exempt: T18 (a), PT-M14 criterion 2's band
T18_RESTORED: Final = 0.5  # tunable-exempt: T18 (b), PT-M14 criterion 4's "at least half"
T11_YEARS: Final = (2009, 2015)  # the 132-turn runs' checkpoints (top 10 at 2015)
T11_LONG_YEARS: Final = (2009, 2015, 2020, 2025)  # the long runs' (top 10 at 2025)
SHOCK_BAND: Final = (-0.30, -0.10)  # 2020 Q2 against Q1, a corporate-heavy firm
CLASS_YEAR: Final = 2006  # T6: the first September class a 2005 start can hire
TRANSACTIONAL: Final = ("corporate_ma", "private_equity", "capital_markets", "banking_finance")
T8_MIN_LAWYERS: Final = (
    10  # T8 restructuring: firms this large in December 2008 (Reece, 2026-11-22)
)
CENTS: Final = 100
# PT-M18 (CLAUDE.md 12.1): the targets' counts of seeds as shares (docs/balance-targets.md)
T1_SHARE: Final = 0.9  # tunable-exempt: T1, do-nothing fails on at least 9 of 10
T2_SHARE: Final = 0.6  # tunable-exempt: T2, no strategy best on more than 6 of 10
T9_ROCKET: Final = (0.3, 0.6)  # tunable-exempt: T9, the rocket dissolves on 3-6 of 10
T9_HEEDED: Final = 0.1  # tunable-exempt: T9, the heeded rocket on at most 1 of 10
MILLION: Final = 1_000_000 * CENTS


@dataclass(frozen=True, slots=True)
class RivalCheck:
    """T11 on one run's rivals: the worst gap to the pinned path, misses, the top 10 kept."""

    worst_gap: float
    misses: int
    kept: int


@dataclass(frozen=True, slots=True)
class RunResult:
    strategy: str
    seed: int
    difficulty: str
    turns: int
    seconds: float
    game_state: str
    ended_turn: int | None
    months: tuple[Month, ...]
    class_size: int  # T6: the CLASS_YEAR September class
    class_equity: int  # ... of them equity partners at the end
    rivals: RivalCheck | None
    refused: dict[str, int] = field(default_factory=dict)
    # PT-M18 (T15, T16; the long runs only): real rivals' revenue growth a year, 2025-2034, and
    # collapses over 2026-2034 among the real rivals active in December 2025 (and their count)
    rival_growth: tuple[float, ...] = ()
    rival_collapses: int = 0
    rivals_2025: int = 0
    ai_era: AiEraReading | None = None  # PT-M18 (T18): an `ai-era` pseudo-run's reading
    # PT-M24: a `capital:<script>` pseudo-run's reading (ptk.balance.capital), long runs only
    capital: CapitalRun | None = None
    # PT-M26: a `funded:<script>` pseudo-run's reading (ptk.balance.funded), long runs only
    funded: FundedRun | None = None
    # PT-M30 (T25): careers' reading (ptk.balance.careers): steady's 30-year and 132-month
    # runs, and the `careers:alumni` pseudo-run
    careers: CareerReading | None = None
    # PT-M23 (item 3; the long runs only): each free-play rival merger 2026-2034, True when the
    # target's region differs from the buyer's
    free_mergers: tuple[bool, ...] = ()
    # PT-M23 (T20, T21): the world's readings in December 2015 and 2025, where played
    world: tuple[WorldReading, ...] = ()
    # PT-M25 (T23): the competitors' readings each December of competitors.READ_YEARS played
    competitors: tuple[CompetitorReading, ...] = ()
    # PT-M27 (work item 2; the long runs only): rivals' outside capital 2026-2034, by route:
    # ((route, rival-Januaries its partners owned it with the route open, deals), ...)
    rival_capital: tuple[tuple[str, int, int], ...] = ()
    # PT-M30a (the long runs only): every case file at the end, for T26 and the judges' check
    cases: CasesRun | None = None

    @property
    def dissolved(self) -> bool:
        return self.game_state == "dissolved"

    def december(self, year: int) -> Month | None:
        return next((m for m in self.months if m.ym == (year, 12)), None)

    def year_revenue(self, year: int) -> int:
        return sum(m.revenue_cents for m in self.months if m.ym[0] == year)

    def year_practice_revenue(self, year: int) -> Counter[str]:
        out: Counter[str] = Counter()
        for m in self.months:
            if m.ym[0] == year:
                for practice, cents in m.practice_revenue:
                    out[practice] += cents
        return out

    @property
    def score_30y(self) -> float:
        """T17: T2's score to year 30 (the founding partner's allocations 2005-2034; 0 for a
        firm that dissolved)."""
        if self.dissolved or self.december(2034) is None:
            return 0.0
        return float(sum(m.founder_comp_cents for m in self.months))

    @property
    def score(self) -> float:
        """T2's score at year 11: what the founding partner (the player's partner) was
        allocated over 2005-2015 (TST's founder value, for a partnership); 0 for a firm that
        dissolved."""
        if self.dissolved or self.december(FINAL_YEAR) is None:
            return 0.0
        return float(sum(m.founder_comp_cents for m in self.months))


@cache
def _loaded(data_dir: str) -> tuple[GameData, Balance]:
    path = Path(data_dir)
    return load_game_data(path), load_balance(path)


def play(
    strategy: str,
    seed: int,
    turns: int = TURNS,
    difficulty: str = "standard",
    data_dir: str = "data",
) -> RunResult:
    """One strategy on one seed. Picklable arguments and result (worker processes)."""
    started = time.perf_counter()
    data, balance = _loaded(data_dir)
    game = start_game(data, balance, seed, SCENARIO, difficulty)
    script = PLAYABLE[strategy]
    world: list[WorldReading] = []
    rivals_read: list[CompetitorReading] = []  # PT-M25
    work = _career_work(game, strategy, difficulty, turns)  # PT-M30 (T25)
    for _ in range(turns):
        if game.state.ended:
            break
        if strategy != "do_nothing":
            fill_seats(game)  # PT-M8: a sensible player fills seats as they open
        script(game)
        game.turn()
        world = _world(game, world)
        rivals_read = record_competitors(game, rivals_read)
        if work is not None:
            work.step(game)
    result = _result(game, strategy, seed, difficulty, turns, time.perf_counter() - started)
    careers = None if work is None else careers_reading(game, strategy, seed, work)
    return replace(result, world=tuple(world), competitors=tuple(rivals_read), careers=careers)


def _career_work(game: Game, strategy: str, difficulty: str, turns: int) -> NewWork | None:
    """PT-M30 (T25): steady's 30-year runs count new work from 2009; its 132-month runs from
    2013 (against the `careers:alumni` pseudo-run). None when careers are off."""
    if game.balance.careers is None or difficulty != "standard":
        return None
    if strategy == CAREERS_LONG_RUN and turns >= LONG_TURNS:
        return NewWork(game)
    if strategy == "steady" and turns == TURNS:
        return NewWork(game, PROGRAMME_FROM_TURN)
    return None


def play_careers(seed: int) -> RunResult:
    """PT-M30 (T25.programme): the `alumni` strategy (steady with a programme from 2010) to
    December 2015, its new work counted from 2013: a pseudo-run, judged in T25's rows only."""
    from ptk.balance.careers import readings as career_readings

    started = time.perf_counter()
    reading = career_readings("alumni", seed, TURNS, PROGRAMME_FROM_TURN)
    return RunResult(
        strategy=CAREERS_PROGRAMME_RUN,
        seed=seed,
        difficulty="standard",
        turns=TURNS,
        seconds=time.perf_counter() - started,
        game_state="reading",
        ended_turn=None,
        months=(),
        class_size=0,
        class_equity=0,
        rivals=None,
        careers=reading,
    )


def _world(game: Game, world: list[WorldReading]) -> list[WorldReading]:
    """PT-M23 (T20, T21): the December reading of each `global_targets.YEARS` year played."""
    last = game.months[-1] if game.months else None
    if last is None or last.ym[1] != 12 or last.ym[0] not in WORLD_YEARS:  # tunable-exempt
        return world
    if any(w.year == last.ym[0] for w in world):
        return world
    reading = world_reading(
        game.state, game.data, last.ym[0], last.revenue_12m_cents, last.pep_cents
    )
    return [*world, reading]


def _result(
    game: Game, strategy: str, seed: int, difficulty: str, turns: int, seconds: float
) -> RunResult:
    state = game.state
    klass = game.hired_classes.get(CLASS_YEAR, ())
    equity = sum(
        1
        for pid in klass
        if pid in state.staff_ids(PLAYER) and state.person(pid).level == "equity_partner"
    )
    long_rivals = _long_rivals(state) if turns >= LONG_TURNS and state.turn >= turns else ((), 0, 0)
    return RunResult(
        strategy=strategy,
        seed=seed,
        difficulty=difficulty,
        turns=turns,
        seconds=seconds,
        game_state=state.save_meta.game_state,
        ended_turn=state.save_meta.ended_turn,
        months=tuple(game.months),
        class_size=len(klass),
        class_equity=equity,
        rivals=(
            rival_check(
                state, game.data, game.balance, T11_LONG_YEARS if turns >= LONG_TURNS else T11_YEARS
            )
            if state.turn >= turns
            else None
        ),
        refused=dict(game.refused),
        rival_growth=long_rivals[0],
        rival_collapses=long_rivals[1],
        rivals_2025=long_rivals[2],
        free_mergers=free_mergers(state, game.data) if turns >= LONG_TURNS else (),
        rival_capital=rival_capital(state, game.data) if turns >= LONG_TURNS else (),
        cases=read_cases(state, game.data, game.balance, strategy, seed)
        if turns >= LONG_TURNS and game.balance.cases is not None
        else None,
    )


def rival_capital(state: GameState, data: GameData) -> tuple[tuple[str, int, int], ...]:
    """PT-M27 (work item 2, printed): each January 2026-2034, the rivals still their
    partners' whose home bar opened a route to outside capital, and the deals taken."""
    from ptk.sim.rivals.capital import route

    first, last = T15_YEARS[0] + 1, T15_YEARS[1]
    open_years: Counter[str] = Counter()
    deals: Counter[str] = Counter()
    for f in state.rivals.firms:
        for year in range(first, last + 1):
            t = ym_to_turn(year, 1, state.save_meta.start_ym)
            if f.founded_turn > t or (f.ended_turn is not None and f.ended_turn <= t):
                continue
            if f.capital_turn is not None and f.capital_turn < t:
                continue
            kind = route(data, f, (year, 1))
            if kind is None:
                continue
            open_years[kind] += 1
            deals[kind] += f.capital_turn == t
    return tuple((k, open_years[k], deals[k]) for k in sorted(open_years))


def free_mergers(state: GameState, data: GameData) -> tuple[bool, ...]:
    """PT-M23: rivals merged into another rival from January 2026 (free play), in order; True
    where the two headquarters' regions differ."""
    from ptk.sim.geo.cities import rival_region

    start = ym_to_turn(T15_YEARS[0] + 1, 1, (2005, 1))
    out = []
    for f in sorted(state.rivals.firms, key=lambda f: (f.ended_turn or 0, f.id)):
        if f.status != "merged" or f.ended_turn is None or f.ended_turn < start:
            continue
        buyer = state.rivals.by_key(f.successor or "")
        if buyer is not None:
            out.append(rival_region(data, buyer.hq) != rival_region(data, f.hq))
    return tuple(out)


def _long_rivals(state: GameState) -> tuple[tuple[float, ...], int, int]:
    """T15 and T16's readings of a long run's real rivals (PT-M18)."""
    first, last = T15_YEARS
    start_2026 = ym_to_turn(first + 1, 1, (2005, 1))
    growth: list[float] = []
    alive, collapsed = 0, 0
    for f in state.rivals.firms:
        if f.kind != "real":
            continue
        a = next((h.revenue_cents for h in f.history if h.year == first), None)
        b = next((h.revenue_cents for h in f.history if h.year == last), None)
        if a and b and a > 0:
            growth.append((b / a) ** (1 / (last - first)) - 1)
        if a is not None and (f.ended_turn is None or f.ended_turn >= start_2026):
            alive += 1
            collapsed += f.status in ("collapsed", "failed")  # a dissolution either way
    return tuple(growth), collapsed, alive


def rival_check(
    state: GameState,
    data: GameData,
    balance: Balance,
    years: Sequence[int] = T11_YEARS,
) -> RivalCheck:
    """T11 (PT-M5's measure): pinned rivals' FY revenue against history at each checkpoint
    year, and how many of history's top 10 by the last year's revenue are in the game's top 10
    (PT-M10: 2020 and 2025 too, on the long runs)."""
    band = balance.rivals.pin.band
    final = years[-1]
    ended = {
        e.firm: e.ym[0]
        for e in data.rivals.firms.events
        if e.kind in ("collapse", "absorbed", "merger")
    }
    ended |= {e.other: e.ym[0] for e in data.rivals.firms.events if e.kind == "merger" and e.other}

    def pinned(year: int) -> dict[str, int]:
        out = {}
        for f in data.rivals.firms.firms:
            if ended.get(f.key, 9999) <= year:
                continue
            point = next((p for p in f.path if p.year == year), None)
            if point and point.revenue_cents and point.src.startswith("rev S"):
                out[f.key] = point.revenue_cents
        return out

    worst, misses = 0.0, 0
    for year in years:
        for key, revenue in pinned(year).items():
            firm = state.rivals.by_key(key)
            record = (
                next((h for h in firm.history if h.year == year), None)
                if firm is not None
                else None
            )
            if record is None:
                misses += 1
                continue
            gap = record.revenue_cents / revenue - 1
            worst = max(worst, abs(gap))
            misses += abs(gap) > band
    history = sorted(pinned(final).items(), key=lambda kv: -kv[1])[:10]
    game = sorted(
        (f for f in state.rivals.firms if f.active),
        key=lambda f: -next((h.revenue_cents for h in f.history if h.year == final), 0),
    )[:10]
    kept = len({k for k, _ in history} & {f.key for f in game})
    return RivalCheck(worst, misses, kept)


def run_all(
    seeds: Sequence[int] = SEEDS,
    turns: int = TURNS,
    strategies: Iterable[str] = tuple(STRATEGIES),
    extra_runs: bool = True,
    jobs: int = 1,
    data_dir: str = "data",
    long_runs: bool = False,
) -> list[RunResult]:
    """Every strategy on every seed at standard difficulty, plus T5's difficulty runs and the
    T8/T9 variants; `long_runs` (PT-M10): steady to December 2034 as well (first, the
    longest)."""
    plan = [(s, seed, "standard", turns) for s in strategies for seed in seeds]
    if extra_runs:
        plan += [(s, seed, d, turns) for s, d in DIFFICULTY_RUNS for seed in seeds]
        plan += [(v, seed, "standard", turns) for v in VARIANT_RUNS for seed in seeds]
    if long_runs:  # PT-M18 (T17): every strategy to 2034, steady's first (the longest)
        plan = [(s, seed, "standard", LONG_TURNS) for s in LONG_STRATEGIES for seed in seeds] + plan
        # PT-M25 (T23): europe to December 2025, for the Big Four's 2020 and 2025 readings
        plan += [(EUROPE_LONG, seed, "standard", EUROPE_LONG_TURNS) for seed in seeds]
    ai_seeds = list(seeds) if long_runs else []  # PT-M18 (T18): the AI era, a seed each
    # PT-M24: the capital strategies against their base, a seed each, to December 2034
    capital = [(s, seed) for s in CAPITAL_SCRIPTS for seed in seeds] if long_runs else []
    # PT-M26: the funded strategy against its base, a seed each, to December 2025
    funded = [(s, seed) for s in FUNDED_SCRIPTS for seed in seeds] if long_runs else []
    # PT-M30 (T25.programme): the alumni programme against steady, a seed each, to 2015
    careers = list(seeds) if long_runs and _careers_on(data_dir) else []
    if jobs <= 1:
        return (
            [play_ai_era(seed, data_dir) for seed in ai_seeds]
            + [play_capital(s, seed) for s, seed in capital]
            + [play_funded(s, seed) for s, seed in funded]
            + [play_careers(seed) for seed in careers]
            + [play(s, seed, n, d, data_dir) for s, seed, d, n in plan]
        )
    with ProcessPoolExecutor(jobs) as pool:
        futures = [pool.submit(play_ai_era, seed, data_dir) for seed in ai_seeds]
        futures += [pool.submit(play_capital, s, seed) for s, seed in capital]
        futures += [pool.submit(play_funded, s, seed) for s, seed in funded]
        futures += [pool.submit(play_careers, seed) for seed in careers]
        futures += [pool.submit(play, s, seed, n, d, data_dir) for s, seed, d, n in plan]
        return [f.result() for f in futures]


def _careers_on(data_dir: str) -> bool:
    return _loaded(data_dir)[1].careers is not None


def play_funded(script: str, seed: int) -> RunResult:
    """PT-M26's reading of one script on one seed (`ptk.balance.funded`), a pseudo-run as
    `play_capital`'s: judged in the PT-M26 and T24 rows only."""
    started = time.perf_counter()
    run = funded_run(script, seed)
    return RunResult(
        strategy=f"funded:{script}",
        seed=seed,
        difficulty="standard",
        turns=LONG_TURNS,
        seconds=time.perf_counter() - started,
        game_state="reading",
        ended_turn=None,
        months=(),
        class_size=0,
        class_equity=0,
        rivals=None,
        funded=run,
    )


def play_capital(script: str, seed: int) -> RunResult:
    """PT-M24's reading of one script on one seed (`ptk.balance.capital`), as a pseudo-run of
    the shards' results: the summary judges it in the PT-M24 and T22 rows; every other row
    leaves it out."""
    started = time.perf_counter()
    run = capital_run(script, seed)
    return RunResult(
        strategy=f"capital:{script}",
        seed=seed,
        difficulty="standard",
        turns=LONG_TURNS,
        seconds=time.perf_counter() - started,
        game_state="reading",
        ended_turn=None,
        months=(),
        class_size=0,
        class_equity=0,
        rivals=None,
        capital=run,
    )


def play_ai_era(seed: int, data_dir: str = "data") -> RunResult:
    """T18's reading on one seed (`ptk.balance.ai_era`), as a pseudo-run of the shards'
    results: the summary judges it as row T18; every other row leaves it out."""
    started = time.perf_counter()
    reading = read_seed(seed, data_dir)
    return RunResult(
        strategy=AI_ERA,
        seed=seed,
        difficulty="standard",
        turns=LONG_TURNS,
        seconds=time.perf_counter() - started,
        game_state="reading",
        ended_turn=None,
        months=(),
        class_size=0,
        class_equity=0,
        rivals=None,
        ai_era=reading,
    )


# --- Shards (PT-M18 sub-task 2: the nightly's balance run in parallel jobs) -------------------


def seed_range(seeds: Sequence[int], k: int, n: int) -> list[int]:
    """The k-th (0-based) of n contiguous, near-equal ranges of `seeds` (sorted)."""
    if not 0 <= k < n:
        raise ValueError(f"shard {k} is not in 0..{n - 1}")
    ordered = sorted(seeds)
    size, extra = divmod(len(ordered), n)
    start = k * size + min(k, extra)
    return ordered[start : start + size + (1 if k < extra else 0)]


def save_results(path: Path, results: Sequence[RunResult]) -> None:
    """A shard's runs, for the summary job (`load_shards`)."""
    import pickle

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(list(results)))


def load_shards(folder: Path) -> list[RunResult]:
    """Every shard's saved runs in `folder` (any depth), by strategy, difficulty and seed;
    a run present in two shards is an error (the ranges overlap)."""
    import pickle

    out: list[RunResult] = []
    for path in sorted(folder.rglob("*.pkl")):
        out.extend(pickle.loads(path.read_bytes()))
    keys = [(r.strategy, r.difficulty, r.seed, r.turns) for r in out]
    if len(keys) != len(set(keys)):
        raise ValueError("a run appears in two shards")
    return sorted(out, key=lambda r: (r.strategy, r.difficulty, r.seed, r.turns))


# --- Targets ---------------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Row:
    target: str
    measure: str
    value: str
    band: str
    ok: bool | None  # None: printed only
    gate: bool = False  # a pass/fail target (T1, T2, T11, T12): the runner exits 1 if it fails
    score: float | None = None  # the numeric measure a known miss's bound reads


def _runs(
    results: Sequence[RunResult], strategy: str, difficulty: str = "standard"
) -> list[RunResult]:
    return [r for r in results if r.strategy == strategy and r.difficulty == difficulty]


def _in(value: float | None, low: float, high: float) -> bool:
    return value is not None and low <= value <= high


def _med(values: Iterable[float]) -> float | None:
    vals = list(values)
    return median(vals) if vals else None


def _m(cents: float | None) -> str:
    return "-" if cents is None else f"${cents / MILLION:.2f}M"


def _pct(x: float | None) -> str:
    return "-" if x is None else f"{x * 100:.1f}%"


def winners(results: Sequence[RunResult]) -> Counter[str]:
    """T2: the strategy with the best firm score on each seed (a tie wins nobody)."""
    wins: Counter[str] = Counter()
    standard = [r for r in results if r.difficulty == "standard" and r.strategy in STRATEGIES]
    for seed in sorted({r.seed for r in standard}):
        runs = sorted((r for r in standard if r.seed == seed), key=lambda r: -r.score)
        if len(runs) > 1 and runs[0].score > runs[1].score:
            wins[runs[0].strategy] += 1
    return wins


def evaluate(results: Sequence[RunResult]) -> list[Row]:
    readings = [r.ai_era for r in results if r.ai_era is not None]
    capital = [r.capital for r in results if r.capital is not None]
    # T18's and PT-M24's pseudo-runs are read in their own rows
    funded = [r.funded for r in results if r.funded is not None]
    careers = _careers_rows(results)  # PT-M30 (T25; ptk/balance/careers.py)
    results = [r for r in results if r.strategy != CAREERS_PROGRAMME_RUN]
    results = [r for r in results if r.ai_era is None and r.capital is None and r.funded is None]
    return [
        *capital_rows(capital),  # PT-M24 (ptk/balance/capital.py)
        *funded_rows(funded),  # PT-M26 (ptk/balance/funded.py)
        *careers,
        *_t1(results),
        *_t2(results),
        *_t3(results),
        *_t4(results),
        *_t5(results),
        *_t6(results),
        *_t7(results),
        *_t8(results),
        *_t9(results),
        *_t10(results),
        *_t11(results),
        *_t12(results),
        *_shock(results),
        *_thirty(results),
        *_t15(results),
        *_t16(results),
        *_rival_capital(results),
        *_cross_region(results),
        *_global(results),
        *_t17(results),
        *_t18(readings),
        *_pt_m12(results),
        *europe_rows(results),  # PT-M20 (ptk/balance/europe.py)
        *competitor_rows(results),  # PT-M25 (ptk/balance/competitors.py)
        *case_report_rows([r.cases for r in results if r.cases is not None]),  # PT-M30a
    ]


def _careers_rows(results: Sequence[RunResult]) -> list[Row]:
    """T25 (PT-M30): steady's 30-year runs; steady's 132-month runs against the programme's
    pseudo-runs (docs/balance-targets.md T25, approved 2026-12-13): the share, the programme,
    the associate rows, the to-client row and real people are gates; the partner rows print,
    judged against their bands, as other systems' outcomes (known misses owned by PT-M30b)."""

    def of(pred: Callable[[RunResult], bool]) -> list[CareerReading]:
        return [r.careers for r in results if r.careers is not None and pred(r)]

    long_rows = of(lambda r: r.strategy == CAREERS_LONG_RUN)
    steady = of(lambda r: r.strategy == "steady" and r.difficulty == "standard")
    programme = of(lambda r: r.strategy == CAREERS_PROGRAMME_RUN)
    rows = []
    for target, measure, value, band, ok in t25_rows(long_rows, steady, programme):
        shown = "-" if value is None else (str(value) if target == "T25.real" else _pct(value))
        if target in ("T25.revolving", "T25.bench") and value is not None:
            shown = f"{value:.2f}"
        rows.append(
            Row(
                target,
                measure,
                shown,
                band,
                ok,
                gate=t25_gated(target),
                score=t25_score(value, band),
            )
        )
    return rows


def real_2005(cents: float, year: int, data: GameData, balance: Balance) -> float:
    """A year's revenue in 2005 dollars: deflated by the market's rate index that year (the
    macro history's January rises, ptk.sim.matters.rates)."""
    from ptk.sim.matters.rates import market_index

    return cents / market_index(ym_to_turn(year, 6, (2005, 1)), (2005, 1), data, balance)


def _t1(results: Sequence[RunResult]) -> list[Row]:
    runs = _runs(results, "do-nothing")
    if not runs:
        return []
    data, balance = _loaded("data")

    def failing(r: RunResult, real: bool) -> bool:
        now, before = r.year_revenue(YEAR_5), r.year_revenue(YEAR_5 - 1)
        level = real_2005(now, YEAR_5, data, balance) if real else now
        return r.dissolved or (level < 3 * MILLION and now < before)

    failed = sum(failing(r, True) for r in runs)
    nominal = sum(failing(r, False) for r in runs)
    need = at_least(T1_SHARE, len(runs))  # PT-M18: 9 of 10 as at least 90%
    return [
        Row(
            "T1",
            "do-nothing fails (2009 revenue < $3M in 2005 dollars and falling, or dissolved)",
            f"{failed}/{len(runs)} ({nominal} nominal)",
            f">= {need}/{len(runs)}",
            failed >= need,
            gate=True,
            score=-failed / len(runs),  # PT-M18: a share of seeds
        )
    ]


def _t2(results: Sequence[RunResult]) -> list[Row]:
    wins = winners(results)
    seeds = len({r.seed for r in results if r.difficulty == "standard"})
    if not wins and not seeds:
        return []
    top = max(wins.values(), default=0)
    best = ", ".join(f"{s} {n}" for s, n in wins.most_common())
    limit = at_most(T2_SHARE, seeds)  # PT-M18: 6 of 10 as at most 60%
    return [
        Row(
            "T2",
            "no dominant strategy (best founder's earnings 2005-2015, wins)",
            best or "-",
            f"<= {limit}/{seeds} each",
            top <= limit,
            gate=True,
            score=top / seeds if seeds else None,  # PT-M18: the most wins as a share of seeds
        )
    ]


def _t3(results: Sequence[RunResult]) -> list[Row]:
    runs = _runs(results, "steady")
    if not runs:
        return []
    lawyers = _med((r.december(FINAL_YEAR) or r.months[-1]).lawyers for r in runs)
    revenue = _med(r.year_revenue(FINAL_YEAR) for r in runs)
    return [
        Row(
            "T3.lawyers",
            "steady lawyers, Dec 2015 (median)",
            f"{lawyers}",
            "100-250",
            _in(lawyers, 100, 250),
            score=None if lawyers is None else -lawyers,  # fewer is worse
        ),
        Row(
            "T3.revenue",
            "steady revenue 2015 (median)",
            _m(revenue),
            "$60M-$150M",
            _in(revenue, 60 * MILLION, 150 * MILLION),
            score=None if revenue is None else -revenue / MILLION,  # PT-M7c: less is worse
        ),
    ]


def _pep(results: Sequence[RunResult], strategy: str) -> float | None:
    vals = []
    for r in _runs(results, strategy):
        last = r.december(FINAL_YEAR)
        vals.append(0 if r.dissolved or last is None or last.pep_cents is None else last.pep_cents)
    return _med(vals)


def _t4(results: Sequence[RunResult]) -> list[Row]:
    out = []
    for strategy, lo, hi in (("steady", 0.5, 1.2), ("boutique", 1.0, 2.5), ("pyramid", 0.7, 1.6)):
        if not _runs(results, strategy):
            continue
        pep = _pep(results, strategy)
        out.append(
            Row(
                f"T4.{strategy}",
                f"{strategy} PEP 2015 (median)",
                _m(pep),
                f"${lo}M-${hi}M",
                _in(pep, lo * MILLION, hi * MILLION),
                score=None if pep is None else pep / MILLION,  # $M: higher is worse (above band)
            )
        )
    return out


def _t5(results: Sequence[RunResult]) -> list[Row]:
    out = []
    for difficulty, lo, hi in (("easy", 0.0, 0.10), ("standard", 0.05, 0.20), ("hard", 0.20, 0.45)):
        runs = _runs(results, "steady", difficulty)
        if not runs:
            continue
        rate = sum(r.dissolved for r in runs) / len(runs)
        out.append(
            Row(
                f"T5.{difficulty}",
                f"steady dissolves ({difficulty})",
                _pct(rate),
                f"{lo:.0%}-{hi:.0%}",
                _in(rate, lo, hi),
                score=-rate,  # too few dissolve is the miss: fewer is worse
            )
        )
    return out


def _attrition(r: RunResult, layoffs: bool = False) -> list[float]:
    """Associates who left in each full year / the year's average associates: departures
    other than layoffs (Reece, 2026-11-24), or with `layoffs` the layoffs alone."""
    out = []
    for year in range(2006, FINAL_YEAR + 1):
        ms = [m for m in r.months if m.ym[0] == year]
        avg = sum(m.associates for m in ms) / len(ms) if len(ms) == 12 else 0
        if avg >= 2:
            laid = sum(m.associates_laid_off for m in ms)
            left = laid if layoffs else sum(m.associates_left for m in ms) - laid
            out.append(left / avg)
    return out


def _t6(results: Sequence[RunResult]) -> list[Row]:
    rates = [
        x
        for r in results
        if r.difficulty == "standard" and r.strategy in STRATEGIES and r.strategy != "do-nothing"
        for x in _attrition(r)
    ]
    attrition = _med(rates)
    active = [
        r
        for r in results
        if r.difficulty == "standard" and r.strategy in STRATEGIES and r.strategy != "do-nothing"
    ]
    laid = sum(m.associates_laid_off for r in active for m in r.months if m.ym[0] >= 2006)
    years = sum(m.associates for r in active for m in r.months if m.ym[0] >= 2006) / 12
    by = ", ".join(
        f"{s} {sum(m.associates_laid_off for r in active if r.strategy == s for m in r.months)}"
        for s in sorted({r.strategy for r in active})
    )
    steady = _runs(results, "steady")
    size = sum(r.class_size for r in steady)
    share = sum(r.class_equity for r in steady) / size if size else None
    return [
        Row(
            "T6.attrition",
            "associate attrition a year, layoffs apart (median of years and strategies)",
            _pct(attrition),
            "15%-25%",
            _in(attrition, 0.15, 0.25),
        ),
        Row(  # Reece (2026-11-24): layoffs print as their own line
            "T6.layoffs",
            f"associates laid off a year, pooled (2006-2015; {by})",
            _pct(laid / years if years else None),
            "printed",
            None,
        ),
        Row(
            "T6.partners",
            f"steady: Sept {CLASS_YEAR} class made equity partner by Dec 2015",
            _pct(share),
            "8%-15%",
            _in(share, 0.08, 0.15),
            score=None if share is None else -share,  # PT-M18: its known-miss row's measure
        ),
    ]


def _t7(results: Sequence[RunResult]) -> list[Row]:
    runs = [r for r in results if r.difficulty == "standard" and r.strategy in STRATEGIES]
    months = [m for r in runs for m in r.months if m.ym[0] >= 2006]
    decembers = [m for m in months if m.ym[1] == 12]

    def med(attr: str, rows: Sequence[Month]) -> float | None:
        return _med(getattr(m, attr) for m in rows if getattr(m, attr) is not None)

    util, real = med("utilisation_bp", months), med("realisation_bp", decembers)
    coll, lock = med("collection_bp", decembers), med("lockup_days", decembers)
    bp = lambda x: None if x is None else x / 10_000  # noqa: E731
    return [
        Row(
            "T7.realisation", "median realisation", _pct(bp(real)), "84%-92%", _in(real, 8400, 9200)
        ),
        Row("T7.collection", "median collection", _pct(bp(coll)), "93%-98%", _in(coll, 9300, 9800)),
        Row(
            "T7.utilisation", "median utilisation", _pct(bp(util)), "75%-90%", _in(util, 7500, 9000)
        ),
        Row(
            "T7.lockup",
            "median lockup (days)",
            "-" if lock is None else f"{lock:.0f}",
            "90-150",
            _in(lock, 90, 150),
        ),
    ]


def _change(r: RunResult) -> float | None:
    before = r.year_revenue(2008)
    return (
        None
        if before <= 0 or (r.dissolved and (r.ended_turn or 0) < ym_to_turn(2009, 12, (2005, 1)))
        else r.year_revenue(2009) / before - 1
    )


def _t8(results: Sequence[RunResult]) -> list[Row]:
    corporate, restructuring = [], []
    for r in results:
        if r.difficulty != "standard" or r.strategy in LONG_STRATEGIES:  # long runs repeat 2005-15
            continue
        if r.strategy in PT_M25_RUNS:  # PT-M25: T8's pool stays main's
            continue
        mix = r.year_practice_revenue(2008)
        total = sum(mix.values())
        if total <= 0:
            continue
        change = _change(r)
        if change is None:
            continue
        if sum(mix[p] for p in TRANSACTIONAL) / total >= 0.5:
            corporate.append(change)
        mix09 = r.year_practice_revenue(2009)
        dec08 = r.december(2008)
        sized = dec08 is not None and dec08.lawyers >= T8_MIN_LAWYERS
        if sized and sum(mix09.values()) > 0 and mix09["restructuring"] / sum(mix09.values()) > 0.2:
            restructuring.append(change)
    c, s = _med(corporate), _med(restructuring)
    return [
        Row(
            "T8.corporate",
            f"2009 vs 2008, corporate-heavy firms (n={len(corporate)})",
            _pct(c),
            "-30% to -10%",
            _in(c, -0.30, -0.10),
            score=c,  # a smaller fall is worse
        ),
        Row(
            "T8.restructuring",
            f"2009 vs 2008, restructuring > 20%, 10+ lawyers (n={len(restructuring)})",
            _pct(s),
            "-5% to +20%",
            _in(s, -0.05, 0.20),
            score=s,  # more growth is worse
        ),
    ]


def _t9(results: Sequence[RunResult]) -> list[Row]:
    out = []
    rocket = _runs(results, "lateral-rocket")
    if rocket:
        n = sum(r.dissolved for r in rocket)
        lo, hi = T9_ROCKET  # PT-M18: 3-6 of 10 as 30%-60%
        out.append(
            Row(
                "T9.rocket",
                "lateral rocket dissolves by 2015",
                f"{n}/{len(rocket)}",
                f"{at_least(lo, len(rocket))}-{at_most(hi, len(rocket))}/{len(rocket)}",
                at_least(lo, len(rocket)) <= n <= at_most(hi, len(rocket)),
                score=n / len(rocket),  # too many dissolve: more is worse (a share)
            )
        )
    heeded = _runs(results, "lateral-rocket-heeded")
    if heeded:
        n = sum(r.dissolved for r in heeded)
        top = at_most(T9_HEEDED, len(heeded))  # PT-M18: 1 of 10 as at most 10%
        out.append(
            Row(
                "T9.heeded",
                "the rocket with the CFO's warnings heeded dissolves",
                f"{n}/{len(heeded)}",
                f"<= {top}/{len(heeded)}",
                n <= top,
                score=n / len(heeded),  # a share of seeds
            )
        )
    return out


def _burnout(results: Sequence[RunResult], strategy: str) -> float | None:
    runs = _runs(results, strategy)
    burnouts = sum(m.burnouts for r in runs for m in r.months)
    years = sum(m.associates for r in runs for m in r.months) / 12
    return burnouts / years if years > 0 else None


def _t10(results: Sequence[RunResult]) -> list[Row]:
    pyramid, steady = _burnout(results, "pyramid"), _burnout(results, "steady")
    ratio = None if not pyramid or not steady else pyramid / steady
    return [
        Row(
            "T10.ratio",
            "pyramid burnout / steady's (per associate-year)",
            "-" if ratio is None else f"{ratio:.2f}x",
            ">= 2x",
            ratio is not None and ratio >= 2.0,
            score=None if ratio is None else -ratio,  # a smaller ratio is worse
        ),
        Row(
            "T10.steady",
            "steady burnout a year",
            _pct(steady),
            "<= 5%",
            steady is not None and steady <= 0.05,
        ),
    ]


def _t11(results: Sequence[RunResult]) -> list[Row]:
    rows = []
    for strategy, label in (("steady", "2009, 2015"), (LONG_RUN, "2009-2025")):
        checks = [
            r.rivals
            for r in results
            if r.rivals is not None and r.difficulty == "standard" and r.strategy == strategy
        ]
        if not checks:
            continue
        worst = max(c.worst_gap for c in checks)
        misses = sum(c.misses for c in checks)
        kept = min(c.kept for c in checks)
        rows.append(
            Row(
                "T11" if strategy == "steady" else "T11.2025",
                f"rivals hold history at {label} (worst gap, misses, top-10 kept)",
                f"{worst:.1%}, {misses}, {kept}",
                "±15%, 0, >= 8",
                misses == 0 and kept >= 8,
                gate=True,
            )
        )
    return rows


def _t12(results: Sequence[RunResult]) -> list[Row]:
    runs = _runs(results, "steady")
    ms = [m.seconds * 1000 for r in runs for m in r.months if m.ym[0] == FINAL_YEAR]
    t = _med(ms)
    return [
        Row(
            "T12",
            "steady's median turn in 2015 (pure sim, runner's machine)",
            "-" if t is None else f"{t:.0f} ms",
            "<= 250 ms",
            t is not None and t <= 250,
            gate=False,  # the gate is `make check-timing` (alone; the runner's workers share cores)
            score=t,
        )
    ]


def quarter_revenue(r: RunResult, year: int, quarter: int) -> int:
    months = range(3 * quarter - 2, 3 * quarter + 1)
    return sum(m.revenue_cents for m in r.months if m.ym[0] == year and m.ym[1] in months)


def corporate_heavy(r: RunResult, year: int) -> bool:
    mix = r.year_practice_revenue(year)
    total = sum(mix.values())
    return total > 0 and sum(mix[p] for p in TRANSACTIONAL) / total >= 0.5


def shock_reading(r: RunResult) -> tuple[float, bool] | None:
    """PT-M10: 2020's April-June revenue against January-March, and whether Q4 2021's
    revenue is back to Q1 2020's (None: the firm was gone by 2021)."""
    q1, q2 = quarter_revenue(r, 2020, 1), quarter_revenue(r, 2020, 2)
    if q1 <= 0 or r.december(2021) is None:
        return None
    return q2 / q1 - 1, quarter_revenue(r, 2021, 4) >= q1


def _shock(results: Sequence[RunResult]) -> list[Row]:
    runs = [r for r in _runs(results, LONG_RUN) if corporate_heavy(r, 2019)]
    readings = [x for x in (shock_reading(r) for r in runs) if x is not None]
    if not readings:
        return []
    change = _med(c for c, _ in readings)
    back = sum(ok for _, ok in readings)
    lo, hi = SHOCK_BAND
    # recovered: the median firm's Q4 2021 is back to its Q1 2020 (a quarter's revenue is
    # lumpy, so a firm-by-firm "all" reads deal timing; PT-M10's decision)
    return [
        Row(
            "T8.2020",
            f"2020 Q2 vs Q1, corporate-heavy firms (n={len(readings)}); back by Q4 2021",
            f"{_pct(change)}, {back}/{len(readings)}",
            "-30% to -10%, most back",
            _in(change, lo, hi) and 2 * back > len(readings),
            score=change,
        )
    ]


def _thirty(results: Sequence[RunResult]) -> list[Row]:
    runs = _runs(results, LONG_RUN)
    if not runs:
        return []
    lawyers = _med((r.december(2034) or r.months[-1]).lawyers for r in runs)
    revenue = _med(r.year_revenue(2034) for r in runs)
    pep = _med(
        0 if r.dissolved or r.december(2034) is None else (r.december(2034).pep_cents or 0)  # type: ignore[union-attr]
        for r in runs
    )
    gone = sum(r.dissolved for r in runs)
    return [
        Row(
            "30y.steady",
            "steady at December 2034: lawyers, revenue, PEP (medians), dissolved (information)",
            f"{lawyers}, {_m(revenue)}, {_m(pep)}, {gone}/{len(runs)}",
            "printed (PT-M18)",
            None,
        )
    ]


def _t15(results: Sequence[RunResult]) -> list[Row]:
    runs = [r for r in _runs(results, LONG_RUN) if r.rival_growth]
    if not runs:
        return []
    growth = [g for r in runs for g in r.rival_growth]
    lo, hi = T15_EACH
    mlo, mhi = T15_MEDIAN
    med = median(growth)
    outside = sum(1 for g in growth if not lo <= g <= hi)
    return [
        Row(
            "T15",
            "real rivals' revenue growth a year 2025-2034 (min, median, max; outside the range)",
            f"{_pct(min(growth))}, {_pct(med)}, {_pct(max(growth))}; {outside}/{len(growth)}",
            f"each {_pct(lo)}-{_pct(hi)}, median {_pct(mlo)}-{_pct(mhi)}",
            outside == 0 and mlo <= med <= mhi,
            score=med,
        )
    ]


def _t16(results: Sequence[RunResult]) -> list[Row]:
    runs = [r for r in _runs(results, LONG_RUN) if r.rivals_2025]
    if not runs:
        return []
    decade = [r.rival_collapses * 10 / 9 for r in runs]  # 2026-2034 is nine years
    med = median(decade)
    anyone = sum(1 for r in runs if r.rival_collapses > 0)
    lo, hi = T16_MEDIAN
    need = at_least(T16_ANY_SHARE, len(runs))
    return [
        Row(
            "T16",
            "real rivals' collapses a decade, 2026-2034 (median; seeds with any)",
            f"{med:.1f}; {anyone}/{len(runs)}",
            f"{lo:.0f}-{hi:.0f}; >= {need}/{len(runs)}",
            lo <= med <= hi and anyone >= need,
            score=med,
        )
    ]


def _rival_capital(results: Sequence[RunResult]) -> list[Row]:
    """PT-M27 (work item 2, printed): rivals' outside-capital deals 2026-2034 over every long
    run, a year per open rival-January, by route, against the dossier's rate
    (`capital.rivals.investors_bp` and `mso_bp`; docs/research/outside-capital.md)."""
    open_years: Counter[str] = Counter()
    deals: Counter[str] = Counter()
    runs = [r for r in results if r.turns >= LONG_TURNS and r.rival_capital]
    for r in runs:
        for kind, n, d in r.rival_capital:
            open_years[kind] += n
            deals[kind] += d
    if not runs:
        return []
    parts = [
        f"{k} {deals[k]}/{open_years[k]} = {deals[k] / open_years[k] * 100:.2f}% a year"
        for k in sorted(open_years)
        if open_years[k]
    ]
    per_run = sum(deals.values()) / len(runs)
    return [
        Row(
            "PT-M27.rival_capital",
            "rivals taking outside capital 2026-2034 (pooled over long runs, by route)",
            "; ".join(parts) + f"; {per_run:.1f} deals a run",
            "dossier: investors ~0.6% a year (UK top 50, Australia), MSO ~0.5% (US)",
            None,
        )
    ]


def _cross_region(results: Sequence[RunResult]) -> list[Row]:
    """PT-M23 (item 3, printed): free-play rival mergers 2026-2034 over every long run, the
    share across regions against the dossier's (`mergers.rival.free_cross_region_bp`)."""
    pooled = [x for r in results if r.turns >= LONG_TURNS for x in r.free_mergers]
    if not pooled:
        return []
    share = sum(pooled) / len(pooled)
    half = 1.96 * (share * (1 - share) / len(pooled)) ** 0.5  # binomial 95% interval
    return [
        Row(
            "PT-M23.cross_region",
            "free-play rival mergers 2026-2034 across regions (all long runs, pooled)",
            f"{_pct(share)} of {len(pooled)} (+-{half * 100:.1f})",
            "dossier 50% (docs/research/rival-combinations.md)",
            None,
            score=share,
        )
    ]


def _world_by_year(results: Sequence[RunResult], year: int) -> list[WorldReading]:
    """One reading a seed: steady's (to 2015) or steady-30y's (to 2034), whichever has it."""
    out: dict[int, WorldReading] = {}
    for strategy in ("steady", "steady-30y"):
        for r in _runs(results, strategy):
            w = next((w for w in r.world if w.year == year), None)
            if w is not None and r.seed not in out:
                out[r.seed] = w
    return [out[s] for s in sorted(out)]


def _global(results: Sequence[RunResult]) -> list[Row]:
    """PT-M23 (T20, T21; docs/research/global-targets.md): the world's firms in December 2015
    and 2025, medians over seeds. T20 gates 2015 (2025 printed; its PEP is not sourced, so its
    guard is a positive ratio); T21 gates both years."""
    out = []
    lo, hi = T20_RATIO
    for year in WORLD_YEARS:
        readings = _world_by_year(results, year)
        if not readings:
            continue
        ratio = _med(w.pep_ratio for w in readings if w.pep_ratio is not None)
        share = _med(w.non_us_share for w in readings)
        gated = year == WORLD_YEARS[0]
        out.append(
            Row(
                f"T20.{year}",
                f"global firms' median PEP / US firms', $1-3bn revenue, Dec {year} "
                f"({len(readings)} seeds, median)",
                "-" if ratio is None else f"{ratio:.2f}",
                f"{lo:.2f}-{hi:.2f}" if gated else "> 0 (printed)",
                _in(ratio, lo, hi) if gated else (ratio is not None and ratio > 0),
                score=ratio,
            )
        )
        slo, shi = T21_SHARE
        out.append(
            Row(
                f"T21.{year}",
                f"non-US firms' share of the top 100's revenue, Dec {year} "
                f"({len(readings)} seeds, median)",
                _pct(share),
                f"{_pct(slo)}-{_pct(shi)}",
                _in(share, slo, shi),
                score=share,
            )
        )
    return out


def _t17(results: Sequence[RunResult]) -> list[Row]:
    field = [r for r in results if r.strategy in LONG_STRATEGIES and r.difficulty == "standard"]
    if len({r.strategy for r in field}) < 2:
        return []
    wins: Counter[str] = Counter()
    for seed in sorted({r.seed for r in field}):
        runs = sorted((r for r in field if r.seed == seed), key=lambda r: -r.score_30y)
        if len(runs) > 1 and runs[0].score_30y > runs[1].score_30y:
            wins[runs[0].strategy.removesuffix("-30y")] += 1
    seeds = len({r.seed for r in field})
    top = max(wins.values(), default=0)
    limit = at_most(T17_SHARE, seeds)
    return [
        Row(
            "T17",
            "no dominant strategy at year 30 (best founder's earnings 2005-2034, wins)",
            ", ".join(f"{s} {n}" for s, n in wins.most_common()) or "-",
            f"<= {limit}/{seeds} each",
            top <= limit,
            score=top / seeds if seeds else None,
        )
    ]


def _t18(readings: Sequence[AiEraReading]) -> list[Row]:
    if not readings:
        return []
    lo, hi = T18_SAVING
    savings = [r.saving for r in readings]
    losses = [r.lost for r in readings if r.cohort]
    shares = [x for x in (r.restored for r in readings) if x is not None]
    loss = median(losses) if losses else None
    share = median(shares) if shares else None
    inside = sum(1 for x in savings if lo <= x <= hi)
    return [
        Row(
            "T18",
            "the AI era: exposed tasks' saving by 2030 (range; seeds inside); the 2030 juniors' "
            "loss without training (median) and the share training restores (median)",
            f"{_pct(min(savings))}-{_pct(max(savings))} ({inside}/{len(savings)}); "
            f"{'-' if loss is None else f'{loss:.3f}'}; "
            f"{'-' if share is None else f'{share:.2f}'} over {len(shares)} seeds",
            f"{lo:.0%}-{hi:.0%} every seed; > 0; >= {T18_RESTORED:.1f}",
            inside == len(savings)
            and loss is not None
            and loss > 0
            and share is not None
            and share >= T18_RESTORED,
            score=share,
        )
    ]


def shock_table(results: Sequence[RunResult]) -> str:
    """PT-M10: the long runs' 2020 shock and 2034 numbers, one line a seed."""
    head = "seed  heavy  2020Q1   2020Q2   Q2/Q1   2021Q4  back  2034 lawyers  revenue      PEP"
    lines = [head]
    for r in sorted(_runs(results, LONG_RUN), key=lambda r: r.seed):
        reading = shock_reading(r)
        last = r.december(2034)
        lines.append(
            f"{r.seed:4d}  {'yes' if corporate_heavy(r, 2019) else 'no ':5s}"
            f"{_m(quarter_revenue(r, 2020, 1)):>8s} {_m(quarter_revenue(r, 2020, 2)):>8s} "
            f"{_pct(reading[0] if reading else None):>7s} {_m(quarter_revenue(r, 2021, 4)):>8s} "
            f"{('yes' if reading and reading[1] else 'no'):>5s} "
            f"{(last.lawyers if last else 0):12d} {_m(r.year_revenue(2034)):>8s} "
            f"{_m(last.pep_cents if last else None):>8s} {r.game_state}"
        )
    return "\n".join(lines)


def table(rows: Sequence[Row]) -> str:
    width = max(len(r.measure) for r in rows)
    lines = []
    marks = {"printed": "    ", "ok": " ok ", "known": "MISS", "fail": "FAIL"}
    for r in rows:
        v = verdict(r)
        known = known_miss(r.target) if v == "known" else None
        tail = f"  KNOWN MISS ({known.owner})" if known else ""
        lines.append(
            f"{marks[v]} {r.target:16s} {r.measure:{width}s}  {r.value:>24s}  ({r.band}){tail}"
        )
    return "\n".join(lines)


def runs_table(results: Sequence[RunResult]) -> str:
    """One line per run: the end state and 2015's numbers."""
    head = ("strategy", "seed", "diff", "state", "lawyers", "revenue 2015", "PEP", "09/08", "secs")
    lines = [" ".join(f"{h:>10s}" for h in head)]
    for r in sorted(results, key=lambda r: (r.strategy, r.difficulty, r.seed)):
        if r.ai_era is not None or r.capital is not None or r.funded is not None:
            continue  # T18's, PT-M24's and PT-M26's readings print in their rows
        last = r.december(FINAL_YEAR) or (r.months[-1] if r.months else None)
        change = _change(r)
        lines.append(
            f"{r.strategy:24s} {r.seed:4d} {r.difficulty:8s} {r.game_state:10s} "
            f"{last.lawyers if last else 0:7d} {_m(r.year_revenue(FINAL_YEAR)):>12s} "
            f"{_m(last.pep_cents if last else None):>10s} {_pct(change):>9s} {r.seconds:6.0f}"
        )
    return "\n".join(lines)


# --- PT-M12: the practice strategies ----------------------------------------------------------

SPECIALIST_SURVIVES: Final = 0.7  # tunable-exempt: PT-M12's "at least 7 of 10", as a share


def _pep_change(r: RunResult, year: int) -> float | None:
    """December's trailing PEP over the December before's, less 1 (None: dissolved or none)."""
    now, before = r.december(year), r.december(year - 1)
    if r.dissolved or now is None or before is None or not before.pep_cents:
        return None
    if now.pep_cents is None or before.pep_cents <= 0:
        return None
    return now.pep_cents / before.pep_cents - 1


def _pt_m12(results: Sequence[RunResult]) -> list[Row]:
    """PT-M12's criteria: the specialist survives on 7 of 10 and its 2009 PEP falls less than
    steady's; T2 with it in the field (no strategy best on more than 6 of 10); the full-service
    strategy's T3 lawyers and revenue against steady's (printed)."""
    spec = _runs(results, "specialist")
    rows: list[Row] = []
    if spec:
        n = len(spec)
        alive = sum(1 for r in spec if not r.dissolved)
        need = at_least(SPECIALIST_SURVIVES, n)  # PT-M18: 7 of 10 as at least 70%
        rows.append(
            Row(
                "PT-M12.specialist",
                "specialist (restructuring + financial regulation) survives to Dec 2015",
                f"{alive}/{n}",
                f">= {need}/{n}",
                alive >= need,
            )
        )
        s09 = _med(x for r in spec if (x := _pep_change(r, YEAR_5)) is not None)
        st09 = _med(
            x for r in _runs(results, "steady") if (x := _pep_change(r, YEAR_5)) is not None
        )
        rows.append(
            Row(
                "PT-M12.specialist_2009",
                "2009 PEP change, specialist vs steady (medians)",
                f"{_pct(s09)} vs {_pct(st09)}",
                "specialist falls less",
                s09 is not None and st09 is not None and s09 > st09,
            )
        )
        field = [
            r
            for r in results
            if r.difficulty == "standard"
            and (r.strategy in STRATEGIES or r.strategy == "specialist")
        ]
        wins: Counter[str] = Counter()
        for seed in sorted({r.seed for r in field}):
            runs = sorted((r for r in field if r.seed == seed), key=lambda r: -r.score)
            if len(runs) > 1 and runs[0].score > runs[1].score:
                wins[runs[0].strategy] += 1
        seeds = len({r.seed for r in field})
        top = max(wins.values(), default=0)
        limit = at_most(T2_SHARE, seeds)
        rows.append(
            Row(
                "T2.specialist",
                "T2 with the specialist in the field (wins)",
                ", ".join(f"{s} {k}" for s, k in wins.most_common()) or "-",
                f"<= {limit}/{seeds} each",
                top <= limit,
            )
        )
    full = _runs(results, "full-service")
    if full:
        steady = _runs(results, "steady")
        rows.append(
            Row(
                "PT-M12.full_service",
                "full-service vs steady: lawyers Dec 2015 and 2015 revenue (medians)",
                (
                    f"{_med((r.december(FINAL_YEAR) or r.months[-1]).lawyers for r in full)}"
                    f" / {_m(_med(r.year_revenue(FINAL_YEAR) for r in full))} vs "
                    f"{_med((r.december(FINAL_YEAR) or r.months[-1]).lawyers for r in steady)}"
                    f" / {_m(_med(r.year_revenue(FINAL_YEAR) for r in steady))}"
                ),
                "printed (T3's growth from more practices)",
                None,
            )
        )
    return rows
