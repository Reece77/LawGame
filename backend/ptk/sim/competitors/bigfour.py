"""The Big Four's legal arms on clients' panels (PT-M25 sub-task 2; ADR PT-0027 1, 5).

An arm practises in a region from its dated presence rows (data/competitors.yaml, pinned to
the dossier's history to 2025) unless one of lane B's dated bars covers the month: the United
States throughout (ABA Model Rule 5.4; KPMG Law US's 2025 Arizona licence is history, with no
market in the game until PT-M24's Arizona row), mainland China from July 2022 when the four
networks closed their PRC firms. It never acts for a client its network audits (SOX s201 and
SEC Rule 2-01(c)(4)(ix) from 2003; EU Regulation 537/2014 Art. 5 from 2016): each client's
auditor is drawn once (stream `competitor_audit`, 311, keyed by client id, at turn 0).

**Seats.** When a client first appears, each arm allowed for it holds a seat on its panel with
chance `big_four.seat_bp`; each January an allowed arm without one joins with chance
`entry_bp` (stream `competitor_seat`, 312, keyed (client id, year)). A seat that stops being
allowed (an exit or a bar) ends. Panel reviews reshuffle seats (`contenders`, `record_award`).

**Appeal.** A = the arm's base + `appeal.rival_strong` in its strong practices +
`scale_weight` x ln(its lawyers worldwide that year / `scale_ref_lawyers`): it grows as its
network's legal arm grew. Its weight e^A joins `player_share`'s denominator for the client.
"""

from __future__ import annotations

from dataclasses import replace

from simcore.kernel import dmath
from simcore.kernel.calendar import turn_to_ym

from ptk.sim.competitors.config import YM, ArmDef
from ptk.sim.competitors.models import (
    Audit,
    CompetitorsState,
    competitor_key,
    is_competitor,
    with_seats,
)
from ptk.sim.data_models import Balance, GameData
from ptk.sim.matters.models import Client
from ptk.sim.rivals.models import Rfp
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

BP = 10000  # tunable-exempt: basis points
MONTHS = 12  # tunable-exempt


def arms_on(data: GameData, balance: Balance) -> bool:
    return bool(data.competitors.big_four) and balance.competitors is not None


def ym_of(state: GameState) -> YM:
    y, m = turn_to_ym(state.turn, state.save_meta.start_ym)
    return (y, m)


def client_region(client: Client, data: GameData) -> str:
    from ptk.sim.geo.cities import region_of_city

    return region_of_city(data, client.city)


def present(arm: ArmDef, region: str, ym: YM) -> bool:
    return any(p.region == region and p.covers(ym) for p in arm.presence)


def barred(arm: str, region: str, ym: YM, data: GameData) -> bool:
    return any(b.region == region and b.covers(arm, ym) for b in data.competitors.bars)


def allowed(arm: ArmDef, region: str, ym: YM, auditor: str | None, data: GameData) -> bool:
    """The arm may act for this client: present, not barred, not its network's audit client."""
    return present(arm, region, ym) and not barred(arm.key, region, ym, data) and auditor != arm.key


def arm_appeal(arm: ArmDef, practice: str, ym: YM, balance: Balance) -> float:
    cb = balance.competitors
    assert cb is not None
    year = ym[0] + (ym[1] - 1) / MONTHS
    scale = cb.big_four.scale_weight * dmath.log(
        arm.lawyers_at(year) / cb.big_four.scale_ref_lawyers
    )
    strong = balance.appeal.rival_strong if practice in arm.strong else 0.0
    return arm.appeal + strong + scale


def allowed_seats(state: GameState, client: Client, data: GameData) -> tuple[ArmDef, ...]:
    cs = state.competitors
    region, ym, auditor = client_region(client, data), ym_of(state), cs.auditor(client.id)
    arms = set(cs.seats_of(client.id))
    return tuple(
        a
        for a in data.competitors.big_four
        if a.key in arms and allowed(a, region, ym, auditor, data)
    )


def others_weight(
    state: GameState, client: Client, practice: str, data: GameData, balance: Balance
) -> float:
    """Σ e^A of the arms on the client's panel (0.0 when PT-M25 is off: an exact no-op)."""
    if not arms_on(data, balance) or not state.competitors.seats:
        return 0.0
    ym = ym_of(state)
    return sum(
        dmath.exp(arm_appeal(a, practice, ym, balance)) for a in allowed_seats(state, client, data)
    )


def _audit(gen_u: float, client: Client, data: GameData, balance: Balance) -> str:
    cb = balance.competitors
    assert cb is not None
    arms = data.competitors.big_four
    if client.size_class != "large":
        # a mid-sized company is audited by a Big Four network with chance mid_audited_bp
        p = cb.big_four.mid_audited_bp / BP
        if gen_u >= p:
            return ""
        gen_u = gen_u / p
    total = sum(a.audit_weight for a in arms)
    acc = 0.0
    for a in arms:
        acc += a.audit_weight / total
        if gen_u < acc:
            return a.key
    return arms[-1].key


def assign(state: GameState, rng: RngFactory, data: GameData, balance: Balance) -> GameState:
    """Before intake: new clients' auditors and first seats; January's entries; ended seats."""
    if not arms_on(data, balance):
        return state
    cb = balance.competitors
    assert cb is not None
    cs = state.competitors
    ym = ym_of(state)
    known = {a.client_id for a in cs.audits}
    audits = list(cs.audits)
    fresh: set[int] = set()
    for client in state.market.clients:
        if client.id in known:
            continue
        u = float(rng.stream(0, "competitor_audit", client.id).random())
        audits.append(Audit(client.id, _audit(u, client, data, balance)))
        fresh.add(client.id)
    if fresh:
        cs = replace(cs, audits=tuple(sorted(audits, key=lambda a: a.client_id)))
    state = replace(state, competitors=cs)
    for client in state.market.clients:
        january = ym[1] == 1
        if client.id not in fresh and not january and not cs.seats_of(client.id):
            continue
        region, auditor = client_region(client, data), cs.auditor(client.id)
        held = set(cs.seats_of(client.id))
        keep = [
            a.key
            for a in data.competitors.big_four
            if a.key in held and allowed(a, region, ym, auditor, data)
        ]
        if client.id in fresh or january:
            chance = cb.big_four.seat_bp if client.id in fresh else cb.big_four.entry_bp
            gen = rng.stream(0, "competitor_seat", client.id, 0 if client.id in fresh else ym[0])
            for a in data.competitors.big_four:
                u = float(gen.random())  # one draw per arm, in data order, every time
                if a.key in held or not allowed(a, region, ym, auditor, data):
                    continue
                if u < chance / BP:
                    keep.append(a.key)
        arms = tuple(sorted(keep))
        if arms != tuple(sorted(held)):
            cs = with_seats(cs, client.id, arms, state.turn)
    return replace(state, competitors=cs)


def contenders(
    state: GameState, rfp: Rfp, rng: RngFactory, data: GameData, balance: Balance
) -> list[tuple[float, str]]:
    """The arms competing in an RFP award, scored as rivals are (stream `competitor_rfp`, 310,
    keyed by RFP id): an arm on the client's panel competes for its seat; another allowed arm
    bids with chance `bid_bp`. Empty when PT-M25 is off (no draw is made)."""
    if not arms_on(data, balance):
        return []
    cb = balance.competitors
    assert cb is not None
    rb = balance.rivals.rfp
    client = state.market.client(rfp.client_id)
    region, ym = client_region(client, data), ym_of(state)
    auditor = state.competitors.auditor(client.id)
    held = set(state.competitors.seats_of(client.id))
    gen = rng.stream(state.turn, "competitor_rfp", rfp.id)
    out = []
    for a in data.competitors.big_four:
        u, noise = float(gen.random()), float(gen.normal(0.0, rb.noise_sd))
        if not allowed(a, region, ym, auditor, data):
            continue
        incumbent = a.key in held and rfp.kind == "panel"
        if not incumbent and u >= cb.big_four.bid_bp / BP:
            continue
        appeal = sum(arm_appeal(a, p, ym, balance) for p in rfp.practices) / len(rfp.practices)
        bonus = rb.w_incumbent if incumbent else 0.0
        out.append((appeal + bonus + noise, competitor_key(a.key)))
    return out


def record_award(
    state: GameState,
    rfp: Rfp,
    winners: tuple[str, ...],
    player_key: str,
    data: GameData,
    balance: Balance,
) -> GameState:
    """After a panel review: the arms among its winners hold the client's seats, and the
    player's panel status (PT-M25 sub-task 4) follows whether it won."""
    if rfp.kind != "panel" or balance.competitors is None or not data.competitors.on:
        return state
    cs: CompetitorsState = state.competitors
    arms = tuple(sorted(k[2:] for k in winners if is_competitor(k)))
    if arms_on(data, balance):
        cs = with_seats(cs, rfp.client_id, arms, state.turn)
    status = set(cs.panel_status)
    if player_key in winners:
        status.add(rfp.client_id)
    else:
        status.discard(rfp.client_id)
    cs = replace(cs, panel_status=tuple(sorted(status)))
    return replace(state, competitors=cs)
