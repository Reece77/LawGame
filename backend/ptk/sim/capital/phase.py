"""Capital's monthly steps (PT-M24; ADR PT-0026 8-11), called from `ptk.sim.turn`.

- **Phase 1** (`phase_one`): licensed entities take effect (`conversion.take_effect`); every
  active entity's cached facts are refreshed (the cities it holds, its corporation tax rate,
  the founder's income tax rate), so the hook can read them without the data.
- **Phase 6** (`phase_six`): a company's shareholder-employees are paid their salaries (5030);
  an equity partner admitted after conversion is put on salary, a departed one comes off it.
- **Month end** (`month_end`, after the offices' local tax): each entity's month of fees and
  profit is recorded; a company pays corporation tax on its home office's profit (6980); in
  December it pays dividends of `payout_bp` of the year's profit after tax to its holders by
  shares, and each partner's comp becomes their salary and dividend for the year.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace

from simcore.kernel.money import pct_of

from ptk.sim.capital import hook as _hook  # noqa: F401  (installs the ownership hook)
from ptk.sim.capital.conversion import take_effect
from ptk.sim.capital.models import Entity, with_entity, with_month, with_paid
from ptk.sim.capital.rules import entity_offices
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.local import month_of
from ptk.sim.geo.models import HOME_OFFICE_ID
from ptk.sim.geo.offices import office_pnl
from ptk.sim.ledger import (
    CASH,
    LOCAL_TAX,
    SHAREHOLDER_SALARIES,
    UNDISTRIBUTED_PROFIT,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    line_office,
    reported,
    reporting_value,
)
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.partnership.common import put
from ptk.sim.partnership.models import with_partner
from ptk.sim.state import GameState

MONTHS = 12  # tunable-exempt: months in a year
DECEMBER = 12  # tunable-exempt
BP = 10_000  # tunable-exempt: basis points in one


def _active(state: GameState) -> tuple[Entity, ...]:
    return tuple(e for e in state.capital.entities if e.active)


def phase_one(
    state: GameState, balance: Balance, data: GameData
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    if not state.capital.entities:
        return state, [], []
    state, entries, logs = take_effect(state, balance, data)
    return refresh(state, balance, data), entries, logs


def refresh(state: GameState, balance: Balance, data: GameData) -> GameState:
    ym = month_of(state)
    income_bp = round(balance.founder_life.personal.tax_rate * BP)
    cs = state.capital
    for e in _active(state):
        offices = entity_offices(state, data, e)
        cities = () if offices is None else tuple(sorted({o.city for o in offices}))
        tax = 0 if e.route == "mso" else balance.capital.tax_bp(e.jurisdiction, ym) or 0
        if (cities, tax, income_bp) != (e.cities, e.tax_bp, e.income_tax_bp):
            cs = with_entity(cs, replace(e, cities=cities, tax_bp=tax, income_tax_bp=income_bp))
    return replace(state, capital=cs)


def _salary_list(state: GameState, e: Entity, balance: Balance) -> tuple[tuple[int, int], ...]:
    fp = state.partnership.of(e.firm_id)
    if fp is None:
        return ()
    bp = balance.capital.conversion.company_salary_bp
    out: list[tuple[int, int]] = []
    for p in fp.equity_partners:
        cents = e.salary(p.person_id)
        if not cents:
            cents = max(p.comp_last_cents, p.budget_cents) * bp // BP // MONTHS
        out.append((p.person_id, cents))
    return tuple(sorted(out))


def phase_six(state: GameState, balance: Balance) -> tuple[GameState, list[LedgerEntry]]:
    entries: list[LedgerEntry] = []
    cs = state.capital
    for e in _active(state):
        if e.route != "company":
            continue
        e = replace(e, salaries=_salary_list(state, e, balance))
        for pid, cents in e.salaries:
            if cents <= 0:
                continue
            entries.append(
                LedgerEntry.transfer(
                    turn=state.turn,
                    firm_id=e.firm_id,
                    memo=f"Shareholder salary: person {pid}",
                    debit=SHAREHOLDER_SALARIES,
                    credit=CASH,
                    amount=cents,
                )
            )
            e = with_paid(e, pid, cents, 0)
        cs = with_entity(cs, e)
    return replace(state, capital=cs), entries


def _month_split(
    entries: Iterable[LedgerEntry], firm_id: int, data: GameData
) -> tuple[dict[int, int], dict[int, int]]:
    """Each office's fees (income lines) and profit (income less expenses) this month."""
    types = {a.code: a.type for a in data.accounts}
    fees: dict[int, int] = {}
    for e in entries:
        if e.firm_id != firm_id:
            continue
        for line in e.lines:
            if types.get(line.account) == "income":
                oid = line_office(line)
                oid = HOME_OFFICE_ID if oid is None else oid
                fees[oid] = fees.get(oid, 0) - reporting_value(line)
    return fees, office_pnl(entries, firm_id, data)


def month_end(
    state: GameState,
    entries: tuple[LedgerEntry, ...],
    balances: LedgerBalances,
    balance: Balance,
    data: GameData,
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    active = _active(state)
    if not active:
        return state, [], []
    out: list[LedgerEntry] = []
    logs: list[LogItem] = []
    december = month_of(state)[1] == DECEMBER
    for e in active:
        fees, profit = _month_split(entries, e.firm_id, data)
        held = entity_offices(state, data, e)
        ids = None if held is None else {o.id for o in held}
        revenue = sum(v for k, v in fees.items() if ids is None or k in ids)
        made = sum(v for k, v in profit.items() if ids is None or k in ids)
        if e.route == "company":
            home = profit.get(HOME_OFFICE_ID, 0)
            tax = pct_of(home, e.tax_bp) if home > 0 and e.tax_bp > 0 else 0
            if tax:
                out.append(
                    LedgerEntry(
                        turn=state.turn,
                        firm_id=e.firm_id,
                        memo="Corporation tax on profit",
                        lines=(LedgerLine(LOCAL_TAX, tax), LedgerLine(CASH, -tax)),
                    )
                )
                made -= tax
        e = with_month(e, revenue, made)
        if e.route == "company" and december:
            state, e, paid, log = _dividends(state, e, balances, balance)
            out += paid
            logs += log
        state = replace(state, capital=with_entity(state.capital, e))
    return state, out, logs


def _dividends(
    state: GameState, e: Entity, balances: LedgerBalances, balance: Balance
) -> tuple[GameState, Entity, list[LedgerEntry], list[LogItem]]:
    """December: a company's dividend, by shares, to its people (outside holders: sub-task 3);
    no more than its cash. Each partner's comp becomes the year's salary and dividend."""
    year = sum(e.profit[-MONTHS:])
    cash = reported(balances, e.firm_id, CASH)
    pool = min(pct_of(year, balance.capital.conversion.payout_bp), cash) if year > 0 else 0
    total = e.total_shares
    entries: list[LedgerEntry] = []
    got: dict[int, int] = {}
    if pool > 0 and total > 0:
        people = [h for h in e.holdings if h.kind == "person"]
        for h in people:
            cents = pool * h.shares // total
            if cents <= 0:
                continue
            got[h.holder_id] = cents
            entries.append(
                LedgerEntry.transfer(
                    turn=state.turn,
                    firm_id=e.firm_id,
                    memo=f"Dividend: person {h.holder_id}",
                    debit=UNDISTRIBUTED_PROFIT,
                    credit=CASH,
                    amount=cents,
                )
            )
            e = with_paid(e, h.holder_id, 0, cents)
    fp = state.partnership.of(e.firm_id)
    if fp is not None:
        for p in fp.equity_partners:
            comp = e.salary(p.person_id) * MONTHS + got.get(p.person_id, 0)
            fp = with_partner(fp, replace(p, comp_last_cents=comp, budget_cents=comp))
        state = put(state, fp)
    log = inbox_item(
        state.turn,
        e.firm_id,
        "capital_dividend",
        link_kind="finance",
        amount_cents=sum(got.values()),
    )
    return state, e, entries, [log]
