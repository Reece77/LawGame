"""PT-M25's player actions (ADR-0014: they take effect at once).

- `OutsourceMatter`: send an open matter's exposed tasks to a provider (an ALSP or offshore
  centre from data/competitors.yaml, or "centre" for the firm's own centre while it has room);
  the provider starts after its lead time. Not for pro bono work.
- `RecallMatter`: bring the matter's exposed tasks back to the firm's lawyers.
- `OpenCentre`: build the firm's own centre in a cheaper city (one at a time; capex at once).
- `CloseCentre`: close it; its matters come back to the firm.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Literal

from simcore.hiring.actions import acting_entity

from ptk.sim.competitors import outsourcing as out
from ptk.sim.competitors.models import Outsourced, open_or_closed
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.matters.intake import with_matter
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState


@dataclass(frozen=True, slots=True)
class OutsourceMatter:
    actor_id: int
    matter_id: int
    provider: str  # a providers key, or "centre"
    kind: Literal["outsource_matter"] = "outsource_matter"


@dataclass(frozen=True, slots=True)
class RecallMatter:
    actor_id: int
    matter_id: int
    kind: Literal["recall_matter"] = "recall_matter"


@dataclass(frozen=True, slots=True)
class OpenCentre:
    actor_id: int
    city: str  # a centre_cities key
    kind: Literal["open_centre"] = "open_centre"


@dataclass(frozen=True, slots=True)
class CloseCentre:
    actor_id: int
    kind: Literal["close_centre"] = "close_centre"


CompetitorAction = OutsourceMatter | RecallMatter | OpenCentre | CloseCentre
COMPETITOR_ACTION_TYPES: dict[str, type[Any]] = {
    "outsource_matter": OutsourceMatter,
    "recall_matter": RecallMatter,
    "open_centre": OpenCentre,
    "close_centre": CloseCentre,
}


def _off(data: GameData, balance: Balance) -> bool:
    return balance.competitors is None or not data.competitors.on


def apply_competitor_action(
    state: GameState, action: CompetitorAction, data: GameData, balance: Balance
) -> Outcome:
    if _off(data, balance):
        raise InvalidActionError("competitors are not in this game")
    cb = balance.competitors
    assert cb is not None
    firm_id = acting_entity(state, action.actor_id)
    cs = state.competitors
    if isinstance(action, OpenCentre):
        city = next((c for c in data.competitors.centre_cities if c.key == action.city), None)
        if city is None:
            raise InvalidActionError(f"no centre city {action.city!r}")
        if out.year_of(state) < cb.centre.from_year:
            raise InvalidActionError(f"own centres open from {cb.centre.from_year}")
        if cs.centre(firm_id) is not None:
            raise InvalidActionError("the firm already has a centre")
        state, entry = out.open_centre(state, firm_id, city, balance)
        return Outcome(state, (entry,), ())
    if isinstance(action, CloseCentre):
        centre = cs.centre(firm_id)
        if centre is None:
            raise InvalidActionError("the firm has no centre")
        centres = tuple(
            replace(c, closed_turn=state.turn) if c is centre else c for c in cs.centres
        )
        state = replace(state, competitors=replace(cs, centres=centres))
        for o in cs.outsourced:
            if o.provider == out.CENTRE:
                state = _recall(state, o.matter_id)
        return Outcome(state, (), ())
    matter = open_or_closed(state.market, action.matter_id)
    if matter.firm_id != firm_id or matter.status != "open":
        raise InvalidActionError("not an open matter of the firm")
    if isinstance(action, RecallMatter):
        if matter.provider is None:
            raise InvalidActionError("the matter is not outsourced")
        return Outcome(_recall(state, matter.id), (), ())
    if matter.pro_bono:
        raise InvalidActionError("pro bono work stays with the firm")
    if matter.provider is not None:
        raise InvalidActionError("the matter is already outsourced")
    if action.provider == out.CENTRE:
        centre = cs.centre(firm_id)
        if centre is None:
            raise InvalidActionError("the firm has no centre")
        city = data.competitors.centre_city(centre.city)
        starts = max(state.turn, centre.open_turn)  # a matter sent early waits for it to open
        if centre.used_tenths >= out.capacity_tenths(centre, city, max(starts, state.turn + 1)):
            raise InvalidActionError("the centre is full")
    else:
        p = out.provider_def(action.provider, data)
        if p is None or not out.provider_open(p, state):
            raise InvalidActionError(f"no provider {action.provider!r} this month")
        starts = state.turn + p.lead_months
    o = Outsourced(matter.id, action.provider, state.turn, starts)
    cs = replace(cs, outsourced=tuple(sorted((*cs.outsourced, o), key=lambda x: x.matter_id)))
    state = replace(state, competitors=cs)
    state = replace(
        state, market=with_matter(state.market, replace(matter, provider=action.provider))
    )
    return Outcome(state, (), ())


def _recall(state: GameState, matter_id: int) -> GameState:
    cs = state.competitors
    cs = replace(cs, outsourced=tuple(o for o in cs.outsourced if o.matter_id != matter_id))
    matter = open_or_closed(state.market, matter_id)
    market = with_matter(state.market, replace(matter, provider=None))
    return replace(state, competitors=cs, market=market)
