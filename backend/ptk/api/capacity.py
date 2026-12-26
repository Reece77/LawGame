"""Capacity levers (PT-M30e, playtest N-1): lay-offs, short time and deferring the incoming
class, each with what it costs before the player confirms it. The rules are
`ptk.sim.recruitment.capacity`'s; every write is one player action in its own transaction."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel
from simcore.hiring.formulas import monthly_salary_cents

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.firmorg.authority import utilisation_bp
from ptk.sim.player_actions import Action
from ptk.sim.recruitment.actions import LayOff
from ptk.sim.recruitment.capacity import (
    DeferClass,
    SetShortTime,
    incoming_class,
    short_time_bp,
    stipend_cents,
)
from ptk.sim.state import GameState


class CapacityPersonOut(BaseModel):
    person_id: int
    name: str
    level: str
    role: str
    severance_cents: int  # paid at once if they are let go
    hours: int  # hours worked last month


class CapacityOut(BaseModel):
    utilisation_bp: int | None  # last month's, everyone who bills
    people: list[CapacityPersonOut]  # who may be let go, least worked first
    short_time_bp: int  # of full hours and pay below partner; 10000: full time
    short_time_min_bp: int
    class_size: int  # signed first-years who can still be deferred
    class_max_months: int
    class_stipend_month_cents: int  # what each month of deferral costs


class ShortTimeIn(BaseModel):
    pct_bp: int


class DeferClassIn(BaseModel):
    months: int


def capacity_out(state: GameState, data: GameData, balance: Balance) -> CapacityOut:
    firm = state.player.id
    staff = [e for e in state.staff(firm) if e.status == "active"]
    worked: dict[int, int] = {}
    for r in state.market.hours:
        worked[r.person_id] = worked.get(r.person_id, 0) + r.tenths
    people = []
    for e in staff:
        p = state.person(e.person_id)
        if p.is_founder or p.level in PARTNER_LEVELS:
            continue
        people.append(
            CapacityPersonOut(
                person_id=p.id,
                name=f"{p.first_name} {p.last_name}",
                level=p.level,
                role=data.role(p.role).label,
                severance_cents=monthly_salary_cents(e.salary_cents) * balance.pay.severance_months,
                hours=worked.get(p.id, 0) // 10,  # tunable-exempt: tenths of an hour
            )
        )
    people.sort(key=lambda p: (p.hours, p.person_id))
    return CapacityOut(
        utilisation_bp=utilisation_bp(state, tuple(e.person_id for e in staff), data, balance),
        people=people,
        short_time_bp=short_time_bp(state, firm),
        short_time_min_bp=balance.capacity.short_time.min_bp,
        class_size=len(incoming_class(state, firm, balance)),
        class_max_months=balance.capacity.deferral.max_months,
        class_stipend_month_cents=stipend_cents(state, firm, 1, balance),
    )


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _view(path: Path) -> CapacityOut:
    return capacity_out(saves.read_state(path)[0], loader.game_data(), loader.balance())


def _act(slug: str, build: Any) -> CapacityOut:
    path = _path(slug)
    state = saves.read_state(path)[0]
    actor = state.founder_of(state.player.id)
    if actor is None:
        raise NotFoundError("the firm has no founding partner to act")
    action: Action = build(actor)
    saves.run_action(path, action, loader.balance(), loader.game_data())
    return _view(path)


def make_capacity_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}/capacity"
    kw: dict[str, Any] = {"response_model": CapacityOut, "responses": errors}

    @router.get(base, operation_id="getCapacity", **kw)
    def get_capacity(slug: str) -> CapacityOut:
        return _view(_path(slug))

    @router.post(f"{base}/lay-off/{{person_id}}", operation_id="layOff", **kw)
    def lay_off(slug: str, person_id: int) -> CapacityOut:
        return _act(slug, lambda a: LayOff(a, person_id))

    @router.put(f"{base}/short-time", operation_id="setShortTime", **kw)
    def set_short_time(slug: str, body: ShortTimeIn) -> CapacityOut:
        return _act(slug, lambda a: SetShortTime(a, body.pct_bp))

    @router.post(f"{base}/defer-class", operation_id="deferClass", **kw)
    def defer_class(slug: str, body: DeferClassIn) -> CapacityOut:
        return _act(slug, lambda a: DeferClass(a, body.months))

    return router
