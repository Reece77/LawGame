"""Conversion: a firm, or its offices in an allowing bar, becomes a company (PT-M24 sub-task 2;
ADR PT-0026 8-11).

1. **The proposal** (the managing partner, energy `capital_convert`): the route (`abs`,
   `company`, `mso`) and the bar must be allowed on the date (`ptk.sim.capital.rules`). It
   opens a partners' vote of kind `conversion` carrying its terms (threshold, utilities,
   licence), counted in phase 1 like every other vote.
2. **Passed:** the entity is formed and licensed after the bar's `licence_months` (a company
   from the next January after that, so a firm year is never split); the licence's cost is a
   professional fee.
3. **Effective** (phase 1 of its first month): the entity issues its shares. An ABS's and an
   MSO's are the partnership's. A company's go to its equity partners in proportion to their
   capital, which becomes share capital (3000 to 3300); a positive current account is paid out
   in cash, an overdrawn one is set against their share capital; capital instalments stop; each
   equity partner becomes a shareholder-employee on a salary (`company_salary_bp` of their
   comp).
4. **A company's year** (`ptk.sim.capital.phase`): salaries monthly (5030); in December,
   dividends of `payout_bp` of the year's profit after tax to every holder by shares, and each
   partner's comp becomes salary plus dividend (what flight compares with an offer).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Literal

from simcore.hiring.actions import acting_entity, spend_energy

from ptk.sim.capital.models import Entity, Holding, Route, with_entity, with_holding
from ptk.sim.capital.rules import jurisdiction_of_bar, refusal, rule_on
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.ledger import (
    CASH,
    PARTNER_CURRENT,
    PARTNERS_CAPITAL,
    PROFESSIONAL_FEES,
    SHARE_CAPITAL,
    LedgerEntry,
)
from ptk.sim.log import LinkKind, LogItem, inbox_item
from ptk.sim.ownership import VoteKindSpec, register_vote_kind
from ptk.sim.partnership.common import put, require_mp, ym
from ptk.sim.partnership.governance import open_vote
from ptk.sim.partnership.models import FirmPartnership, Partner, Vote, with_partner
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState

FINANCE: LinkKind = "finance"
MONTHS = 12  # tunable-exempt: months in a year


@dataclass(frozen=True, slots=True)
class ProposeConversion:
    actor_id: int
    route: Route
    bar: str
    kind: Literal["capital_convert"] = "capital_convert"


def _entry(turn: int, firm: int, memo: str, debit: str, credit: str, cents: int) -> LedgerEntry:
    return LedgerEntry.transfer(
        turn=turn, firm_id=firm, memo=memo, debit=debit, credit=credit, amount=cents
    )


def propose(state: GameState, a: ProposeConversion, balance: Balance, data: GameData) -> Outcome:
    firm = acting_entity(state, a.actor_id)
    require_mp(state, firm, a.actor_id)
    now = ym(state)
    why = refusal(state, data, firm, a.route, a.bar, now)
    if why is not None:
        raise InvalidActionError(why)
    rule = rule_on(data, a.bar, now)
    cfg = balance.capital.conversion
    state = spend_energy(
        state, a.actor_id, "capital_convert", balance.energy.cost["capital_convert"]
    )
    state, vote = open_vote(
        state,
        firm,
        "conversion",
        None,
        {
            "route": a.route,
            "bar": a.bar,
            "jurisdiction": jurisdiction_of_bar(data, a.bar),
            "threshold_bp": cfg.vote_bp,
            "u_base": cfg.utility_base,
            "u_confidence": cfg.confidence_weight,
            "u_retire_years": cfg.near_retirement_years,
            "u_retire": cfg.near_retirement_bonus,
            "licence_months": rule.licence_months if rule is not None and a.route != "mso" else 0,
            "licence_cents": rule.licence_cents if rule is not None and a.route != "mso" else 0,
            "shares": cfg.shares_issued,
        },
    )
    log = inbox_item(
        state.turn,
        firm,
        "capital_vote_opened",
        link_kind=FINANCE,
        title=conversion_title(state, vote),
    )
    return Outcome(state, (), (log,))


# --- the registered vote kind (ADR PT-0026 5) ----------------------------------------------


def _int(vote: Vote, name: str) -> int:
    value = vote.param(name)
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def _float(vote: Vote, name: str) -> float:
    value = vote.param(name)
    return float(value) if isinstance(value, int | float) and not isinstance(value, bool) else 0.0


def _threshold(fp: FirmPartnership, params: Any) -> int:
    value = params.get("threshold_bp")
    return value if isinstance(value, int) else fp.agreement.terms_bp


def _utility(state: GameState, fp: FirmPartnership, vote: Vote, p: Partner) -> float:
    """Keen if confident in the managing partner; keener near retirement (shares to sell)."""
    u = _float(vote, "u_base") + _float(vote, "u_confidence") * (p.confidence - 50) / 50
    age = state.person(p.person_id).age(state.turn)
    if age + _int(vote, "u_retire_years") >= fp.agreement.retirement_age:
        u += _float(vote, "u_retire")
    return u


def conversion_title(state: GameState, vote: Vote) -> str:
    route = str(vote.param("route"))
    words = {"abs": "an ABS", "company": "a company", "mso": "a management-services company"}
    return f"convert to {words.get(route, route)} ({vote.param('bar')})"


def _effect(state: GameState, vote: Vote) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    route = str(vote.param("route"))
    bar = str(vote.param("bar"))
    firm = vote.firm_id
    months = _int(vote, "licence_months")
    effective = state.turn + months
    if route == "company":
        m = ym(state, effective)[1]
        effective += (MONTHS + 1 - m) % MONTHS  # the next January (this one if January)
    cs = state.capital
    entity = Entity(
        id=cs.next_id,
        firm_id=firm,
        route=route,  # type: ignore[arg-type]
        bar=bar,
        jurisdiction=str(vote.param("jurisdiction") or ""),
        proposed_turn=vote.opened_turn,
        effective_turn=effective,
        holdings=(Holding("firm", 0, _int(vote, "shares")),),
    )
    cs = replace(with_entity(cs, entity), next_id=cs.next_id + 1)
    entries: list[LedgerEntry] = []
    fee = _int(vote, "licence_cents")
    if fee:
        entries.append(_entry(state.turn, firm, "Licence to convert", PROFESSIONAL_FEES, CASH, fee))
    log = inbox_item(
        state.turn,
        firm,
        "capital_converting",
        link_kind=FINANCE,
        title=conversion_title(state, vote),
        months=str(effective - state.turn),
    )
    return replace(state, capital=cs), entries, [log]


register_vote_kind(
    "conversion",
    VoteKindSpec(threshold=_threshold, utility=_utility, title=conversion_title, effect=_effect),
)


# --- effective -------------------------------------------------------------------------------


def take_effect(
    state: GameState, balance: Balance, data: GameData
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    """Phase 1: entities whose licence is due take effect."""
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    for e in state.capital.entities:
        if e.status != "licensing" or e.effective_turn > state.turn:
            continue
        e = replace(
            e, status="active", jurisdiction=e.jurisdiction or jurisdiction_of_bar(data, e.bar)
        )
        if e.route == "company":
            state, e, more = _to_company(state, e, balance)
            entries += more
        state = replace(state, capital=with_entity(state.capital, e))
        logs.append(
            inbox_item(state.turn, e.firm_id, "capital_converted", link_kind=FINANCE, route=e.route)
        )
    return state, entries, logs


def _to_company(
    state: GameState, e: Entity, balance: Balance
) -> tuple[GameState, Entity, list[LedgerEntry]]:
    cfg = balance.capital.conversion
    fp = state.partnership.of(e.firm_id)
    if fp is None:
        return state, e, []
    turn, firm = state.turn, e.firm_id
    entries: list[LedgerEntry] = []
    stakes: dict[int, int] = {}
    salaries: list[tuple[int, int]] = []
    converted: list[tuple[int, int, int]] = []
    for p in fp.partners:
        if not p.equity:
            continue
        cap, cur = p.capital_cents, p.current_cents
        paid_out = max(cur, 0)
        set_off = min(cap, max(-cur, 0))  # an overdraft beyond their capital stays owed
        if cap:
            memo = "Capital becomes share capital"
            entries.append(_entry(turn, firm, memo, PARTNERS_CAPITAL, SHARE_CAPITAL, cap))
        if paid_out:
            memo = "Current account paid on conversion"
            entries.append(_entry(turn, firm, memo, PARTNER_CURRENT, CASH, paid_out))
        if set_off:
            memo = "Overdrawn account set against share capital"
            entries.append(_entry(turn, firm, memo, SHARE_CAPITAL, PARTNER_CURRENT, set_off))
        stakes[p.person_id] = cap - set_off
        converted.append((p.person_id, paid_out, set_off))
        comp = max(p.comp_last_cents, p.budget_cents)
        salaries.append((p.person_id, comp * cfg.company_salary_bp // 10_000 // MONTHS))
        fp = with_partner(
            fp,
            replace(
                p,
                capital_cents=0,
                current_cents=cur - paid_out + set_off,
                capital_required_cents=0,
                capital_instalment_cents=0,
                drawn_ytd_cents=0,
            ),
        )
    total = sum(stakes.values())
    weights = stakes if total > 0 else {p.person_id: 1 for p in fp.equity_partners}
    wsum = sum(weights.values()) or 1
    shares = e.total_shares
    people = sorted(weights)
    if people:  # the firm's founding block becomes the partners'
        e = with_holding(e, Holding("firm", 0, 0))
    given = 0
    for i, pid in enumerate(people):
        n = shares - given if i == len(people) - 1 else shares * weights[pid] // wsum
        given += n
        e = with_holding(e, Holding("person", pid, n))
    e = replace(
        e,
        salaries=tuple(sorted(salaries)),
        converted=tuple(sorted(converted)),
        nominal_cents=total,
        good_leaver_bp=cfg.good_leaver_bp,
        bad_leaver_bp=cfg.bad_leaver_bp,
    )
    state = put(state, fp)
    return state, e, entries


CAPITAL_ACTION_TYPES: dict[str, type[Any]] = {"capital_convert": ProposeConversion}
