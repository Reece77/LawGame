"""Org actions (TST ADR-0014): units, leaders, moves, raises, promotions and hiring plans
(TST formulas.md 13.1, 13.7, 13.8, 13.10). They take effect at once.

Ported from backend/tst/sim/actions/org.py @ 02fba2aa (Tech Startup Tycoon); changed: unit
kinds are practice groups (one per practice, from 10 lawyers) and teams; a co-founding
partner may lead and be moved (only the player's own founding partner sits at the root);
promotions follow ADR PT-0006's levels (`org.promote_to`), a class-year step is
"accelerated" and partnership is the vote (PT-M4); raises go through
`interfaces.salary_cents` and `set_salary`;
plans have PT's channels, no equity, an owner who leads a unit or is a recruiting manager,
and campus plans are a practice group's campus target. Divisions, policies, seats and
founder energy are not ported (founder energy arrives with PT-M1b's actions; org actions cost
none until then). One-off morale changes are recorded as `MoraleNudge`s (interfaces.py).

sim-core 0.4 (SC-0017): the state changes and the general rules (units, plans, members,
nudges, names, a dissolution, a change of leader, the raise's morale, pausing plans) are
sim-core's (`simcore.org.actions`); Partner Track keeps its action types, its unit kinds and
where they sit, who may own a plan, promotions and the dispatcher.

Every rule an action could break raises a `SimError`, changing nothing.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Final, Literal

from simcore.org import actions as core
from simcore.org.models import (
    HiringPlan,
    OrgPerson,
    OrgState,
    OrgUnit,
    PlanFocus,
    PlanStatus,
)

from ptk.sim import interfaces
from ptk.sim.action_checks import action_kind, check_action
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError, OrgActionError, OrgRuleError
from ptk.sim.firmorg.kinds import (
    CAMPUS_LEVEL,
    PLAN_CHANNELS,
    PLAN_FOCUSES,
    UNIT_KINDS,
    PlanChannel,
    UnitKind,
)
from ptk.sim.firmorg.rules import practice_groups_unlocked
from ptk.sim.log import LogItem
from ptk.sim.state import GameState

# --- Action types ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CreateUnit:
    actor_id: int
    unit_kind: UnitKind
    name: str | None = None  # a practice group defaults to its practice's label
    parent_id: int | None = None  # None = the firm root
    practice: str | None = None  # practice groups only
    kind: Literal["create_unit"] = "create_unit"


@dataclass(frozen=True, slots=True)
class DissolveUnit:
    actor_id: int
    unit_id: int
    kind: Literal["dissolve_unit"] = "dissolve_unit"


@dataclass(frozen=True, slots=True)
class RenameUnit:
    actor_id: int
    unit_id: int
    name: str
    kind: Literal["rename_unit"] = "rename_unit"


@dataclass(frozen=True, slots=True)
class MoveUnit:
    """Re-parent a team under a practice group or the firm root (13.7)."""

    actor_id: int
    unit_id: int
    parent_id: int | None
    kind: Literal["move_unit"] = "move_unit"


@dataclass(frozen=True, slots=True)
class SetLeader:
    actor_id: int
    unit_id: int
    person_id: int | None  # None removes the current leader
    kind: Literal["set_leader"] = "set_leader"


@dataclass(frozen=True, slots=True)
class MovePerson:
    actor_id: int
    person_id: int
    unit_id: int | None  # None = the firm root
    kind: Literal["move_person"] = "move_person"


@dataclass(frozen=True, slots=True)
class GiveRaise:
    actor_id: int
    person_id: int
    salary_cents: int  # the new annual salary
    kind: Literal["give_raise"] = "give_raise"


@dataclass(frozen=True, slots=True)
class Promote:
    actor_id: int
    person_id: int
    kind: Literal["promote"] = "promote"


@dataclass(frozen=True, slots=True)
class CreatePlan:
    actor_id: int
    owner_id: int
    role: str
    target: int
    channel: PlanChannel
    ratio_bp: int
    unit_id: int | None = None
    focus: PlanFocus = "current"
    level: str | None = None
    kind: Literal["create_plan"] = "create_plan"


@dataclass(frozen=True, slots=True)
class UpdatePlan:
    """Every editable field of a plan, as it should be after the change."""

    actor_id: int
    plan_id: int
    owner_id: int
    role: str
    target: int
    channel: PlanChannel
    ratio_bp: int
    unit_id: int | None = None
    focus: PlanFocus = "current"
    level: str | None = None
    kind: Literal["update_plan"] = "update_plan"


@dataclass(frozen=True, slots=True)
class ClosePlan:
    actor_id: int
    plan_id: int
    kind: Literal["close_plan"] = "close_plan"


type OrgAction = (
    CreateUnit
    | DissolveUnit
    | RenameUnit
    | MoveUnit
    | SetLeader
    | MovePerson
    | GiveRaise
    | Promote
    | CreatePlan
    | UpdatePlan
    | ClosePlan
)

ACTION_TYPES: Final[dict[str, type[OrgAction]]] = {
    "create_unit": CreateUnit,
    "dissolve_unit": DissolveUnit,
    "rename_unit": RenameUnit,
    "move_unit": MoveUnit,
    "set_leader": SetLeader,
    "move_person": MovePerson,
    "give_raise": GiveRaise,
    "promote": Promote,
    "create_plan": CreatePlan,
    "update_plan": UpdatePlan,
    "close_plan": ClosePlan,
}


@dataclass(frozen=True, slots=True)
class OrgOutcome:
    state: GameState
    log_items: tuple[LogItem, ...] = ()
    unit_id: int | None = None  # a created unit
    plan_id: int | None = None  # a created plan


# --- State helpers ----------------------------------------------------------------------------


def with_org(state: GameState, org: OrgState) -> GameState:
    return replace(state, org=org)


def with_unit(state: GameState, unit: OrgUnit) -> GameState:
    return with_org(state, core.put_unit(state.org, unit))


def with_plan(state: GameState, plan: HiringPlan) -> GameState:
    return with_org(state, core.put_plan(state.org, plan))


def with_org_person(state: GameState, person: OrgPerson) -> GameState:
    return with_org(state, core.put_org_person(state.org, person))


def place(state: GameState, person_id: int, unit_id: int | None) -> GameState:
    """Put a person in a unit (None: the firm root)."""
    return with_org(state, core.place_member(state.org, person_id, unit_id))


def nudge(state: GameState, person_id: int, points: float, reason: str) -> GameState:
    """Record a one-off morale change for an employee; the founding partner has none."""
    return with_org(state, _nudge_org(state)(state.org, person_id, points, reason))


def _nudge_org(state: GameState) -> core.Nudge:
    """sim-core's nudge on an org, skipping founding partners (who have no morale)."""

    def add(org: OrgState, person_id: int, points: float, reason: str) -> OrgState:
        if points == 0 or state.person(person_id).is_founder:
            return org
        return core.add_nudge(org, person_id, state.turn, points, reason)

    return add


def acting_firm(state: GameState, actor_id: int) -> int:
    firm = state.employer_of(actor_id)
    if firm is None:
        raise NotFoundError(f"person {actor_id} is not on staff and cannot act")
    return firm


def active_unit(state: GameState, firm_id: int, unit_id: int) -> OrgUnit:
    return core.find_active_unit(state.org, firm_id, unit_id)


def employee(state: GameState, firm_id: int, person_id: int, what: str) -> None:
    """A staff member other than the founding partner the player plays (who sits at the root)."""
    if state.employer_of(person_id) != firm_id:
        raise NotFoundError(f"person {person_id} is not on staff")
    if state.person(person_id).is_founder:
        raise OrgRuleError(f"the managing founding partner cannot {what}")


def unit_members(state: GameState, unit_id: int) -> tuple[int, ...]:
    """Staff in the unit, ascending."""
    return core.members_of(state.org, unit_id, lambda pid: state.employer_of(pid) is not None)


# --- Units ----------------------------------------------------------------------------------


def create_unit(
    state: GameState, action: CreateUnit, balance: Balance, data: GameData
) -> OrgOutcome:
    firm = acting_firm(state, action.actor_id)
    if action.unit_kind not in UNIT_KINDS:
        raise OrgRuleError(f"unknown unit kind {action.unit_kind!r}")
    if action.unit_kind == "practice_group":
        if action.parent_id is not None:
            raise OrgRuleError("a practice group sits directly under the firm")
        if action.practice not in data.practice_keys:
            raise OrgActionError(f"unknown practice {action.practice!r}")
        if not practice_groups_unlocked(state, firm, data, balance):
            raise OrgRuleError(
                f"practice groups unlock at {balance.org.practice_group_unlock_lawyers} lawyers"
            )
        if any(u.area == action.practice for u in state.org.entity_units(firm)):
            raise OrgRuleError("the firm already has a group for that practice")
        default = next(p.label for p in data.practices if p.key == action.practice)
        name = core.clean_name(state.org, firm, action.name if action.name is not None else default)
    else:
        if action.practice is not None:
            raise OrgRuleError("only a practice group has a practice")
        if action.parent_id is not None:
            parent = active_unit(state, firm, action.parent_id)
            if parent.kind == "team":
                raise OrgRuleError("a team sits under the firm or a practice group")
        name = core.clean_name(state.org, firm, action.name or "")
    unit = OrgUnit(
        id=state.org.next_unit_id,
        entity_id=firm,
        kind=action.unit_kind,
        name=name,
        parent_id=action.parent_id,
        leader_id=None,
        created_turn=state.turn,
        area=action.practice,
    )
    return OrgOutcome(with_org(state, core.new_unit(state.org, unit)), unit_id=unit.id)


def dissolve_unit(state: GameState, action: DissolveUnit, balance: Balance) -> OrgOutcome:
    """Members and child teams move to the parent; each member loses morale (13.7)."""
    firm = acting_firm(state, action.actor_id)
    unit = active_unit(state, firm, action.unit_id)
    org = core.dissolved_org(
        state.org,
        unit,
        state.turn,
        unit_members(state, unit.id),
        balance.org.reorg,
        _nudge_org(state),
    )
    return OrgOutcome(with_org(state, org))


def rename_unit(state: GameState, action: RenameUnit) -> OrgOutcome:
    firm = acting_firm(state, action.actor_id)
    unit = active_unit(state, firm, action.unit_id)
    name = core.clean_name(state.org, firm, action.name, keep=unit.id)
    if name == unit.name:
        raise OrgRuleError(f"the unit is already named {name!r}")
    return OrgOutcome(with_unit(state, replace(unit, name=name)))


def move_unit(state: GameState, action: MoveUnit) -> OrgOutcome:
    """A team moves with its members and leader; nobody's morale changes (13.7)."""
    firm = acting_firm(state, action.actor_id)
    unit = active_unit(state, firm, action.unit_id)
    if unit.kind == "practice_group":
        raise OrgRuleError("a practice group sits directly under the firm")
    if action.parent_id is not None:
        parent = active_unit(state, firm, action.parent_id)
        if parent.kind == "team":
            raise OrgRuleError("a team sits under the firm or a practice group")
    if unit.parent_id == action.parent_id:
        raise OrgRuleError(f"{unit.name} is already there")
    return OrgOutcome(with_unit(state, replace(unit, parent_id=action.parent_id)))


def set_leader(state: GameState, action: SetLeader, balance: Balance) -> OrgOutcome:
    """Any change of leader: -1 for each other member, -5 for the leader who loses the post.
    A plan owner who stops leading any unit (and is no recruiting manager) pauses their plans."""
    firm = acting_firm(state, action.actor_id)
    unit = active_unit(state, firm, action.unit_id)
    new = action.person_id
    if new is not None:
        employee(state, firm, new, "lead a unit")
    core.leader_rules(state.org, unit, new)
    org = core.change_leader(
        state.org, unit, new, unit_members(state, unit.id), balance.org.reorg, _nudge_org(state)
    )
    state = with_org(state, org)
    return OrgOutcome(pause_unqualified_plans(state, balance))


def move_person(state: GameState, action: MovePerson, balance: Balance) -> OrgOutcome:
    firm = acting_firm(state, action.actor_id)
    employee(state, firm, action.person_id, "leave the firm root")
    if action.unit_id is not None:
        active_unit(state, firm, action.unit_id)
    if state.org.unit_of(action.person_id) == action.unit_id:
        raise OrgRuleError("they are already in that unit")
    leads = state.org.led_unit(action.person_id)
    if leads is not None:
        raise OrgRuleError(f"they lead {leads.name}; replace or remove them as leader first")
    state = place(state, action.person_id, action.unit_id)
    return OrgOutcome(nudge(state, action.person_id, balance.org.reorg.move, "moved"))


# --- Pay and level --------------------------------------------------------------------------


def raise_morale_change(
    old_cents: int, new_cents: int, last_raise_turn: int | None, turn: int, balance: Balance
) -> float:
    """+3 for a raise of at least 5% (once per 12 turns), -10 for any cut, else 0 (13.8)."""
    return core.raise_morale_points(old_cents, new_cents, last_raise_turn, turn, balance.org)


def give_raise(state: GameState, action: GiveRaise, balance: Balance) -> OrgOutcome:
    """The new salary applies from the next payroll (phase 6)."""
    firm = acting_firm(state, action.actor_id)
    employee(state, firm, action.person_id, "be given a raise")
    if action.salary_cents <= 0:
        raise OrgActionError("salary must be positive")
    old = interfaces.salary_cents(state, action.person_id)
    if old is None:
        raise OrgRuleError("salaries arrive with payroll (PT-M1b)")
    if action.salary_cents == old:
        raise OrgActionError("that is their current salary")
    record = state.org.person(action.person_id)
    change = raise_morale_change(
        old, action.salary_cents, record.last_raise_turn, state.turn, balance
    )
    state = interfaces.set_salary(state, action.person_id, action.salary_cents)
    last = state.turn if change > 0 else record.last_raise_turn
    state = with_org_person(state, replace(record, last_raise_turn=last))
    reason = "pay cut" if change < 0 else "raise"
    return OrgOutcome(nudge(state, action.person_id, change, reason))


def promotion_target(level: str, balance: Balance) -> str | None:
    return balance.org.promote_to.get(level)


def is_accelerated(level: str, target: str, balance: Balance) -> bool:
    """A promotion to the class year September would bring anyway skips a year ahead."""
    return balance.people.levels[level].next_level == target


def promote(state: GameState, action: Promote, balance: Balance) -> OrgOutcome:
    """One level up (ADR PT-0006 1); +5 morale once (13.8). The new level's market pay
    applies from then on, so promote and raise together."""
    firm = acting_firm(state, action.actor_id)
    employee(state, firm, action.person_id, "be promoted")
    person = state.person(action.person_id)
    target = promotion_target(person.level, balance)
    if target is None:
        if person.level in ("counsel", "income_partner"):
            raise OrgRuleError("partnership comes by the partnership vote (PT-M4)")
        raise OrgRuleError(f"{person.level.replace('_', ' ')} is as far as a promotion goes")
    record = state.org.person(person.id)
    accelerated = record.accelerated_years + (
        1 if is_accelerated(person.level, target, balance) else 0
    )
    state = replace(
        state,
        people=tuple(replace(p, level=target) if p.id == person.id else p for p in state.people),
    )
    state = with_org_person(
        state, replace(record, accelerated_years=accelerated, last_promoted_turn=state.turn)
    )
    return OrgOutcome(nudge(state, person.id, balance.org.promote_morale, "promoted"))


# --- Hiring plans ---------------------------------------------------------------------------


PLAN_AREAS = frozenset({"hiring", "offices"})  # automation areas whose owner opens plans


def may_own_plan(state: GameState, person_id: int, balance: Balance) -> bool:
    """A delegate leads a unit, is a recruiting manager (`org.delegates.plan_owner_roles`) or
    (PT-M30e) runs an automated area that hires: every plan of a CHRO who was neither was
    refused, silently, and the delegated firm never replaced anyone."""
    if state.org.led_unit(person_id) is not None:
        return True
    if any(o.person_id == person_id and o.area in PLAN_AREAS for o in state.automation.owners):
        return True
    return state.person(person_id).role in balance.org.delegates.plan_owner_roles


def _check_plan(
    state: GameState,
    firm: int,
    owner_id: int,
    role: str,
    target: int,
    channel: str,
    ratio_bp: int,
    unit_id: int | None,
    focus: str,
    level: str | None,
    balance: Balance,
    data: GameData,
    plan_id: int | None = None,
) -> str | None:
    """Validate a plan's fields; return the level it searches at (a campus plan's is fixed)."""
    employee(state, firm, owner_id, "own a hiring plan (it needs a delegate)")
    if not may_own_plan(state, owner_id, balance):
        raise OrgRuleError("a plan's owner leads a unit or is a recruiting manager")
    if focus not in PLAN_FOCUSES:
        raise OrgActionError(f"unknown focus {focus!r}")
    if role not in {r.key for r in data.roles}:
        raise OrgActionError(f"unknown role {role!r}")
    if target < 1:
        raise OrgActionError("a plan needs a target of at least one hire")
    if channel not in PLAN_CHANNELS:
        raise OrgActionError(f"unknown channel {channel!r}")
    max_ratio = balance.org.delegates.max_ratio_bp
    if not 0 < ratio_bp <= max_ratio:
        raise OrgActionError(f"the salary ratio must be above 0 and at most {max_ratio} bp")
    if level is not None and level not in balance.people.levels:
        raise OrgActionError(f"unknown level {level!r}")
    unit = active_unit(state, firm, unit_id) if unit_id is not None else None
    if channel != "campus":
        return level
    # A campus plan is a practice group's campus target: next September's first years.
    if unit is None or unit.kind != "practice_group":
        raise OrgRuleError("a campus target belongs to a practice group")
    if data.role(role).practice != unit.area:
        raise OrgRuleError("a campus target hires the group's own practice")
    for other in state.org.entity_plans(firm):
        if other.id != plan_id and (other.channel == "campus") and other.unit_id == unit.id:
            raise OrgRuleError(f"{unit.name} already has a campus target")
    return CAMPUS_LEVEL


def create_plan(
    state: GameState, action: CreatePlan, balance: Balance, data: GameData
) -> OrgOutcome:
    firm = acting_firm(state, action.actor_id)
    level = _check_plan(
        state, firm, action.owner_id, action.role, action.target, action.channel,
        action.ratio_bp, action.unit_id, action.focus, action.level, balance, data,
    )  # fmt: skip
    plan = HiringPlan(
        id=state.org.next_plan_id,
        entity_id=firm,
        owner_id=action.owner_id,
        unit_id=action.unit_id,
        role=action.role,
        target=action.target,
        channel=action.channel,
        ratio_bp=action.ratio_bp,
        created_turn=state.turn,
        focus=action.focus,
        level=level,
    )
    return OrgOutcome(with_org(state, core.new_plan(state.org, plan)), plan_id=plan.id)


def live_plan(state: GameState, firm_id: int, plan_id: int) -> HiringPlan:
    return core.find_live_plan(state.org, firm_id, plan_id)


def update_plan(
    state: GameState, action: UpdatePlan, balance: Balance, data: GameData
) -> OrgOutcome:
    """A paused plan with a qualified owner, or a filled plan with room, becomes active."""
    firm = acting_firm(state, action.actor_id)
    plan = live_plan(state, firm, action.plan_id)
    level = _check_plan(
        state, firm, action.owner_id, action.role, action.target, action.channel,
        action.ratio_bp, action.unit_id, action.focus, action.level, balance, data, plan.id,
    )  # fmt: skip
    status: PlanStatus = "active" if plan.hired < action.target else "filled"
    updated = replace(
        plan,
        owner_id=action.owner_id,
        role=action.role,
        target=action.target,
        channel=action.channel,
        ratio_bp=action.ratio_bp,
        unit_id=action.unit_id,
        status=status,
        focus=action.focus,
        level=level,
    )
    return OrgOutcome(with_plan(state, updated))


def close_plan(state: GameState, action: ClosePlan) -> OrgOutcome:
    """Free. Offers already made still resolve; the delegate closes the plan's searches in
    phase 2 (TST 13.10)."""
    firm = acting_firm(state, action.actor_id)
    plan = live_plan(state, firm, action.plan_id)
    return OrgOutcome(with_org(state, core.close(state.org, plan, state.turn)))


def pause_unqualified_plans(state: GameState, balance: Balance) -> GameState:
    """Plans whose owner left the firm or may no longer own a plan pause (ADR-0015)."""

    def qualified(plan: HiringPlan) -> bool:
        on_staff = state.employer_of(plan.owner_id) == plan.entity_id
        return on_staff and may_own_plan(state, plan.owner_id, balance)

    org = core.pause_plans_where(state.org, qualified)
    return state if org is state.org else with_org(state, org)


# --- Dispatch -------------------------------------------------------------------------------


def apply_org_action(
    state: GameState, action: OrgAction, balance: Balance, data: GameData
) -> OrgOutcome:
    """Apply one org action at once (ADR-0014). Pure: no randomness, no clock."""
    check_action(state, action_kind(action), data, action)  # PT-M29: a game's rules (challenges)
    match action:
        case CreateUnit():
            return create_unit(state, action, balance, data)
        case DissolveUnit():
            return dissolve_unit(state, action, balance)
        case RenameUnit():
            return rename_unit(state, action)
        case MoveUnit():
            return move_unit(state, action)
        case SetLeader():
            return set_leader(state, action, balance)
        case MovePerson():
            return move_person(state, action, balance)
        case GiveRaise():
            return give_raise(state, action, balance)
        case Promote():
            return promote(state, action, balance)
        case CreatePlan():
            return create_plan(state, action, balance, data)
        case UpdatePlan():
            return update_plan(state, action, balance, data)
        case ClosePlan():
            return close_plan(state, action)
