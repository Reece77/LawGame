"""Monthly intake (spec 7.4; ADR PT-0004): clients instruct the firms on their panels.

For each client whose panel the firm sits on (by client id), and each practice it is
instructed in: the firm's fees this month are the client's wallet x the firm's wallet share.
A practice's `flow_share` of them is flow work. The rest arrives as discrete matters of the
practice's kinds: for a kind with LogNormal size (median, sigma) and mean size m, matters
arrive at rate F_k / m a month; those of at least the named threshold (`matters.named_min_cents`,
or `key_named_min_cents` for a key client) are drawn individually (Poisson count, size from
the LogNormal's tail), and the smaller ones' expected fees join the flow. Draws come from
stream `intake` keyed by the client, in practices.yaml then matter-kind order.

A client the firm is adverse to on an open matter sends no work until that matter ends (its
flow is suspended and its new matters would be conflicts: ADR PT-0009).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Final

import numpy as np
from simcore.kernel import dmath
from simcore.kernel.fastcopy import replace

from ptk.sim.competitors.bigfour import others_weight
from ptk.sim.competitors.market import fee_factor
from ptk.sim.data_models import Balance, GameData, MatterKindDef, PracticeDef
from ptk.sim.geo.cities import matter_office_id, person_office_id
from ptk.sim.geo.jurisdictions import JurisdictionDef
from ptk.sim.geo.law import draw_law
from ptk.sim.geo.models import Office
from ptk.sim.geo.presence import absent_refusal, flow_refusal, take_refusal
from ptk.sim.interfaces import practice_leader_effect
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters import formulas as fx
from ptk.sim.matters.conflicts import ConflictIndex, adverse_to, affected_client, conflict_index
from ptk.sim.matters.market import Wallets, firm_reputation, player_share, wallets
from ptk.sim.matters.models import (
    Client,
    MarketState,
    Matter,
    Relationship,
    with_matter_by_id,
)
from ptk.sim.matters.rates import client_indexes, market_index
from ptk.sim.matters.staffing import fee_earners, monthly_need, staff_matter
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

# PT-M12: the regulatory practices' other side is mostly the government too
GOVERNMENT_PRACTICES: Final = frozenset(
    {"white_collar", "tax", "financial_regulation", "healthcare"}
)
OMP: Final = "office_managing_partner"  # PT-M11: seats.yaml
type Forums = tuple[str | None, str | None]  # a local court and arbitral seat (PT-M19c)
NO_FORUMS: Final[Forums] = (None, None)  # the home market: the matter kind's forum
CASE_KINDS: Final = frozenset({"case", "investigation"})


@dataclass(frozen=True, slots=True)
class IntakeResult:
    state: GameState
    flow_tenths: dict[tuple[int, str], int]  # (client, practice) -> tenths of flow demanded
    flow_fees: dict[tuple[int, str], float]
    log: tuple[LogItem, ...]


def key_clients(market: MarketState, firm_id: int, balance: Balance) -> frozenset[int]:
    """Top `matters.key_clients` clients by trailing-12-month fees (ADR PT-0004 1)."""
    ranked = sorted(
        (r for r in market.relationships if r.firm_id == firm_id and r.fees_12m > 0),
        key=lambda r: (-r.fees_12m, r.client_id),
    )
    return frozenset(r.client_id for r in ranked[: balance.matters.key_clients])


def _pick_client(
    gen: np.random.Generator,
    clients: tuple[Client, ...],
    exclude: int,
    pooled: frozenset[str] = frozenset(),
) -> Client:
    """An adverse company drawn by size from the client universe (PT-M12: never a pool of
    individuals)."""
    weights = [0.0 if c.id == exclude or c.sector in pooled else c.revenue_bn for c in clients]
    total = sum(weights)
    u = float(gen.random()) * total
    acc = 0.0
    for c, w in zip(clients, weights, strict=True):
        acc += w
        if u < acc:
            return c
    return clients[-1] if clients[-1].id != exclude else clients[0]


def _forum(gen: np.random.Generator, kind: MatterKindDef) -> str | None:
    if not kind.forums:
        float(gen.random())  # keep one draw per matter regardless of kind
        return None
    total = sum(kind.forums.values())
    u = float(gen.random()) * total
    acc = 0.0
    for key, w in kind.forums.items():
        acc += w
        if u < acc:
            return key
    return next(reversed(kind.forums))


def new_matter(
    matter_id: int,
    firm_id: int,
    client: Client,
    rel: Relationship,
    practice: PracticeDef,
    kind: MatterKindDef,
    size_cents: int,
    gen: np.random.Generator,
    market: MarketState,
    turn: int,
    data: GameData,
    balance: Balance,
    rate_index: float = 1.0,
    forums: Forums = NO_FORUMS,
) -> Matter:
    """A named matter's intake draws, in a fixed order: months, critical, adverse, merits,
    opposing counsel, stakes, forum."""
    out = balance.outcomes
    months = int(gen.integers(kind.months[0], kind.months[1] + 1))
    critical = float(gen.random()) < kind.critical_bp / 10000
    adverse_roll = float(gen.random())
    adverse = _pick_client(gen, market.clients, client.id, data.clients.pooled_sectors)
    merits = out.merits_sd * float(gen.standard_normal())
    opposing = min(
        20.0, max(1.0, out.opposing_mean + out.opposing_sd * float(gen.standard_normal()))
    )
    stakes_mult = float(gen.uniform(out.stakes_mult.lo, out.stakes_mult.hi))
    court = _forum(gen, kind)
    local_court, local_seat = forums  # PT-M11, PT-M19c: a local client's case is heard locally
    if court is not None and (local_court is not None or local_seat is not None):
        arbitration = data.courts.court(court).kind == "arbitration"
        court = (local_seat if arbitration else local_court) or court
    is_adverse_client = adverse_roll < practice.conflict_bp / 10000
    if is_adverse_client:
        adverse_name, adverse_id = adverse.name, adverse.id
    else:
        adverse_name = (
            "the government" if practice.key in GOVERNMENT_PRACTICES else "a non-client party"
        )
        adverse_id = None
    kind_def = data.market.kinds[kind.kind]
    rate = fx.blended_rate(practice, fx.kind_tasks(kind_def), data)
    hours = max(fx.TENTHS, round(size_cents * fx.TENTHS / rate))
    if court is not None:
        months = max(1, round(months * data.courts.court(court).pace))
    against = adverse_id is not None and kind.kind in CASE_KINDS
    label = f"{kind.label}, {adverse_name}" if against else kind.label
    return Matter(
        id=matter_id,
        firm_id=firm_id,
        client_id=client.id,
        practice=practice.key,
        kind_key=kind.key,
        kind=kind.kind,
        name=f"{client.name}: {label}",
        opened_turn=turn,
        planned_months=months,
        expected_fees_cents=size_cents if rate_index == 1.0 else round(size_cents * rate_index),
        hours_needed_tenths=hours,
        adverse_client_id=adverse_id,
        adverse_name=adverse_name,
        critical=critical,
        originator_id=rel.partner_id,
        court=court,
        stakes_cents=round(size_cents * stakes_mult) if kind.kind in CASE_KINDS else 0,
        merits=merits if kind_def.outcome == "case" else 0.0,
        opposing_quality=opposing if kind_def.outcome == "case" else 0.0,
    )


def _with_matter(market: MarketState, matter: Matter) -> MarketState:
    return replace(market, matters=with_matter_by_id(market.matters, matter))


def with_relationship(market: MarketState, rel: Relationship) -> MarketState:
    rest = [
        r for r in market.relationships if (r.client_id, r.firm_id) != (rel.client_id, rel.firm_id)
    ]
    merged = sorted([*rest, rel], key=lambda r: (r.client_id, r.firm_id))
    return replace(market, relationships=tuple(merged))


def bump(market: MarketState, client_id: int, firm_id: int, points: float) -> MarketState:
    rel = market.relationship(client_id, firm_id)
    if rel is None or points == 0:
        return market
    return with_relationship(market, replace(rel, score=min(100.0, max(0.0, rel.score + points))))


def open_checked(
    state: GameState,
    matter: Matter,
    index: ConflictIndex,
    data: GameData,
    balance: Balance,
    key: frozenset[int],
) -> tuple[GameState, tuple[LogItem, ...]]:
    """Run the conflicts check (ADR PT-0009) and open, hold or hide the matter."""
    firm = state.firm(matter.firm_id)
    market = state.market
    affected = affected_client(matter, index)
    logs: list[LogItem] = []
    if not firm.conflict_checks:
        matter = replace(matter, checked=False, hidden_conflict=affected is not None)
    elif affected is not None:
        matter = replace(matter, status="conflicted")
        market = bump(market, matter.client_id, firm.id, balance.relationships.conflict_refused)
        logs.append(
            inbox_item(
                state.turn,
                firm.id,
                "matter_conflicted",
                link_kind="matter",
                link_id=matter.id,
                matter=matter.name,
                affected=market.client(affected).name,
            )
        )
        return replace(state, market=_with_matter(market, matter)), tuple(logs)
    client = market.client(matter.client_id)
    for other in sorted(key):  # positional conflicts (ADR PT-0009 3)
        rival = market.client(other)
        if (
            other != client.id
            and rival.sector == client.sector
            and rival.size_class == "large" == client.size_class
        ):
            market = bump(market, other, firm.id, balance.relationships.positional)
    state = replace(state, market=_with_matter(market, matter))
    staffed = staff_matter(state, matter, data, balance)
    logs.append(
        inbox_item(
            state.turn,
            firm.id,
            "matter_opened",
            link_kind="matter",
            link_id=matter.id,
            matter=matter.name,
            fees_cents=matter.expected_fees_cents,
        )
    )
    return replace(state, market=_with_matter(state.market, staffed)), tuple(logs)


FULLY_BOOKED: Final = "its lawyers are fully booked"


class _Room:
    """PT-M30e (P-3): whether an office abroad can take another matter. Every matter a client
    awarded was opened, however few people the office had: four lawyers in Hong Kong held 155
    open matters, most with no one on them, and billed their agreed fees. An office takes a new
    matter while what its open matters need a month is below `capacity.office_load` x its
    people's hours."""

    def __init__(self, state: GameState, firm_id: int, data: GameData, balance: Balance) -> None:
        self.limit: dict[int, float] = {}
        self.load: dict[int, int] = {}
        if not state.geo.firm_offices(firm_id):
            return
        for e in fee_earners(state, firm_id, data, balance):
            oid = person_office_id(state, firm_id, e.person)
            hours = balance.capacity.office_load * e.capacity
            self.limit[oid] = self.limit.get(oid, 0.0) + hours
        for m in state.market.open_matters(firm_id):
            self.take(matter_office_id(state, m), m)

    def full(self, office_id: int) -> bool:
        return self.load.get(office_id, 0) >= self.limit.get(office_id, 0.0)

    def take(self, office_id: int, matter: Matter) -> None:
        self.load[office_id] = self.load.get(office_id, 0) + monthly_need(matter)


def intake(
    state: GameState,
    firm_id: int,
    rng: RngFactory,
    demand: tuple[int, ...],
    data: GameData,
    balance: Balance,
) -> IntakeResult:
    turn = state.turn
    market = state.market
    shares: Wallets = wallets(market.clients, data, balance, turn, state.save_meta.start_ym)
    key = key_clients(market, firm_id, balance)
    keys = data.practice_keys
    reps = {p: firm_reputation(state, firm_id, p, balance) for p in keys}
    appeals = dict(state.rivals.appeals) or None  # PT-M5: rival firms' live appeal
    from ptk.sim.mergers.verein import verein_clients

    shared = verein_clients(state, firm_id)  # PT-M13: conflicts across the verein
    flow_fees: dict[tuple[int, str], float] = {}
    logs: list[LogItem] = []
    named_min = balance.matters.named_min_cents
    # PT-M8 (spec 9.1): a practice group leader keeps the group's diary full
    k_pgl = balance.seats.effects.pgl_flow
    diary = {
        p: 1.0 + k_pgl * practice_leader_effect(state, firm_id, p, balance, data) for p in keys
    }
    # PT-M7a: the firm's card against the market's; PT-M7b: each practice's card
    # PT-M7c: each client's card by its tier, against what the market charges that tier
    tiers = client_indexes(state, state.firm(firm_id), balance)
    market_idx = market_index(turn, state.save_meta.start_ym, data, balance)

    def price(p: str, client: Client) -> float:
        return 1.0 - tiers(p, client.id) / (market_idx * tiers.reference(client.id))

    local = local_terms(state, firm_id, data, balance)  # PT-M11: each city's market
    rules = local_rules(state, firm_id, data)  # PT-M19d: each office's rules at intake
    room = _Room(state, firm_id, data, balance)  # PT-M30e
    refused: dict[int, tuple[int, str]] = {}  # office id -> (matters refused, first reason)
    for rel in [r for r in market.relationships if r.firm_id == firm_id]:
        client = state.market.client(rel.client_id)
        if adverse_to(state.market, firm_id, client.id):
            continue
        market_demand, reach, rate_f, forums = (
            local(client.city) if client.city else (demand, 0.0, 1.0, NO_FORUMS)
        )
        office, jur = rules(client.city)
        if office is None and client.city and absent_refusal(state, client, data):
            continue  # PT-M23: a local-headquarters rule (no office in the client's city)
        gen = rng.stream(turn, "intake", client.id)
        threshold = balance.matters.key_named_min_cents if client.id in key else named_min
        instructed = False
        drawn = 0  # PT-M19d: the client's named matters this month (the law stream's key)
        for p in rel.practices:
            if office is not None and (why := flow_refusal(state, office, p, data)):
                count, first = refused.get(office.id, (0, why))
                refused[office.id] = (count + 1, first)
                continue
            practice = data.practice(p)
            fees = shares.wallet(client.id, keys.index(p), market_demand) * player_share(
                client,
                rel,
                p,
                reps[p],
                False,
                data,
                balance,
                appeals,
                price(p, client),
                reach,
                others_weight(state, client, p, data, balance),  # PT-M25: the Big Four
            )
            if fees > 0:
                fees *= fee_factor(state, firm_id, client, p, data, balance)  # PT-M25
            if fees <= 0:
                continue
            instructed = True
            flow = fees * practice.flow_share
            discrete = fees - flow
            total_w = sum(k.weight for k in practice.matter_kinds)
            for kind in practice.matter_kinds:
                f_k = discrete * kind.weight / total_w
                rate = f_k / fx.lognormal_mean(kind.median_cents, kind.sigma)
                p_tail, fee_tail, cdf = fx.tail_split(kind.median_cents, kind.sigma, threshold)
                flow += f_k * (1.0 - fee_tail)
                count = fx.poisson_from_uniform(rate * p_tail, float(gen.random()))
                for _ in range(count):
                    u = float(gen.uniform(cdf, 1.0))
                    z = dmath.normal_inv_cdf(min(max(u, 1e-12), 1 - 1e-12))
                    size = round(kind.median_cents * dmath.exp(kind.sigma * z))
                    matter = new_matter(
                        state.market.next_matter_id,
                        firm_id,
                        client,
                        rel,
                        practice,
                        kind,
                        size,
                        gen,
                        state.market,
                        turn,
                        data,
                        balance,
                        # PT-M7a: fees on the firm's card; PT-M7b: the practice's card;
                        # PT-M11: the city's card
                        tiers(p, client.id) * rate_f,
                        forums,
                    )
                    if jur is not None:  # PT-M19d: its governing law, and the office's rules
                        law = draw_law(rng, turn, drawn, matter, client, jur, data, balance)
                        drawn += 1
                        if law:
                            matter = replace(matter, law=law)
                    if office is not None and (why := take_refusal(state, office, matter, data)):
                        count, first = refused.get(office.id, (0, why))
                        refused[office.id] = (count + 1, first)
                        continue
                    if office is not None:  # PT-M30e
                        if room.full(office.id):
                            count, first = refused.get(office.id, (0, FULLY_BOOKED))
                            refused[office.id] = (count + 1, first)
                            continue
                        room.take(office.id, matter)
                    index = conflict_index(state.market, firm_id, turn, balance, shared)
                    state, items = open_checked(state, matter, index, data, balance, key)
                    logs.extend(items)
            flow *= diary[p]
            flow_fees[(client.id, p)] = flow_fees.get((client.id, p), 0.0) + flow
        if instructed:
            current = state.market.relationship(client.id, firm_id)
            assert current is not None
            state = replace(
                state,
                market=with_relationship(state.market, replace(current, last_instructed_turn=turn)),
            )
    for oid, (count, why) in sorted(refused.items()):  # PT-M19d: one line an office
        office_row = state.geo.office(oid)
        assert office_row is not None
        logs.append(
            inbox_item(
                turn,
                firm_id,
                "matter_refused",
                link_kind="offices",
                link_id=oid,
                city=data.geo.city(office_row.city).label,
                count=count,
                reason=why,
            )
        )
    flow_tenths = {
        (cid, p): round(
            f * fx.TENTHS / fx.blended_rate(data.practice(p), data.market.flow_tasks, data)
        )
        for (cid, p), f in flow_fees.items()
    }
    return IntakeResult(state=state, flow_tenths=flow_tenths, flow_fees=flow_fees, log=tuple(logs))


type LocalTerms = tuple[tuple[int, ...], float, float, Forums]


def local_rules(
    state: GameState, firm_id: int, data: GameData
) -> Callable[[str], tuple[Office | None, JurisdictionDef | None]]:
    """PT-M19d: for a client's city (\"\" the home market), the firm's office there (None: the
    home office) and the jurisdiction whose law shares its matters draw from (None: no
    jurisdictions data)."""
    from ptk.sim.geo.cities import office_in
    from ptk.sim.geo.jurisdictions import of_office
    from ptk.sim.geo.regions import home_bar

    if not data.world.jurisdictions:
        return lambda _city: (None, None)
    home = data.world.of_bar(home_bar(data, state.save_meta.scenario_id))
    cache: dict[str, tuple[Office | None, JurisdictionDef | None]] = {}

    def look(city: str) -> tuple[Office | None, JurisdictionDef | None]:
        if city not in cache:
            office = office_in(state, firm_id, city) if city and state.geo.offices else None
            cache[city] = (office, of_office(data, office) if office is not None else home)
        return cache[city]

    return look


def local_terms(
    state: GameState, firm_id: int, data: GameData, balance: Balance
) -> Callable[[str], LocalTerms]:
    """PT-M11: a city's (demand, reach penalty, rate factor, local forums) for its clients'
    work (PT-M19c: its jurisdiction's court and arbitral seat)."""
    from ptk.sim.firmorg.seats import effect as seat_effect
    from ptk.sim.geo.cities import office_in
    from ptk.sim.geo.formulas import rate_factor
    from ptk.sim.geo.jurisdictions import local_forums, office_forums
    from ptk.sim.geo.local import city_rate_index, month_of
    from ptk.sim.mergers.verein import member_city_counts

    zeros = tuple(0 for _ in data.practices)
    cache: dict[str, LocalTerms] = {}
    member_cities = member_city_counts(state, firm_id, data)

    def terms(city: str) -> LocalTerms:
        if city not in cache:
            cdef = data.geo.city(city)
            office = office_in(state, firm_id, city)
            members = member_cities.get(city, 0)  # PT-M13: a verein member's city
            if office is None and members:
                reach = -balance.mergers.verein.appeal_share * members
            elif office is None:
                reach = balance.geo.reach_penalty
            else:  # spec 9.1: the office managing partner's local business development
                e = seat_effect(state, firm_id, OMP, balance, data, office.id)
                reach = -balance.geo.omp_appeal * e
            cache[city] = (
                state.geo.city_demand(city) or zeros,
                reach,
                rate_factor(cdef, city_rate_index(data, city, month_of(state))),
                office_forums(data, office) if office is not None else local_forums(data, cdef.key),
            )
        return cache[city]

    return terms


def expire_conflicted(
    state: GameState, firm_id: int, balance: Balance
) -> tuple[GameState, tuple[LogItem, ...]]:
    """Conflicted instructions with no waiver in time are declined."""
    window = balance.matters.conflicted_window_turns
    logs = []
    market = state.market
    for m in market.matters:
        if (
            m.firm_id == firm_id
            and m.status == "conflicted"
            and state.turn - m.opened_turn >= window
        ):
            market = _with_matter(market, replace(m, status="declined", closed_turn=state.turn))
            logs.append(
                inbox_item(
                    state.turn,
                    firm_id,
                    "matter_declined",
                    link_kind="matter",
                    link_id=m.id,
                    matter=m.name,
                )
            )
    return replace(state, market=market), tuple(logs)


def with_matter(market: MarketState, matter: Matter) -> MarketState:
    return _with_matter(market, matter)
