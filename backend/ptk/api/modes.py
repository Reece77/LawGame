"""Modes endpoints and schemas (PT-M29 sub-tasks 4-6; ADR PT-0030; design note Parts C and D).

- `GET /api/challenges`: the challenges a New Game can start, with their goals, limits and
  deadline in words.
- `GET /api/challenge-rankings`: the save directory's challenge rankings (`rankings.json`),
  each challenge's best rows.
- `GET /api/saves/{slug}/mode`: how a save plays: its first month, its challenge and verdict.
- `GET /api/saves/{slug}/tutorial`, `POST .../tutorial` (on or off), `POST .../tutorial/skip`:
  the tutorial's steps and progress. The tutorial is a save-level row outside the game's state;
  turning it on, off or skipping it changes no result.

Nothing hidden is read: goals are judged on published or the player's own figures.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel
from simcore.kernel.calendar import format_turn
from simcore.kernel.money import format_money

from ptk import loader
from ptk.config import get_settings
from ptk.db import challenge_rankings, saves, tutorial_io
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.models import SaveMetaRow
from ptk.db.modes_io import load_modes
from ptk.db.state_io import META_ID
from ptk.sim.data_models import GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.modes.config import ChallengeDef, GoalSpec
from ptk.sim.modes.models import ModesState, start_turn
from ptk.sim.modes.tutorial import current

MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


class ChallengeOut(BaseModel):
    id: str
    name: str
    description: str
    starts: list[str]  # scenario ids it may be played from; [] any
    goals: list[str]  # each goal in words
    keep: list[str]  # goals that must hold every month
    limits: list[str]  # each limit's reason
    deadline_label: str
    ironman_only: bool


class RankingRowOut(BaseModel):
    save: str
    firm_name: str
    start: str
    difficulty: str
    result: str
    month_label: str
    score: int


class ChallengeRankingOut(BaseModel):
    challenge: str
    name: str
    rows: list[RankingRowOut]


class ModeOut(BaseModel):
    kind: str  # campaign or challenge
    start_label: str  # the firm's first month
    challenge: ChallengeOut | None
    result: str | None  # success or failure, once judged
    result_label: str | None
    score: int


class TutorialStepOut(BaseModel):
    key: str
    title: str
    text: str
    screen: str  # the route under the game ("" the Overview)
    control: str
    months_label: str
    done: bool
    offered: bool


class TutorialOut(BaseModel):
    on: bool
    skipped: bool
    month: int  # the firm's month (1 = its first)
    current: str | None  # the step to show, None when none is open
    finished: bool  # every step done
    steps: list[TutorialStepOut]


class TutorialIn(BaseModel):
    on: bool


def _ym_label(ym: tuple[int, int]) -> str:
    return f"{MONTHS[ym[1] - 1]} {ym[0]}"


def _dollars(cents: int) -> str:
    return format_money(cents)


def goal_text(goal: GoalSpec) -> str:
    if goal.kind == "revenue_place":
        return f"Place in the top {goal.value} of the revenue table for fiscal {goal.year}"
    if goal.kind == "revenue":
        return f"Revenue of at least {_dollars(goal.value)} in fiscal {goal.year}"
    if goal.kind == "pep":
        return f"Profit per equity partner of at least {_dollars(goal.value)} in fiscal {goal.year}"
    if goal.kind == "lawyers":
        return f"At least {goal.value} lawyers on the books"
    if goal.kind == "offices":
        return f"Offices in at least {goal.value} cities across {goal.regions} regions"
    return "The founding partner stays managing partner"


def challenge_out(c: ChallengeDef) -> ChallengeOut:
    return ChallengeOut(
        id=c.id,
        name=c.name,
        description=c.description,
        starts=list(c.starts),
        goals=[goal_text(g) for g in c.goals],
        keep=[goal_text(g) for g in c.keep],
        limits=[lim.reason for lim in c.limits],
        deadline_label=_ym_label(c.deadline_ym),
        ironman_only=c.ironman_only,
    )


def rankings_out(save_dir: Path, data: GameData) -> list[ChallengeRankingOut]:
    rows = challenge_rankings.read_rankings(save_dir)
    names = {c.id: c.name for c in data.challenges}
    out = []
    for cid in [c.id for c in data.challenges] + sorted({r.challenge for r in rows} - set(names)):
        mine = [r for r in rows if r.challenge == cid]
        out.append(
            ChallengeRankingOut(
                challenge=cid,
                name=names.get(cid, cid),
                rows=[
                    RankingRowOut(
                        save=r.save,
                        firm_name=r.firm_name,
                        start=r.start,
                        difficulty=r.difficulty,
                        result=r.result,
                        month_label=_ym_label((r.year, r.month)),
                        score=r.score,
                    )
                    for r in mine
                ],
            )
        )
    return out


def _small(path: Path) -> tuple[ModesState, tuple[int, int], int]:
    """The save's mode, start month and month now, from its small rows only (every screen's
    header asks for the mode: never the whole state)."""
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session:
        meta = session.get(SaveMetaRow, META_ID)
        if meta is None:
            raise NotFoundError("the save has no record")
        return load_modes(session), (meta.start_year, meta.start_month), meta.current_turn


def mode_out(modes: ModesState, start: tuple[int, int], data: GameData) -> ModeOut:
    mode = modes.mode
    found = data.challenge(mode.challenge) if mode is not None and mode.challenge else None
    judged = mode.result_turn if mode is not None else None
    return ModeOut(
        kind=mode.kind if mode is not None else "campaign",
        start_label=format_turn(start_turn(mode), start),
        challenge=challenge_out(found) if found is not None else None,
        result=mode.result if mode is not None else None,
        result_label=format_turn(judged, start) if judged is not None else None,
        score=mode.score if mode is not None else 0,
    )


def tutorial_out(path: Path, data: GameData) -> TutorialOut:
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session:
        tutorial = tutorial_io.load_tutorial(session)
        views = tutorial_io.saved_views(session, data)
    now = current(views) if tutorial.active else None
    return TutorialOut(
        on=tutorial.on,
        skipped=tutorial.skipped,
        month=views[0].month if views else 1,
        current=now.step.key if now is not None else None,
        finished=all(v.done for v in views),
        steps=[
            TutorialStepOut(
                key=v.step.key,
                title=v.step.title,
                text=v.step.text,
                screen=v.step.screen,
                control=v.step.control,
                months_label=(
                    f"month {v.step.months[0]}"
                    if v.step.months[0] == v.step.months[1]
                    else f"months {v.step.months[0]}-{v.step.months[1]}"
                ),
                done=v.done,
                offered=v.offered,
            )
            for v in views
        ],
    )


def _set_tutorial(path: Path, data: GameData, *, on: bool | None, skip: bool) -> None:
    """Turn the tutorial on or off, or skip it. Turning it on ticks what is already done (the
    one write that reads the whole state)."""
    state = saves.read_state(path)[0] if on else None
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        t = tutorial_io.load_tutorial(session)
        if state is not None:
            t = tutorial_io.ticked(session, state, data)
        if on is not None:
            t = tutorial_io.Tutorial(on=on, skipped=False if on else t.skipped, done=t.done)
        if skip:
            t = tutorial_io.Tutorial(on=t.on, skipped=True, done=t.done)
        tutorial_io.write_tutorial(session, t)


def make_modes_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()

    @router.get("/api/challenges", response_model=list[ChallengeOut], operation_id="getChallenges")
    def get_challenges() -> list[ChallengeOut]:
        return [challenge_out(c) for c in loader.game_data().challenges]

    @router.get(
        "/api/challenge-rankings",
        response_model=list[ChallengeRankingOut],
        operation_id="getChallengeRankings",
    )
    def get_challenge_rankings() -> list[ChallengeRankingOut]:
        return rankings_out(get_settings().resolved_save_dir(), loader.game_data())

    @router.get(
        "/api/saves/{slug}/mode", response_model=ModeOut, responses=errors, operation_id="getMode"
    )
    def get_mode(slug: str) -> ModeOut:
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        modes, start, _ = _small(path)
        return mode_out(modes, start, loader.game_data())

    @router.get(
        "/api/saves/{slug}/tutorial",
        response_model=TutorialOut,
        responses=errors,
        operation_id="getTutorial",
    )
    def get_tutorial(slug: str) -> TutorialOut:
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        return tutorial_out(path, loader.game_data())

    @router.post(
        "/api/saves/{slug}/tutorial",
        response_model=TutorialOut,
        responses=errors,
        operation_id="setTutorial",
    )
    def set_tutorial(slug: str, body: TutorialIn) -> TutorialOut:
        """Turn the tutorial on (from its first open step) or off."""
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        _set_tutorial(path, loader.game_data(), on=body.on, skip=False)
        return tutorial_out(path, loader.game_data())

    @router.post(
        "/api/saves/{slug}/tutorial/skip",
        response_model=TutorialOut,
        responses=errors,
        operation_id="skipTutorial",
    )
    def skip_tutorial(slug: str) -> TutorialOut:
        """Skip the rest of the tutorial (it can be turned on again)."""
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        _set_tutorial(path, loader.game_data(), on=None, skip=True)
        return tutorial_out(path, loader.game_data())

    return router
