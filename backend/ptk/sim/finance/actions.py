"""The managing partner's funding decisions (PT-M26; ADR PT-0028).

- `SeekPortfolio(jurisdiction)`: ask funders for portfolio terms on the firm's open contingency
  cases there; the offer stands `portfolio.offer_months`.
- `AnswerPortfolio(offer_id, accept)`: sign it (the cases' WIP to date is advanced at once) or
  let it go.
- `OpenFacility`, `DrawAdvance(amount)`, `RepayAdvance(amount)`: a lender's advances against WIP
  and receivables (recourse).
- `OpenArm(commitment)`, `CloseArm`: an owned funding arm, held by an entity that may hold one.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal

from simcore.hiring.actions import acting_entity
from simcore.kernel.calendar import turn_to_ym
from simcore.kernel.fastcopy import replace
from simcore.kernel.money import pct_of

from ptk.sim.billing import books as bk
from ptk.sim.billing.funding import advance_cents
from ptk.sim.billing.models import Engagement
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import FinanceActionError
from ptk.sim.finance import arm as am
from ptk.sim.finance import facility as fc
from ptk.sim.finance import portfolio as pf
from ptk.sim.finance.models import Arm, Facility, FinanceState, Portfolio
from ptk.sim.ledger import (
    CASH,
    FUNDER_ADVANCES,
    MONETISATION,
    PARTNERS_CAPITAL,
    SHARE_CAPITAL,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    reported,
)
from ptk.sim.log import inbox_item
from ptk.sim.partnership.common import require_mp
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

FINANCE_LINK: Final = "finance"


@dataclass(frozen=True, slots=True)
class SeekPortfolio:
    actor_id: int
    jurisdiction: str
    kind: Literal["seek_portfolio"] = "seek_portfolio"


@dataclass(frozen=True, slots=True)
class AnswerPortfolio:
    actor_id: int
    offer_id: int
    accept: bool
    kind: Literal["answer_portfolio"] = "answer_portfolio"


@dataclass(frozen=True, slots=True)
class OpenFacility:
    actor_id: int
    kind: Literal["open_facility"] = "open_facility"


@dataclass(frozen=True, slots=True)
class DrawAdvance:
    actor_id: int
    amount_cents: int
    kind: Literal["draw_advance"] = "draw_advance"


@dataclass(frozen=True, slots=True)
class RepayAdvance:
    actor_id: int
    amount_cents: int
    close: bool = False  # close the facility once nothing is drawn
    kind: Literal["repay_advance"] = "repay_advance"


@dataclass(frozen=True, slots=True)
class OpenArm:
    actor_id: int
    commitment_cents: int
    kind: Literal["open_arm"] = "open_arm"


@dataclass(frozen=True, slots=True)
class CloseArm:
    actor_id: int
    kind: Literal["close_arm"] = "close_arm"


type FinanceAction = (
    SeekPortfolio | AnswerPortfolio | OpenFacility | DrawAdvance | RepayAdvance | OpenArm | CloseArm
)

FINANCE_ACTION_TYPES: Final[dict[str, type[FinanceAction]]] = {
    "seek_portfolio": SeekPortfolio,
    "answer_portfolio": AnswerPortfolio,
    "open_facility": OpenFacility,
    "draw_advance": DrawAdvance,
    "repay_advance": RepayAdvance,
    "open_arm": OpenArm,
    "close_arm": CloseArm,
}


def _with(state: GameState, fs: FinanceState) -> GameState:
    return replace(state, finance=fs)


def _entry(
    state: GameState, firm: int, memo: str, debit: str, credit: str, amount: int
) -> LedgerEntry:
    return LedgerEntry(
        turn=state.turn,
        firm_id=firm,
        memo=memo,
        lines=(LedgerLine(debit, amount), LedgerLine(credit, -amount)),
    )


def apply_finance_action(
    state: GameState,
    action: FinanceAction,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
    balances: LedgerBalances,
) -> Outcome:
    firm = acting_entity(state, action.actor_id)
    require_mp(state, firm, action.actor_id)
    match action:
        case SeekPortfolio():
            return _seek(state, firm, action, rng, balance, data)
        case AnswerPortfolio():
            return _answer(state, firm, action, balance)
        case OpenFacility():
            return _open_facility(state, firm, balance)
        case DrawAdvance():
            return _draw(state, firm, action, balance)
        case RepayAdvance():
            return _repay(state, firm, action)
        case OpenArm():
            return _open_arm(state, firm, action, balance, data, balances)
        case CloseArm():
            return _close_arm(state, firm)


# --- portfolios ------------------------------------------------------------------------------


def _seek(
    state: GameState, firm: int, a: SeekPortfolio, rng: RngFactory, b: Balance, data: GameData
) -> Outcome:
    fs = state.finance
    if any(o.firm_id == firm and o.jurisdiction == a.jurisdiction for o in fs.offers):
        raise FinanceActionError("a portfolio offer for that jurisdiction is already open")
    if any(
        p.firm_id == firm and p.jurisdiction == a.jurisdiction and p.is_open for p in fs.portfolios
    ):
        raise FinanceActionError("the firm already has a portfolio deal there")
    offer = pf.draw_offer(state, firm, a.jurisdiction, rng, b.finance, data, fs.next_id, b)
    if offer is None:
        raise FinanceActionError(
            "no funder offers a portfolio there now (the rules, the funders, or too few open "
            f"contingency cases without funding: {b.finance.portfolio.min_cases} needed)"
        )
    fs = replace(fs, offers=(*fs.offers, offer), next_id=fs.next_id + 1)
    log = inbox_item(
        state.turn,
        firm,
        "portfolio_offer",
        link_kind=FINANCE_LINK,
        funder=offer.funder,
        cases=len(offer.matter_ids),
    )
    return Outcome(_with(state, fs), (), (log,))


def _answer(state: GameState, firm: int, a: AnswerPortfolio, b: Balance) -> Outcome:
    fs = state.finance
    offer = next((o for o in fs.offers if o.id == a.offer_id and o.firm_id == firm), None)
    if offer is None:
        raise FinanceActionError("no such portfolio offer")
    offers = tuple(o for o in fs.offers if o.id != offer.id)
    if not a.accept:
        return Outcome(_with(state, replace(fs, offers=offers)), (), ())
    open_ids = {
        e.matter_id
        for e in state.billing.engagements
        if not e.closed and e.funded_turn is None and e.portfolio_id is None
    }
    cases = tuple(m for m in offer.matter_ids if m in open_ids)
    window = state.turn + b.finance.portfolio.window_months
    p = Portfolio(
        id=offer.id,
        firm_id=firm,
        jurisdiction=offer.jurisdiction,
        funder=offer.funder,
        funded_bp=offer.funded_bp,
        return_bp=offer.return_bp,
        share_bp=offer.share_bp,
        signed_turn=state.turn,
        window_end_turn=window,
    )
    state, p, entries = join_cases(state, p, cases, b)
    fs = state.finance
    fs = replace(fs, offers=offers, portfolios=(*fs.portfolios, p))
    log = inbox_item(
        state.turn,
        firm,
        "portfolio_signed",
        link_kind=FINANCE_LINK,
        funder=offer.funder,
        cases=len(p.matter_ids),
    )
    return Outcome(_with(state, fs), entries, (log,))


def join_cases(
    state: GameState, p: Portfolio, matter_ids: tuple[int, ...], b: Balance
) -> tuple[GameState, Portfolio, tuple[LedgerEntry, ...]]:
    """Cases join a portfolio: each is marked, and its WIP to date is advanced at once (2800),
    within the funder's budget for the case (`pf.budget_cents`)."""
    if not matter_ids:
        return state, p, ()
    from ptk.sim.geo.cities import client_office_id

    joining = set(matter_ids)
    entries: list[LedgerEntry] = []
    engagements = []
    advanced = 0
    for e in state.billing.engagements:
        if e.matter_id in joining:
            adv = pf.capped_advance(
                advance_cents(e.wip_cents, p.funded_bp), e.advances_cents, case_budget(state, e, b)
            )
            e = replace(
                e,
                funded_bp=p.funded_bp,
                advances_cents=e.advances_cents + adv,
                funded_turn=state.turn,
                portfolio_id=p.id,
            )
            if adv > 0:
                office = (
                    client_office_id(state, p.firm_id, state.market.client(e.client_id)) or None
                )
                entries.append(
                    LedgerEntry(
                        turn=state.turn,
                        firm_id=p.firm_id,
                        memo=bk.FUNDING,
                        lines=(
                            LedgerLine(CASH, adv, practice=e.practice, office_id=office),
                            LedgerLine(
                                FUNDER_ADVANCES, -adv, practice=e.practice, office_id=office
                            ),
                        ),
                    )
                )
            advanced += adv
        engagements.append(e)
    p = replace(
        p,
        matter_ids=tuple(sorted({*p.matter_ids, *matter_ids})),
        advanced_cents=p.advanced_cents + advanced,
    )
    state = replace(state, billing=replace(state.billing, engagements=tuple(engagements)))
    return state, p, tuple(entries)


def case_budget(state: GameState, e: Engagement, b: Balance) -> int:
    """A portfolio funder's budget for one case (ADR PT-0028 2): by its claim."""
    m = state.market.matter(e.matter_id)
    stakes = m.stakes_cents if m is not None else 0
    full = pf.budget_cents(stakes, e.share_bp, b.billing.recovery_bp, b.finance.portfolio.budget_bp)
    from ptk.sim.cases.funders import portfolio_budget  # PT-M30a: by the funder's screen

    return portfolio_budget(state, e.matter_id, full, b)


# --- facilities ------------------------------------------------------------------------------


def _open_facility(state: GameState, firm: int, b: Balance) -> Outcome:
    fs = state.finance
    if fs.facility_of(firm) is not None:
        raise FinanceActionError("the firm already has a facility")
    cfg = b.finance.facility
    limit = pct_of(fc.trailing_fees_cents(state.billing, firm), cfg.limit_of_revenue_bp)
    if limit <= 0:
        raise FinanceActionError("a lender needs a year of fees to set a limit")
    f = Facility(
        id=fs.next_id,
        firm_id=firm,
        opened_turn=state.turn,
        limit_cents=limit,
        receivables_bp=cfg.receivables_bp,
        wip_bp=cfg.wip_bp,
        spread_bp=cfg.spread_bp,
    )
    fs = replace(fs, facilities=(*fs.facilities, f), next_id=fs.next_id + 1)
    return Outcome(_with(state, fs), (), ())


def _replace_facility(fs: FinanceState, f: Facility) -> FinanceState:
    return replace(fs, facilities=tuple(f if x.id == f.id else x for x in fs.facilities))


def _draw(state: GameState, firm: int, a: DrawAdvance, b: Balance) -> Outcome:
    f = state.finance.facility_of(firm)
    if f is None:
        raise FinanceActionError("the firm has no facility")
    if a.amount_cents <= 0:
        raise FinanceActionError("draw a positive amount")
    c = fc.collateral(state.billing, firm, state.turn, b.finance.facility)
    room = fc.available_cents(f, c) - f.drawn_cents
    if a.amount_cents > room:
        raise FinanceActionError(f"the base allows {max(0, room)} cents more")
    f = replace(f, drawn_cents=f.drawn_cents + a.amount_cents)
    entry = _entry(
        state, firm, "Advance against WIP and receivables", CASH, MONETISATION, a.amount_cents
    )
    return Outcome(_with(state, _replace_facility(state.finance, f)), (entry,), ())


def _repay(state: GameState, firm: int, a: RepayAdvance) -> Outcome:
    f = state.finance.facility_of(firm)
    if f is None:
        raise FinanceActionError("the firm has no facility")
    if a.amount_cents < 0 or a.amount_cents > f.drawn_cents:
        raise FinanceActionError(f"repay between 0 and {f.drawn_cents} cents")
    drawn = f.drawn_cents - a.amount_cents
    status = "closed" if a.close and drawn == 0 else f.status
    if a.close and drawn != 0:
        raise FinanceActionError("a facility closes only once nothing is drawn")
    f = replace(f, drawn_cents=drawn, status=status)
    entries: tuple[LedgerEntry, ...] = ()
    if a.amount_cents > 0:
        entries = (_entry(state, firm, "Advance repaid", MONETISATION, CASH, a.amount_cents),)
    return Outcome(_with(state, _replace_facility(state.finance, f)), entries, ())


# --- an owned arm ----------------------------------------------------------------------------


def _open_arm(
    state: GameState, firm: int, a: OpenArm, b: Balance, data: GameData, balances: LedgerBalances
) -> Outcome:
    fs = state.finance
    if fs.arm_of(firm) is not None:
        raise FinanceActionError("the firm already has a funding arm")
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    entity = am.holding_entity(state, data, firm, ym)
    if entity is None:
        raise FinanceActionError(
            "an arm needs an active ABS or company in a bar that allows one (England and Wales "
            "from 2012, Arizona from 2021, Australia)"
        )
    cfg = b.finance.arm
    capital = -reported(balances, firm, PARTNERS_CAPITAL) - reported(balances, firm, SHARE_CAPITAL)
    cap = pct_of(max(0, capital), cfg.max_commit_of_capital_bp)
    if a.commitment_cents < cfg.min_commit_cents or a.commitment_cents > cap:
        raise FinanceActionError(f"commit between {cfg.min_commit_cents} and {cap} cents")
    arm = Arm(
        id=fs.next_id,
        firm_id=firm,
        entity_id=entity.id,
        opened_turn=state.turn,
        commitment_cents=a.commitment_cents,
    )
    fs = replace(fs, arms=(*fs.arms, arm), next_id=fs.next_id + 1)
    return Outcome(_with(state, fs), (), ())


def _close_arm(state: GameState, firm: int) -> Outcome:
    fs = state.finance
    arm = fs.arm_of(firm)
    if arm is None:
        raise FinanceActionError("the firm has no funding arm")
    arms = tuple(replace(x, closed_turn=state.turn) if x.id == arm.id else x for x in fs.arms)
    return Outcome(_with(state, replace(fs, arms=arms)), (), ())
