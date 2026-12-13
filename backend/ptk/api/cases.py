"""Case and trial endpoints (PT-M30a sub-task 6; ADR PT-0032; spec 16's Matter and Trial screens).

The Matter screen's **Case view**: the side the client takes, the stage, the firm's range as a
chance at trial (from the revealed range only, with opposing counsel assumed of the usual
quality), every offer and counter-offer in money, an expert. The **Trial screen**: a trial week's
steps as played (the approach, whether the lead chose it, how it went in words, the rulings) and
the result. Writes are one action each (`saves.run_action`).

Hidden values never appear (CLAUDE.md section 10; ADR PT-0032 7): not the merit, nor any side's
error, nor the other side's ceiling, nor a step's swing as a number; offers are money, never a
share of the stakes.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field
from simcore.kernel.calendar import format_turn

from ptk import loader
from ptk.api.matters import MatterOut, matter_view
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.cases.actions import (
    CaseAction,
    CounterOffer,
    DelegateTrial,
    InstructExpert,
    TrialStepAction,
)
from ptk.sim.cases.config import TRIAL_STEPS
from ptk.sim.cases.models import TrialWeek
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import MatterActionError, NotFoundError
from ptk.sim.state import GameState

BP = 10_000  # tunable-exempt: basis points
WENT = 0.1  # tunable-exempt: a step's swing beyond this (logit points) reads "well" or "badly"
STEP_LABELS = {
    "openings": "Openings",
    "claimant_witnesses": "The claimant's witnesses",
    "defence_witnesses": "The defence's witnesses",
    "experts": "The experts",
    "closings": "Closings and the verdict",
}


class RulingOut(BaseModel):
    subject: str
    movant: Literal["firm", "other_side"]
    granted: bool


class TrialStepOut(BaseModel):
    key: str
    label: str
    played: bool
    approach: Literal["steady", "press"] | None
    by_lead: bool
    went: Literal["well", "evenly", "badly"] | None
    rulings: list[RulingOut]


class TrialOut(BaseModel):
    matter_id: int
    matter: str
    client: str
    side: Literal["claimant", "defendant"]
    court: str | None
    judge: str | None
    lead: str | None
    days: int
    listed_label: str
    status: Literal["listed", "verdict", "settled", "ended"]
    delegated: bool
    steps: list[TrialStepOut]
    next_step: str | None
    can_step: bool
    result: str | None  # the matter's outcome once it has ended


class TrialRowOut(BaseModel):
    matter_id: int
    matter: str
    status: Literal["listed", "verdict", "settled", "ended"]
    listed_label: str
    result: str | None


class CaseCounterIn(BaseModel):
    amount_cents: int = Field(gt=0)


class StepIn(BaseModel):
    approach: Literal["steady", "press"]


def _went(swing: float) -> Literal["well", "evenly", "badly"]:
    return "well" if swing > WENT else "badly" if swing < -WENT else "evenly"


def trial_out(state: GameState, matter_id: int, data: GameData, b: Balance) -> TrialOut:
    m = state.market.matter(matter_id)
    f = state.cases.file(matter_id)
    if m is None or m.firm_id != state.player.id or f is None or f.trial is None:
        raise NotFoundError(f"no trial for matter {matter_id}")
    t: TrialWeek = f.trial
    played = {s.step: s for s in t.steps}
    steps = []
    for i, key in enumerate(TRIAL_STEPS):
        s = played.get(i)
        steps.append(
            TrialStepOut(
                key=key,
                label=STEP_LABELS[key],
                played=s is not None,
                approach=None if s is None else s.approach,
                by_lead=s is not None and s.delegated,
                went=None if s is None else _went(s.swing),
                rulings=[]
                if s is None
                else [
                    RulingOut(
                        subject=r.subject,
                        movant="firm" if r.movant == f.side else "other_side",
                        granted=r.granted,
                    )
                    for r in s.rulings
                ],
            )
        )
    listed = t.status == "listed" and m.is_open
    lead = state.person(m.lead_id) if m.lead_id is not None else None
    judge = state.market.judge(m.judge_id) if m.judge_id is not None else None
    return TrialOut(
        matter_id=m.id,
        matter=m.name,
        client=state.market.client(m.client_id).name,
        side=f.side,
        court=data.courts.court(m.court).label if m.court else None,
        judge=None if judge is None else f"{judge.first_name} {judge.last_name}",
        lead=None if lead is None else f"{lead.first_name} {lead.last_name}",
        days=t.days,
        listed_label=format_turn(t.listed_turn, state.save_meta.start_ym),
        status=t.status,
        delegated=t.delegated,
        steps=steps,
        next_step=TRIAL_STEPS[len(t.steps)] if listed and len(t.steps) < len(TRIAL_STEPS) else None,
        can_step=listed and not t.delegated and len(t.steps) < len(TRIAL_STEPS),
        result=None if m.is_open else m.outcome,
    )


def trial_rows(state: GameState) -> list[TrialRowOut]:
    out = []
    for f in reversed(state.cases.files):
        m = state.market.matter(f.matter_id)
        if f.trial is None or m is None:
            continue
        out.append(
            TrialRowOut(
                matter_id=m.id,
                matter=m.name,
                status=f.trial.status,
                listed_label=format_turn(f.trial.listed_turn, state.save_meta.start_ym),
                result=None if m.is_open else m.outcome,
            )
        )
    return out


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _state(slug: str) -> GameState:
    return saves.read_state(_path(slug))[0]


def _act(slug: str, make: Any) -> GameState:
    path = _path(slug)
    state = saves.read_state(path)[0]
    founder = state.founder_of(state.player.id)
    if founder is None:
        raise NotFoundError("the firm has no founding partner to act")
    action: CaseAction = make(founder)
    saves.run_action(path, action, loader.balance(), loader.game_data())
    return saves.read_state(path)[0]


def counter_fraction(state: GameState, matter_id: int, amount_cents: int) -> int:
    m = state.market.matter(matter_id)
    if m is None or m.firm_id != state.player.id:
        raise NotFoundError(f"no matter {matter_id}")
    if m.stakes_cents <= 0:
        raise MatterActionError(f"{m.name} has nothing at stake to settle")
    return min(BP, round(amount_cents * BP / m.stakes_cents))


def make_cases_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}"
    matter_kw: dict[str, Any] = {"response_model": MatterOut, "responses": errors}
    trial_kw: dict[str, Any] = {"response_model": TrialOut, "responses": errors}

    def matter_out(state: GameState, matter_id: int) -> MatterOut:
        return matter_view(state, matter_id, loader.game_data(), loader.balance())

    def trial(state: GameState, matter_id: int) -> TrialOut:
        return trial_out(state, matter_id, loader.game_data(), loader.balance())

    @router.post(f"{base}/matters/{{matter_id}}/counter", operation_id="counterOffer", **matter_kw)
    def counter(slug: str, matter_id: int, body: CaseCounterIn) -> MatterOut:
        """PT-M30a: answer the other side's offer with the firm's own price."""
        fraction = counter_fraction(_state(slug), matter_id, body.amount_cents)
        return matter_out(_act(slug, lambda a: CounterOffer(a, matter_id, fraction)), matter_id)

    @router.post(f"{base}/matters/{{matter_id}}/expert", operation_id="instructExpert", **matter_kw)
    def expert(slug: str, matter_id: int) -> MatterOut:
        """PT-M30a: instruct an outside expert (a disbursement); the range narrows."""
        return matter_out(_act(slug, lambda a: InstructExpert(a, matter_id)), matter_id)

    @router.get(
        f"{base}/trials",
        response_model=list[TrialRowOut],
        responses=errors,
        operation_id="listTrials",
    )
    def list_trials(slug: str) -> list[TrialRowOut]:
        return trial_rows(_state(slug))

    @router.get(f"{base}/trials/{{matter_id}}", operation_id="getTrial", **trial_kw)
    def get_trial(slug: str, matter_id: int) -> TrialOut:
        return trial(_state(slug), matter_id)

    @router.post(f"{base}/trials/{{matter_id}}/step", operation_id="playTrialStep", **trial_kw)
    def step(slug: str, matter_id: int, body: StepIn) -> TrialOut:
        """PT-M30a: play the trial's next step with an approach."""
        return trial(_act(slug, lambda a: TrialStepAction(a, matter_id, body.approach)), matter_id)

    @router.post(f"{base}/trials/{{matter_id}}/delegate", operation_id="delegateTrial", **trial_kw)
    def delegate(slug: str, matter_id: int) -> TrialOut:
        """PT-M30a: leave the rest of the trial to its lead (played next month)."""
        return trial(_act(slug, lambda a: DelegateTrial(a, matter_id)), matter_id)

    return router


__all__ = ["make_cases_router", "trial_out"]
