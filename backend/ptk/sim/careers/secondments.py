"""Secondments (ADR PT-0031 5; spec s19; dossier B s5).

The player seconds an associate (balance `careers.secondment.levels`; generated, not the
founder, on the books and not leaving) to a client the firm has a relationship with, for
`min_months`-`max_months` months; at most `max_share_bp` of the firm's associates are out at
once. While out they stay employed and paid but do no billable work for the firm (their ids
join PT-M15's suspension set in `matters.staffing.fee_earners`, Reece 2026-12-12); the firm's
relationship with the client gains `score_a_month` a month (the client's loyalty to the firm)
and the associate `skill_a_month` a month in each of `skills`. The client pays nothing (B
bands g4: free to key clients) [A]. At the end they come back (the relationship gains
`return_score`), or with chance `join_bp` they join the client instead (stream `secondment`:
they give notice and become an alum in its legal team). The player can recall them early.
"""

from __future__ import annotations

from dataclasses import replace

from simcore.hiring.records import with_employment, with_people
from simcore.kernel.scale import clamp_attr

from ptk.sim.careers.alumni import Step, eligible
from ptk.sim.careers.config import CareersBalance
from ptk.sim.careers.models import Secondment, with_secondment
from ptk.sim.data_models import Balance
from ptk.sim.errors import InvalidActionError
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.intake import bump
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

BP = 10_000  # tunable-exempt: basis points
JOIN_REASON = "client"  # tunable-exempt: the end reason of a secondee who joins the client


def associates(state: GameState, firm_id: int, c: CareersBalance) -> int:
    levels = set(c.secondment.levels)
    return sum(1 for i in state.staff_ids(firm_id) if state.person(i).level in levels)


def second(
    state: GameState, firm_id: int, person_id: int, client_id: int, months: int, c: CareersBalance
) -> GameState:
    """The checks and the record of a new secondment (the action's body)."""
    s = c.secondment
    e = state.employment_of(person_id)
    if e is None or e.entity_id != firm_id or e.status != "active":
        raise InvalidActionError("not one of the firm's people on its books")
    person = state.person(person_id)
    if not eligible(person) or person.level not in s.levels:
        raise InvalidActionError("only the firm's associates may be seconded")
    if person_id in state.careers.seconded_ids():
        raise InvalidActionError("already on secondment")
    if not s.min_months <= months <= s.max_months:
        raise InvalidActionError(f"a secondment lasts {s.min_months}-{s.max_months} months")
    if state.market.relationship(client_id, firm_id) is None:
        raise InvalidActionError("the firm has no relationship with that client")
    out = sum(1 for x in state.careers.secondments if x.status == "out" and x.firm_id == firm_id)
    cap = max(1, associates(state, firm_id, c) * s.max_share_bp // BP)
    if out + 1 > cap:
        raise InvalidActionError(f"at most {cap} associates can be out on secondment")
    ids = [x.id for x in state.careers.secondments]
    sec = Secondment(
        id=max(ids, default=0) + 1,
        person_id=person_id,
        firm_id=firm_id,
        client_id=client_id,
        start_turn=state.turn,
        end_turn=state.turn + months,
    )
    return replace(state, careers=with_secondment(state.careers, sec))


def recall(state: GameState, firm_id: int, secondment_id: int) -> GameState:
    sec = state.careers.secondment(secondment_id)
    if sec is None or sec.firm_id != firm_id or sec.status != "out":
        raise InvalidActionError(f"no secondment {secondment_id} out")
    back = replace(sec, status="back", end_turn=state.turn)
    return replace(state, careers=with_secondment(state.careers, back))


def month(state: GameState, rng: RngFactory, balance: Balance) -> Step:
    """Phase 8: secondees learn and the client's regard rises; those due come back or join."""
    c = balance.careers
    if c is None or not state.careers.secondments:
        return Step(state)
    s = c.secondment
    logs: list[LogItem] = []
    for sec in state.careers.secondments:
        if sec.status != "out":
            continue
        e = state.employment_of(sec.person_id)
        if e is None or e.entity_id != sec.firm_id or e.status != "active":
            ended = replace(sec, status="back", end_turn=state.turn)
            state = replace(state, careers=with_secondment(state.careers, ended))
            continue
        person = state.person(sec.person_id)
        held = [k for k in s.skills if k in person.skills]
        skills = {k: clamp_attr(person.skills[k] + s.skill_a_month) for k in held}
        if skills:
            state = with_people(state, [replace(person, skills=person.skills.updated(skills))])
        if sec.end_turn > state.turn:
            market = bump(state.market, sec.client_id, sec.firm_id, s.score_a_month)
            state = replace(state, market=market)
            continue
        client = state.market.client(sec.client_id)
        name = f"{person.first_name} {person.last_name}"
        gen = rng.stream(state.turn, "secondment", sec.id)
        if float(gen.random()) < s.join_bp / BP:
            state = with_employment(
                state,
                replace(e, status="notice", end_turn=state.turn + 1, end_reason=JOIN_REASON),
            )
            done = replace(sec, status="joined")
            template = "secondee_joined"
        else:
            state = replace(
                state, market=bump(state.market, sec.client_id, sec.firm_id, s.return_score)
            )
            done = replace(sec, status="back")
            template = "secondee_back"
        state = replace(state, careers=with_secondment(state.careers, done))
        logs.append(
            inbox_item(
                state.turn,
                sec.firm_id,
                template,
                link_kind="alumni",
                link_id=sec.id,
                name=name,
                client=client.name,
            )
        )
    return Step(state, (), tuple(logs))
