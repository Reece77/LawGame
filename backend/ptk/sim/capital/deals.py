"""Deals in an entity's shares (PT-M24 sub-task 3; ADR PT-0026 14-16): the managing partner
answers private equity's offers, lists an entity and places new shares. A stake, a listing and
a take-private need the partners' vote (the registered kind `investment`, two thirds); a
placing is the managing partner's call within `listing.place_max_bp`.

Money: new shares sold bring cash into the firm against outside equity (1000 / 3400); the
sponsor's fee and the prospectus are professional fees (6600). A take-private moves shares
between outsiders and posts nothing in the firm's books.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Literal

from simcore.hiring.actions import acting_entity, spend_energy
from simcore.markets import formulas as mf
from simcore.markets.offering import Terms, price_offering
from simcore.markets.quote import Quote
from simcore.markets.register import issue, transfer

from ptk.sim.capital.market import MONTHS, climate, fair_value_cents, results
from ptk.sim.capital.models import RANKS, DealOffer, Entity, Investor, with_entity, with_investor
from ptk.sim.capital.people import grant_earn_outs
from ptk.sim.capital.rules import may_list, outside_cap_bp, still_allowed
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.ledger import CASH, OUTSIDE_EQUITY, PROFESSIONAL_FEES, LedgerEntry
from ptk.sim.log import LinkKind, LogItem, inbox_item
from ptk.sim.ownership import VoteKindSpec, register_vote_kind
from ptk.sim.partnership.common import require_mp, ym
from ptk.sim.partnership.governance import open_vote
from ptk.sim.partnership.models import FirmPartnership, Partner, Vote
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

FINANCE: LinkKind = "finance"
BP = 10_000  # tunable-exempt: basis points in one


@dataclass(frozen=True, slots=True)
class AnswerOffer:
    actor_id: int
    offer_id: int
    accept: bool
    kind: Literal["capital_answer"] = "capital_answer"


@dataclass(frozen=True, slots=True)
class ListShares:
    actor_id: int
    entity_id: int
    float_bp: int
    kind: Literal["capital_list"] = "capital_list"


@dataclass(frozen=True, slots=True)
class PlaceShares:
    actor_id: int
    entity_id: int
    share_bp: int
    kind: Literal["capital_place"] = "capital_place"


type DealAction = AnswerOffer | ListShares | PlaceShares
DEAL_ACTION_TYPES: dict[str, type[Any]] = {
    "capital_answer": AnswerOffer,
    "capital_list": ListShares,
    "capital_place": PlaceShares,
}


def _entity(state: GameState, firm: int, entity_id: int) -> Entity:
    e = state.capital.entity(entity_id)
    if e is None or e.firm_id != firm or not e.active:
        raise InvalidActionError("no such active entity")
    return e


def _open(
    state: GameState, firm: int, params: dict[str, Any], balance: Balance, cash_cents: int = 0
) -> GameState:
    """Open the partners' vote on a deal. Partners weigh the cash it brings the firm, shared
    among the equity partners of the day, against their own last year's pay (ADR PT-0026 24)."""
    fp = state.partnership.of(firm)
    partners = len(fp.equity_partners) if fp is not None else 0
    people = balance.capital.people
    terms = {
        "threshold_bp": balance.capital.conversion.vote_bp,
        "u_base": balance.capital.conversion.utility_base,
        "u_confidence": balance.capital.conversion.confidence_weight,
        "cash_per_partner": cash_cents // partners if partners else 0,
        "u_cash": people.vote_cash_weight,
        "u_cash_cap": people.vote_cash_cap,
        **params,
    }
    state, _ = open_vote(state, firm, "investment", None, terms)
    return state


def apply_deal_action(
    state: GameState, a: DealAction, rng: RngFactory, balance: Balance, data: GameData
) -> Outcome:
    firm = acting_entity(state, a.actor_id)
    require_mp(state, firm, a.actor_id)
    if isinstance(a, AnswerOffer):
        offer = state.capital.offer(a.offer_id)
        if offer is None:
            raise InvalidActionError("no such offer")
        _entity(state, firm, offer.entity_id)
        if not a.accept:
            cs = replace(
                state.capital, offers=tuple(o for o in state.capital.offers if o.id != offer.id)
            )
            return Outcome(replace(state, capital=cs), (), ())
        state = spend_energy(state, a.actor_id, "capital_deal", balance.energy.cost["capital_deal"])
        cash = offer.price_cents * offer.shares if offer.kind == "stake" else 0
        state = _open(state, firm, {"deal": offer.kind, "offer_id": offer.id}, balance, cash)
        return Outcome(state, (), (_vote_log(state, firm, offer.kind),))
    e = _entity(state, firm, a.entity_id)
    lc = balance.capital.listing
    if isinstance(a, ListShares):
        if e.quote is not None:
            raise InvalidActionError("already listed")
        refused = sponsor_refuses(state, e, balance, data)
        if refused:
            raise InvalidActionError(refused)
        if not may_list(data, e, ym(state)):
            raise InvalidActionError("the bar's rules do not allow this entity to list")
        lo, hi = lc.float_bp
        if not lo <= a.float_bp <= hi:
            raise InvalidActionError(f"a listing floats {lo}-{hi} bp")
        if e.outside_bp + a.float_bp > outside_cap_bp(data, e, ym(state)):
            raise InvalidActionError("outside holders would exceed the bar's cap")
        state = spend_energy(state, a.actor_id, "capital_deal", balance.energy.cost["capital_deal"])
        gross = fair_value_cents(state, e, balance.capital, data) * a.float_bp // BP
        state = _open(
            state,
            firm,
            {"deal": "listing", "entity_id": e.id, "float_bp": a.float_bp},
            balance,
            gross,
        )
        return Outcome(state, (), (_vote_log(state, firm, "listing"),))
    # a placing: new shares to the public (listed) at a discount, the board's call
    if e.quote is None:
        raise InvalidActionError("only a listed entity places shares")
    if not 0 < a.share_bp <= lc.place_max_bp:
        raise InvalidActionError(f"a placing issues up to {lc.place_max_bp} bp")
    state = spend_energy(state, a.actor_id, "capital_deal", balance.energy.cost["capital_deal"])
    new = e.total_shares * a.share_bp // BP
    price = mf.discount_price_cents(e.quote.price_cents, lc.deals.placing_discount_bp)
    gross = price * new
    fee = mf.fee_cents(gross, lc.fee)
    e = replace(e, holdings=issue(e.holdings, "public", 0, new, RANKS))
    assert e.quote is not None
    from simcore.markets.quote import with_shares

    e = replace(e, quote=with_shares(e.quote, e.total_shares))
    state = replace(state, capital=with_entity(state.capital, e))
    entries = (
        _entry(state.turn, firm, "Placing of new shares", CASH, OUTSIDE_EQUITY, gross),
        _entry(state.turn, firm, "Placing fee", PROFESSIONAL_FEES, CASH, fee),
    )
    log = inbox_item(state.turn, firm, "capital_placed", link_kind=FINANCE, amount_cents=gross)
    return Outcome(state, entries, (log,))


def _entry(turn: int, firm: int, memo: str, debit: str, credit: str, cents: int) -> LedgerEntry:
    return LedgerEntry.transfer(
        turn=turn, firm_id=firm, memo=memo, debit=debit, credit=credit, amount=cents
    )


def _vote_log(state: GameState, firm: int, deal: str) -> LogItem:
    return inbox_item(
        state.turn, firm, "capital_vote_opened", link_kind=FINANCE, title=_words(deal)
    )


def _words(deal: str) -> str:
    return {
        "stake": "sell a stake to private equity",
        "listing": "list the firm's shares",
        "take_private": "accept a bid for every public share",
    }.get(deal, deal)


# --- the registered vote kind `investment` -----------------------------------------------


def _threshold(fp: FirmPartnership, params: Any) -> int:
    value = params.get("threshold_bp")
    return value if isinstance(value, int) else fp.agreement.terms_bp


def _utility(state: GameState, fp: FirmPartnership, vote: Vote, p: Partner) -> float:
    base = vote.param("u_base")
    weight = vote.param("u_confidence")
    u = float(base) if isinstance(base, int | float) else 0.0
    w = float(weight) if isinstance(weight, int | float) else 0.0
    u += w * (p.confidence - 50) / 50
    cash, cw, cap = (vote.param(k) for k in ("cash_per_partner", "u_cash", "u_cash_cap"))
    if isinstance(cash, int) and isinstance(cw, int | float) and isinstance(cap, int | float):
        # money-exact: ratio
        u += min(float(cap), float(cw) * cash / max(p.comp_last_cents or 0, 1))
    return u


def _title(state: GameState, vote: Vote) -> str:
    return _words(str(vote.param("deal")))


def _effect(state: GameState, vote: Vote) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    """A passed vote queues the deal; phase 1 carries it out with the month's stream, balance
    and data (`run_approved`), which a vote kind's effect does not receive."""
    deal = str(vote.param("deal"))
    ref = vote.param("entity_id" if deal == "listing" else "offer_id")
    fl = vote.param("float_bp")
    item = (deal, ref if isinstance(ref, int) else 0, fl if isinstance(fl, int) else 0)
    cs = replace(state.capital, approved=(*state.capital.approved, item))
    return replace(state, capital=cs), [], []


def run_approved(
    state: GameState, rng: RngFactory, balance: Balance, data: GameData
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    queue = state.capital.approved
    state = replace(state, capital=replace(state.capital, approved=()))
    for deal, ref, fl in queue:
        if deal == "listing":
            e = state.capital.entity(ref)
            if e is None or not e.active or e.quote is not None:
                continue
            if sponsor_refuses(state, e, balance, data):  # results or the window turned
                continue
            state, more, log = list_entity(state, e, fl, rng, balance, data)
        else:
            offer = state.capital.offer(ref)
            if offer is None:
                continue
            others = tuple(o for o in state.capital.offers if o.id != offer.id)
            state = replace(state, capital=replace(state.capital, offers=others))
            e = state.capital.entity(offer.entity_id)
            if e is None or not e.active or not still_allowed(data, e, ym(state)):
                continue
            state, more, log = take_offer(state, e, offer, balance)
        entries += more
        logs += log
    return state, entries, logs


def take_offer(
    state: GameState, e: Entity, offer: DealOffer, balance: Balance
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    cs = state.capital
    inv = Investor(
        id=cs.next_investor_id,
        entity_id=e.id,
        name=offer.name,
        invested_turn=state.turn,
        paid_cents=offer.price_cents * offer.shares,
        seats=offer.seats,
        veto=offer.veto,
        margin_target_bp=offer.margin_target_bp,
        exit_turn=state.turn + offer.horizon_months,
    )
    entries: list[LedgerEntry] = []
    if offer.kind == "stake":
        e = replace(e, holdings=issue(e.holdings, "investor", inv.id, offer.shares, RANKS))
        entries.append(
            _entry(
                state.turn,
                e.firm_id,
                "Shares sold to private equity",
                CASH,
                OUTSIDE_EQUITY,
                inv.paid_cents,
            )
        )
    else:  # a take-private: the bidder buys the public's shares; the entity delists
        shares = e.held_by("public")
        e = replace(
            e,
            holdings=transfer(e.holdings, ("public", 0), ("investor", inv.id), shares, RANKS),
            quote=None,
            delisted_turn=state.turn,
        )
        inv = replace(inv, paid_cents=offer.price_cents * shares)
    cs = replace(cs, next_investor_id=cs.next_investor_id + 1)
    cs = with_entity(with_investor(cs, inv), e)
    log = inbox_item(state.turn, e.firm_id, "capital_invested", link_kind=FINANCE, name=inv.name)
    state = replace(state, capital=cs)
    if offer.kind == "stake":  # the partners' earn-outs and lock-in (sub-task 4)
        state = grant_earn_outs(state, e, inv.paid_cents, balance.capital.people)
    return state, entries, [log]


def sponsor_refuses(state: GameState, e: Entity, balance: Balance, data: GameData) -> str:
    """Why a sponsor will not take an entity to market now, or "" (ADR PT-0026 26): it needs
    two years of results (a track record), the last at a margin of at least `min_margin_bp`,
    fees no lower than the year before and up by no more than `max_list_growth` (a one-off),
    and an issuance window open to at least `min_issuance`."""
    lc = balance.capital.listing
    if len(e.revenue) < 2 * MONTHS:
        return "a listing needs two years of results"
    revenue, profit = sum(e.revenue[-MONTHS:]), sum(e.profit[-MONTHS:])
    if revenue <= 0 or profit * BP < revenue * lc.min_margin_bp:
        return f"a listing needs a year of results at a {lc.min_margin_bp // 100}% margin"
    growth = results(e).growth
    if growth < 0:
        return "a sponsor will not list a firm whose fees fell over the last year"
    if growth > lc.max_list_growth:
        return "a sponsor will not list on a one-off year: fees rose too far to be a record"
    if climate(state, data) < lc.min_issuance:
        return "the issuance window is shut: no sponsor will take a listing to market now"
    return ""


def _listing_stream(rng: RngFactory, turn: int, entity_id: int):  # type: ignore[no-untyped-def]
    """The one call site of stream `capital_listing` (ADR PT-0012)."""
    return rng.stream(turn, "capital_listing", entity_id)


def list_entity(
    state: GameState, e: Entity, float_bp: int, rng: RngFactory, balance: Balance, data: GameData
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    lc = balance.capital.listing
    value = fair_value_cents(state, e, balance.capital, data)
    terms = Terms(
        value_cents=value,
        shares_before=e.total_shares,
        share_sold=float_bp / BP,
        quality=1.0,
        ambition=1.0,
        fee=lc.fee,
    )
    o = price_offering(
        terms, climate(state, data), _listing_stream(rng, state.turn, e.id), lc.demand, lc.first_day
    )
    e = replace(e, holdings=issue(e.holdings, "public", 0, o.new_shares, RANKS))
    q = Quote(
        entity_id=e.id,
        listed_turn=state.turn,
        shares=e.total_shares,
        listing_price_cents=o.price_cents,
        price_cents=o.close_cents,
        sentiment=1.0 + o.first_day_return,
        value_cents=value,
        history=(o.close_cents,),
    )
    e = replace(e, quote=q, listed_turn=state.turn, lock_until_turn=state.turn + lc.lock_months)
    firm = e.firm_id
    entries = [
        _entry(state.turn, firm, "Shares sold at listing", CASH, OUTSIDE_EQUITY, o.gross_cents),
        _entry(
            state.turn,
            firm,
            "Listing: sponsor's fee and prospectus",
            PROFESSIONAL_FEES,
            CASH,
            o.fee_cents + lc.prospectus_cents,
        ),
    ]
    log = inbox_item(
        state.turn,
        firm,
        "capital_listed",
        link_kind=FINANCE,
        price_cents=o.price_cents,
        amount_cents=o.gross_cents,
    )
    state = replace(state, capital=with_entity(state.capital, e))
    net = o.gross_cents - o.fee_cents - lc.prospectus_cents
    state = grant_earn_outs(state, e, max(net, 0), balance.capital.people)
    return state, entries, [log]


register_vote_kind(
    "investment",
    VoteKindSpec(threshold=_threshold, utility=_utility, title=_title, effect=_effect),
)
