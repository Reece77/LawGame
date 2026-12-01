"""Partner Track's event effects (TST formulas.md 16.3; ADR-0005, ADR-0014): the engine
disposes. sim-core's `Resolver` (`simcore.events.effects`) clamps each effect again against
the stored severity and cash base, skips any ADR PT-0013 refuses (`ptk.sim.firmevents.content`)
and runs the core's own `follow_up` and `modifier`; every other effect is a handler here, and
anything whose target is gone (someone left, a pair ended, a matter closed) is skipped.

Ported from backend/tst/sim/events/effects.py @ 02fba2aa (Tech Startup Tycoon); changed: law
effects (client relationships, colleague pairs, strain, a matter's hours and merits, WIP
write-downs, reputation and confidence through interfaces' hooks) replace product, board,
loan and industry steps; Continue is blocked by critical events only (spec 15). PT-M19e: the
resolution, auto-resolution, choosing and Continue's check are sim-core's; `resolver` builds
PT's.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Final

from simcore.events.colleagues import clamp_relationship, pair_key, with_pair_value
from simcore.events.effects import Applied, EffectHandlers, Resolver
from simcore.events.models import Effect, EventsState, GameEvent
from simcore.hiring.models import PersonState
from simcore.hiring.records import with_employment, with_person_states, with_reveals
from simcore.kernel.money import exact
from simcore.people.formulas import clamp_strain

from ptk.sim import interfaces
from ptk.sim.data_models import Balance, GameData
from ptk.sim.firmevents.data import CATALOG, SCHEME
from ptk.sim.ledger import CASH, FEES, GENERAL_ADMIN, LedgerEntry
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.intake import bump, with_matter
from ptk.sim.state import GameState, with_person

MORALE_MAX = 100.0  # tunable-exempt: morale scale 0-100
PERCENT = 100  # tunable-exempt: percent, as an integer for exact money
PAIR = 2  # tunable-exempt: two people

type Done = Applied[GameState, LedgerEntry, LogItem]
type Handler = Callable[[GameState, GameEvent, Effect, str, tuple[int, ...], float], Done]


class Host:
    """Where the events state lives on Partner Track's state."""

    def events_of(self, state: GameState) -> EventsState:
        return state.events

    def with_events(self, state: GameState, events: EventsState) -> GameState:
        return replace(state, events=events)


def _employees(state: GameState, firm_id: int) -> list[int]:
    founder = state.founder_of(firm_id)
    return [p for p in state.staff_ids(firm_id) if p != founder]


def _unit_members(state: GameState, firm_id: int, unit_id: int) -> list[int]:
    staff = set(_employees(state, firm_id))
    return sorted(
        m.person_id for m in state.org.members if m.unit_id == unit_id and m.person_id in staff
    )


def _people_of(state: GameState, firm_id: int, kind: str, ids: tuple[int, ...]) -> list[int]:
    staff = set(state.staff_ids(firm_id))
    if kind == SCHEME.person and ids and ids[0] in staff:
        return [ids[0]]
    if kind == SCHEME.unit and ids:
        return _unit_members(state, firm_id, ids[0])
    if kind == SCHEME.entity:
        return _employees(state, firm_id)
    return []


def _on_staff(state: GameState, event: GameEvent, kind: str, ids: tuple[int, ...]) -> bool:
    return kind == SCHEME.person and bool(ids) and ids[0] in state.staff_ids(event.entity_id)


def _name(state: GameState, person_id: int) -> str:
    person = state.person(person_id)
    return f"{person.first_name} {person.last_name}"


def handlers(balance: Balance, data: GameData) -> EffectHandlers[GameState, LedgerEntry, LogItem]:
    """Partner Track's effect handlers (every effect but the core's follow_up and modifier)."""
    out: EffectHandlers[GameState, LedgerEntry, LogItem] = EffectHandlers()

    def morale(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        moved: list[PersonState] = []
        for pid in _people_of(state, e.entity_id, kind, ids):
            ps = state.person_state(pid)
            if ps.morale is not None:
                moved.append(replace(ps, morale=max(0.0, min(MORALE_MAX, ps.morale + v))))
        return Applied(with_person_states(state, moved))

    def strain(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        for pid in _people_of(state, e.entity_id, kind, ids):
            person = state.person(pid)
            state = with_person(state, replace(person, strain=clamp_strain(person.strain + v)))
        return Applied(state)

    def relationship(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if kind == SCHEME.party and ids:
            state = replace(state, market=bump(state.market, ids[0], e.entity_id, v))
        return Applied(state)

    def pair(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if kind == SCHEME.pair and len(ids) == PAIR:
            found = state.events.pair(*pair_key(ids[0], ids[1]))
            if found is not None:
                moved = clamp_relationship(found.value + v, balance.colleagues)
                state = replace(
                    state, events=with_pair_value(state.events, found.a, found.b, moved)
                )
        return Applied(state)

    def cash(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if kind != SCHEME.entity or not round(v):
            return Applied(state)
        cents = round(v)
        entry = LedgerEntry.transfer(
            turn=state.turn,
            firm_id=e.entity_id,
            memo=f"Event: {e.title or e.template_id}",
            debit=GENERAL_ADMIN if cents < 0 else CASH,
            credit=CASH if cents < 0 else FEES,
            amount=abs(cents),
        )
        return Applied(state, (entry,))

    def reputation(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if kind == SCHEME.entity:
            state = interfaces.reputation_change(state, e.entity_id, v, balance)
        return Applied(state)

    def confidence(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if kind in SCHEME.extras:  # the partnership
            state = interfaces.confidence_change(state, e.entity_id, v)
        return Applied(state)

    def on_matter(step: str) -> Handler:
        def apply(
            state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
        ) -> Done:
            if kind != SCHEME.project or not ids:
                return Applied(state)
            matter = state.market.matter(ids[0])
            if matter is None or not matter.is_open or matter.firm_id != e.entity_id:
                return Applied(state)
            if step == "hours_pct":
                # Exactly, rounded half-to-even once; never below the hours already worked.
                needed = round(matter.hours_needed_tenths * (1 + exact(v) / PERCENT))
                matter = replace(matter, hours_needed_tenths=max(matter.worked_tenths + 1, needed))
                return Applied(replace(state, market=with_matter(state.market, matter)))
            if step == "merits_shift":
                matter = replace(matter, merits=matter.merits + v)
                return Applied(replace(state, market=with_matter(state.market, matter)))
            state, posted = interfaces.write_down_wip(state, matter.id, v, balance)
            return Applied(state, tuple(posted))

        return apply

    def growth(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if not _on_staff(state, e, kind, ids):
            return Applied(state)
        person = state.person(ids[0])
        skill = data.role(person.role).primary[0]
        skills = person.skills.updated({skill: person.skills[skill] + v})
        return Applied(with_person(state, replace(person, skills=skills)))

    def reveal_tag(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if not _on_staff(state, e, kind, ids):
            return Applied(state)
        fid = e.entity_id
        person = state.person(ids[0])
        reveal = state.reveal(fid, person.id)
        known = {tag for tag, _ in reveal.revealed_tags} if reveal else set()
        hidden = [tag for tag in person.tags if tag not in known]
        if reveal is None or not hidden:
            return Applied(state)
        tag = hidden[0]
        state = with_reveals(
            state, [replace(reveal, revealed_tags=(*reveal.revealed_tags, (tag, state.turn)))]
        )
        item = inbox_item(
            state.turn,
            fid,
            "tag_revealed",
            link_kind="person",
            link_id=person.id,
            name=f"{person.first_name} {person.last_name}",
            reveal_text=next(x.reveal_text for x in data.tags if x.key == tag),
        )
        return Applied(state, (), (item,))

    def salary(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if not _on_staff(state, e, kind, ids):
            return Applied(state)
        pay = interfaces.salary_cents(state, ids[0])
        if pay is not None and pay > 0 and v > 0:
            # Exactly, rounded half-to-even once (ADR-0003).
            state = interfaces.set_salary(state, ids[0], round(pay * (1 + exact(v) / PERCENT)))
        return Applied(state)

    def resign(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        if not _on_staff(state, e, kind, ids):
            return Applied(state)
        employment = state.employment_of(ids[0])
        person = state.person(ids[0])
        if employment is None or employment.status != "active" or person.is_founder:
            return Applied(state)
        state = with_employment(
            state,
            replace(employment, status="notice", end_turn=state.turn + 1, end_reason="resigned"),
        )
        item = inbox_item(
            state.turn,
            e.entity_id,
            "resigned",
            link_kind="person",
            link_id=person.id,
            name=_name(state, person.id),
        )
        return Applied(state, (), (item,))

    def retain(
        state: GameState, e: GameEvent, f: Effect, kind: str, ids: tuple[int, ...], v: float
    ) -> Done:
        """Someone serving notice after resigning stays (TST 23.3): the notice is withdrawn."""
        if kind != SCHEME.person or not ids:
            return Applied(state)
        employment = state.employment_of(ids[0])
        if (
            employment is None
            or employment.status != "notice"
            or employment.end_reason != "resigned"
        ):
            return Applied(state)
        state = with_employment(
            state, replace(employment, status="active", end_turn=None, end_reason=None)
        )
        item = inbox_item(
            state.turn,
            employment.entity_id,
            "retained",
            link_kind="person",
            link_id=ids[0],
            name=_name(state, ids[0]),
        )
        return Applied(state, (), (item,))

    out.register("morale_delta", morale)
    out.register("relationship_delta", relationship)
    out.register("pair_delta", pair)
    out.register("cash_delta", cash)
    out.register("reputation_delta", reputation)
    out.register("hours_pct", on_matter("hours_pct"))
    out.register("strain_delta", strain)
    out.register("wip_writedown", on_matter("wip_writedown"))
    out.register("merits_shift", on_matter("merits_shift"))
    out.register("confidence_delta", confidence)
    out.register("growth_boost", growth)
    out.register("reveal_tag", reveal_tag)
    out.register("salary_change", salary)
    out.register("resign", resign)
    out.register("retain", retain)
    return out


HOST: Final = Host()


def resolver(balance: Balance, data: GameData) -> Resolver[GameState, LedgerEntry, LogItem]:
    """sim-core's resolver with Partner Track's handlers, catalog, target words and caps."""
    return Resolver(
        HOST,
        handlers(balance, data),
        CATALOG,
        SCHEME,
        balance.events,
        data.event_template,
    )
