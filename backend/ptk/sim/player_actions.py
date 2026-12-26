"""Immediate actions (ADR-0014), taken by the player between turns or by delegates in phase 2
(ADR-0015). PT-M19b (ADR PT-0020): the dispatcher is sim-core's `ActionRegistry`
(`simcore.actions`); this module registers each system's kinds with its handler, in the order
the former dispatcher tested them (lookups are by exact class, so the order cannot matter).

Ported from backend/tst/sim/actions/__init__.py @ 02fba2aa (Tech Startup Tycoon) as a
pattern; changed: hiring actions (PT-M1b), client and matter actions (PT-M3a), billing actions
(PT-M3b), the answer to an event (PT-M6), rival-firm actions (PT-M5) and the founder's life
(PT-M17), the press and the directory submission (PT-M16); later milestones
(PT-M3b), the answer to an event (PT-M6), rival-firm actions (PT-M5), the founder's life
(PT-M17), automation (PT-M9) and technology (PT-M14); later milestones
add theirs here.

`apply_action` is pure: it takes the state and returns the new state, any ledger entries and
log items, all belonging to `state.turn`. Randomness inside a player action uses stream
`actions` keyed by the action's `seq` within the turn (ADR-0013); a delegate passes its own
generator (stream `delegate`) through `ptk.sim.interfaces`.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any, Final

import numpy as np
from simcore.actions import ActionRegistry
from simcore.actions import action_payload as action_payload

from ptk.sim.action_checks import action_kind, check_action
from ptk.sim.automation.actions import (
    AUTOMATION_ACTION_TYPES,
    AutomationAction,
    apply_automation_action,
)
from ptk.sim.billing.actions import (
    BILLING_ACTION_TYPES,
    BillingAction,
    apply_billing_action,
)
from ptk.sim.capital.conversion import CAPITAL_ACTION_TYPES, ProposeConversion, propose
from ptk.sim.capital.deals import DEAL_ACTION_TYPES, DealAction, apply_deal_action
from ptk.sim.careers.actions import CAREERS_ACTION_TYPES, CareersAction, apply_careers_action
from ptk.sim.cases.actions import CASE_ACTION_TYPES, CaseAction, apply_case_action
from ptk.sim.competitors.actions import (
    COMPETITOR_ACTION_TYPES,
    CompetitorAction,
    apply_competitor_action,
)
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import GameOverError, InvalidActionError
from ptk.sim.finance.actions import (
    FINANCE_ACTION_TYPES,
    FinanceAction,
    apply_finance_action,
)
from ptk.sim.firmevents.actions import EVENT_ACTION_TYPES, ChooseEvent, apply_event_action
from ptk.sim.firmorg.pitches import AnswerPitch, answer_pitch
from ptk.sim.firmorg.practices import ENTER_ACTION_TYPES, EnterPractice, enter_practice
from ptk.sim.firmorg.seats import SEAT_ACTION_TYPES, SeatAction, apply_seat_action
from ptk.sim.founder.actions import FOUNDER_ACTION_TYPES, FounderAction, apply_founder_action
from ptk.sim.geo.actions import GEO_ACTION_TYPES, GeoAction, apply_geo_action
from ptk.sim.geo.local import localise
from ptk.sim.ledger import CASH, LedgerBalances, reported
from ptk.sim.macro_seed import world_data
from ptk.sim.matters.actions import MATTER_ACTION_TYPES, MatterAction, apply_matter_action
from ptk.sim.mergers.actions import MERGER_ACTION_TYPES, MergerAction, apply_merger_action
from ptk.sim.partnership.actions import (
    PARTNERSHIP_ACTION_TYPES,
    PartnershipAction,
    apply_partnership_action,
)
from ptk.sim.press.actions import STANDING_ACTION_TYPES, StandingAction, apply_standing_action
from ptk.sim.recruitment.actions import (
    CloseSearch,
    HiringAction,
    Interview,
    LayOff,
    MakeOffer,
    OpenSearch,
    Outcome,
    ReferenceCheck,
    Scout,
    SetPayPolicy,
    WithdrawOffer,
    apply_hiring,
)
from ptk.sim.recruitment.capacity import (
    CAPACITY_ACTION_TYPES,
    CapacityAction,
    apply_capacity_action,
)
from ptk.sim.risk.actions import RISK_ACTION_TYPES, RiskAction, apply_risk_action
from ptk.sim.rivals.actions import RIVAL_ACTION_TYPES, RivalAction, apply_rival_action
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.talks.service import TALK_ACTION_TYPES, HoldTalk, hold
from ptk.sim.tech.actions import TECH_ACTION_TYPES, TechAction, apply_tech_action

type Action = (
    HiringAction
    | MatterAction
    | BillingAction
    | PartnershipAction
    | ChooseEvent
    | RivalAction
    | SeatAction
    | AnswerPitch
    | FounderAction
    | StandingAction
    | AutomationAction
    | TechAction
    | CompetitorAction  # PT-M25
    | GeoAction
    | EnterPractice
    | RiskAction
    | MergerAction
    | ProposeConversion
    | DealAction
    | FinanceAction
    | HoldTalk  # PT-M28
    | CareersAction  # PT-M30
    | CaseAction  # PT-M30a
    | CapacityAction  # PT-M30e
)

HIRING_ACTION_TYPES: Final[dict[str, type[Any]]] = {
    "open_search": OpenSearch,
    "close_search": CloseSearch,
    "interview": Interview,
    "reference_check": ReferenceCheck,
    "scout": Scout,
    "make_offer": MakeOffer,
    "withdraw_offer": WithdrawOffer,
    "set_pay_policy": SetPayPolicy,
    "lay_off": LayOff,  # PT-M10
}


@dataclass(frozen=True, slots=True)
class _Ctx:
    state: GameState
    seq: int
    rng: RngFactory
    balance: Balance
    data: GameData
    ledger_balances: LedgerBalances
    draws: Callable[[], np.random.Generator]


type _Handler = Callable[[_Ctx, Any], Outcome]


def _automation(c: _Ctx, action: Any) -> Outcome:  # PT-M9
    auto = apply_automation_action(
        c.state,
        action,
        seq=c.seq,
        rng=c.rng,
        b=c.balance,
        data=c.data,
        ledger_balances=c.ledger_balances,
    )
    return Outcome(auto.state, auto.entries, auto.log)


def _pitch(c: _Ctx, action: Any) -> Outcome:  # PT-M8
    answered = answer_pitch(c.state, action, c.rng, c.draws, c.balance, c.data, c.ledger_balances)
    return Outcome(answered.state, answered.entries, answered.log)


def _seat(c: _Ctx, action: Any) -> Outcome:  # PT-M8
    seated = apply_seat_action(c.state, action, c.balance, c.data)
    return Outcome(seated.state, (), seated.log)


def _talk(c: _Ctx, action: Any) -> Outcome:  # PT-M28 (ADR PT-0029): a conversation
    if action.delegated:  # only the Conversations area holds a delegated talk (sub-task 4)
        raise InvalidActionError("the player holds their own conversations")
    held = hold(c.state, action, c.rng, c.balance, c.data)
    return Outcome(held.state, held.entries, held.log)


def _risk(c: _Ctx, action: Any) -> Outcome:  # PT-M15: claims, cases, the policy
    cash = reported(c.ledger_balances, c.state.player.id, CASH)
    return apply_risk_action(c.state, action, c.balance, c.data, cash)


def _capacity(c: _Ctx, action: Any) -> Outcome:  # PT-M30e: short time, a deferred class
    done = apply_capacity_action(c.state, action, c.balance, c.data, c.ledger_balances)
    return Outcome(done.state, done.entries, done.log)


REGISTRY: Final[ActionRegistry[_Handler]] = ActionRegistry()
for _kinds, _handler in (
    (AUTOMATION_ACTION_TYPES, _automation),
    (
        TECH_ACTION_TYPES,
        lambda c, a: apply_tech_action(c.state, a, c.draws, c.rng, c.data, c.balance),
    ),
    (ENTER_ACTION_TYPES, lambda c, a: enter_practice(c.state, a, c.rng, c.balance, c.data)),
    (
        GEO_ACTION_TYPES,
        lambda c, a: apply_geo_action(c.state, a, c.rng, c.balance, c.data, c.ledger_balances),
    ),
    (RISK_ACTION_TYPES, _risk),
    (CAPITAL_ACTION_TYPES, lambda c, a: propose(c.state, a, c.balance, c.data)),  # PT-M24
    (DEAL_ACTION_TYPES, lambda c, a: apply_deal_action(c.state, a, c.rng, c.balance, c.data)),
    (  # PT-M26
        FINANCE_ACTION_TYPES,
        lambda c, a: apply_finance_action(c.state, a, c.rng, c.balance, c.data, c.ledger_balances),
    ),
    (MERGER_ACTION_TYPES, lambda c, a: apply_merger_action(c.state, a, c.rng, c.balance, c.data)),
    (EVENT_ACTION_TYPES, lambda c, a: apply_event_action(c.state, a, c.balance, c.data)),
    (TALK_ACTION_TYPES, _talk),  # PT-M28
    ({"answer_pitch": AnswerPitch}, _pitch),
    (SEAT_ACTION_TYPES, _seat),
    (STANDING_ACTION_TYPES, lambda c, a: apply_standing_action(c.state, a, c.balance, c.data)),
    (
        FOUNDER_ACTION_TYPES,
        lambda c, a: apply_founder_action(c.state, a, c.draws, c.balance, c.data),
    ),
    (RIVAL_ACTION_TYPES, lambda c, a: apply_rival_action(c.state, a, c.draws, c.balance, c.data)),
    (
        PARTNERSHIP_ACTION_TYPES,
        lambda c, a: apply_partnership_action(
            c.state, a, c.rng, c.draws, c.balance, c.data, c.ledger_balances
        ),
    ),
    (
        BILLING_ACTION_TYPES,
        lambda c, a: apply_billing_action(c.state, a, c.draws, c.balance, c.data, c.rng),
    ),
    (MATTER_ACTION_TYPES, lambda c, a: apply_matter_action(c.state, a, c.draws, c.balance, c.data)),
    (CASE_ACTION_TYPES, lambda c, a: apply_case_action(c.state, a, c.draws, c.balance, c.data)),
    (COMPETITOR_ACTION_TYPES, lambda c, a: apply_competitor_action(c.state, a, c.data, c.balance)),
    (CAREERS_ACTION_TYPES, lambda c, a: apply_careers_action(c.state, a, c.data, c.balance)),
    (CAPACITY_ACTION_TYPES, _capacity),
):
    REGISTRY.register(_kinds, _handler)
REGISTRY.register_fallback(
    HIRING_ACTION_TYPES,
    lambda c, a: apply_hiring(c.state, a, c.draws, c.balance, c.data, c.ledger_balances),
)
ACTION_TYPES: Final = REGISTRY.kinds


def apply_action(
    state: GameState,
    action: Action,
    *,
    seq: int,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
    ledger_balances: LedgerBalances,
) -> Outcome:
    """Apply one player action at once. Raises a `SimError` and changes nothing if a rule
    forbids it."""
    if state.ended:
        raise GameOverError("the game is over")
    data = world_data(data, balance, state.save_meta.master_seed)  # PT-M10: the save's world
    check_action(state, action_kind(action), data, action)  # PT-M29: a game's rules (challenges)
    draws = lambda: rng.stream(state.turn, "actions", seq)  # noqa: E731
    ctx = _Ctx(state, seq, rng, balance, data, ledger_balances, draws)
    out = REGISTRY.handler(action)(ctx, action)
    if not out.entries:
        return out
    # PT-M19 (ADR PT-0021): an office abroad's income and expenses in its own currency
    return replace(out, entries=localise(out.state, data, out.entries))


def action_from_payload(payload: dict[str, Any]) -> Action:
    """Rebuild an action from its decision_log payload (replay, ADR-0014 section 3)."""
    action: Action = REGISTRY.from_payload(payload)
    return action
