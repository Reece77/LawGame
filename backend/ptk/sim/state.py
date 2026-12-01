"""Immutable game state. Cash is never a field: it is derived from ledger balances (ADR-0003).

Pattern from tst/sim/state.py @ 02fba2aa: frozen dataclasses, tuples sorted by id, new
objects returned rather than mutated. Partner Track's own fields; later milestones add
theirs (people, matters, clients, rivals) as sorted tuples with empty defaults.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Final, Literal

from simcore.events.models import EMPTY_EVENTS, EventsState
from simcore.hiring.models import Candidate, Offer, PayPolicy, PersonState, Search
from simcore.kernel.calendar import YearMonth
from simcore.kernel.fastcopy import replace
from simcore.org.models import OrgState
from simcore.people.models import Employment, Person, RevealState
from simcore.state import RootState, SubStateRegistry, SubStateSpec, check_root

from ptk.sim.automation.models import EMPTY_AUTOMATION, AutomationState
from ptk.sim.billing.models import EMPTY_BILLING, BillingState
from ptk.sim.family.models import EMPTY_FAMILY, FamilyState
from ptk.sim.firmorg.kinds import EMPTY_ORG
from ptk.sim.firmorg.seat_models import EMPTY_LEADERSHIP, LeadershipState
from ptk.sim.founder.models import EMPTY_FOUNDER_LIFE, FounderLifeState
from ptk.sim.geo.models import EMPTY_GEO, GeoState
from ptk.sim.matters.models import EMPTY_MARKET, MarketState
from ptk.sim.mergers.models import EMPTY_MERGERS, MergersState
from ptk.sim.partnership.models import EMPTY_PARTNERSHIP, PartnershipState
from ptk.sim.reputation.models import EMPTY_STANDING, StandingState
from ptk.sim.risk.models import EMPTY_RISK, RiskState
from ptk.sim.rivals.models import EMPTY_RIVALS, RIVAL_PERSON_BASE, RivalsState
from ptk.sim.tech.models import EMPTY_TECH, TechState

# ADR PT-0007 section 4: a game ends when the campaign completes or the firm dissolves.
# Ironman (ADR PT-0007 3): losing the MP election is final.
# PT-M13 (ADR PT-0016 1): an absorption the partnerships passed ends the campaign as an exit.
type GameOutcome = Literal["active", "campaign_complete", "dissolved", "election_lost", "exit"]


_STAFF: dict[int, tuple[object, tuple[int, ...]]] = {}  # firm -> (employments, ids)
_STAFF_KEEP = 256  # tunable-exempt: memoised firms (a cache, not a rule)

# PT-M18 (T12): id lookups into the state's tuples (people, employments, person states,
# reveals) were linear scans, called thousands of times a turn. Each kind keeps the index of
# its last few tuples, memoised on the tuple's identity (tuples are immutable, and the entry
# holds the tuple, so the identity is never reused). A tuple is indexed on its eighth lookup:
# a tuple read a few times (a state about to be replaced) costs scans, as before. The first
# match wins, as the scans did.
_INDEX_SLOTS = 4  # tunable-exempt: memoised tuples a kind (a cache, not a rule)
_INDEX_AFTER = 8  # tunable-exempt: lookups into one tuple before it is indexed (a cache)
_INDEXES: dict[str, list[list[object]]] = {}  # kind -> [[tuple, index or reads], ...]


def _indexed[T](
    kind: str, items: tuple[T, ...], key: Callable[[T], object | None]
) -> dict[object, T] | None:
    """The index of `items` by `key` (None: skip an item), or None while the tuple has had
    fewer than `_INDEX_AFTER` lookups (the caller scans)."""
    slots = _INDEXES.setdefault(kind, [])
    for slot in slots:
        if slot[0] is items:
            if isinstance(slot[1], dict):
                return slot[1]
            reads = slot[1] + 1  # type: ignore[operator]
            if reads < _INDEX_AFTER:
                slot[1] = reads
                return None
            index: dict[object, T] = {}
            for item in items:
                k = key(item)
                if k is not None and k not in index:
                    index[k] = item
            slot[1] = index
            return index
    if len(slots) >= _INDEX_SLOTS:
        slots.pop(0)
    slots.append([items, 1])
    return None


@dataclass(frozen=True, slots=True)
class SaveMeta:
    name: str
    master_seed: int
    scenario_id: str
    difficulty: str
    start_ym: YearMonth  # turn 0 (ADR PT-0002)
    game_state: GameOutcome = "active"
    ended_turn: int | None = None


@dataclass(frozen=True, slots=True)
class FirmState:
    id: int
    name: str
    is_player: bool
    stage: int  # spec section 3: 0 founding .. 5 global
    founded_turn: int
    home_city: str
    pay_policy: PayPolicy = field(default_factory=PayPolicy)  # PT-M1b (spec 5.4)
    conflict_checks: bool = True  # PT-M3a (ADR PT-0009 5): run checks at intake
    # PT-M7a: pro bono (spec 7.8) and the yearly rate rise
    pro_bono_credit_hours: int | None = None  # hours a year credited; None: balance default
    pro_bono_avg_tenths: float = 0.0  # pro bono tenths a lawyer a month, a moving average
    rate_rise_bp: int | None = None  # each January's rise; None: the market's
    rate_index: float = 1.0  # the firm's rate card over the practices' 2005 cards
    # PT-M7b: the firm's share of each practice's top card, bp by practice key, sorted; a
    # practice not listed bills at the full card (10000)
    rate_card: tuple[tuple[str, int], ...] = ()
    # PT-M7b: the firm-wide billable target, hours a year; None: the levels' targets
    billable_target_hours: int | None = None


@dataclass(frozen=True, slots=True)
class GameState(RootState):
    save_meta: SaveMeta
    turn: int  # the next turn to be played; 0 = the scenario's start month
    firms: tuple[FirmState, ...]  # sorted by id
    people: tuple[Person, ...] = ()  # sorted by id (PT-M1a)
    employments: tuple[Employment, ...] = ()  # sorted by id
    reveals: tuple[RevealState, ...] = ()  # sorted by (observer_firm_id, person_id)
    # PT-M1b: hiring and per-person state; every record stays (no ids are reused).
    searches: tuple[Search, ...] = ()  # sorted by id
    candidates: tuple[Candidate, ...] = ()  # sorted by person_id
    offers: tuple[Offer, ...] = ()  # sorted by id
    person_states: tuple[PersonState, ...] = ()  # sorted by person_id
    org: OrgState = EMPTY_ORG  # units, membership, plans, delegates (PT-M2)
    market: MarketState = EMPTY_MARKET  # clients, relationships, matters, judges (PT-M3a)
    events: EventsState = EMPTY_EVENTS  # events, storylines, modifiers, colleagues (PT-M6)
    billing: BillingState = EMPTY_BILLING  # WIP, bills, client money, totals (PT-M3b)
    rivals: RivalsState = EMPTY_RIVALS  # rival firms, their key people, RFPs (PT-M5)
    partnership: PartnershipState = EMPTY_PARTNERSHIP  # capital, comp, votes, flight (PT-M4)
    leadership: LeadershipState = EMPTY_LEADERSHIP  # seats, authority, pitches (PT-M8)
    founder_life: FounderLifeState = EMPTY_FOUNDER_LIFE  # persona, personal book (PT-M17)
    family: FamilyState = EMPTY_FAMILY  # the player's own family (PT-M17)
    standing: StandingState = EMPTY_STANDING  # reputation, press and rankings (PT-M16)
    automation: AutomationState = EMPTY_AUTOMATION  # areas, owners, proposals (PT-M9)
    tech: TechState = EMPTY_TECH  # adoption, training, products (PT-M14)
    geo: GeoState = EMPTY_GEO  # offices, admissions, the UK path (PT-M11)
    risk: RiskState = EMPTY_RISK  # claims, insurance, discipline, trust accounts (PT-M15)
    mergers: MergersState = EMPTY_MERGERS  # deals, integrations, the verein, the exit (PT-M13)

    @property
    def ended(self) -> bool:
        return self.save_meta.game_state != "active"

    def person(self, person_id: int) -> Person:
        index = _indexed("person", self.people, _person_key)
        if index is not None:
            hit = index.get(person_id)
            if hit is None:
                raise KeyError(f"no person {person_id}")
            return hit
        for person in self.people:
            if person.id == person_id:
                return person
        raise KeyError(f"no person {person_id}")

    def staff_ids(self, firm_id: int) -> tuple[int, ...]:
        """Ids of the people on a firm's books (active or notice), ascending (memoised on the
        employments tuple's identity, which is immutable: PT-M10, T12)."""
        hit = _STAFF.get(firm_id)
        if hit is not None and hit[0] is self.employments:
            return hit[1]
        ids = tuple(
            sorted(
                e.person_id
                for e in self.employments
                if e.entity_id == firm_id and e.counts_as_staff
            )
        )
        if len(_STAFF) >= _STAFF_KEEP:
            _STAFF.clear()
        _STAFF[firm_id] = (self.employments, ids)
        return ids

    def founder_of(self, firm_id: int) -> int | None:
        """The firm's own founding partner played by the player (the org root's leader)."""
        staff = set(self.staff_ids(firm_id))
        for person in self.people:
            if person.is_founder and person.id in staff:
                return person.id
        return None

    def employer_of(self, person_id: int) -> int | None:
        """The firm whose books the person is on (active or notice), if any."""
        e = self.employment_of(person_id)
        return None if e is None else e.entity_id

    def reveal(self, observer_firm_id: int, person_id: int) -> RevealState | None:
        index = _indexed("reveal", self.reveals, _reveal_key)
        if index is not None:
            return index.get((observer_firm_id, person_id))
        for state in self.reveals:
            if state.observer_id == observer_firm_id and state.person_id == person_id:
                return state
        return None

    @property
    def player(self) -> FirmState:
        for firm in self.firms:
            if firm.is_player:
                return firm
        raise LookupError("no player firm")

    # --- PT-M1b lookups ----------------------------------------------------------------------

    def firm(self, firm_id: int) -> FirmState:
        for firm in self.firms:
            if firm.id == firm_id:
                return firm
        raise KeyError(f"no firm {firm_id}")

    def employment_of(self, person_id: int) -> Employment | None:
        """The person's current (active or notice) employment."""
        index = _indexed("employment", self.employments, _staff_key)
        if index is not None:
            return index.get(person_id)
        for e in self.employments:
            if e.person_id == person_id and e.counts_as_staff:
                return e
        return None

    def staff(self, firm_id: int) -> tuple[Employment, ...]:
        """A firm's active and notice employments, by person id."""
        return tuple(
            sorted(
                (e for e in self.employments if e.entity_id == firm_id and e.counts_as_staff),
                key=lambda e: e.person_id,
            )
        )

    def search(self, search_id: int) -> Search | None:
        return next((s for s in self.searches if s.id == search_id), None)

    def candidate(self, person_id: int) -> Candidate | None:
        return next((c for c in self.candidates if c.person_id == person_id), None)

    def offer(self, offer_id: int) -> Offer | None:
        return next((o for o in self.offers if o.id == offer_id), None)

    def pending_offer_for(self, person_id: int) -> Offer | None:
        return next(
            (o for o in self.offers if o.candidate_id == person_id and o.status == "pending"),
            None,
        )

    def person_state(self, person_id: int) -> PersonState:
        index = _indexed("person_state", self.person_states, _person_state_key)
        if index is not None:
            found = index.get(person_id)
            return PersonState(person_id=person_id) if found is None else found
        for ps in self.person_states:
            if ps.person_id == person_id:
                return ps
        return PersonState(person_id=person_id)

    def next_id(self, kind: Literal["person", "employment", "search", "offer"]) -> int:
        """max + 1 of a table's ids (records are never dropped, so ids are never reused)."""
        ids: Iterable[int]
        if kind == "person":
            # PT-M5: rival people have ids from RIVAL_PERSON_BASE; the player's stay below
            ids = (p.id for p in self.people if p.id < RIVAL_PERSON_BASE)
        elif kind == "employment":
            ids = (e.id for e in self.employments)
        elif kind == "search":
            ids = (s.id for s in self.searches)
        else:
            ids = (o.id for o in self.offers)
        return max(ids, default=0) + 1


# PT-M19a (ADR PT-0019; SC-0003): GameState's sub-states, registered with sim-core. Each is a
# frozen dataclass with an empty value, encodable by sim-core's canonical codec (its save
# contract); tests/unit/test_core_adoption.py checks the registry against GameState's fields and
# round-trips a played state. PT-M19d (sim-core 0.4, SC-0016; PT-M19a's cut 3): GameState is a
# sim-core state root (`RootState`) declaring them as `__substates__`; the mixin adds no field
# or slot, so the class, its fields and their order (what the state cache hashes) are PT's.
SUB_STATES: Final = SubStateRegistry(
    (
        SubStateSpec("org", OrgState, EMPTY_ORG),
        SubStateSpec("market", MarketState, EMPTY_MARKET),
        SubStateSpec("events", EventsState, EMPTY_EVENTS),
        SubStateSpec("billing", BillingState, EMPTY_BILLING),
        SubStateSpec("rivals", RivalsState, EMPTY_RIVALS),
        SubStateSpec("partnership", PartnershipState, EMPTY_PARTNERSHIP),
        SubStateSpec("leadership", LeadershipState, EMPTY_LEADERSHIP),
        SubStateSpec("founder_life", FounderLifeState, EMPTY_FOUNDER_LIFE),
        SubStateSpec("family", FamilyState, EMPTY_FAMILY),
        SubStateSpec("standing", StandingState, EMPTY_STANDING),
        SubStateSpec("automation", AutomationState, EMPTY_AUTOMATION),
        SubStateSpec("tech", TechState, EMPTY_TECH),
        SubStateSpec("geo", GeoState, EMPTY_GEO),
        SubStateSpec("risk", RiskState, EMPTY_RISK),
        SubStateSpec("mergers", MergersState, EMPTY_MERGERS),
    )
).freeze()
GameState.__substates__ = SUB_STATES
check_root(GameState)


def _person_key(p: Person) -> int:
    return p.id


def _staff_key(e: Employment) -> int | None:
    return e.person_id if e.counts_as_staff else None


def _reveal_key(r: RevealState) -> tuple[int, int]:
    return (r.observer_id, r.person_id)


def _person_state_key(ps: PersonState) -> int:
    return ps.person_id


# --- Upserts (return new states; tuples stay sorted) -----------------------------------------


def with_firm(state: GameState, firm: FirmState) -> GameState:
    return replace(state, firms=tuple(firm if f.id == firm.id else f for f in state.firms))


def with_employment(state: GameState, employment: Employment) -> GameState:
    rest = [e for e in state.employments if e.id != employment.id]
    return replace(state, employments=tuple(sorted([*rest, employment], key=lambda e: e.id)))


def with_person(state: GameState, person: Person) -> GameState:
    rest = [p for p in state.people if p.id != person.id]
    return replace(state, people=tuple(sorted([*rest, person], key=lambda p: p.id)))


def with_search(state: GameState, search: Search) -> GameState:
    rest = [s for s in state.searches if s.id != search.id]
    return replace(state, searches=tuple(sorted([*rest, search], key=lambda s: s.id)))


def with_candidates(state: GameState, candidates: Iterable[Candidate]) -> GameState:
    new = {c.person_id: c for c in candidates}
    if not new:
        return state
    rest = [c for c in state.candidates if c.person_id not in new]
    merged = sorted([*rest, *new.values()], key=lambda c: c.person_id)
    return replace(state, candidates=tuple(merged))


def with_offer(state: GameState, offer: Offer) -> GameState:
    rest = [o for o in state.offers if o.id != offer.id]
    return replace(state, offers=tuple(sorted([*rest, offer], key=lambda o: o.id)))


def with_person_states(state: GameState, states: Iterable[PersonState]) -> GameState:
    new = {ps.person_id: ps for ps in states}
    if not new:
        return state
    rest = [ps for ps in state.person_states if ps.person_id not in new]
    merged = sorted([*rest, *new.values()], key=lambda ps: ps.person_id)
    return replace(state, person_states=tuple(merged))


def with_reveals(state: GameState, reveals: Iterable[RevealState]) -> GameState:
    new = {(r.observer_id, r.person_id): r for r in reveals}
    if not new:
        return state
    rest = [r for r in state.reveals if (r.observer_id, r.person_id) not in new]
    merged = sorted([*rest, *new.values()], key=lambda r: (r.observer_id, r.person_id))
    return replace(state, reveals=tuple(merged))


def with_people(state: GameState, people: Iterable[Person]) -> GameState:
    new = {p.id: p for p in people}
    if not new:
        return state
    rest = [p for p in state.people if p.id not in new]
    return replace(state, people=tuple(sorted([*rest, *new.values()], key=lambda p: p.id)))
