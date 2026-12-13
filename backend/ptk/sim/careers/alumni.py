"""Alumni (ADR PT-0031 2; spec s19's alumni engine; dossier Part A).

**Leaving.** Every generated lawyer whose employment with the player's firm ends this month
(phase 1, after notices end) becomes an alum. The departure places some: a partner who left
with a rival as suitor, or an associate who accepted a rival's approach, is at that rival; one
who left with a static firm as suitor is at "another firm"; a retirement, a government post
or the bench say where they went. The rest draw a destination from the dossier's table for
their group (associates; counsel and partners) and their office's country (stream
`career_move`): another firm (`rival_share` of them a rival on the books), a company's legal
team (`client_share` of those one of the firm's clients, by its fees), government, public
work, out of the law, or (at `retire_min_age` or older) retirement. In-house moves gain
`in_house_drift` a year from 2005, taken from another firm. Founders and people flagged `real`
never become alumni (ADR PT-0013).

**Regard.** An alum's affinity starts by their end reason, drifts `affinity_decay` a month down
to `affinity_floor`, and while the firm runs a programme rises `affinity_gain` a month up to
`affinity_cap`.

**Work.** Each month an active alum (under `active_age`) in a company's legal team, at another
firm or at a rival sends work with chance `referral_bp[destination]` x affinity / 50 (x
`referral_mult` while a programme runs; stream `alumni`): in a legal team, their own company;
elsewhere, a company drawn by size. If the firm has no relationship with it, one opens in the
firm's practice the company most needs (score `referral_score`); else the firm is introduced
to a practice it is not yet instructed in; if it holds them all, nothing is sent.

**The programme** costs its tier's `cost_tiers` a year by the firm's lawyers, monthly to 6400.

Alumni also tilt panel reviews and RFPs (`rfp_term`) and rivals' approaches to former
colleagues (`poach_term`): both exactly 0 with no alumni record.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from simcore.kernel.calendar import MONTHS_PER_YEAR, turn_to_ym
from simcore.people.models import Employment, Person

from ptk.sim.careers.config import CareersBalance, Weights
from ptk.sim.careers.models import (
    Alum,
    CareersState,
    Destination,
    Group,
    Referral,
    with_alum,
    with_alumni,
)
from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.founder.models import PersonalEntry
from ptk.sim.ledger import CASH, LedgerEntry
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

MARKETING = "6400_marketing"  # tunable-exempt: accounts.yaml (as firmorg.pitches)
SENIOR_LEVELS = frozenset({"counsel", *PARTNER_LEVELS})  # tunable-exempt: the partner group
AFFINITY_MID = 50.0  # tunable-exempt: referral_bp is quoted at this affinity
AFFINITY_MAX = 100.0  # tunable-exempt: the 0-100 scale
BP = 10_000  # tunable-exempt: basis points
DRIFT_FROM = 2005  # tunable-exempt: in_house_drift counts from the dossier's base year


@dataclass(frozen=True, slots=True)
class Step:
    state: GameState
    entries: tuple[LedgerEntry, ...] = ()
    log: tuple[LogItem, ...] = ()
    personal: tuple[PersonalEntry, ...] = ()  # the founder's book (a hand-over to the bench)


def cfg(balance: Balance) -> CareersBalance | None:
    return balance.careers


def _name(p: Person) -> str:
    return f"{p.first_name} {p.last_name}"


def group_of(level: str) -> Group:
    return "partner" if level in SENIOR_LEVELS else "associate"


def country_of(person: Person, data: GameData) -> str | None:
    """The country (bar_rules.yaml's ISO code) of the person's city's jurisdiction; the first
    listed jurisdiction's where the city is unknown (test states); None with no jurisdiction."""
    try:
        jur = data.geo.city(person.city).jurisdiction
    except KeyError:
        return data.geo.jurisdictions[0].country if data.geo.jurisdictions else None
    return next((j.country for j in data.geo.jurisdictions if j.key == jur), None)


def eligible(person: Person) -> bool:
    """A person careers may move (ADR PT-0013: never a real person; the founder's own exits
    are the founder system's, and the bench offer is theirs)."""
    return not person.real and not person.is_founder


def leavers(state: GameState) -> tuple[Employment, ...]:
    """The player's employments that ended this month (phase 1's notices), by person id."""
    pid = state.player.id
    return tuple(
        sorted(
            (
                e
                for e in state.employments
                if e.entity_id == pid and e.status == "ended" and e.end_turn == state.turn
            ),
            key=lambda e: e.person_id,
        )
    )


def _weights(w: Weights, age: int, c: CareersBalance, year: int) -> list[tuple[Destination, float]]:
    drift = max(0.0, (year - DRIFT_FROM) * c.alumni.in_house_drift)
    total = w.firm + w.in_house + w.government + w.public + w.out + w.retired
    moved = min(w.firm, drift * total)
    out: list[tuple[Destination, float]] = [
        ("firm", w.firm - moved),
        ("in_house", w.in_house + moved),
        ("government", w.government),
        ("public", w.public),
        ("out", w.out),
        ("retired", w.retired if age >= c.alumni.retire_min_age else 0.0),
    ]
    return out


def _pick[T](gen: np.random.Generator, items: list[tuple[T, float]]) -> T:
    """One item by weight (one draw); the last item with weight if the draw runs past."""
    total = sum(w for _, w in items)
    u = float(gen.random()) * total
    acc = 0.0
    last = items[-1][0]
    for item, w in items:
        if w <= 0:
            continue
        acc += w
        last = item
        if u < acc:
            return item
    return last


def _placed(state: GameState, e: Employment) -> tuple[Destination, str, int | None] | None:
    """A departure that already says where the person went (rival, firm, retirement)."""
    pid = e.person_id
    for a in state.rivals.approaches:
        if a.person_id == pid and a.status == "accepted":
            firm = state.rivals.firm(a.firm_id)
            return ("rival", firm.name if firm else "", a.firm_id)
    fp = state.partnership.of(e.entity_id)
    if fp is not None:
        for d in reversed(fp.departures):
            if d.person_id != pid:
                continue
            if d.suitor_firm_id:
                firm = state.rivals.firm(d.suitor_firm_id)
                return ("rival", firm.name if firm else d.suitor_name or "", d.suitor_firm_id)
            if d.suitor_key:
                return ("firm", d.suitor_name or "", None)
            break
    if e.end_reason == "retired":
        return ("retired", "", None)
    return None


def _firm_clients(state: GameState) -> list[tuple[int, float]]:
    pid = state.player.id
    return [
        (r.client_id, float(r.fees_12m) + 1.0)
        for r in state.market.relationships
        if r.firm_id == pid and r.client_id > 0
    ]


def _company(state: GameState, gen: np.random.Generator) -> int | None:
    """A company drawn by size from the client universe."""
    clients = [(c.id, c.revenue_bn) for c in state.market.clients if c.revenue_bn > 0]
    if not clients:
        float(gen.random())
        return None
    return _pick(gen, clients)


def new_alum(
    state: GameState,
    e: Employment,
    rng: RngFactory,
    data: GameData,
    c: CareersBalance,
) -> Alum:
    person = state.person(e.person_id)
    gen = rng.stream(state.turn, "career_move", person.id)
    group = group_of(person.level)
    reason = e.end_reason or "resigned"
    affinity = c.alumni.affinity_start.get(reason, c.alumni.affinity_other)
    base = Alum(
        person_id=person.id,
        firm_id=e.entity_id,
        left_turn=state.turn,
        level=person.level,
        group=group,
        reason=reason,
        destination="out",
        affinity=affinity,
    )
    if reason == "government":
        return replace(base, destination="government")
    if reason == "bench":
        return replace(base, destination="bench")
    if reason == "client":  # a secondee who joined the client (secondments.month)
        sec = next(
            (
                x
                for x in reversed(state.careers.secondments)
                if x.person_id == person.id and x.status == "joined"
            ),
            None,
        )
        if sec is not None:
            name = state.market.client(sec.client_id).name
            return replace(
                base, destination="in_house", client_id=sec.client_id, where=name, to_client=True
            )
    placed = _placed(state, e)
    if placed is not None:
        dest, where, rival = placed
        return replace(base, destination=dest, where=where, rival_id=rival)
    table = data.careers.table(country_of(person, data))
    if table is None:
        return base
    weights = table.partner if group == "partner" else table.associate
    year = turn_to_ym(state.turn, state.save_meta.start_ym)[0]
    dest = _pick(gen, _weights(weights, person.age(state.turn), c, year))
    u = float(gen.random())
    if dest == "firm" and u < c.alumni.rival_share:
        active = [(f.id, max(1.0, f.demand_cents)) for f in state.rivals.active]
        if active:
            rival = _pick(gen, active)
            firm = state.rivals.firm(rival)
            name = firm.name if firm is not None else ""
            return replace(base, destination="rival", rival_id=rival, where=name)
    if dest == "in_house":
        ours = _firm_clients(state)
        to_client = bool(ours) and u < c.alumni.client_share
        client = _pick(gen, ours) if to_client else _company(state, gen)
        if client is not None:
            name = state.market.client(client).name
            ours_now = to_client or any(cid == client for cid, _ in ours)
            return replace(
                base, destination="in_house", client_id=client, where=name, to_client=ours_now
            )
    if dest == "public" and data.careers.public_labels:
        labels = data.careers.public_labels
        return replace(base, destination="public", where=labels[int(u * len(labels)) % len(labels)])
    return replace(base, destination=dest)


def after_notices(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance
) -> tuple[GameState, tuple[LogItem, ...]]:
    """Phase 1: this month's leavers become alumni (government and bench leavers start their
    post or seat: `revolving.start_posts`, `bench.seat`)."""
    c = cfg(balance)
    if c is None:
        return state, ()
    cs = state.careers
    for e in leavers(state):
        person = state.person(e.person_id)
        level = balance.people.levels.get(person.level)
        if not eligible(person) or level is None or level.kind != "lawyer":
            continue
        alum = new_alum(state, e, rng, data, c)
        cs = with_alum(cs, alum)
    return replace(state, careers=cs), ()


def active(alum: Alum, state: GameState, c: CareersBalance) -> bool:
    person = state.person(alum.person_id)
    if person.age(state.turn) > c.alumni.active_age or state.employment_of(person.id) is not None:
        return False
    if alum.destination == "rival":
        firm = state.rivals.firm(alum.rival_id) if alum.rival_id is not None else None
        return firm is not None and firm.active
    return True


def _drift(alum: Alum, running: bool, c: CareersBalance) -> float:
    a = alum.affinity
    if running:
        cap = c.programme.affinity_cap
        return min(cap, a + c.programme.affinity_gain) if a < cap else a
    floor = c.alumni.affinity_floor
    return max(floor, a - c.alumni.affinity_decay) if a > floor else a


def held_practices(state: GameState, data: GameData, balance: Balance) -> tuple[str, ...]:
    from ptk.sim.mergers.profile import player_side

    return tuple(p for p, _ in player_side(state, data, balance).practices)


def _refer(
    state: GameState,
    alum: Alum,
    client_id: int,
    gen: np.random.Generator,
    held: tuple[str, ...],
    data: GameData,
    balance: Balance,
    c: CareersBalance,
) -> tuple[GameState, Referral | None]:
    """The alum sends the client's work: a new relationship, or a practice introduced."""
    from ptk.sim.matters.intake import with_relationship
    from ptk.sim.matters.market import client_weight
    from ptk.sim.matters.models import Relationship

    pid = state.player.id
    client = state.market.client(client_id)
    rel = state.market.relationship(client_id, pid)
    have = set(rel.practices) if rel is not None else set()
    options = [p for p in held if p not in have]
    score = float(gen.uniform(*c.alumni.referral_score))
    if not options:
        return state, None
    practice = max(options, key=lambda p: (client_weight(client, p, data, balance), -held.index(p)))
    if client_weight(client, practice, data, balance) <= 0:
        return state, None
    if rel is None:
        rel = Relationship(
            client_id=client_id,
            firm_id=pid,
            score=score,
            partner_id=state.founder_of(pid),
            practices=(practice,),
            since_turn=state.turn,
        )
        new = True
    else:
        practices = tuple(p for p in data.practice_keys if p in have | {practice})
        intros = tuple(sorted({**dict(rel.intro_turns), practice: state.turn}.items()))
        rel = replace(rel, practices=practices, intro_turns=intros)
        new = False
    state = replace(state, market=with_relationship(state.market, rel))
    return state, Referral(state.turn, alum.person_id, client_id, practice, new)


def _alumni_gen(rng: RngFactory, turn: int, person_id: int) -> np.random.Generator:
    """An alum's month: the draw to send, then what they send (`month`, `refer_now`)."""
    return rng.stream(turn, "alumni", person_id)


def _send(
    state: GameState,
    alum: Alum,
    gen: np.random.Generator,
    held: tuple[str, ...],
    data: GameData,
    balance: Balance,
    c: CareersBalance,
) -> tuple[GameState, Referral | None, LogItem | None]:
    """One alum sends work this month (the draw to send is the caller's): their own company in
    a legal team, else a company drawn by size; the inbox item that says so."""
    client_id = alum.client_id if alum.destination == "in_house" else _company(state, gen)
    if client_id is None:
        return state, None, None
    state, ref = _refer(state, alum, client_id, gen, held, data, balance, c)
    if ref is None:
        return state, None, None
    item = inbox_item(
        state.turn,
        state.player.id,
        "alumni_referral" if ref.new_client else "alumni_introduction",
        link_kind="alumni",
        link_id=alum.person_id,
        name=_name(state.person(alum.person_id)),
        client=state.market.client(client_id).name,
        practice=data.practice(ref.practice).label,
    )
    return state, ref, item


def refer_now(
    state: GameState, person_id: int, rng: RngFactory, data: GameData, balance: Balance
) -> Step:
    """An alum sends work at once, as in `month` without the draw to send (the e2e suite's
    test-only route; never called by the turn)."""
    c = cfg(balance)
    alum = state.careers.alum(person_id)
    if c is None or alum is None:
        return Step(state)
    gen = _alumni_gen(rng, state.turn, person_id)
    state, ref, item = _send(
        state, alum, gen, held_practices(state, data, balance), data, balance, c
    )
    if ref is None or item is None:
        return Step(state)
    done = replace(alum, referrals=alum.referrals + 1, last_referral_turn=state.turn)
    cs = with_alumni(state.careers, {person_id: done})
    cs = replace(cs, referrals=(*cs.referrals, ref))
    return Step(replace(state, careers=cs), (), (item,))


def month(
    state: GameState,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
) -> Step:
    """Phase 8: alumni's regard drifts, active alumni send work, the programme is paid."""
    c = cfg(balance)
    if c is None:
        return Step(state)
    cs: CareersState = state.careers
    pid = state.player.id
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    programme = cs.programme(pid)
    running = programme is not None
    if running:
        monthly = programme_cost_cents(state, balance) // MONTHS_PER_YEAR
        if monthly > 0:
            entries.append(
                LedgerEntry.transfer(
                    turn=state.turn,
                    firm_id=pid,
                    memo="Alumni programme",
                    debit=MARKETING,
                    credit=CASH,
                    amount=monthly,
                )
            )
    if not cs.alumni:
        return Step(state, tuple(entries))
    changed: dict[int, Alum] = {}
    for alum in cs.alumni:
        if alum.firm_id != pid:
            continue
        a = _drift(alum, running, c)
        if a != alum.affinity:
            changed[alum.person_id] = replace(alum, affinity=a)
    cs = with_alumni(cs, changed)
    held: tuple[str, ...] | None = None
    referrals: list[Referral] = []
    changed = {}
    mult = c.programme.referral_mult if running else 1.0
    for alum in cs.alumni:
        base_bp = c.alumni.referral_bp.get(alum.destination, 0)
        if alum.firm_id != pid or base_bp <= 0 or not active(alum, state, c):
            continue
        gen = _alumni_gen(rng, state.turn, alum.person_id)
        p = base_bp / BP * alum.affinity / AFFINITY_MID * mult
        if float(gen.random()) >= p:
            continue
        if held is None:
            held = held_practices(state, data, balance)
        state, ref, item = _send(state, alum, gen, held, data, balance, c)
        if ref is None or item is None:
            continue
        referrals.append(ref)
        changed[alum.person_id] = replace(
            alum, referrals=alum.referrals + 1, last_referral_turn=state.turn
        )
        logs.append(item)
    cs = with_alumni(cs, changed)
    if referrals:
        cs = replace(cs, referrals=(*cs.referrals, *referrals))
    return Step(replace(state, careers=cs), tuple(entries), tuple(logs))


def rfp_term(state: GameState, client_id: int, balance: Balance) -> float:
    """Panel reviews and RFPs: alumni in the client's legal team favour the firm (0 with
    none)."""
    c = balance.careers
    if c is None or not state.careers.alumni:
        return 0.0
    pid = state.player.id
    at = [
        a.affinity / AFFINITY_MAX
        for a in state.careers.at_client(client_id)
        if a.firm_id == pid and active(a, state, c)
    ]
    if not at:
        return 0.0
    at.sort(reverse=True)
    return c.alumni.rfp_points * sum(at[: int(c.alumni.rfp_cap)])


def poach_term(state: GameState, rival_id: int, balance: Balance) -> float:
    """A rival's approach: alumni there pull their former colleagues (0 with none)."""
    c = balance.careers
    if c is None or not state.careers.alumni:
        return 0.0
    pid = state.player.id
    at = [
        a.affinity / AFFINITY_MAX
        for a in state.careers.at_rival(rival_id)
        if a.firm_id == pid and active(a, state, c)
    ]
    if not at:
        return 0.0
    at.sort(reverse=True)
    return c.alumni.poach_points * sum(at[: int(c.alumni.poach_cap)])


def programme_cost_cents(state: GameState, balance: Balance) -> int:
    c = balance.careers
    if c is None:
        return 0
    pid = state.player.id
    lawyers = sum(
        1
        for i in state.staff_ids(pid)
        if (lv := balance.people.levels.get(state.person(i).level)) is not None
        and lv.kind == "lawyer"
    )
    return c.programme.cost_cents(lawyers)


__all__ = [
    "CareersState",
    "Step",
    "active",
    "after_notices",
    "country_of",
    "eligible",
    "group_of",
    "leavers",
    "month",
    "poach_term",
    "programme_cost_cents",
    "rfp_term",
]
