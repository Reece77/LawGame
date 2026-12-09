"""PT-M25: the competitors that are not law firms (the Market screen's panel) and the
outsourcing and own-centre actions (the Matter screen). Firm-level facts only; no hidden value
(a client's auditor is public client data; quality-failure odds are not shown)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from ptk import loader
from ptk.api.screens import format_turn
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.competitors import bigfour
from ptk.sim.competitors.actions import (
    CloseCentre,
    CompetitorAction,
    OpenCentre,
    OutsourceMatter,
    RecallMatter,
)
from ptk.sim.competitors.market import alsp_take, year_frac
from ptk.sim.competitors.outsourcing import CENTRE, capacity_tenths, provider_open
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.state import GameState


class ArmOut(BaseModel):
    key: str
    name: str
    network: str
    regions: list[str]  # where it practises this month
    strong: list[str]
    seats: int  # client panels it sits on in the firm's markets
    clients_audited: int  # the firm's clients its network audits (it may not act for them)
    history: list[str]


class ProviderOut(BaseModel):
    key: str
    name: str
    kind: str  # alsp, centre
    cost_bp: int  # its price an hour, in bp of the firm's junior rate
    lead_months: int
    available: bool


class CentreCityOut(BaseModel):
    key: str
    label: str
    pay_bp: int
    capex_cents: int
    capacity_tenths: int
    ramp_months: int
    open_months: int


class CentreOut(BaseModel):
    city: str
    label: str
    opened_label: str
    open: bool  # doing work yet
    capacity_tenths: int  # this month's
    used_tenths: int  # last month's


class OutsourcedOut(BaseModel):
    matter_id: int
    matter: str
    provider: str
    provider_name: str
    started: bool
    tenths: int  # its hours last month
    cost_cents: int
    errors: int


class CompetitorsOut(BaseModel):
    on: bool
    big_four: list[ArmOut]
    alsp_share_bp: int  # ALSPs' share of clients' outside spend this month
    providers: list[ProviderOut]
    centre_cities: list[CentreCityOut]
    centre: CentreOut | None
    outsourced: list[OutsourcedOut]
    centre_from_year: int | None


class OutsourceIn(BaseModel):
    provider: str


class OpenCentreIn(BaseModel):
    city: str


def competitors_view(state: GameState, data: GameData, balance: Balance) -> CompetitorsOut:
    cd, cb = data.competitors, balance.competitors
    if cb is None or not cd.on:
        return CompetitorsOut(
            on=False,
            big_four=[],
            alsp_share_bp=0,
            providers=[],
            centre_cities=[],
            centre=None,
            outsourced=[],
            centre_from_year=None,
        )
    cs = state.competitors
    ym = bigfour.ym_of(state)
    player = state.player.id
    mine = {r.client_id for r in state.market.relationships if r.firm_id == player}
    arms = [
        ArmOut(
            key=a.key,
            name=a.name,
            network=a.network,
            regions=sorted(
                {
                    p.region
                    for p in a.presence
                    if p.covers(ym) and not bigfour.barred(a.key, p.region, ym, data)
                }
            ),
            strong=list(a.strong),
            seats=sum(1 for s in cs.seats if s.arm == a.key),
            clients_audited=sum(1 for x in cs.audits if x.arm == a.key and x.client_id in mine),
            history=list(a.history),
        )
        for a in cd.big_four
    ]
    year = year_frac(state)
    total = sum(p.demand_cents for p in data.practices)
    alsp = sum(alsp_take(p.key, year, data, balance) * p.demand_cents for p in data.practices)
    names = {p.key: p.name for p in cd.providers}
    centre = cs.centre(player)
    centre_out = None
    if centre is not None:
        city = cd.centre_city(centre.city)
        centre_out = CentreOut(
            city=city.key,
            label=city.label,
            opened_label=format_turn(centre.open_turn, state.save_meta.start_ym),
            open=state.turn >= centre.open_turn,
            capacity_tenths=capacity_tenths(centre, city, state.turn),
            used_tenths=centre.used_tenths,
        )
        names[CENTRE] = f"Own centre ({city.label})"
    outsourced = []
    for o in cs.outsourced:
        m = state.market.matter(o.matter_id)
        if m is None or m.firm_id != player:
            continue
        outsourced.append(
            OutsourcedOut(
                matter_id=m.id,
                matter=m.name,
                provider=o.provider,
                provider_name=names.get(o.provider, o.provider),
                started=o.starts_turn <= state.turn,
                tenths=o.tenths,
                cost_cents=o.cost_cents,
                errors=o.errors,
            )
        )
    return CompetitorsOut(
        on=True,
        big_four=arms,
        alsp_share_bp=round(alsp / total * 10000) if total else 0,
        providers=[
            ProviderOut(
                key=p.key,
                name=p.name,
                kind=p.kind,
                cost_bp=p.cost_bp,
                lead_months=p.lead_months,
                available=provider_open(p, state),
            )
            for p in cd.providers
        ],
        centre_cities=[
            CentreCityOut(
                key=c.key,
                label=c.label,
                pay_bp=c.pay_bp,
                capex_cents=c.capex_cents,
                capacity_tenths=c.capacity_tenths,
                ramp_months=c.ramp_months,
                open_months=c.open_months,
            )
            for c in cd.centre_cities
        ],
        centre=centre_out,
        outsourced=outsourced,
        centre_from_year=cb.centre.from_year,
    )


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _act(slug: str, make: Any) -> GameState:
    path = _path(slug)
    state = saves.read_state(path)[0]
    founder = state.founder_of(state.player.id)
    if founder is None:
        raise NotFoundError("the firm has no founding partner to act")
    action: CompetitorAction = make(founder)
    saves.run_action(path, action, loader.balance(), loader.game_data())
    return saves.read_state(path)[0]


def make_competitors_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}"

    def _view(state: GameState) -> CompetitorsOut:
        return competitors_view(state, loader.game_data(), loader.balance())

    @router.get(
        f"{base}/competitors",
        response_model=CompetitorsOut,
        responses=errors,
        operation_id="getCompetitors",
    )
    def get_competitors(slug: str) -> CompetitorsOut:
        return _view(saves.read_state(_path(slug))[0])

    @router.post(
        f"{base}/matters/{{matter_id}}/outsource",
        response_model=CompetitorsOut,
        responses=errors,
        operation_id="outsourceMatter",
    )
    def outsource(slug: str, matter_id: int, body: OutsourceIn) -> CompetitorsOut:
        return _view(_act(slug, lambda a: OutsourceMatter(a, matter_id, body.provider)))

    @router.post(
        f"{base}/matters/{{matter_id}}/recall",
        response_model=CompetitorsOut,
        responses=errors,
        operation_id="recallMatter",
    )
    def recall(slug: str, matter_id: int) -> CompetitorsOut:
        return _view(_act(slug, lambda a: RecallMatter(a, matter_id)))

    @router.post(
        f"{base}/centre", response_model=CompetitorsOut, responses=errors, operation_id="openCentre"
    )
    def open_centre(slug: str, body: OpenCentreIn) -> CompetitorsOut:
        return _view(_act(slug, lambda a: OpenCentre(a, body.city)))

    @router.post(
        f"{base}/centre/close",
        response_model=CompetitorsOut,
        responses=errors,
        operation_id="closeCentre",
    )
    def close_centre(slug: str) -> CompetitorsOut:
        return _view(_act(slug, lambda a: CloseCentre(a)))

    return router
