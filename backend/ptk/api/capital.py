"""Capital endpoints and schemas (PT-M24 sub-task 7; ADR PT-0026).

The Capital screen reads one view:
- the conversion options: each route (an ABS, a company, an MSO) in each bar the firm practises
  in, with why the rules refuse it now, if they do;
- the firm's entities: route, bar, status, cap table (holders by kind with their shares),
  salaries, outside dividends paid, the share price and its history while listed (never the
  quote's hidden sentiment or value), the lock-in's end;
- its investors (contract terms: seats, veto, margin target, exit) and offers to answer;
- partners' earn-outs (vested and unvested);
- the real listed law firms as capital-market history (`ptk.sim.capital.history`): each firm's
  price against its offer, its multiples at listing, its standing; and the market's dated news.

Never in a schema (CLAUDE.md 10): a quote's sentiment or value, fair value, any chance or draw.
Every write is one player action, logged to `decision_log`, and returns the fresh view.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field
from simcore.kernel.calendar import format_turn, turn_to_ym

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.capital.conversion import ProposeConversion
from ptk.sim.capital.deals import AnswerOffer, ListShares, PlaceShares
from ptk.sim.capital.history import history
from ptk.sim.capital.models import Entity
from ptk.sim.capital.rules import home_bar, may_list, refusal
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.geo.jurisdictions import office_bar
from ptk.sim.player_actions import Action
from ptk.sim.state import GameState

ROUTES: tuple[Literal["abs", "company", "mso"], ...] = ("abs", "company", "mso")
BP = 10_000  # tunable-exempt: basis points in one


class CapitalOptionOut(BaseModel):
    route: str
    bar: str
    bar_label: str
    allowed: bool
    reason: str  # why the rules refuse it now, or ""


class CapitalHolderOut(BaseModel):
    kind: str  # firm, person, investor, public
    holder_id: int
    name: str
    shares: int
    bp: int  # of the register


class CapitalSalaryOut(BaseModel):
    person_id: int
    name: str
    cents: int  # a month


class CapitalEntityOut(BaseModel):
    id: int
    route: str
    bar: str
    bar_label: str
    status: str
    proposed_label: str
    effective_label: str
    total_shares: int
    outside_bp: int
    holders: list[CapitalHolderOut]
    salaries: list[CapitalSalaryOut]
    outside_dividends_cents: int
    listed: bool
    may_list: bool
    listed_label: str
    delisted_label: str
    listing_price_cents: int | None
    price_cents: int | None
    market_cap_cents: int | None
    prices: list[int]  # month-end prices, oldest first
    lock_until_label: str


class CapitalInvestorOut(BaseModel):
    id: int
    entity_id: int
    name: str
    invested_label: str
    paid_cents: int
    seats: int
    veto: bool
    margin_target_bp: int
    exit_label: str
    status: str


class CapitalOfferOut(BaseModel):
    id: int
    entity_id: int
    kind: str
    name: str
    price_cents: int
    shares: int
    seats: int
    veto: bool
    margin_target_bp: int
    horizon_months: int
    expires_label: str


class CapitalEarnOutOut(BaseModel):
    person_id: int
    name: str
    total_cents: int
    vested_cents: int
    unvested_cents: int
    forfeited: bool


class CapitalListedFirmOut(BaseModel):
    key: str
    name: str
    exchange: str
    currency: str
    listed_label: str
    offer_minor: int
    price_minor: int
    price_bp: int  # of the offer
    peak_bp: int
    status: str
    outcome_label: str
    revenue_multiple: float | None
    earnings_multiple: float | None


class CapitalNewsOut(BaseModel):
    label: str
    key: str
    text: str


class CapitalScreenOut(BaseModel):
    home_bar: str
    options: list[CapitalOptionOut]
    entities: list[CapitalEntityOut]
    investors: list[CapitalInvestorOut]
    offers: list[CapitalOfferOut]
    earn_outs: list[CapitalEarnOutOut]
    comparables: list[CapitalListedFirmOut]
    news: list[CapitalNewsOut]


class CapitalConvertIn(BaseModel):
    route: Literal["abs", "company", "mso"]
    bar: str


class CapitalAnswerIn(BaseModel):
    accept: bool


class CapitalListIn(BaseModel):
    float_bp: int = Field(ge=0, le=BP)


class CapitalPlaceIn(BaseModel):
    share_bp: int = Field(ge=0, le=BP)


def _label(state: GameState, turn: int | None) -> str:
    return "" if turn is None else format_turn(turn, state.save_meta.start_ym)


def _ym_label(ym: tuple[int, int] | None) -> str:
    return "" if ym is None else f"{ym[0]}-{ym[1]:02d}"


def _person(state: GameState, pid: int) -> str:
    try:
        p = state.person(pid)
    except KeyError:
        return f"#{pid}"
    return f"{p.first_name} {p.last_name}"


def _bar_label(data: GameData, bar: str) -> str:
    rules = data.geo.rules(bar)
    return rules.label if rules is not None else bar


def _holder_name(state: GameState, entity: Entity, kind: str, holder_id: int) -> str:
    if kind == "firm":
        return state.firm(entity.firm_id).name
    if kind == "person":
        return _person(state, holder_id)
    if kind == "investor":
        i = next((x for x in state.capital.investors if x.id == holder_id), None)
        return i.name if i is not None else f"investor #{holder_id}"
    return "the public"


def _entity_out(state: GameState, data: GameData, e: Entity) -> CapitalEntityOut:
    total = e.total_shares
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    q = e.quote
    return CapitalEntityOut(
        id=e.id,
        route=e.route,
        bar=e.bar,
        bar_label=_bar_label(data, e.bar),
        status=e.status,
        proposed_label=_label(state, e.proposed_turn),
        effective_label=_label(state, e.effective_turn),
        total_shares=total,
        outside_bp=e.outside_bp,
        holders=[
            CapitalHolderOut(
                kind=h.kind,
                holder_id=h.holder_id,
                name=_holder_name(state, e, h.kind, h.holder_id),
                shares=h.shares,
                bp=h.shares * BP // total if total else 0,
            )
            for h in e.holdings
        ],
        salaries=[
            CapitalSalaryOut(person_id=p, name=_person(state, p), cents=c) for p, c in e.salaries
        ],
        outside_dividends_cents=e.outside_dividends_cents,
        listed=q is not None,
        may_list=e.active and q is None and may_list(data, e, ym),
        listed_label=_label(state, e.listed_turn),
        delisted_label=_label(state, e.delisted_turn),
        listing_price_cents=q.listing_price_cents if q is not None else None,
        price_cents=q.price_cents if q is not None else None,
        market_cap_cents=q.market_cap_cents if q is not None else None,
        prices=list(q.history) if q is not None else [],
        lock_until_label=_label(state, e.lock_until_turn) if e.lock_until_turn > state.turn else "",
    )


def _bars(state: GameState, data: GameData, firm: int) -> list[str]:
    bars = [home_bar(state, data, firm)]
    for o in state.geo.offices:
        if o.firm_id == firm and o.is_open:
            b = office_bar(data, o)
            if b and b not in bars:
                bars.append(b)
    return bars


def capital_out(state: GameState, data: GameData, balance: Balance) -> CapitalScreenOut:
    firm = state.player.id
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    cs = state.capital
    mine = cs.of_firm(firm)
    ids = {e.id for e in mine}
    options = []
    for bar in _bars(state, data, firm):
        for route in ROUTES:
            why = refusal(state, data, firm, route, bar, ym)
            options.append(
                CapitalOptionOut(
                    route=route,
                    bar=bar,
                    bar_label=_bar_label(data, bar),
                    allowed=why is None,
                    reason=why or "",
                )
            )
    views, news = history(data, balance.capital.history, state.save_meta.master_seed, ym)
    return CapitalScreenOut(
        home_bar=home_bar(state, data, firm),
        options=options,
        entities=[_entity_out(state, data, e) for e in mine],
        investors=[
            CapitalInvestorOut(
                id=i.id,
                entity_id=i.entity_id,
                name=i.name,
                invested_label=_label(state, i.invested_turn),
                paid_cents=i.paid_cents,
                seats=i.seats,
                veto=i.veto,
                margin_target_bp=i.margin_target_bp,
                exit_label=_label(state, i.exit_turn),
                status=i.status,
            )
            for i in cs.investors
            if i.entity_id in ids
        ],
        offers=[
            CapitalOfferOut(
                id=o.id,
                entity_id=o.entity_id,
                kind=o.kind,
                name=o.name,
                price_cents=o.price_cents,
                shares=o.shares,
                seats=o.seats,
                veto=o.veto,
                margin_target_bp=o.margin_target_bp,
                horizon_months=o.horizon_months,
                expires_label=_label(state, o.expires_turn),
            )
            for o in cs.offers
            if o.entity_id in ids
        ],
        earn_outs=[
            CapitalEarnOutOut(
                person_id=x.person_id,
                name=_person(state, x.person_id),
                total_cents=x.total_cents,
                vested_cents=x.vested_cents,
                unvested_cents=x.unvested_cents,
                forfeited=x.forfeited,
            )
            for x in cs.earn_outs
            if x.entity_id in ids
        ],
        comparables=[
            CapitalListedFirmOut(
                key=v.key,
                name=v.name,
                exchange=v.exchange,
                currency=v.currency,
                listed_label=_ym_label(v.listed_ym),
                offer_minor=v.offer_minor,
                price_minor=v.price_minor,
                price_bp=v.price_bp,
                peak_bp=v.peak_bp,
                status=v.status,
                outcome_label=_ym_label(v.outcome_ym),
                revenue_multiple=v.revenue_multiple,
                earnings_multiple=v.earnings_multiple,
            )
            for v in views
        ],
        news=[
            CapitalNewsOut(label=_ym_label(n.ym), key=n.key, text=n.text) for n in reversed(news)
        ],
    )


# --- Router -------------------------------------------------------------------------------------


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _view(path: Path) -> CapitalScreenOut:
    state = saves.read_state(path)[0]
    return capital_out(state, loader.game_data(), loader.balance())


def _act(slug: str, build: Any) -> CapitalScreenOut:
    path = _path(slug)
    state = saves.read_state(path)[0]
    actor = state.founder_of(state.player.id)
    if actor is None:
        raise NotFoundError("the firm has no founding partner to act")
    action: Action = build(actor)
    saves.run_action(path, action, loader.balance(), loader.game_data())
    return _view(path)


def make_capital_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}/capital"
    kw: dict[str, Any] = {"response_model": CapitalScreenOut, "responses": errors}

    @router.get(base, operation_id="getCapital", **kw)
    def get_capital(slug: str) -> CapitalScreenOut:
        return _view(_path(slug))

    @router.post(f"{base}/convert", operation_id="proposeConversion", **kw)
    def convert(slug: str, body: CapitalConvertIn) -> CapitalScreenOut:
        return _act(slug, lambda a: ProposeConversion(actor_id=a, route=body.route, bar=body.bar))

    @router.post(f"{base}/offers/{{offer_id}}/answer", operation_id="answerCapitalOffer", **kw)
    def answer(slug: str, offer_id: int, body: CapitalAnswerIn) -> CapitalScreenOut:
        return _act(slug, lambda a: AnswerOffer(actor_id=a, offer_id=offer_id, accept=body.accept))

    @router.post(f"{base}/entities/{{entity_id}}/list", operation_id="listShares", **kw)
    def list_shares(slug: str, entity_id: int, body: CapitalListIn) -> CapitalScreenOut:
        return _act(
            slug, lambda a: ListShares(actor_id=a, entity_id=entity_id, float_bp=body.float_bp)
        )

    @router.post(f"{base}/entities/{{entity_id}}/place", operation_id="placeShares", **kw)
    def place_shares(slug: str, entity_id: int, body: CapitalPlaceIn) -> CapitalScreenOut:
        return _act(
            slug, lambda a: PlaceShares(actor_id=a, entity_id=entity_id, share_bp=body.share_bp)
        )

    return router
