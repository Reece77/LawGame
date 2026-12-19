"""PT-M30's balance module (lane C): PT-M30 switched off, for the identity check, and T25's
readings (ADR PT-0031 1, 6).

`off` drops balance.yaml's `careers` section and empties data/careers.yaml: every hook PT-M30
added is then an exact no-op, so a game plays exactly as on `main` before PT-M30
(tests/fixtures/pt_m30_off_hashes.json: the state cache as recorded there).

`readings` plays a strategy on a seed for the standard 360 months and reads T25's measures
(docs/research/people-pack.md, Summary): the share of the firm's new work (client
relationships opened and practices introduced) that came through an alum, from year 5; and
where departing associates and partners went.
"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

from ptk.balance.game import Game, start_game
from ptk.sim.careers.config import CareersData
from ptk.sim.careers.models import DESTINATIONS
from ptk.sim.data_models import Balance, GameData
from ptk.sim.state import GameState

OFF_FILE: Final = (
    Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "pt_m30_off_hashes.json"
)
TURNS: Final = 360  # the standard campaign
FROM_TURN: Final = 48  # T25 counts new work from year 5 (the dossier: "from about year 5")
PROGRAMME_YM: Final = (2010, 1)  # the `alumni` strategy funds a programme from January 2010


def off(data: GameData, balance: Balance) -> tuple[GameData, Balance]:
    """PT-M30 off. PT-M30b: case merit (PT-M30a, after PT-M30) is off too, so the game is
    `main`'s before PT-M30 exactly, as the fixtures that use this were recorded."""
    return (
        data.model_copy(update={"careers": CareersData()}),
        balance.model_copy(update={"careers": None, "cases": None}),
    )


def off_hashes(job: tuple[str, int], turns: int | None = None) -> list[str]:
    """As `state_cache.run_hashes`, with PT-M30 off."""
    from ptk.balance import state_cache as m30
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats

    name, seed = job
    turns = m30.TURNS if turns is None else turns
    data, balance = off(*m30.loaded())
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


def run_programme(g: Game) -> None:
    """The `alumni` strategy's step: from PROGRAMME_YM the firm runs an alumni programme."""
    from ptk.sim.careers.actions import StartProgramme

    if g.ym < PROGRAMME_YM or g.state.careers.programme(g.state.player.id) is not None:
        return
    g.act(StartProgramme(g.founder_id))


def alumni_strategy(g: Game) -> None:
    """steady, with an alumni programme from PROGRAMME_YM (T25's programme row)."""
    from ptk.balance.strategies import steady

    run_programme(g)
    steady(g)


CAREER_VARIANTS: Final = {"alumni": alumni_strategy}


@dataclass(frozen=True, slots=True)
class Reading:
    strategy: str
    seed: int
    turns: int
    new_work: int  # (client, practice) pairs the firm gained from FROM_TURN
    alumni_work: int  # of them, through an alum
    destinations: tuple[tuple[str, str, int], ...] = ()  # (group, destination, alumni)
    to_clients: int = 0  # associates who joined one of the firm's clients
    posts: int = 0  # partners who took a government post
    returned: int = 0  # of them, back at the firm
    posts_ended: int = 0  # of them, posts that ended (back at the firm, or gone elsewhere)
    to_practice: int = 0  # of the ended, back in private practice: the firm or a rival
    appointed: int = 0  # the firm's lawyers appointed judges (the founder included)
    secondments: int = 0
    real_moved: tuple[int, ...] = field(default=())  # never anything: ADR PT-0013
    from_turn: int = FROM_TURN  # new work and referrals counted from this turn
    ended: bool = False  # the firm ended before `turns` (dissolved or sold)

    @property
    def share(self) -> float:
        return self.alumni_work / self.new_work if self.new_work else 0.0


def _pairs(g: Game) -> set[tuple[int, str]]:
    pid = g.state.player.id
    return {
        (r.client_id, p)
        for r in g.state.market.relationships
        if r.firm_id == pid
        for p in r.practices
    }


CAREER_END_REASONS = frozenset({"government", "bench", "client"})  # tunable-exempt: PT-M30's


def real_events(state: GameState) -> tuple[int, ...]:
    """People flagged `real` who got a career event from PT-M30 (ADR PT-0013: never any): in any
    careers record, or an employment ended for a government post, the bench or a client."""
    real = {p.id for p in state.people if p.real}
    cs = state.careers
    moved = (
        {a.person_id for a in cs.alumni}
        | {p.person_id for p in cs.posts}
        | {a.person_id for a in cs.appointments}
        | {s.person_id for s in cs.secondments}
        | {o.person_id for o in cs.offers}
        | {e.person_id for e in state.employments if e.end_reason in CAREER_END_REASONS}
    )
    return tuple(sorted(moved & real))


class NewWork:
    """Counts the (client, practice) pairs the firm gains each month played, from `from_turn`
    (a pair counts in the month it first appears, again if lost and regained)."""

    def __init__(self, g: Game, from_turn: int = FROM_TURN) -> None:
        self.from_turn = from_turn
        self.before = _pairs(g)
        self.n = 0

    def step(self, g: Game) -> None:
        """After `g.turn()`: the month just played is `g.state.turn - 1`."""
        now = _pairs(g)
        if g.state.turn > self.from_turn:
            self.n += len(now - self.before)
        self.before = now


def reading_of(g: Game, strategy: str, seed: int, work: NewWork) -> Reading:
    """T25's reading of a game played to its end, with its new work counted."""
    cs = g.state.careers
    counts = Counter((a.group, a.destination) for a in cs.alumni)
    return Reading(
        strategy=strategy,
        seed=seed,
        turns=g.state.turn,
        new_work=work.n,
        alumni_work=sum(1 for r in cs.referrals if r.turn >= work.from_turn),
        destinations=tuple(
            (grp, d, counts[(grp, d)]) for grp in ("associate", "partner") for d in DESTINATIONS
        ),
        to_clients=sum(1 for a in cs.alumni if a.group == "associate" and a.to_client),
        posts=len(cs.posts),
        returned=sum(1 for p in cs.posts if p.status == "returned"),
        posts_ended=sum(1 for p in cs.posts if p.status in ("returned", "out")),
        to_practice=sum(
            1
            for p in cs.posts
            if p.status == "returned"
            or (
                p.status == "out"
                and (a := cs.alum(p.person_id)) is not None
                and a.destination == "rival"
            )
        ),
        appointed=len(cs.appointments),
        secondments=len(cs.secondments),
        real_moved=real_events(g.state),
        from_turn=work.from_turn,
        ended=g.state.ended,
    )


def readings(strategy: str, seed: int, turns: int = TURNS, from_turn: int = FROM_TURN) -> Reading:
    from ptk.balance import state_cache as m30
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats
    from ptk.balance.strategies import PLAYABLE

    data, balance = m30.loaded()
    g = start_game(data, balance, seed, SCENARIO)
    script = PLAYABLE[strategy]
    work = NewWork(g, from_turn)
    while g.state.turn < turns and not g.state.ended:
        if strategy != "do_nothing":
            fill_seats(g)
        script(g)
        g.turn()
        work.step(g)
    return reading_of(g, strategy, seed, work)


def run_all(
    strategy: str, seeds: Sequence[int], turns: int = TURNS, workers: int = 4
) -> list[Reading]:
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(readings, [strategy] * len(seeds), seeds, [turns] * len(seeds)))


def shares(group: str, rows: Sequence[Reading]) -> dict[str, float]:
    """Each destination's share of the group's departures, all seeds pooled."""
    totals: Counter[str] = Counter()
    for r in rows:
        for grp, d, n in r.destinations:
            if grp == group:
                totals[d] += n
    n = sum(totals.values())
    return {d: totals[d] / n if n else 0.0 for d in DESTINATIONS}


def summary(rows: Sequence[Reading]) -> str:
    """T25's printed readings (the brief: printed, proposed to the product manager)."""
    lines = []
    pooled = sum(r.alumni_work for r in rows) / max(1, sum(r.new_work for r in rows))
    per_seed = sorted(r.share for r in rows)
    mid = per_seed[len(per_seed) // 2] if per_seed else 0.0
    lines.append(
        f"alumni share of new work from year 5: pooled {pooled:.1%}, median seed {mid:.1%}, "
        f"range {per_seed[0]:.1%}-{per_seed[-1]:.1%}"
        if per_seed
        else "no rows"
    )
    for group in ("associate", "partner"):
        s = shares(group, rows)
        lines.append(f"{group}s: " + ", ".join(f"{d} {v:.0%}" for d, v in s.items() if v))
    assoc = sum(n for r in rows for g, _, n in r.destinations if g == "associate")
    lines.append(
        f"associates to the firm's clients: {sum(r.to_clients for r in rows) / max(1, assoc):.1%}"
    )
    posts = sum(r.posts for r in rows)
    back = sum(r.returned for r in rows)
    seats = sum(r.appointed for r in rows)
    out = sum(r.secondments for r in rows)
    real = sum(len(r.real_moved) for r in rows)
    lines.append(
        f"posts {posts}, returned {back}, appointed {seats}, secondments {out}, real {real}"
    )
    return "\n".join(lines)


# --- T25 (the balance report's rows; docs/balance-targets.md) -------------------------------

PROGRAMME_FROM_TURN: Final = 96  # T25.programme reads January 2013 to December 2015: 3-5 years
# after the `alumni` strategy's programme starts in January 2010 (the dossier: "3-5 years")
LONG_RUN: Final = "steady-30y"  # T25's shares and destinations: steady to December 2034
PROGRAMME_RUN: Final = "careers:alumni"  # the programme's pseudo-run (ptk.balance.report)
# T25's bands: the dossier's candidates (docs/research/people-pack.md, Summary; US rows), as
# proposed to the product manager; tunable-exempt: targets
SHARE_BAND: Final = (0.08, 0.17)  # alumni's share of new work from year 5
PROGRAMME_BAND: Final = (0.02, 0.05)  # a programme's extra share, 3-5 years in (points)
TO_CLIENT_BAND: Final = (0.08, 0.12)  # of associates' departures, to one of the firm's clients
ASSOCIATE_BANDS: Final = {
    "firm": (0.40, 0.55),  # another firm, a rival on the books included
    "in_house": (0.18, 0.30),
    "government": (0.04, 0.10),
    "public": (0.02, 0.06),
    "out": (0.08, 0.15),
}
PARTNER_BANDS: Final = {
    "firm": (0.55, 0.75),  # another firm, a rival on the books included
    "in_house": (0.04, 0.10),
    "government": (0.02, 0.06),  # government or the bench
    "retired": (0.15, 0.30),
    "out": (0.03, 0.08),
}
MERGED: Final = {"rival": "firm", "bench": "government"}  # the dossier's columns


def t25_gated(target: str) -> bool:
    """T25's gates (the product manager, 2026-12-13): every row but the partner rows (other
    systems' outcomes: PT-M4's flight, PT-M5's approaches, the partnership's retirement) and
    the printed counts."""
    if target in ("T25.revolving", "T25.bench") or target.startswith("T25.partner."):
        return False
    return target.startswith("T25.")


def t25_score(value: float | None, band: str) -> float | None:
    """A known miss's score: the value above its band, minus the value below it (a larger
    score is worse either way); None inside it or without a band."""
    if value is None or "-" not in band or not band.endswith("%"):
        return None
    low, high = (float(x.rstrip("%")) / 100 for x in band.split("-", 1))
    if value > high:
        return value
    if value < low:
        return -value
    return None


def _grouped(group: str, rows: Sequence[Reading]) -> dict[str, float]:
    """Destinations' shares in the dossier's columns (a rival is another firm; for partners,
    the bench is with government; associates have no bench column)."""
    raw = shares(group, rows)
    out: dict[str, float] = {}
    for d, v in raw.items():
        key = MERGED.get(d, d) if group == "partner" or d == "rival" else d
        out[key] = out.get(key, 0.0) + v
    return out


def t25_rows(
    long_rows: Sequence[Reading], steady: Sequence[Reading], programme: Sequence[Reading]
) -> list[tuple[str, str, float | None, str, bool | None]]:
    """(target, measure, value, band, ok) for T25: alumni's share of new work and departures'
    destinations on steady's 30-year runs; a programme's extra share (the `alumni` pseudo-runs
    against steady's own 132-month runs, seed by seed); real people moved (never any)."""
    if not long_rows:
        return []
    out: list[tuple[str, str, float | None, str, bool | None]] = []

    def band(name: str, measure: str, v: float | None, b: tuple[float, float] | None) -> None:
        ok = None if b is None or v is None else b[0] <= v <= b[1]
        text = "-" if b is None else f"{b[0]:.0%}-{b[1]:.0%}"
        out.append((name, measure, v, text, ok))

    work = sum(r.new_work for r in long_rows)
    band(
        "T25.share",
        f"alumni's share of new work from 2009, steady to 2034 (n={len(long_rows)})",
        sum(r.alumni_work for r in long_rows) / work if work else None,
        SHARE_BAND,
    )
    # the product manager (2026-12-13): pooled over the seeds both runs read, as T25.share (a
    # median seed's gain reads 0 when most seeds' alumni send nothing in 2013-2015)
    by_seed = {r.seed: r for r in steady}
    paired = [(p, by_seed[p.seed]) for p in programme if p.seed in by_seed]
    with_work = sum(p.new_work for p, _ in paired)
    without_work = sum(s.new_work for _, s in paired)
    gain = (
        sum(p.alumni_work for p, _ in paired) / with_work
        - sum(s.alumni_work for _, s in paired) / without_work
        if with_work and without_work
        else None
    )
    band(
        "T25.programme",
        f"a programme's extra share, 2013-2015, seeds pooled (n={len(paired)})",
        gain,
        PROGRAMME_BAND,
    )
    assoc = sum(n for r in long_rows for g, _, n in r.destinations if g == "associate")
    band(
        "T25.to_client",
        "associates' departures to one of the firm's clients",
        sum(r.to_clients for r in long_rows) / assoc if assoc else None,
        TO_CLIENT_BAND,
    )
    for group, bands in (("associate", ASSOCIATE_BANDS), ("partner", PARTNER_BANDS)):
        got = _grouped(group, long_rows)
        for d in sorted(set(got) | set(bands)):
            if d not in bands and not got.get(d):
                continue
            band(f"T25.{group}.{d}", f"{group}s' departures: {d}", got.get(d, 0.0), bands.get(d))
    posts = sum(r.posts for r in long_rows)
    out.append(
        (
            "T25.revolving",
            "government posts a run; of the posts that ended, back in practice (the firm)",
            posts / len(long_rows),
            f"{sum(r.to_practice for r in long_rows)} ({sum(r.returned for r in long_rows)}) of "
            f"{sum(r.posts_ended for r in long_rows)} ended (55%-75% in practice)",
            None,
        )
    )
    out.append(
        (
            "T25.bench",
            "the firm's lawyers appointed judges a decade",
            sum(r.appointed for r in long_rows) / len(long_rows) / 3,
            "-",
            None,
        )
    )
    real = sum(len(r.real_moved) for r in long_rows)
    out.append(("T25.real", "real people given a career event (ADR PT-0013)", real, "0", real == 0))
    return out


__all__ = ["Reading", "off", "off_hashes", "off_recorded", "readings", "replace", "run_all"]
