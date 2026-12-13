"""PT-M30: careers after the firm (the Alumni screen; ADR PT-0031). The firm's alumni, where
they went and what they sent back, its alumni programme, partners in government posts and on
the bench, secondments, and the founder's bench offer. No hidden value: whether a partner in
government will come back is not shown, nor any judge's traits."""

from __future__ import annotations

import os
from collections import Counter
from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel
from simcore.kernel.calendar import format_turn

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.careers import alumni as alumni_engine
from ptk.sim.careers.actions import (
    AcceptBench,
    CareersAction,
    DeclineBench,
    RecallSecondee,
    SecondAssociate,
    StartProgramme,
    StopProgramme,
)
from ptk.sim.careers.models import DESTINATIONS
from ptk.sim.careers.secondments import BP, associates
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.state import GameState

RECENT_REFERRALS = 20  # tunable-exempt: the screen's list length
DEST_LABELS = {
    "firm": "Another firm",
    "rival": "A rival",
    "in_house": "In-house",
    "government": "Government",
    "public": "Public work",
    "bench": "The bench",
    "out": "Out of the law",
    "retired": "Retired",
}  # tunable-exempt: display labels


class AlumOut(BaseModel):
    person_id: int
    name: str
    level: str
    left_label: str
    destination: str
    destination_label: str
    where: str
    at_client: bool  # in the legal team of one of the firm's clients now
    affinity: int  # 0-100: their regard for the firm
    referrals: int


class ReferralOut(BaseModel):
    date_label: str
    alum: str
    client_id: int
    client: str
    practice: str
    new_client: bool


class DestinationCountOut(BaseModel):
    destination: str
    label: str
    count: int


class ProgrammeOut(BaseModel):
    running: bool
    since_label: str | None
    cost_cents_year: int  # at the firm's size now


class PostOut(BaseModel):
    person_id: int
    name: str
    agency: str
    status: str  # notice, serving, returned, out
    start_label: str | None
    end_label: str


class AppointmentOut(BaseModel):
    person_id: int
    name: str
    court: str
    sits_label: str
    founder: bool


class BenchOfferOut(BaseModel):
    id: int
    court: str
    expires_label: str
    successor: str | None  # the founder's named successor, if one may succeed
    can_accept: bool


class SecondmentOut(BaseModel):
    id: int
    person_id: int
    name: str
    client_id: int
    client: str
    start_label: str
    end_label: str
    status: str  # out, back, joined


class CareersOptionOut(BaseModel):
    id: int
    name: str


class CareersOut(BaseModel):
    on: bool
    alumni: list[AlumOut]
    destinations: list[DestinationCountOut]
    referrals: list[ReferralOut]
    referral_total: int
    programme: ProgrammeOut | None  # None while careers are off
    posts: list[PostOut]
    appointments: list[AppointmentOut]
    bench_offer: BenchOfferOut | None
    secondments: list[SecondmentOut]
    secondable: list[CareersOptionOut]  # associates who may go
    clients: list[CareersOptionOut]  # clients the firm has a relationship with
    min_months: int
    max_months: int
    secondment_cap: int
    seconded_now: int


class SecondIn(BaseModel):
    person_id: int
    client_id: int
    months: int


def _name(state: GameState, pid: int) -> str:
    try:
        p = state.person(pid)
    except KeyError:
        return f"#{pid}"
    return f"{p.first_name} {p.last_name}"


def _off() -> CareersOut:
    return CareersOut(
        on=False,
        alumni=[],
        destinations=[],
        referrals=[],
        referral_total=0,
        programme=None,
        posts=[],
        appointments=[],
        bench_offer=None,
        secondments=[],
        secondable=[],
        clients=[],
        min_months=0,
        max_months=0,
        secondment_cap=0,
        seconded_now=0,
    )


def careers_view(state: GameState, data: GameData, balance: Balance) -> CareersOut:
    c = balance.careers
    if c is None:
        return _off()
    from ptk.sim.family.succession import candidates, player_id

    start = state.save_meta.start_ym
    firm = state.player.id
    cs = state.careers
    mine = {r.client_id for r in state.market.relationships if r.firm_id == firm}
    alumni = [a for a in cs.alumni if a.firm_id == firm]
    counts = Counter(a.destination for a in alumni)
    agencies = {a.key: a.label for a in data.careers.agencies}
    courts = {ct.key: ct.label for ct in data.courts.courts}
    client_name = {cl.id: cl.name for cl in state.market.clients}
    prog = cs.programme(firm)
    offer = next(
        (
            o
            for o in cs.offers
            if o.firm_id == firm and o.status == "open" and o.expires_turn >= state.turn
        ),
        None,
    )
    offer_out = None
    if offer is not None:
        you = player_id(state)
        life = state.founder_life.life(you) if you is not None else None
        plan = life.successor_plan if life is not None else None
        ok = plan is not None and plan in candidates(state)
        offer_out = BenchOfferOut(
            id=offer.id,
            court=courts.get(offer.court, offer.court),
            expires_label=format_turn(offer.expires_turn, start),
            successor=_name(state, plan) if ok and plan is not None else None,
            can_accept=ok,
        )
    seconded = state.careers.seconded_ids()
    secondable = [
        CareersOptionOut(id=pid, name=_name(state, pid))
        for pid in state.staff_ids(firm)
        if pid not in seconded
        and alumni_engine.eligible(state.person(pid))
        and state.person(pid).level in c.secondment.levels
        and (e := state.employment_of(pid)) is not None
        and e.status == "active"
    ]
    out_now = sum(1 for s in cs.secondments if s.firm_id == firm and s.status == "out")
    referrals = [
        r for r in cs.referrals if (a := cs.alum(r.person_id)) is not None and a.firm_id == firm
    ]
    return CareersOut(
        on=True,
        alumni=[
            AlumOut(
                person_id=a.person_id,
                name=_name(state, a.person_id),
                level=a.level,
                left_label=format_turn(a.left_turn, start),
                destination=a.destination,
                destination_label=DEST_LABELS.get(a.destination, a.destination),
                where=a.where,
                at_client=a.destination == "in_house" and a.client_id in mine,
                affinity=round(a.affinity),
                referrals=a.referrals,
            )
            for a in sorted(alumni, key=lambda a: (-a.left_turn, a.person_id))
        ],
        destinations=[
            DestinationCountOut(destination=d, label=DEST_LABELS.get(d, d), count=counts[d])
            for d in DESTINATIONS
        ],
        referrals=[
            ReferralOut(
                date_label=format_turn(r.turn, start),
                alum=_name(state, r.person_id),
                client_id=r.client_id,
                client=client_name.get(r.client_id, ""),
                practice=r.practice,
                new_client=r.new_client,
            )
            for r in sorted(referrals, key=lambda r: -r.turn)[:RECENT_REFERRALS]
        ],
        referral_total=len(referrals),
        programme=ProgrammeOut(
            running=prog is not None,
            since_label=format_turn(prog.start_turn, start) if prog is not None else None,
            cost_cents_year=alumni_engine.programme_cost_cents(state, balance),
        ),
        posts=[
            PostOut(
                person_id=p.person_id,
                name=_name(state, p.person_id),
                agency=agencies.get(p.agency, p.agency),
                status=p.status,
                start_label=format_turn(p.start_turn, start) if p.start_turn is not None else None,
                end_label=format_turn(p.end_turn, start),
            )
            for p in cs.posts
            if p.firm_id == firm
        ],
        appointments=[
            AppointmentOut(
                person_id=a.person_id,
                name=_name(state, a.person_id),
                court=courts.get(a.court, a.court),
                sits_label=format_turn(a.sits_turn, start),
                founder=a.founder,
            )
            for a in cs.appointments
            if a.firm_id == firm
        ],
        bench_offer=offer_out,
        secondments=[
            SecondmentOut(
                id=s.id,
                person_id=s.person_id,
                name=_name(state, s.person_id),
                client_id=s.client_id,
                client=client_name.get(s.client_id, ""),
                start_label=format_turn(s.start_turn, start),
                end_label=format_turn(s.end_turn, start),
                status=s.status,
            )
            for s in sorted(cs.secondments, key=lambda s: -s.id)
            if s.firm_id == firm
        ],
        secondable=sorted(secondable, key=lambda o: o.name),
        clients=sorted(
            (CareersOptionOut(id=cid, name=client_name.get(cid, "")) for cid in mine),
            key=lambda o: o.name,
        ),
        min_months=c.secondment.min_months,
        max_months=c.secondment.max_months,
        secondment_cap=max(1, associates(state, firm, c) * c.secondment.max_share_bp // BP),
        seconded_now=out_now,
    )


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _act(slug: str, make: Any) -> GameState:
    path = _path(slug)
    state = saves.read_state(path)[0]
    founder = state.founder_of(state.player.id)
    if founder is None:
        raise NotFoundError("the firm has no founding partner to act")
    action: CareersAction = make(founder)
    saves.run_action(path, action, loader.balance(), loader.game_data())
    return saves.read_state(path)[0]


def make_careers_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}"

    def _view(state: GameState) -> CareersOut:
        return careers_view(state, loader.game_data(), loader.balance())

    @router.get(
        f"{base}/careers", response_model=CareersOut, responses=errors, operation_id="getCareers"
    )
    def get_careers(slug: str) -> CareersOut:
        return _view(saves.read_state(_path(slug))[0])

    @router.post(
        f"{base}/careers/programme",
        response_model=CareersOut,
        responses=errors,
        operation_id="startAlumniProgramme",
    )
    def start_programme(slug: str) -> CareersOut:
        return _view(_act(slug, lambda a: StartProgramme(a)))

    @router.post(
        f"{base}/careers/programme/stop",
        response_model=CareersOut,
        responses=errors,
        operation_id="stopAlumniProgramme",
    )
    def stop_programme(slug: str) -> CareersOut:
        return _view(_act(slug, lambda a: StopProgramme(a)))

    @router.post(
        f"{base}/careers/secondments",
        response_model=CareersOut,
        responses=errors,
        operation_id="secondAssociate",
    )
    def second(slug: str, body: SecondIn) -> CareersOut:
        return _view(
            _act(slug, lambda a: SecondAssociate(a, body.person_id, body.client_id, body.months))
        )

    @router.post(
        f"{base}/careers/secondments/{{secondment_id}}/recall",
        response_model=CareersOut,
        responses=errors,
        operation_id="recallSecondee",
    )
    def recall(slug: str, secondment_id: int) -> CareersOut:
        return _view(_act(slug, lambda a: RecallSecondee(a, secondment_id)))

    @router.post(
        f"{base}/careers/bench-offers/{{offer_id}}/accept",
        response_model=CareersOut,
        responses=errors,
        operation_id="acceptBenchOffer",
    )
    def accept(slug: str, offer_id: int) -> CareersOut:
        return _view(_act(slug, lambda a: AcceptBench(a, offer_id)))

    @router.post(
        f"{base}/careers/bench-offers/{{offer_id}}/decline",
        response_model=CareersOut,
        responses=errors,
        operation_id="declineBenchOffer",
    )
    def decline(slug: str, offer_id: int) -> CareersOut:
        return _view(_act(slug, lambda a: DeclineBench(a, offer_id)))

    if os.environ.get("PTK_DEBUG_ROUTES") == "1":
        router.include_router(_debug_router(errors))
    return router


# --- Test-only routes (PTK_DEBUG_ROUTES=1; the e2e suite) ------------------------------------


def _debug_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()

    @router.post(
        "/api/saves/{slug}/debug/alum-refers",
        response_model=CareersOut,
        responses=errors,
        operation_id="debugAlumRefers",
        include_in_schema=False,
    )
    def alum_refers(slug: str) -> CareersOut:
        """The first alum who can sends work now, through the engine's own call
        (`alumni.refer_now`): e2e sees an alum refer work without playing for years. Alumni in
        a client's legal team are tried first."""
        from ptk.db.careers_io import write_careers
        from ptk.db.core import make_sessionmaker, shared_engine
        from ptk.db.market_io import write_market
        from ptk.db.state_io import load_state, write_log
        from ptk.sim.errors import InvalidActionError
        from ptk.sim.streams import RngFactory

        data, balance = loader.game_data(), loader.balance()
        path = _path(slug)
        with make_sessionmaker(shared_engine(path))() as session, session.begin():
            state = load_state(session)
            rng = RngFactory(state.save_meta.master_seed)
            mine = [a for a in state.careers.alumni if a.firm_id == state.player.id]
            mine.sort(key=lambda a: (a.destination != "in_house", a.person_id))
            for alum in mine:
                step = alumni_engine.refer_now(state, alum.person_id, rng, data, balance)
                if step.log:
                    write_market(session, step.state.market, append_hours=False)
                    write_careers(session, step.state.careers)
                    write_log(session, step.state, step.log, data.inbox_templates)
                    return careers_view(step.state, data, balance)
            raise InvalidActionError("no alum can send work")

    return router
