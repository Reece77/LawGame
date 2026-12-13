"""Case actions (PT-M30a; ADR-0014: they take effect at once; ADR PT-0032).

- `CounterOffer`: the firm answers the other side's open offer with its own price; the other
  side accepts at once if it is at or under its ceiling (`settlement.ceiling_bp`), else its
  offer still stands. At most `offers.counter_max` counters to one offer.
- `InstructExpert`: an outside expert for a case; its fee is a disbursement (posted by the
  cases step next month), its report narrows the range now (the action's draw).
- `TrialStepAction`: the player plays the listed trial's next step with an approach (steady or
  press), with the action's draws; after the last step (or a granted motion) the verdict closes
  the matter.
- `DelegateTrial`: the lead plays the rest of the trial in the next month's work phase.

Answering an offer (accept or reject) is `RespondSettlement` (PT-M3a), which reads the file
when merit is on (`respond_on_file`). Every rule an action could break raises a `SimError` and
changes nothing.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Final, Literal

import numpy as np
from simcore.hiring.actions import acting_entity, spend_energy

from ptk.sim.cases.config import TRIAL_STEPS, Approach
from ptk.sim.cases.merit import case_kind, cases_cfg, evidence_step
from ptk.sim.cases.models import CaseFile, CaseOffer, with_file
from ptk.sim.cases.phase import instruct
from ptk.sim.cases.settlement import counter_accepted, lapse, settle_case
from ptk.sim.cases.trial import STEP_DRAWS, play_step, quality
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import MatterActionError, UnknownMatterError
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.intake import with_matter
from ptk.sim.matters.models import Matter
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState

type Draws = Callable[[], np.random.Generator]
BP: Final = 10_000  # tunable-exempt: basis points
EXPERT_PHASES: Final = frozenset({"pleadings", "discovery", "motions", "trial"})


@dataclass(frozen=True, slots=True)
class CounterOffer:
    actor_id: int
    matter_id: int
    fraction_bp: int  # the firm's price: a share of the stakes the client would recover
    kind: Literal["counter_offer"] = "counter_offer"


@dataclass(frozen=True, slots=True)
class InstructExpert:
    actor_id: int
    matter_id: int
    kind: Literal["instruct_expert"] = "instruct_expert"


@dataclass(frozen=True, slots=True)
class TrialStepAction:
    actor_id: int
    matter_id: int
    approach: Approach
    kind: Literal["trial_step"] = "trial_step"


@dataclass(frozen=True, slots=True)
class DelegateTrial:
    actor_id: int
    matter_id: int
    kind: Literal["delegate_trial"] = "delegate_trial"


type CaseAction = CounterOffer | InstructExpert | TrialStepAction | DelegateTrial

CASE_ACTION_TYPES: dict[str, type[CaseAction]] = {
    "counter_offer": CounterOffer,
    "instruct_expert": InstructExpert,
    "trial_step": TrialStepAction,
    "delegate_trial": DelegateTrial,
}


def _case(state: GameState, firm: int, matter_id: int, b: Balance) -> tuple[Matter, CaseFile]:
    if cases_cfg(b) is None:
        raise MatterActionError("case merit is off in this game")
    m = state.market.matter(matter_id)
    if m is None or m.firm_id != firm:
        raise UnknownMatterError(f"no matter {matter_id}")
    f = state.cases.file(matter_id)
    if f is None or not m.is_open:
        raise MatterActionError(f"{m.name} is not an open case with a file")
    return m, f


def _stage(m: Matter, f: CaseFile, data: GameData) -> str:
    if f.trial is not None:
        return "trial"
    phases = data.market.kinds[m.kind].phases
    return phases[min(m.phase_index, len(phases) - 1)].key


def _put(state: GameState, m: Matter, f: CaseFile) -> GameState:
    return replace(state, market=with_matter(state.market, m), cases=with_file(state.cases, f))


def counter_offer(state: GameState, a: CounterOffer, b: Balance, data: GameData) -> Outcome:
    firm = acting_entity(state, a.actor_id)
    m, f = _case(state, firm, a.matter_id, b)
    cfg = cases_cfg(b)
    assert cfg is not None
    if f.open_offer is None or m.settlement is None or state.turn > m.settlement.expires_turn:
        raise MatterActionError(f"{m.name} has no open settlement offer")
    if not 0 <= a.fraction_bp <= BP:
        raise MatterActionError("a counter-offer is 0-100% of the stakes")
    if a.fraction_bp <= m.settlement.fraction_bp:
        raise MatterActionError("a counter-offer asks for more than the offer; accept it instead")
    if f.counters >= cfg.offers.counter_max:
        raise MatterActionError(f"the other side will hear no more counters on {m.name}")
    state = spend_energy(state, a.actor_id, "counter_offer", cfg.energy["counter"])
    stage = _stage(m, f, data)
    ours = CaseOffer(turn=state.turn, stage=stage, by="firm", fraction_bp=a.fraction_bp)
    people = {p.id: p for p in state.people}
    if counter_accepted(m, f, a.fraction_bp, stage, b, cfg):
        f = replace(f, offers=(*f.offers[:-1], replace(f.offers[-1], result="countered"), ours))
        market, f, item = settle_case(
            state.market, m, f, a.fraction_bp, state.turn, "firm", data, b, people
        )
        return Outcome(
            state=replace(state, market=market, cases=with_file(state.cases, f)), log=(item,)
        )
    open_offer = f.offers[-1]
    rejected = replace(ours, result="rejected", answered_by="firm")
    f = replace(f, offers=(*f.offers[:-1], rejected, open_offer), counters=f.counters + 1)
    item = inbox_item(
        state.turn,
        firm,
        "counter_rejected",
        link_kind="matter",
        link_id=m.id,
        matter=m.name,
        counter_cents=m.stakes_cents * a.fraction_bp // BP,
    )
    return Outcome(state=_put(state, m, f), log=(item,))


def respond_on_file(
    state: GameState, m: Matter, accept: bool, b: Balance, data: GameData
) -> Outcome | None:
    """PT-M3a's `RespondSettlement` with merit on: the firm's advice, which the client takes;
    None when the matter has no file (PT-M3a's path)."""
    f = state.cases.file(m.id)
    if cases_cfg(b) is None or f is None or m.settlement is None:
        return None
    if not accept:
        m2, f = lapse(m, f, "rejected", "firm")
        return Outcome(state=_put(state, m2, f))
    people = {p.id: p for p in state.people}
    market, f, item = settle_case(
        state.market, m, f, m.settlement.fraction_bp, state.turn, "firm", data, b, people
    )
    return Outcome(
        state=replace(state, market=market, cases=with_file(state.cases, f)), log=(item,)
    )


def instruct_expert(
    state: GameState, a: InstructExpert, draws: Draws, b: Balance, data: GameData
) -> Outcome:
    firm = acting_entity(state, a.actor_id)
    m, f = _case(state, firm, a.matter_id, b)
    cfg = cases_cfg(b)
    assert cfg is not None
    kind = data.market.kinds[m.kind]
    if not any(p.key == "trial" for p in kind.phases) or case_kind(m, data) is None:
        raise MatterActionError(f"{m.name} is not a court case")
    if f.expert_turn is not None:
        raise MatterActionError(f"{m.name} has an expert already")
    if f.trial is not None and f.trial.steps:
        raise MatterActionError(f"the trial of {m.name} has begun")
    state = spend_energy(state, a.actor_id, "instruct_expert", cfg.energy["expert"])
    f = instruct(f, m, state.turn, cfg)
    m, f = evidence_step(m, f, "expert", float(draws().random()), state.turn, cfg)
    item = inbox_item(
        state.turn,
        firm,
        "expert_instructed",
        link_kind="matter",
        link_id=m.id,
        matter=m.name,
        fee_cents=f.expert_cents,
    )
    return Outcome(state=_put(state, m, f), log=(item,))


def _trial(state: GameState, firm: int, matter_id: int, b: Balance) -> tuple[Matter, CaseFile]:
    m, f = _case(state, firm, matter_id, b)
    if f.trial is None or f.trial.status != "listed":
        raise MatterActionError(f"{m.name} has no trial under way")
    return m, f


def trial_step(
    state: GameState, a: TrialStepAction, draws: Draws, b: Balance, data: GameData
) -> Outcome:
    from ptk.sim.matters.progress import close_matter

    firm = acting_entity(state, a.actor_id)
    m, f = _trial(state, firm, a.matter_id, b)
    cfg = cases_cfg(b)
    assert cfg is not None and f.trial is not None
    if f.trial.delegated:
        raise MatterActionError(f"the trial of {m.name} is left to its lead")
    if a.approach not in ("steady", "press"):
        raise MatterActionError("a step's approach is steady or press")
    state = spend_energy(state, a.actor_id, "trial_step", cfg.energy["trial"])
    if f.open_offer is not None:  # the trial has begun: a standing offer falls away
        m, f = lapse(m, f, "lapsed", None)
    people = {p.id: p for p in state.people}
    f, outcome = play_step(m, f, a.approach, False, draws().random(STEP_DRAWS), people, b)
    assert f.trial is not None
    logs: list[LogItem] = []
    if outcome is None:
        return Outcome(state=_put(state, m, f))
    q = quality(m, f, people, b)
    f = replace(f, trial=replace(f.trial, verdict_turn=state.turn), closed_turn=state.turn)
    market, item = close_matter(with_matter(state.market, m), m, outcome, q, state.turn, b)
    logs.append(item)
    return Outcome(
        state=replace(state, market=market, cases=with_file(state.cases, f)), log=tuple(logs)
    )


def delegate_trial(state: GameState, a: DelegateTrial, b: Balance) -> Outcome:
    firm = acting_entity(state, a.actor_id)
    m, f = _trial(state, firm, a.matter_id, b)
    assert f.trial is not None
    if f.trial.delegated:
        raise MatterActionError(f"the trial of {m.name} is already left to its lead")
    f = replace(f, trial=replace(f.trial, delegated=True))
    return Outcome(state=_put(state, m, f))


def apply_case_action(
    state: GameState, action: CaseAction, draws: Draws, balance: Balance, data: GameData
) -> Outcome:
    match action:
        case CounterOffer():
            return counter_offer(state, action, balance, data)
        case InstructExpert():
            return instruct_expert(state, action, draws, balance, data)
        case TrialStepAction():
            return trial_step(state, action, draws, balance, data)
        case DelegateTrial():
            return delegate_trial(state, action, balance)


TRIAL_STEP_COUNT: Final = len(TRIAL_STEPS)
