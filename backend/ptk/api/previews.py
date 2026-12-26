"""PT-M30f: what an action will cost and do, before it is taken (issue 70, A-5, A-12, B-1,
C-2, D-2).

Each preview applies the player's action to the loaded state in memory and throws the result
away: nothing is written, no month moves and no decision is logged, so the save is exactly as
it was (tests/integration/test_pt_m30f_previews.py compares it). A refusal comes back as the
sentence the action itself would give. Only values the action's own screen shows are returned:
a stay *label*, never the odds; the vote's shown range, never a partner's utility; an office's
lease and team size, never who would come or how good they are.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel
from simcore.kernel.calendar import format_turn, turn_to_ym

from ptk import loader
from ptk.api.forecast import VoteForecastOut, forecast
from ptk.api.mergers import MergerTermsIn, merger_forecast
from ptk.api.offices import OpenOfficeIn, open_office_action
from ptk.api.player_text import clean, name_ids
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError, SimError
from ptk.sim.geo.jurisdictions import of_office
from ptk.sim.geo.offices import lease_money
from ptk.sim.ledger import CASH, LedgerBalances, reported
from ptk.sim.mergers.actions import PutTerms
from ptk.sim.mergers.profile import player_side, rival_side
from ptk.sim.mergers.terms import our_change
from ptk.sim.partnership.actions import CapitalCall, Counter
from ptk.sim.partnership.models import Approach
from ptk.sim.player_actions import Action, apply_action
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

BP = 10_000  # tunable-exempt: basis points in one


class EnergyOut(BaseModel):
    """A-5: the founding partner's energy this month and what each action spends."""

    left: int
    per_month: int
    costs: dict[str, int]


class CapitalCallPreviewOut(BaseModel):
    refusal: str | None
    energy: int
    your_share_cents: int
    vote: VoteForecastOut | None


class CounterPreviewOut(BaseModel):
    refusal: str | None
    energy: int
    name: str
    suitor: str
    offer_comp_cents: int
    raise_cents: int
    guarantee_years: int
    guarantee_until_label: str | None
    answer_by_label: str
    stay_before: str
    stay_after: str


class OfficePreviewOut(BaseModel):
    refusal: str | None
    energy: int
    city: str
    presence: str | None
    jurisdiction_label: str | None
    limits: list[str]
    who: str
    rent_cents: int  # a month, US dollars
    lease_months: int
    lease_total_cents: int
    fit_out_cents: int  # paid at signing
    licence_cost_cents: int
    licence_months: int | None
    cash_at_signing_cents: int  # the fit-out and the licence
    cash_cents: int  # the firm's cash now


class MergerTermsPreviewOut(BaseModel):
    refusal: str | None
    energy: int
    form: Literal["merger", "verein"]
    lines: list[str]  # the terms in plain sentences
    absorbed: bool
    pep_change_pct: int | None  # your partners' profit per partner on the terms (public figures)
    vote: VoteForecastOut | None


def _load(slug: str) -> tuple[Path, GameState, LedgerBalances, int]:
    path = saves.open_save(get_settings().resolved_save_dir(), slug)
    state, balances = saves.read_state(path)
    actor = state.founder_of(state.player.id)
    if actor is None:
        raise NotFoundError("the firm has no player partner")
    return path, state, balances, actor


def dry_run(
    state: GameState, balances: LedgerBalances, action: Action, balance: Balance, data: GameData
) -> tuple[GameState | None, str | None]:
    """The state the action would leave, or the refusal in the player's words."""
    try:
        out = apply_action(
            state,
            action,
            seq=0,  # any: what depends on the draw is never returned
            rng=RngFactory(state.save_meta.master_seed),
            balance=balance,
            data=data,
            ledger_balances=balances,
        )
    except SimError as exc:
        return None, clean(name_ids(exc.message, state))
    return out.state, None


def _office_who(state: GameState, body: OpenOfficeIn, data: GameData) -> str:
    if body.how == "organic":
        if body.partner_id is None:
            return "nobody chosen yet"
        p = state.person(body.partner_id)
        return f"{p.first_name} {p.last_name} moves there; you hire the rest"
    team = f"{body.partners} {'partner' if body.partners == 1 else 'partners'}"
    if body.associates:
        team += f" and {body.associates} {'associate' if body.associates == 1 else 'associates'}"
    practice = data.practice(body.practice).label if body.practice in data.practice_keys else ""
    work = f" in {practice}" if practice else ""
    if body.how == "team_lift":
        rival = state.rivals.by_key(body.rival_key or "")
        source = rival.name if rival is not None else "a rival (choose one)"
        return f"{team}{work}, lifted from {source}; their pay starts at once"
    return f"{team}{work}, hired as a lateral group with a year guaranteed and a recruiter's fee"


def make_previews_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}"

    @router.get(
        f"{base}/energy", response_model=EnergyOut, responses=errors, operation_id="getEnergy"
    )
    def get_energy(slug: str) -> EnergyOut:
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        state = saves.read_state(path)[0]
        you = state.founder_of(state.player.id)
        balance = loader.balance()
        left = state.person_state(you).energy if you is not None else 0
        return EnergyOut(
            left=left or 0, per_month=balance.energy.per_month, costs=dict(balance.energy.cost)
        )

    @router.get(
        f"{base}/partnership/capital-call-preview",
        response_model=CapitalCallPreviewOut,
        responses=errors,
        operation_id="previewCapitalCall",
    )
    def capital_call(slug: str, amount_cents: int = Query(gt=0)) -> CapitalCallPreviewOut:
        _, state, balances, actor = _load(slug)
        balance, data = loader.balance(), loader.game_data()
        after, refusal = dry_run(state, balances, CapitalCall(actor, amount_cents), balance, data)
        vote = None
        share = 0
        fp = after.partnership.of(state.player.id) if after is not None else None
        if after is not None and fp is not None:
            motion = max((v for v in fp.votes if v.kind == "capital_call"), key=lambda v: v.id)
            vote = forecast(after, fp, motion, balance, data)
            you = fp.partner(actor)
            points = sum(p.points for p in fp.equity_partners)
            if you is not None and points:
                share = round(amount_cents * you.points / points)  # money-exact: a shown estimate
        return CapitalCallPreviewOut(
            refusal=refusal,
            energy=balance.energy.cost["capital_call"],
            your_share_cents=share,
            vote=vote,
        )

    @router.get(
        f"{base}/partnership/approaches/{{approach_id}}/counter-preview",
        response_model=CounterPreviewOut,
        responses=errors,
        operation_id="previewCounter",
    )
    def counter(
        slug: str,
        approach_id: int,
        comp_cents: int = Query(default=0, ge=0),
        guarantee_years: int = Query(default=1, ge=0),
        seat: bool = False,
    ) -> CounterPreviewOut:
        _, state, balances, actor = _load(slug)
        balance, data = loader.balance(), loader.game_data()
        firm = state.player.id

        def of(s: GameState) -> Approach | None:
            fp = s.partnership.of(firm)
            return fp.approach(approach_id) if fp is not None else None

        now = of(state)
        if now is None:
            raise NotFoundError("that approach is no longer open")
        action = Counter(actor, approach_id, comp_cents, 0.0, guarantee_years, seat)
        after, refusal = dry_run(state, balances, action, balance, data)
        then = of(after) if after is not None else None
        person = state.person(now.person_id)
        start = state.save_meta.start_ym
        until = state.turn + 12 * guarantee_years  # tunable-exempt: months in a year
        return CounterPreviewOut(
            refusal=refusal,
            energy=balance.energy.cost["counter"],
            name=f"{person.first_name} {person.last_name}",
            suitor=now.suitor_name,
            offer_comp_cents=now.offer_comp_cents,
            raise_cents=comp_cents,
            guarantee_years=guarantee_years,
            guarantee_until_label=format_turn(until, start) if guarantee_years else None,
            answer_by_label=format_turn(now.respond_by_turn, start),
            stay_before=now.stay_hint,
            stay_after=then.stay_hint if then is not None else now.stay_hint,
        )

    @router.post(
        f"{base}/offices/preview",
        response_model=OfficePreviewOut,
        responses=errors,
        operation_id="previewOffice",
    )
    def office(slug: str, body: OpenOfficeIn) -> OfficePreviewOut:
        """Writes nothing (module docstring); a POST only for the form's body."""
        _, state, balances, actor = _load(slug)
        balance, data = loader.balance(), loader.game_data()
        after, refusal = dry_run(state, balances, open_office_action(actor, body), balance, data)
        city = data.geo.city(body.city).label if data.geo.has_city(body.city) else body.city
        out = OfficePreviewOut(
            refusal=refusal,
            energy=balance.energy.cost["open_office"],
            city=city,
            presence=None,
            jurisdiction_label=None,
            limits=[],
            who=_office_who(state, body, data),
            rent_cents=0,
            lease_months=balance.geo.lease_months,
            lease_total_cents=0,
            fit_out_cents=0,
            licence_cost_cents=0,
            licence_months=None,
            cash_at_signing_cents=0,
            cash_cents=reported(balances, state.player.id, CASH),
        )
        if after is None:
            return out
        new = max(after.geo.firm_offices(state.player.id), key=lambda o: o.id)
        money = lease_money(after, data, new)
        out.presence = new.presence
        out.rent_cents = money.dollars(money.rent)
        out.lease_total_cents = money.dollars(money.rent * new.term_months)
        out.fit_out_cents = money.dollars(money.fit_out, money.signing_rate)
        if data.world.jurisdictions:
            from ptk.api.offices import presence_options

            jur = of_office(data, new)
            out.jurisdiction_label = jur.label
            ym = turn_to_ym(state.turn, state.save_meta.start_ym)
            option = next(
                (
                    x
                    for x in presence_options(data, new.city, ym)
                    if x.jurisdiction == jur.key and x.type == new.presence
                ),
                None,
            )
            if option is not None:
                out.limits = option.limits
                out.licence_months = option.licence_months
                out.licence_cost_cents = option.licence_cost_cents or 0
        out.cash_at_signing_cents = out.fit_out_cents + out.licence_cost_cents
        return out

    @router.post(
        f"{base}/mergers/{{deal_id}}/terms-preview",
        response_model=MergerTermsPreviewOut,
        responses=errors,
        operation_id="previewTerms",
    )
    def terms(slug: str, deal_id: int, body: MergerTermsIn) -> MergerTermsPreviewOut:
        """Writes nothing (module docstring); a POST only for the form's body."""
        _, state, balances, actor = _load(slug)
        balance, data = loader.balance(), loader.game_data()
        deal = state.mergers.deal(deal_id)
        firm = state.rivals.firm(deal.rival_id) if deal is not None else None
        if deal is None or firm is None:
            raise NotFoundError("those talks are over")
        action = PutTerms(
            actor_id=actor,
            deal_id=deal_id,
            our_share_bp=body.our_share_bp,
            name=body.name,
            mp=body.mp,
            comp_system=body.comp_system,
            rates=body.rates,
        )
        after, refusal = dry_run(state, balances, action, balance, data)
        put = after.mergers.deal(deal_id) if after is not None else None
        vote = (
            merger_forecast(after, put, data, balance)
            if after is not None and put is not None
            else None
        )
        change = None
        if deal.form == "verein":
            lines = [
                f"You and {firm.name} practise under one brand as separate firms.",
                "Each firm keeps its own partners, books, profits and managing partner.",
                "Shared costs are split by revenue. Nobody's share of profit changes.",
            ]
        else:
            ours, theirs = player_side(state, data, balance), rival_side(firm, data)
            change = round(100 * our_change(ours, theirs, body.our_share_bp))
            name = {
                "ours": f"The firm keeps the name {state.player.name}.",
                "theirs": f"The firm takes the name {firm.name}.",
                "combined": "The firm takes a combined name.",
            }[body.name]
            cards = {
                "ours": "your rate card",
                "theirs": "their rate card",
                "higher": "the higher of the two rate cards",
                "blend": "a blend of the two rate cards",
            }
            share = body.our_share_bp / 100
            lines = [
                f"Your partners take {share:g}% of the merged profits; theirs {100 - share:g}%.",
                name,
                "You stay managing partner."
                if body.mp == "ours"
                else f"{firm.name}'s managing partner leads the merged firm.",
                f"Partners are paid by {body.comp_system.replace('_', ' ')}.",
                f"Clients pay {cards[body.rates]}.",
            ]
        return MergerTermsPreviewOut(
            refusal=refusal,
            energy=balance.energy.cost["merger_terms"],
            form=deal.form,
            lines=lines,
            absorbed=put.absorbed if put is not None else False,
            pep_change_pct=change,
            vote=vote,
        )

    return router
