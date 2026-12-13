"""Delegated hiring in phase 2 (TST formulas.md 13.10, ADR-0015).

Ported from backend/tst/sim/org/delegates.py @ 02fba2aa (Tech Startup Tycoon); changed:
hiring is reached only through PT-M1b's delegate hook (`ptk.sim.interfaces`), so every step
is a hook request applied as the delegate; the delegate's own energy is the hook's, given
each month here (`org.delegates.energy_per_month`) and spent by the hook's costs; a plan's
hires are placed in its unit from the hook's accepted offers; campus plans hire a practice
group's first-year class (the hook only lets campus offers through in the offer month);
scouting is per search; TST's executives-with-authority reuse is not ported.

For each active plan in id order, its delegate opens a search if the plan is short and none
is open for the role, interviews the best candidates the firm does not know well, scouts
with leftover energy, and makes offers. Choosing is deterministic and reads only what the
firm can see (revealed ranges, ADR-0007); randomness happens only inside the hook's
requests, from stream `delegate` keyed (person_id, n), where n counts that delegate's
accepted requests this turn. Replay recomputes these actions from the plans in state.

sim-core 0.4 (SC-0017): the month's machinery is sim-core's (`simcore.org.delegates.work_plans`
over a `Delegation`); Partner Track supplies `PTDelegation` (its hook's requests and views,
what the firm can see, its levels, its log line) and turns each `DelegateStep` into its own
replayable `DelegateAction` (the decision-log payload keeps `firm_id`).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from typing import Final

from simcore.hiring.hook import CandidateView, HireView, SearchView
from simcore.kernel.money import Cents
from simcore.kernel.scale import PRIMARY_WEIGHT, SECONDARY_WEIGHT
from simcore.org.authority import Applied, Draws
from simcore.org.delegates import DelegateStep, activity_text, work_plans
from simcore.org.models import HiringPlan, OrgState, PlanActivity
from simcore.people.models import PA_KEY
from simcore.people.reveal import revealed_range

from ptk.sim.action_checks import check_action
from ptk.sim.data_models import Balance, GameData
from ptk.sim.firmorg.actions import may_own_plan, with_org
from ptk.sim.firmorg.kinds import POTENTIAL_LEVELS
from ptk.sim.interfaces import (
    CloseSearchRequest,
    DelegateHiringHook,
    HiringChannel,
    HiringRequest,
    InterviewRequest,
    OfferRequest,
    OpenSearchRequest,
    ScoutRequest,
)
from ptk.sim.ledger import BalanceKey, LedgerBalances, LedgerEntry, apply_entries
from ptk.sim.log import LogItem
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

ANY_CHANNEL: HiringChannel = "job_post"  # a plan on channel "any" searches with a job post
DELEGATE_STREAM = "delegate"  # keyed (person_id, n): the one call site (ADR-0013, ADR-0015)

type Balances = dict[BalanceKey, Cents]


@dataclass(frozen=True, slots=True)
class DelegateAction:
    """One request a delegate's hook accepted, in the order taken (ADR-0015 section 5)."""

    firm_id: int
    actor_id: int
    plan_id: int
    request: HiringRequest

    def payload(self) -> dict[str, object]:
        """The decision_log payload: the request's fields and its type."""
        return {
            "actor_id": self.actor_id,
            "firm_id": self.firm_id,
            "plan_id": self.plan_id,
            "request": type(self.request).__name__,
            **{f"request_{k}": v for k, v in asdict(self.request).items()},
        }


# --- Ranking from what the firm can see ---------------------------------------------------------


def known_score(state: GameState, firm_id: int, person_id: int, data: GameData) -> float:
    """The firm's displayed range midpoints of the role's skills, primary x 3 (13.10)."""
    reveal = state.reveal(firm_id, person_id)
    if reveal is None:
        return 0.0
    person = state.person(person_id)
    role = data.role(person.role)

    def mid(skill: str) -> float:
        lo, hi = revealed_range(person, reveal, skill)
        return (lo + hi) / 2

    return PRIMARY_WEIGHT * sum(mid(s) for s in role.primary) + SECONDARY_WEIGHT * sum(
        mid(s) for s in role.secondary
    )


def known_potential(state: GameState, firm_id: int, person_id: int) -> float:
    """Midpoint of the firm's displayed potential range (13.10 focus potential)."""
    reveal = state.reveal(firm_id, person_id)
    if reveal is None:
        return 0.0
    lo, hi = revealed_range(state.person(person_id), reveal, PA_KEY)
    return (lo + hi) / 2


# --- Partner Track's delegation ------------------------------------------------------------------


# PT-M29: the player action kind each delegate request stands for (`action_checks`)
REQUEST_KINDS: Final = {
    "OpenSearchRequest": "open_search",
    "CloseSearchRequest": "close_search",
    "InterviewRequest": "interview",
    "ReferenceCheckRequest": "reference_check",
    "ScoutRequest": "scout",
    "OfferRequest": "make_offer",
}


@dataclass(frozen=True, slots=True)
class PTDelegation:
    """sim-core's `Delegation` (and `OrgAccess`) over PT-M1b's delegate hook."""

    hook: DelegateHiringHook | None
    balance: Balance
    data: GameData

    def _hook(self) -> DelegateHiringHook:
        assert self.hook is not None
        return self.hook

    # the org sub-state and the books
    def org(self, state: GameState) -> OrgState:
        return state.org

    def with_org(self, state: GameState, org: OrgState) -> GameState:
        return with_org(state, org)

    def entities(self, state: GameState) -> Sequence[int]:
        return tuple(f.id for f in state.firms)

    def employer_of(self, state: GameState, person_id: int) -> int | None:
        return state.employer_of(person_id)

    def may_own_plan(self, state: GameState, person_id: int) -> bool:
        return may_own_plan(state, person_id, self.balance)

    # what the firm can see of people
    def known_score(self, state: GameState, entity_id: int, person_id: int) -> float:
        return known_score(state, entity_id, person_id, self.data)

    def known_potential(self, state: GameState, entity_id: int, person_id: int) -> float:
        return known_potential(state, entity_id, person_id)

    def potential_level(self, level: str) -> bool:
        return level in POTENTIAL_LEVELS

    # the hiring system
    def energy_cost(self, request: HiringRequest) -> int:
        return self._hook().energy_cost(request, self.balance)

    def energy_left(self, state: GameState, person_id: int) -> int | None:
        return self._hook().energy_left(state, person_id)

    def set_energy(self, state: GameState, person_id: int, energy: int) -> GameState:
        return self._hook().set_energy(state, person_id, energy)

    def searches(self, state: GameState, entity_id: int) -> tuple[SearchView, ...]:
        return self._hook().searches(state, entity_id)

    def candidates(self, state: GameState, entity_id: int, role: str) -> tuple[CandidateView, ...]:
        return self._hook().candidates(state, entity_id, role)

    def hires(self, state: GameState, entity_id: int, turn: int) -> tuple[HireView, ...]:
        return self._hook().hires(state, entity_id, turn)

    def apply(
        self,
        state: GameState,
        request: HiringRequest,
        *,
        actor_id: int,
        draws: Draws,
        balances: Balances,
    ) -> Applied[GameState, LedgerEntry, LogItem]:
        # PT-M29: a game's rules (challenges) see a delegate's request as the player's action
        check_action(state, REQUEST_KINDS.get(type(request).__name__, ""), self.data, request)
        out = self._hook().apply(
            state,
            request,
            actor_id=actor_id,
            draws=draws,
            balance=self.balance,
            data=self.data,
            balances=balances,
        )
        return Applied(out.state, out.entries, out.log)

    def advance(self, balances: Balances, entries: tuple[LedgerEntry, ...]) -> Balances:
        return apply_entries(balances, entries)

    # the requests a delegate sends
    def open_search(
        self, role: str, channel: str, level: str | None, plan_id: int
    ) -> HiringRequest:
        return OpenSearchRequest(
            role=role,
            channel=channel,  # type: ignore[arg-type]  # search_channel's HiringChannel
            level=level,
            plan_id=plan_id,
        )

    def interview(self, candidate_id: int) -> HiringRequest:
        return InterviewRequest(candidate_id)

    def scout(self, search_id: int) -> HiringRequest:
        return ScoutRequest(search_id)

    def offer(
        self, candidate_id: int, salary_cents: int, plan_id: int, unit_id: int | None
    ) -> HiringRequest:
        return OfferRequest(
            candidate_id=candidate_id, salary_cents=salary_cents, plan_id=plan_id, unit_id=unit_id
        )

    def close_search(self, search_id: int) -> HiringRequest:
        return CloseSearchRequest(search_id)

    # the month's terms, and the log of a plan's activity
    def search_channel(self, plan_channel: str) -> str:
        return ANY_CHANNEL if plan_channel == "any" else plan_channel

    def plan_log(self, state: GameState, plan: HiringPlan, activity: PlanActivity) -> LogItem:
        owner = state.person(plan.owner_id)
        role_label = self.data.role(plan.role).label.lower()
        return LogItem(
            turn=state.turn,
            entity_id=plan.entity_id,
            kind="plan_activity",
            message=(
                f"{owner.first_name} {owner.last_name} "
                f"{activity_text(activity, role_label, plan.focus)}"
            ),
            link_kind="person",
            link_id=owner.id,
        )


def run_delegates(
    state: GameState,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
    balances: LedgerBalances,
    hook: DelegateHiringHook | None,
) -> tuple[GameState, tuple[LedgerEntry, ...], tuple[LogItem, ...], tuple[DelegateAction, ...]]:
    """Phase 2 for every firm's delegates (ADR-0015). Plans act in id order. Without a
    hiring system (`hook` None) plans only pause when their owners leave."""
    world = PTDelegation(hook, balance, data)
    run = work_plans(
        state,
        turn=state.turn,
        world=world if hook is not None else None,
        access=world,
        rng=rng,
        stream=DELEGATE_STREAM,
        balances=dict(balances),
        energy_per_month=balance.org.delegates.energy_per_month,
        reserve=balance.org.delegates.reserve,
    )
    return run.state, run.entries, run.log, tuple(_action(s) for s in run.taken)


def _action(step: DelegateStep[HiringRequest]) -> DelegateAction:
    return DelegateAction(step.entity_id, step.actor_id, step.plan_id, step.request)


def available_hook(load: Callable[[], DelegateHiringHook]) -> DelegateHiringHook | None:
    """PT-M1b's hook, or None until its hiring is built (the placeholder raises)."""
    try:
        hook = load()
        hook.energy_left  # noqa: B018 - the placeholder raises on any attribute
    except (ImportError, NotImplementedError):
        return None
    return hook
