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
    return (
        data.model_copy(update={"careers": CareersData()}),
        balance.model_copy(update={"careers": None}),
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
    appointed: int = 0  # the firm's lawyers appointed judges (the founder included)
    secondments: int = 0
    real_moved: tuple[int, ...] = field(default=())  # never anything: ADR PT-0013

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


def readings(strategy: str, seed: int, turns: int = TURNS) -> Reading:
    from ptk.balance import state_cache as m30
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats
    from ptk.balance.strategies import PLAYABLE

    data, balance = m30.loaded()
    g = start_game(data, balance, seed, SCENARIO)
    script = PLAYABLE[strategy]
    new_work = 0
    before = _pairs(g)
    while g.state.turn < turns and not g.state.ended:
        if strategy != "do_nothing":
            fill_seats(g)
        script(g)
        g.turn()
        now = _pairs(g)
        if g.state.turn > FROM_TURN:
            new_work += len(now - before)
        before = now
    cs = g.state.careers
    alumni_work = sum(1 for r in cs.referrals if r.turn >= FROM_TURN)
    counts = Counter((a.group, a.destination) for a in cs.alumni)
    return Reading(
        strategy=strategy,
        seed=seed,
        turns=g.state.turn,
        new_work=new_work,
        alumni_work=alumni_work,
        destinations=tuple(
            (grp, d, counts[(grp, d)]) for grp in ("associate", "partner") for d in DESTINATIONS
        ),
        to_clients=sum(1 for a in cs.alumni if a.group == "associate" and a.to_client),
        posts=len(cs.posts),
        returned=sum(1 for p in cs.posts if p.status == "returned"),
        appointed=len(cs.appointments),
        secondments=len(cs.secondments),
        real_moved=real_events(g.state),
    )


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


__all__ = ["Reading", "off", "off_hashes", "off_recorded", "readings", "replace", "run_all"]
