"""PT-M30's player actions (ADR-0014: they take effect at once; ADR PT-0031).

- `StartProgramme`: the firm starts an alumni programme (its cost by tier, monthly).
- `StopProgramme`: it stops.
- `AcceptBench`: the founder accepts an offered seat on the bench; only with a successor named
  (Reece, 2026-12-12). Play passes to the successor at the month's people phase.
- `DeclineBench`: the founder declines it.
- `SecondAssociate`: an associate goes to a client for some months (`secondments.second`).
- `RecallSecondee`: they come back early.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Literal

from simcore.hiring.actions import acting_entity

from ptk.sim.careers import secondments
from ptk.sim.careers.models import Programme, with_offer
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState


@dataclass(frozen=True, slots=True)
class StartProgramme:
    actor_id: int
    kind: Literal["start_alumni_programme"] = "start_alumni_programme"


@dataclass(frozen=True, slots=True)
class StopProgramme:
    actor_id: int
    kind: Literal["stop_alumni_programme"] = "stop_alumni_programme"


@dataclass(frozen=True, slots=True)
class AcceptBench:
    actor_id: int
    offer_id: int
    kind: Literal["accept_bench"] = "accept_bench"


@dataclass(frozen=True, slots=True)
class DeclineBench:
    actor_id: int
    offer_id: int
    kind: Literal["decline_bench"] = "decline_bench"


@dataclass(frozen=True, slots=True)
class SecondAssociate:
    actor_id: int
    person_id: int
    client_id: int
    months: int
    kind: Literal["second_associate"] = "second_associate"


@dataclass(frozen=True, slots=True)
class RecallSecondee:
    actor_id: int
    secondment_id: int
    kind: Literal["recall_secondee"] = "recall_secondee"


CareersAction = (
    StartProgramme | StopProgramme | AcceptBench | DeclineBench | SecondAssociate | RecallSecondee
)
CAREERS_ACTION_TYPES: dict[str, type[Any]] = {
    "second_associate": SecondAssociate,
    "recall_secondee": RecallSecondee,
    "start_alumni_programme": StartProgramme,
    "stop_alumni_programme": StopProgramme,
    "accept_bench": AcceptBench,
    "decline_bench": DeclineBench,
}


def _answer(state: GameState, action: AcceptBench | DeclineBench) -> Outcome:
    from ptk.sim.family.succession import candidates, player_id

    cs = state.careers
    offer = cs.offer(action.offer_id)
    if offer is None or offer.status != "open" or offer.expires_turn < state.turn:
        raise InvalidActionError(f"no open offer {action.offer_id}")
    you = player_id(state)
    if you != offer.person_id or action.actor_id != you:
        raise InvalidActionError("only the founder it was offered to answers it")
    if isinstance(action, DeclineBench):
        return Outcome(
            replace(state, careers=with_offer(cs, replace(offer, status="declined"))), (), ()
        )
    life = state.founder_life.life(you)
    successor = life.successor_plan if life is not None else None
    if successor is None or successor not in candidates(state):
        raise InvalidActionError("name a successor (an equity partner) before accepting")
    return Outcome(
        replace(state, careers=with_offer(cs, replace(offer, status="accepted"))), (), ()
    )


def apply_careers_action(
    state: GameState, action: CareersAction, data: GameData, balance: Balance
) -> Outcome:
    if balance.careers is None:
        raise InvalidActionError("careers after the firm are not in this game")
    if isinstance(action, AcceptBench | DeclineBench):
        return _answer(state, action)
    firm_id = acting_entity(state, action.actor_id)
    if isinstance(action, SecondAssociate):
        made = secondments.second(
            state, firm_id, action.person_id, action.client_id, action.months, balance.careers
        )
        return Outcome(made, (), ())
    if isinstance(action, RecallSecondee):
        return Outcome(secondments.recall(state, firm_id, action.secondment_id), (), ())
    cs = state.careers
    if isinstance(action, StartProgramme):
        if cs.programme(firm_id) is not None:
            raise InvalidActionError("the firm already runs an alumni programme")
        prog = Programme(firm_id, state.turn)
        programmes = tuple(sorted((*cs.programmes, prog), key=lambda p: (p.firm_id, p.start_turn)))
        return Outcome(replace(state, careers=replace(cs, programmes=programmes)), (), ())
    running = cs.programme(firm_id)
    if running is None:
        raise InvalidActionError("the firm runs no alumni programme")
    programmes = tuple(
        replace(p, end_turn=state.turn) if p is running else p for p in cs.programmes
    )
    return Outcome(replace(state, careers=replace(cs, programmes=programmes)), (), ())
