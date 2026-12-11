"""Funding endpoints and schemas (PT-M26 sub-task 7; ADR PT-0028).

The Finance screen's funding panel reads one view:
- the funding rules where the firm practises: what each jurisdiction allows this month (single
  cases, portfolios, contingency fees and their caps, ATE, whether a share of damages binds);
- funders' open portfolio offers, and the firm's portfolio deals with their terms and exposure
  (advanced, repaid, paid, outstanding);
- the monetisation facility: limit, borrowing base, drawn, rate and what it pledges;
- the owned funding arm: its commitment, the cost of its open tranches, tranches bought,
  resolved and declined (never a tranche's hidden proceeds, SC-0008);
- the exposure in total.

Every write is one player action, logged to `decision_log`, and returns the fresh view.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field
from simcore.kernel.calendar import format_turn, turn_to_ym

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.finance import arm as am
from ptk.sim.finance import facility as fc
from ptk.sim.finance import rules as ru
from ptk.sim.finance.actions import (
    AnswerPortfolio,
    CloseArm,
    DrawAdvance,
    OpenArm,
    OpenFacility,
    RepayAdvance,
    SeekPortfolio,
)
from ptk.sim.finance.rules import ContingencyTerms
from ptk.sim.player_actions import Action
from ptk.sim.state import GameState


class FundingRuleOut(BaseModel):
    jurisdiction: str
    name: str
    single: bool
    portfolio: bool
    contingency: ContingencyTerms  # open: no rule; cfa: a conditional fee; dba: capped
    contingency_cap_bp: int | None  # the mass-torts cap under a DBA; None: no cap
    ate: bool
    share_binds: bool  # a share of damages is enforceable in an agreement signed now


class PortfolioOfferOut(BaseModel):
    id: int
    jurisdiction: str
    funder: str
    funded_bp: int
    return_bp: int
    share_bp: int
    cases: int
    expires: str


class PortfolioOut(BaseModel):
    id: int
    jurisdiction: str
    funder: str
    funded_bp: int
    return_bp: int
    share_bp: int
    signed: str
    window_end: str
    window_open: bool
    cases: int
    advanced_cents: int
    repaid_cents: int
    paid_cents: int
    outstanding_cents: int
    fees_cents: int
    recoveries_cents: int
    renegotiated: bool
    status: str  # open or closed


class FacilityOut(BaseModel):
    opened: str
    status: str
    limit_cents: int
    base_cents: int
    available_cents: int  # more that may be drawn now
    drawn_cents: int
    receivables_bp: int
    wip_bp: int
    rate_bp: int
    interest_cents: int
    pledged_receivables_cents: int
    pledged_wip_cents: int
    over_months: int


class FundingArmOut(BaseModel):
    opened: str
    entity_id: int
    commitment_cents: int
    invested_cents: int  # cost of open tranches
    open_tranches: int
    resolved_tranches: int
    declined: int


class FundingOut(BaseModel):
    rules: list[FundingRuleOut]
    offers: list[PortfolioOfferOut]
    portfolios: list[PortfolioOut]
    facility: FacilityOut | None
    can_open_facility: bool
    arm: FundingArmOut | None
    arm_entity_id: int | None  # the entity that may hold an arm, if any
    arm_min_commit_cents: int
    exposure_cents: int  # portfolio advances outstanding + facility drawn + arm invested


class SeekPortfolioIn(BaseModel):
    jurisdiction: str = Field(min_length=1)


class AnswerPortfolioIn(BaseModel):
    accept: bool


class AmountIn(BaseModel):
    amount_cents: int = Field(gt=0)


class OpenArmIn(BaseModel):
    commitment_cents: int = Field(gt=0)


def _label(state: GameState, turn: int | None) -> str:
    return "" if turn is None else format_turn(turn, state.save_meta.start_ym)


def _funder(data: GameData, key: str) -> str:
    return next((f.name for f in data.finance.funders if f.key == key), key)


def _jurisdictions(state: GameState, data: GameData) -> list[str]:
    """The funding jurisdictions of the firm's offices, the home office's included."""
    from ptk.sim.geo.models import HOME_OFFICE_ID

    firm = state.player.id
    offices = {HOME_OFFICE_ID, *(o.id for o in state.geo.firm_offices(firm))}
    keys = {ru.office_jurisdiction_key(state, firm, o, data) for o in offices}
    keys.discard("")
    return sorted(keys)


def _rules(state: GameState, data: GameData, balance: Balance) -> list[FundingRuleOut]:
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    reversal = ru.paccar_reversal(_rng(state), balance.finance)
    out = []
    for key in _jurisdictions(state, data):
        rule = ru.rule_of(data, key)
        terms = ru.contingency_terms(rule, ym)
        out.append(
            FundingRuleOut(
                jurisdiction=key,
                name=next((j.label for j in data.world.jurisdictions if j.key == key), key),
                single=ru.single_allowed(rule, ym),
                portfolio=ru.portfolio_allowed(rule, ym),
                contingency=terms,
                contingency_cap_bp=(
                    ru.contingency_cap_bp(rule, "mass_torts") if terms == "dba" else None
                ),
                ate=ru.ate_applies(rule),
                share_binds=ru.share_enforceable(rule, ym, ym, reversal),
            )
        )
    return out


def _rng(state: GameState) -> Any:
    from ptk.sim.streams import RngFactory

    return RngFactory(state.save_meta.master_seed)


def funding_out(state: GameState, data: GameData, balance: Balance) -> FundingOut:
    firm = state.player.id
    fs = state.finance
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    offers = [
        PortfolioOfferOut(
            id=o.id,
            jurisdiction=o.jurisdiction,
            funder=_funder(data, o.funder),
            funded_bp=o.funded_bp,
            return_bp=o.return_bp,
            share_bp=o.share_bp,
            cases=len(o.matter_ids),
            expires=_label(state, o.expires_turn),
        )
        for o in fs.offers
        if o.firm_id == firm
    ]
    portfolios = [
        PortfolioOut(
            id=p.id,
            jurisdiction=p.jurisdiction,
            funder=_funder(data, p.funder),
            funded_bp=p.funded_bp,
            return_bp=p.return_bp,
            share_bp=p.share_bp,
            signed=_label(state, p.signed_turn),
            window_end=_label(state, p.window_end_turn),
            window_open=p.is_open and state.turn <= p.window_end_turn,
            cases=len(p.matter_ids),
            advanced_cents=p.advanced_cents,
            repaid_cents=p.repaid_cents,
            paid_cents=p.paid_cents,
            outstanding_cents=p.outstanding_cents,
            fees_cents=p.fees_cents,
            recoveries_cents=p.recoveries_cents,
            renegotiated=p.renegotiated,
            status="open" if p.is_open else "closed",
        )
        for p in fs.portfolios
        if p.firm_id == firm
    ]
    f = fs.facility_of(firm)
    facility = None
    if f is not None:
        cfg = balance.finance.facility
        c = fc.collateral(state.billing, firm, state.turn, cfg)
        pledged = fc.pledged_split(f, c)
        facility = FacilityOut(
            opened=_label(state, f.opened_turn),
            status=f.status,
            limit_cents=f.limit_cents,
            base_cents=c.base_cents(f),
            available_cents=max(0, fc.available_cents(f, c) - f.drawn_cents),
            drawn_cents=f.drawn_cents,
            receivables_bp=f.receivables_bp,
            wip_bp=f.wip_bp,
            rate_bp=fc.rate_bp(f, ym[0], cfg, data),
            interest_cents=f.interest_cents,
            pledged_receivables_cents=pledged[0],
            pledged_wip_cents=pledged[1],
            over_months=f.over_months,
        )
    a = fs.arm_of(firm)
    arm = None
    invested = 0
    if a is not None:
        invested = am.outstanding_cents(state, a)
        mine = [t for t in fs.tranches if t.arm_id == a.id]
        arm = FundingArmOut(
            opened=_label(state, a.opened_turn),
            entity_id=a.entity_id,
            commitment_cents=a.commitment_cents,
            invested_cents=invested,
            open_tranches=sum(1 for t in mine if t.status == "open"),
            resolved_tranches=sum(1 for t in mine if t.status != "open"),
            declined=a.declined,
        )
    holder = am.holding_entity(state, data, firm, ym)
    exposure = (
        sum(p.outstanding_cents for p in fs.portfolios if p.firm_id == firm and p.is_open)
        + (f.drawn_cents if f is not None else 0)
        + invested
    )
    return FundingOut(
        rules=_rules(state, data, balance),
        offers=offers,
        portfolios=portfolios,
        facility=facility,
        can_open_facility=f is None and fc.trailing_fees_cents(state.billing, firm) > 0,
        arm=arm,
        arm_entity_id=holder.id if holder is not None else None,
        arm_min_commit_cents=balance.finance.arm.min_commit_cents,
        exposure_cents=exposure,
    )


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _view(path: Path) -> FundingOut:
    state = saves.read_state(path)[0]
    return funding_out(state, loader.game_data(), loader.balance())


def _act(slug: str, build: Any) -> FundingOut:
    path = _path(slug)
    state = saves.read_state(path)[0]
    actor = state.founder_of(state.player.id)
    if actor is None:
        raise NotFoundError("the firm has no founding partner to act")
    action: Action = build(actor)
    saves.run_action(path, action, loader.balance(), loader.game_data())
    return _view(path)


def make_funding_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}/finance/funding"
    kw: dict[str, Any] = {"response_model": FundingOut, "responses": errors}

    @router.get(base, operation_id="getFunding", **kw)
    def get_funding(slug: str) -> FundingOut:
        return _view(_path(slug))

    @router.post(f"{base}/portfolio/seek", operation_id="seekPortfolio", **kw)
    def seek(slug: str, body: SeekPortfolioIn) -> FundingOut:
        return _act(slug, lambda a: SeekPortfolio(actor_id=a, jurisdiction=body.jurisdiction))

    @router.post(f"{base}/offers/{{offer_id}}/answer", operation_id="answerPortfolio", **kw)
    def answer(slug: str, offer_id: int, body: AnswerPortfolioIn) -> FundingOut:
        return _act(
            slug, lambda a: AnswerPortfolio(actor_id=a, offer_id=offer_id, accept=body.accept)
        )

    @router.post(f"{base}/facility", operation_id="openFacility", **kw)
    def open_facility(slug: str) -> FundingOut:
        return _act(slug, lambda a: OpenFacility(actor_id=a))

    @router.post(f"{base}/facility/draw", operation_id="drawAdvance", **kw)
    def draw(slug: str, body: AmountIn) -> FundingOut:
        return _act(slug, lambda a: DrawAdvance(actor_id=a, amount_cents=body.amount_cents))

    @router.post(f"{base}/facility/repay", operation_id="repayAdvance", **kw)
    def repay(slug: str, body: AmountIn) -> FundingOut:
        return _act(slug, lambda a: RepayAdvance(actor_id=a, amount_cents=body.amount_cents))

    @router.post(f"{base}/arm", operation_id="openArm", **kw)
    def open_arm(slug: str, body: OpenArmIn) -> FundingOut:
        return _act(slug, lambda a: OpenArm(actor_id=a, commitment_cents=body.commitment_cents))

    @router.post(f"{base}/arm/close", operation_id="closeArm", **kw)
    def close_arm(slug: str) -> FundingOut:
        return _act(slug, lambda a: CloseArm(actor_id=a))

    return router
