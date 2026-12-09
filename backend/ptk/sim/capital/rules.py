"""Who may take outside capital, where and when (ADR PT-0010, PT-0026 7; dossier Part A).

The ownership rule is the bar's (`bar_rules.yaml ownership`) in force on the date:
- an `abs` entity holds the firm's open offices admitted in one bar, and needs that bar's rule
  to be `abs` or `any_owner` with `new_entities` (an Arizona ABS needs a Phoenix office);
- a `company` is the whole firm, and needs its home city's bar to allow the same;
- an `mso` owns none of the legal practice, and needs `mso` in the home bar's rule.
A rule that later stops allowing an existing entity's outside holders makes the firm buy them
out (`still_allowed`); none in the data does.
"""

from __future__ import annotations

from ptk.sim.capital.models import Entity, Route
from ptk.sim.data_models import GameData
from ptk.sim.geo.data import OwnershipRule
from ptk.sim.geo.jurisdictions import office_bar
from ptk.sim.geo.models import Office
from ptk.sim.state import GameState

OUTSIDE_RULES = ("abs", "any_owner")


def rule_on(data: GameData, bar: str, ym: tuple[int, int]) -> OwnershipRule | None:
    rules = data.geo.rules(bar)
    if rules is None or not rules.ownership:
        return None
    current: OwnershipRule | None = None
    for row in rules.ownership:
        if row.from_ym <= ym:
            current = row
    return current


def home_bar(state: GameState, data: GameData, firm_id: int) -> str:
    return data.geo.city_bars(state.firm(firm_id).home_city)[0]


def offices_in(state: GameState, data: GameData, firm_id: int, bar: str) -> tuple[Office, ...]:
    return tuple(
        o
        for o in state.geo.offices
        if o.firm_id == firm_id and o.is_open and office_bar(data, o) == bar
    )


def entity_offices(state: GameState, data: GameData, entity: Entity) -> tuple[Office, ...] | None:
    """The offices an entity holds; None means every office and the home office."""
    if entity.route == "abs":
        return offices_in(state, data, entity.firm_id, entity.bar)
    return None


def jurisdiction_of_bar(data: GameData, bar: str) -> str:
    j = data.world.of_bar(bar)
    return j.key if j is not None else ""


def refusal(
    state: GameState, data: GameData, firm_id: int, route: Route, bar: str, ym: tuple[int, int]
) -> str | None:
    """Why the firm may not form this entity now, or None."""
    home = home_bar(state, data, firm_id)
    if any(e.route == route and e.bar == bar for e in state.capital.of_firm(firm_id)):
        return "the firm already has that entity"
    if route == "mso":
        if bar != home:
            return "an MSO serves the whole firm from its home office"
        rule = rule_on(data, home, ym)
        if rule is None or not rule.mso:
            return "the home bar allows no management-services company yet"
        return None
    if route == "company":
        if bar != home:
            return "only the home bar can make the whole firm a company"
        if state.capital.of_firm(firm_id):
            return "the firm already has an entity"
    elif route == "abs":
        if bar == home:
            return "the home office converts the whole firm (a company), not an ABS"
        if not offices_in(state, data, firm_id, bar):
            return "an ABS needs an open office admitted in that bar"
    rule = rule_on(data, bar, ym)
    if rule is None or rule.rule not in OUTSIDE_RULES:
        return "the bar's rules forbid outside ownership"
    if not rule.new_entities:
        return "the bar admits no new entities"
    return None


def still_allowed(data: GameData, entity: Entity, ym: tuple[int, int]) -> bool:
    """Whether the entity's outside holders are still allowed (an MSO owns no practice)."""
    if entity.route == "mso":
        return True
    rule = rule_on(data, entity.bar, ym)
    return rule is not None and rule.rule in OUTSIDE_RULES


def outside_cap_bp(data: GameData, entity: Entity, ym: tuple[int, int]) -> int:
    if entity.route == "mso":
        return 10_000
    rule = rule_on(data, entity.bar, ym)
    if rule is None or rule.rule not in OUTSIDE_RULES:
        return 0
    return rule.outside_max_bp


def may_list(data: GameData, entity: Entity, ym: tuple[int, int]) -> bool:
    if entity.route == "mso":
        return False
    rule = rule_on(data, entity.bar, ym)
    return rule is not None and rule.rule in OUTSIDE_RULES and rule.listing
