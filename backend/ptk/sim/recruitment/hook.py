"""PT-M1b's implementation of the delegate hiring hook (`ptk.sim.interfaces`).

Each request becomes the same hiring action the player takes, with the delegate as actor,
so energy, the interview rule (ADR-0016), campus months and the offer pitch all apply
(ADR-0015). Views carry what the firm can see only. PT-M19e (sim-core 0.4, SC-0015): the
views and their reads are sim-core's (`simcore.hiring.hook`); the requests, their actions and
the energy keys stay Partner Track's.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from simcore.hiring import hook
from simcore.hiring.hook import CandidateView, HireView, SearchView
from simcore.hiring.records import with_person_states
from simcore.kernel.fastcopy import replace

from ptk.sim.data_models import Balance, GameData
from ptk.sim.interfaces import (
    CloseSearchRequest,
    DelegateHiringHook,
    HiringRequest,
    HookResult,
    InterviewRequest,
    OfferRequest,
    OpenSearchRequest,
    ReferenceCheckRequest,
    ScoutRequest,
)
from ptk.sim.ledger import LedgerBalances
from ptk.sim.recruitment.actions import (
    CloseSearch,
    HiringAction,
    Interview,
    MakeOffer,
    OpenSearch,
    ReferenceCheck,
    Scout,
    apply_hiring,
)
from ptk.sim.recruitment.costs import energy_cost
from ptk.sim.state import GameState


def _energy_key(request: HiringRequest) -> str:
    match request:
        case OpenSearchRequest():
            return request.channel
        case CloseSearchRequest():
            return "close_search"
        case InterviewRequest():
            return "interview"
        case ReferenceCheckRequest():
            return "reference_check"
        case ScoutRequest():
            return "scout"
        case OfferRequest():
            return "offer"


def to_action(request: HiringRequest, actor_id: int) -> HiringAction:
    match request:
        case OpenSearchRequest():
            return OpenSearch(
                actor_id=actor_id,
                role=request.role,
                channel=request.channel,
                level=request.level,
                school_tiers=request.school_tiers,
                plan_id=request.plan_id,
            )
        case CloseSearchRequest():
            return CloseSearch(actor_id=actor_id, search_id=request.search_id)
        case InterviewRequest():
            return Interview(actor_id=actor_id, candidate_id=request.candidate_id)
        case ReferenceCheckRequest():
            return ReferenceCheck(actor_id=actor_id, candidate_id=request.candidate_id)
        case ScoutRequest():
            return Scout(actor_id=actor_id, search_id=request.search_id)
        case OfferRequest():
            return MakeOffer(
                actor_id=actor_id,
                candidate_id=request.candidate_id,
                salary_cents=request.salary_cents,
                plan_id=request.plan_id,
                unit_id=request.unit_id,
            )


class HiringHook:
    def energy_cost(self, request: HiringRequest, balance: Balance) -> int:
        return energy_cost(_energy_key(request), balance)

    def energy_left(self, state: GameState, person_id: int) -> int | None:
        return hook.energy_left(state, person_id)

    def set_energy(self, state: GameState, person_id: int, energy: int) -> GameState:
        return with_person_states(state, [replace(state.person_state(person_id), energy=energy)])

    def searches(self, state: GameState, firm_id: int) -> tuple[SearchView, ...]:
        return hook.search_views(state, firm_id)

    def candidates(
        self, state: GameState, firm_id: int, role: str | None = None
    ) -> tuple[CandidateView, ...]:
        # a campus candidate's last month is the offer month (the campus pool's expiry)
        return hook.candidate_views(state, firm_id, _is_campus, role)

    def apply(
        self,
        state: GameState,
        request: HiringRequest,
        *,
        actor_id: int,
        draws: Callable[[], np.random.Generator],
        balance: Balance,
        data: GameData,
        balances: LedgerBalances,
    ) -> HookResult:
        out = apply_hiring(state, to_action(request, actor_id), draws, balance, data, balances)
        return HookResult(state=out.state, entries=out.entries, log=out.log)

    def hires(self, state: GameState, firm_id: int, turn: int) -> tuple[HireView, ...]:
        return hook.hire_views(state, firm_id, turn)


def _is_campus(channel: str) -> bool:
    return channel == "campus"


HIRING_HOOK: DelegateHiringHook = HiringHook()
