"""Capacity levers in a downturn (PT-M30e, playtest N-1): what rivals already do, for the player.

- **Lay-offs** (`LayOff`, PT-M10) cost morale already; `lay_off_pulse` adds the reputation the
  brief asks for, by the share of the firm let go.
- **Short time** (`SetShortTime`): everyone below partner works and is paid `pct_bp` of their
  hours and salary until it is set back to 100%. The cut lowers the morale everyone below
  partner drifts to while it lasts, and costs reputation once.
- **Deferring the class** (`DeferClass`): the signed first-years who have not started start
  `months` later. The firm pays a stipend for those months now, and loses reputation. A class
  is deferred once.

All deterministic; every number is in balance.yaml `capacity:`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Final, Literal

from simcore.hiring.actions import acting_entity, spend_energy
from simcore.hiring.context import Posting
from simcore.hiring.formulas import monthly_salary_cents
from simcore.hiring.models import Offer
from simcore.kernel.fastcopy import replace
from simcore.kernel.money import BP_DENOMINATOR, pct_of

from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.errors import InsufficientCashError, InvalidActionError
from ptk.sim.ledger import CASH, SALARIES, LedgerBalances, LedgerEntry, reported
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.partnership.common import put
from ptk.sim.recruitment.rules import campus_start_turn
from ptk.sim.reputation.formulas import apply_pulses
from ptk.sim.state import GameState

FULL_TIME_BP: Final = BP_DENOMINATOR
TENTH_BP: Final = 1000  # tunable-exempt: the costs are per tenth of the firm, or of the hours


@dataclass(frozen=True, slots=True)
class SetShortTime:
    actor_id: int
    pct_bp: int  # of full hours and pay; 10000 ends short time
    kind: Literal["set_short_time"] = "set_short_time"


@dataclass(frozen=True, slots=True)
class DeferClass:
    actor_id: int
    months: int
    kind: Literal["defer_class"] = "defer_class"


type CapacityAction = SetShortTime | DeferClass
CAPACITY_ACTION_TYPES: Final[dict[str, type[Any]]] = {
    "set_short_time": SetShortTime,
    "defer_class": DeferClass,
}


@dataclass(frozen=True, slots=True)
class CapacityOutcome:
    state: GameState
    entries: tuple[LedgerEntry, ...] = ()
    log: tuple[LogItem, ...] = ()


# --- Reading ------------------------------------------------------------------------------------


def short_time_bp(state: GameState, firm_id: int) -> int:
    """The share of full hours and pay everyone below partner works, in bp."""
    fp = state.partnership.of(firm_id)
    return FULL_TIME_BP if fp is None else fp.short_time_bp


def morale_term(state: GameState, firm_id: int, level: str, balance: Balance) -> float:
    """What short time takes from the morale a person below partner drifts to."""
    cut = FULL_TIME_BP - short_time_bp(state, firm_id)
    if cut <= 0 or level in PARTNER_LEVELS:
        return 0.0
    return -balance.capacity.short_time.morale * cut / TENTH_BP


def lay_off_pulse(state: GameState, firm_id: int, balance: Balance) -> GameState:
    """The reputation one lay-off costs: `lay_off_rep` points per tenth of the firm, spread
    over the people let go (`state` still counts the person, in their notice month)."""
    heads = max(1, len(state.staff_ids(firm_id)))
    points = -balance.capacity.lay_off_rep * BP_DENOMINATOR / TENTH_BP / heads
    return apply_pulses(state, ((firm_id, None, points, "lay-offs"),), balance)


def incoming_class(state: GameState, firm_id: int, balance: Balance) -> tuple[Offer, ...]:
    """The signed first-years who have not started and whose start was never moved."""
    start = state.save_meta.start_ym
    return tuple(
        o
        for o in state.offers
        if o.entity_id == firm_id
        and o.status == "accepted"
        and o.start_turn > state.turn
        and o.start_turn == campus_start_turn(o.made_turn, start, balance)
        and (c := state.candidate(o.candidate_id)) is not None
        and c.status == "signed"
    )


def stipend_cents(state: GameState, firm_id: int, months: int, balance: Balance) -> int:
    """What deferring the incoming class by `months` costs now."""
    share = balance.capacity.deferral.stipend_bp
    return sum(
        pct_of(monthly_salary_cents(o.salary_cents), share) * months
        for o in incoming_class(state, firm_id, balance)
    )


# --- Acting -------------------------------------------------------------------------------------


def set_short_time(state: GameState, a: SetShortTime, balance: Balance) -> CapacityOutcome:
    firm = acting_entity(state, a.actor_id)
    cfg = balance.capacity.short_time
    if not cfg.min_bp <= a.pct_bp <= FULL_TIME_BP:
        raise InvalidActionError(
            f"short time is {cfg.min_bp // 100}% to 100% of full hours"  # tunable-exempt: bp in 1%
        )
    fp = state.partnership.of(firm)
    if fp is None:
        raise InvalidActionError("the firm has no partnership to decide it")
    before = fp.short_time_bp
    if a.pct_bp == before:
        raise InvalidActionError("the firm already works those hours")
    state = spend_energy(state, a.actor_id, "short_time", balance.energy.cost["short_time"])
    state = put(state, replace(fp, short_time_bp=a.pct_bp))
    cut = before - a.pct_bp
    if cut > 0:
        pulse = (firm, None, -cfg.rep * cut / TENTH_BP, "short-time working")
        state = apply_pulses(state, (pulse,), balance)
    template = "short_time_ended" if a.pct_bp == FULL_TIME_BP else "short_time_set"
    log = inbox_item(state.turn, firm, template, link_kind="org", link_id=0, pct=a.pct_bp // 100)
    return CapacityOutcome(state, (), (log,))


def defer_class(
    state: GameState,
    a: DeferClass,
    balance: Balance,
    data: GameData,
    ledger_balances: LedgerBalances,
) -> CapacityOutcome:
    from ptk.sim.recruitment.phases import PTRecruiting

    firm = acting_entity(state, a.actor_id)
    cfg = balance.capacity.deferral
    if not 1 <= a.months <= cfg.max_months:
        raise InvalidActionError(f"a class is deferred by 1 to {cfg.max_months} months")
    offers = incoming_class(state, firm, balance)
    if not offers:
        raise InvalidActionError("no signed class is waiting to start, or it was deferred already")
    cost = stipend_cents(state, firm, a.months, balance)
    if cost > reported(ledger_balances, firm, CASH):
        raise InsufficientCashError("the firm cannot pay the deferred class's stipends")
    state = spend_energy(state, a.actor_id, "defer_class", balance.energy.cost["defer_class"])
    moved = {o.id: replace(o, start_turn=o.start_turn + a.months) for o in offers}
    state = replace(state, offers=tuple(moved.get(o.id, o) for o in state.offers))
    state = apply_pulses(state, ((firm, None, -cfg.rep, "deferring the class"),), balance)
    ctx = PTRecruiting(balance, data)
    entries: tuple[LedgerEntry, ...] = ()
    if cost > 0:
        memo = f"Stipends: the incoming class of {len(offers)} deferred {a.months} months"
        entries = (
            ctx.entry(state.turn, firm, memo, (Posting(SALARIES, cost), Posting(CASH, -cost))),
        )
    log = inbox_item(
        state.turn,
        firm,
        "class_deferred",
        link_kind="recruitment",
        link_id=0,
        count=len(offers),
        months=a.months,
        stipend_cents=cost,
    )
    return CapacityOutcome(state, entries, (log,))


def apply_capacity_action(
    state: GameState,
    action: CapacityAction,
    balance: Balance,
    data: GameData,
    ledger_balances: LedgerBalances,
) -> CapacityOutcome:
    if isinstance(action, SetShortTime):
        return set_short_time(state, action, balance)
    return defer_class(state, action, balance, data, ledger_balances)
