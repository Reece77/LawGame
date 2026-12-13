"""The bench (ADR PT-0031 4; spec s19; dossier B s4).

**The firm's lawyers.** Each month every generated partner of the player's firm (equity or
income; not the founder; `min_age`-`max_age`; not leaving) in a US or UK office may be
appointed a judge (stream `bench`): `partner_bp_year` a year, x `litigator_weight` in a
litigation practice (`careers.yaml bench_practices`), else x `other_weight`. They leave through
PT-M4's departure (reason `bench`, no suitor) and become a `Judge` of a court of their country
(`bench_courts`, by weight) from the month their notice ends to the month they turn
`retire_age`, with procedural traits drawn as generated judges' are (ADR PT-0013: never a
side). An appointed judge carries the firm they came from and never sits on its cases
(`recused`, read by `matters.progress.assign_judge`). Their ids start at `APPOINTED_BASE`,
above every judge made at creation (real judges from 100,000).

**The founder.** While the player's founder is `founder_min_age`-`founder_max_age`, each month
they may be offered a seat (`founder_bp_year` a year; one offer open at a time). The player
accepts it (only with a successor named, Reece 2026-12-12) or declines; it lapses after
`offer_months`. Accepted, play passes to the successor at the next month's people phase
(`family.succession.hand_over`, trigger `bench`), the founder leaves as above and sits, and
their legacy gains the bench part (`legacy_points`, `founder.legacy`). No new game outcome.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

import numpy as np
from simcore.hiring.records import with_employment
from simcore.kernel.calendar import MONTHS_PER_YEAR
from simcore.kernel.scale import clamp_attr

from ptk.sim.careers.alumni import Step, country_of, eligible
from ptk.sim.careers.config import CareersBalance
from ptk.sim.careers.models import Appointment, BenchOffer, next_id, with_offer
from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.founder.models import PersonalEntry
from ptk.sim.ledger import LedgerBalances, LedgerEntry
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.models import Judge, JudgeTraits, MarketState, Matter
from ptk.sim.partnership.common import home_practice
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

APPOINTED_BASE = 200_000  # tunable-exempt: appointed judges' ids (real judges from 100,000)
BP = 10_000  # tunable-exempt: basis points
TRAIT_MEAN = 10.0  # tunable-exempt: as generated judges' (matters.setup)
TRAIT_SD = 3.5  # tunable-exempt: as generated judges' (matters.setup)


def _fixed(gen: np.random.Generator) -> Callable[[], np.random.Generator]:
    return lambda: gen


def recused(judge: Judge, matter: Matter) -> bool:
    """An appointed judge never sits on a case of the firm they came from."""
    return judge.firm_id is not None and judge.firm_id == matter.firm_id


def _court(gen: np.random.Generator, data: GameData, country: str) -> str | None:
    courts = [b for b in data.careers.bench_courts if b.country == country]
    if not courts:
        return None
    total = sum(b.weight for b in courts)
    u = float(gen.random()) * total
    acc = 0.0
    for b in courts:
        acc += b.weight
        if u < acc:
            return b.court
    return courts[-1].court


def _judge(
    state: GameState,
    person_id: int,
    court: str,
    sits: int,
    gen: np.random.Generator,
    data: GameData,
    c: CareersBalance,
) -> Judge:
    person = state.person(person_id)
    keys = tuple(t.key for t in data.courts.judge_traits)
    traits = {k: clamp_attr(TRAIT_MEAN + TRAIT_SD * float(gen.standard_normal())) for k in keys}
    retire = person.birth_turn + c.bench.retire_age * MONTHS_PER_YEAR
    appointed = [j.id for j in state.market.judges if j.id >= APPOINTED_BASE]
    return Judge(
        id=max(appointed, default=APPOINTED_BASE) + 1,
        court=court,
        first_name=person.first_name,
        last_name=person.last_name,
        traits=JudgeTraits.build(keys, traits),
        real=False,
        from_turn=sits,
        until_turn=max(sits + 1, retire),
        firm_id=state.player.id,
        person_id=person_id,
    )


def _with_judge(market: MarketState, judge: Judge) -> MarketState:
    return replace(market, judges=tuple(sorted((*market.judges, judge), key=lambda j: j.id)))


def _leave(
    state: GameState,
    person_id: int,
    gen: np.random.Generator,
    balance: Balance,
    data: GameData,
) -> tuple[GameState, tuple[LedgerEntry, ...], int]:
    """The person gives notice for the bench: a partner through PT-M4's departure; anyone
    else (a retired founder's notice included) by their notice's reason. Returns the month
    they leave."""
    from ptk.sim.interfaces import partner_account, partner_flight

    entries: tuple[LedgerEntry, ...] = ()
    e = state.employment_of(person_id)
    if e is None:
        return state, entries, state.turn
    account = partner_account(state, e.entity_id, person_id)
    if e.status == "active" and account is not None and account.partner:
        res = partner_flight().depart(
            state,
            person_id,
            None,
            "bench",
            draws=_fixed(gen),
            balance=balance,
            data=data,
            balances={},
        )
        state, entries = res.state, res.entries
        e = state.employment_of(person_id)
    elif e is not None:
        end = e.end_turn if e.status == "notice" and e.end_turn else state.turn + 1
        state = with_employment(
            state, replace(e, status="notice", end_turn=end, end_reason="bench")
        )
        e = state.employment_of(person_id)
    leave = e.end_turn if e is not None and e.end_turn is not None else state.turn + 1
    return state, entries, leave


def _seat(
    state: GameState,
    person_id: int,
    court: str,
    gen: np.random.Generator,
    data: GameData,
    balance: Balance,
    c: CareersBalance,
    *,
    founder: bool = False,
) -> tuple[GameState, tuple[LedgerEntry, ...], LogItem]:
    state, entries, leave = _leave(state, person_id, gen, balance, data)
    judge = _judge(state, person_id, court, leave, gen, data, c)
    state = replace(state, market=_with_judge(state.market, judge))
    appt = Appointment(
        person_id=person_id,
        firm_id=state.player.id,
        court=court,
        judge_id=judge.id,
        turn=state.turn,
        sits_turn=leave,
        founder=founder,
    )
    appointments = tuple(sorted((*state.careers.appointments, appt), key=lambda a: a.judge_id))
    state = replace(state, careers=replace(state.careers, appointments=appointments))
    person = state.person(person_id)
    log = inbox_item(
        state.turn,
        state.player.id,
        "bench_appointment",
        link_kind="alumni",
        link_id=person_id,
        name=f"{person.first_name} {person.last_name}",
        court=data.courts.court(court).label,
    )
    return state, entries, log


def appointments(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, c: CareersBalance
) -> Step:
    """The firm's generated partners appointed this month."""
    b = c.bench
    pid = state.player.id
    if not data.careers.bench_courts or state.partnership.of(pid) is None:
        return Step(state)
    litigation = set(data.careers.bench_practices)
    leaving = {p.person_id for p in state.careers.posts if p.status == "notice"}
    base = b.partner_bp_year / BP / MONTHS_PER_YEAR
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    for person_id in state.staff_ids(pid):
        person = state.person(person_id)
        e = state.employment_of(person_id)
        if person.level not in PARTNER_LEVELS or not eligible(person) or person_id in leaving:
            continue
        if (
            e is None
            or e.status != "active"
            or not b.min_age <= person.age(state.turn) <= b.max_age
        ):
            continue
        country = country_of(person, data)
        if country is None:
            continue
        weight = b.litigator_weight if home_practice(person, data) in litigation else b.other_weight
        gen = rng.stream(state.turn, "bench", person_id)
        if float(gen.random()) >= base * weight:
            continue
        court = _court(gen, data, country)
        if court is None:
            continue
        state, posted, log = _seat(state, person_id, court, gen, data, balance, c)
        entries += posted
        logs.append(log)
    return Step(state, tuple(entries), tuple(logs))


def founder_offers(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, c: CareersBalance
) -> Step:
    """Offers lapse; the founder may be offered a seat."""
    from ptk.sim.family.succession import player_id

    b = c.bench
    cs = state.careers
    logs: list[LogItem] = []
    for o in cs.offers:
        if o.status == "open" and o.expires_turn < state.turn:
            cs = with_offer(cs, replace(o, status="lapsed"))
    state = replace(state, careers=cs)
    if any(o.status in ("open", "accepted") for o in cs.offers):
        return Step(state)
    you = player_id(state)
    if you is None or state.ended:
        return Step(state)
    person = state.person(you)
    if person.real or not b.founder_min_age <= person.age(state.turn) <= b.founder_max_age:
        return Step(state)
    country = country_of(person, data)
    if country is None:
        return Step(state)
    gen = rng.stream(state.turn, "bench", you)
    if float(gen.random()) >= b.founder_bp_year / BP / MONTHS_PER_YEAR:
        return Step(state)
    court = _court(gen, data, country)
    if court is None:
        return Step(state)
    offer = BenchOffer(
        id=next_id(cs.offers),
        person_id=you,
        firm_id=state.player.id,
        court=court,
        made_turn=state.turn,
        expires_turn=state.turn + b.offer_months - 1,
    )
    state = replace(state, careers=with_offer(cs, offer))
    logs.append(
        inbox_item(
            state.turn,
            state.player.id,
            "bench_offer",
            link_kind="alumni",
            link_id=offer.id,
            court=data.courts.court(court).label,
            months=b.offer_months,
        )
    )
    return Step(state, (), tuple(logs))


def accepted(
    state: GameState,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
    balances: LedgerBalances,
    c: CareersBalance,
) -> tuple[Step, tuple[PersonalEntry, ...]]:
    """An offer the player accepted: play passes to the successor, the founder sits."""
    from ptk.sim.family.succession import candidates, hand_over, player_id

    offer = next((o for o in state.careers.offers if o.status == "accepted"), None)
    if offer is None:
        return Step(state), ()
    you = player_id(state)
    life = state.founder_life.life(you) if you is not None else None
    successor = life.successor_plan if life is not None else None
    if you != offer.person_id or successor is None or successor not in candidates(state):
        # the successor left or the player changed since: the offer lapses
        cs = with_offer(state.careers, replace(offer, status="lapsed"))
        return Step(replace(state, careers=cs)), ()
    gen = rng.stream(state.turn, "bench", offer.person_id)
    month = hand_over(state, successor, "bench", rng, balance, data, balances)
    state = month.state
    state, entries, log = _seat(
        state, offer.person_id, offer.court, gen, data, balance, c, founder=True
    )
    fl = state.founder_life
    old = fl.life(offer.person_id)
    if old is not None:
        from ptk.sim.founder.models import with_life

        fl = with_life(fl, replace(old, status="retired", until_turn=old.until_turn or state.turn))
        state = replace(state, founder_life=fl)
    cs = with_offer(state.careers, replace(offer, status="done"))
    state = replace(state, careers=cs)
    return Step(state, month.entries + entries, (*month.log, log)), month.personal


def legacy_points(state: GameState, person_id: int, balance: Balance) -> float:
    """The founder's legacy from the bench (0 unless they were appointed)."""
    c = balance.careers
    if c is None or not state.careers.appointments:
        return 0.0
    if any(a.person_id == person_id and a.founder for a in state.careers.appointments):
        return c.bench.legacy_points
    return 0.0
