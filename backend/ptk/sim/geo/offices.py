"""Offices as leases, their monthly postings and each office's P&L (PT-M11; spec 8.8).

Ported from backend/tst/sim/geo/offices.py @ 718997f0 (Tech Startup Tycoon); changed: who
works where is a person's city (`ptk.sim.geo.cities`), not units' offices; a lease is
recognised at signing (right-of-use asset 1510 against lease liability 2500, the term's rent
undiscounted) and each month's rent pays the liability (2500 / cash) and expenses the asset
(6000 / 1510); fit-out is capitalised (1500) and amortised straight-line over the term (6050);
a lease renews itself at the end of its term; breaking one costs `close_penalty_months` of
rent; England and Wales offices pay compulsory indemnity insurance (6300). TST's crowding and
flexible seats have no counterpart. Every line names its office (the ledger's office
dimension), so each office's P&L sums to the firm's (`office_pnl`).

PT-M19 (ADR PT-0021 §5-6): an office abroad signs its lease in its own currency. The city's rent
(2005 dollars) is the local rent at 2005's average rate; the fit-out is paid in dollars and
capitalised in local currency at the signing month's rate; rent paid from the firm's dollar
cash and the head office balances each currency (`LeaseMoney`, `ptk.sim.geo.local`). A dollar
office's lease is the pre-PT-M19 lease to the cent.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from fractions import Fraction

from simcore.kernel.calendar import turn_to_ym
from simcore.kernel.currency import from_reporting
from simcore.kernel.money import Cents, round_half_even

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo import formulas as gf
from ptk.sim.geo.cities import person_office_id
from ptk.sim.geo.jurisdictions import office_currency
from ptk.sim.geo.local import with_head_office
from ptk.sim.geo.models import HOME_OFFICE_ID, Office, with_office
from ptk.sim.ledger import (
    CASH,
    DEPRECIATION,
    INSURANCE,
    LEASES,
    PPE,
    RENT,
    REPORTING,
    RIGHT_OF_USE,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    line_office,
    reported,
    reporting_value,
)
from ptk.sim.state import GameState

PNL_TYPES = frozenset({"income", "expense"})


@dataclass(frozen=True, slots=True)
class LeaseMoney:
    """An office's lease in its own currency (ADR PT-0021 §5-6): the monthly rent and the
    fit-out in local minor units, and this month's and the signing month's average rates (US
    dollars per unit). In dollars every amount is the office's own (`rent_cents`,
    `fit_out_cents`) and every rate 1: the pre-PT-M19 lease to the cent."""

    currency: str
    rent: int
    fit_out: int
    rate: Fraction  # this month's average
    signing_rate: Fraction  # the lease's signing month's average (the fit-out's)
    scale: Fraction = Fraction(1)  # US cents per minor unit at a rate of 1 (100 for the yen)

    def dollars(self, amount: int, rate: Fraction | None = None) -> Cents:
        if self.currency == REPORTING:
            return amount
        r = self.rate if rate is None else rate
        exact = amount * r * self.scale
        return round_half_even(exact.numerator, exact.denominator)


def lease_money(state: GameState, data: GameData, office: Office) -> LeaseMoney:
    code = office_currency(data, office)
    if code == REPORTING:
        one = Fraction(1)
        return LeaseMoney(code, office.rent_cents, office.fit_out_cents, one, one)
    start = state.save_meta.start_ym
    base = data.fx.base(code)
    opened = turn_to_ym(office.opened_turn, start)
    signing = data.fx.average(code, opened)
    rent = from_reporting(data.fx.table, {code: base}, code, office.rent_cents)
    fit_out = from_reporting(data.fx.table, {code: signing}, code, office.fit_out_cents)
    now = data.fx.average(code, turn_to_ym(state.turn, start))
    return LeaseMoney(code, rent, fit_out, now, signing, data.fx.table.scale(code))


def _line(
    account: str, amount: int, office: int, money: LeaseMoney, rate: Fraction | None = None
) -> LedgerLine:
    if money.currency == REPORTING:
        return LedgerLine(account, amount, office_id=office)
    return LedgerLine(
        account,
        amount,
        office_id=office,
        currency=money.currency,
        reporting=money.dollars(amount, rate),
    )


def _pair(
    debit: str,
    credit: str,
    amount: int,
    office: int,
    money: LeaseMoney,
    rate: Fraction | None = None,
) -> tuple[LedgerLine, LedgerLine]:
    """A local pair: both lines in the office's currency (at `rate`, default this month's)."""
    if money.currency == REPORTING:
        return (
            LedgerLine(debit, amount, office_id=office),
            LedgerLine(credit, -amount, office_id=office),
        )
    value = money.dollars(amount, rate)
    return (
        LedgerLine(debit, amount, office_id=office, currency=money.currency, reporting=value),
        LedgerLine(credit, -amount, office_id=office, currency=money.currency, reporting=-value),
    )


def _paid(
    account: str, amount: int, office: int, money: LeaseMoney, rate: Fraction | None = None
) -> tuple[LedgerLine, ...]:
    """A local debit paid from the firm's dollar cash (the head office balances it)."""
    debit = _line(account, amount, office, money, rate)
    if money.currency == REPORTING:
        return (debit, LedgerLine(CASH, -amount, office_id=office))
    return (debit, LedgerLine(CASH, -reporting_value(debit), office_id=office))


def _entry(office: Office, turn: int, memo: str, lines: list[LedgerLine]) -> LedgerEntry:
    return LedgerEntry(turn=turn, firm_id=office.firm_id, memo=memo, lines=with_head_office(lines))


def signing_entries(office: Office, turn: int, money: LeaseMoney) -> tuple[LedgerEntry, ...]:
    """A lease's signing: the liability and its asset; the fit-out paid and capitalised."""
    liability = gf.lease_liability_cents(money.rent, office.term_months)
    lines = list(_pair(RIGHT_OF_USE, LEASES, liability, office.id, money))
    if money.fit_out:
        lines += _paid(PPE, money.fit_out, office.id, money, money.signing_rate)
    return (_entry(office, turn, f"Office lease signed and fitted out: office {office.id}", lines),)


def month_entries(office: Office, turn: int, money: LeaseMoney) -> tuple[LedgerEntry, ...]:
    """A month of the lease: rent paid (the liability falls), rent expensed (the asset falls),
    the fit-out's amortisation."""
    k = office.lease_month(turn)
    if k < 0 or k >= office.term_months:
        return ()
    lines = [
        *_paid(LEASES, money.rent, office.id, money),
        *_pair(RENT, RIGHT_OF_USE, money.rent, office.id, money),
    ]
    if office.opened_turn == office.lease_start_turn:  # fit-out is the first term's only
        amort = gf.straight_line(money.fit_out, office.term_months, k)
        if amort:
            lines += _pair(DEPRECIATION, PPE, amort, office.id, money)
    return (_entry(office, turn, f"Office lease: rent and fit-out, office {office.id}", lines),)


def renewed(office: Office, turn: int, money: LeaseMoney) -> tuple[Office, tuple[LedgerEntry, ...]]:
    """At the term's end the lease renews for another term at the same rent."""
    if office.lease_month(turn) < office.term_months:
        return office, ()
    new = replace(office, lease_start_turn=turn)
    liability = gf.lease_liability_cents(money.rent, new.term_months)
    lines = list(_pair(RIGHT_OF_USE, LEASES, liability, office.id, money))
    return new, (_entry(office, turn, f"Office lease renewed: office {office.id}", lines),)


def closing_entries(
    office: Office, turn: int, balance: Balance, money: LeaseMoney
) -> tuple[LedgerEntry, ...]:
    """Breaking the lease: the penalty, the rest of the liability and asset derecognised, the
    fit-out's unamortised rest written off."""
    k = max(0, office.lease_month(turn))  # months already paid this term
    left = gf.lease_liability_cents(money.rent, max(0, office.term_months - k))
    lines: list[LedgerLine] = []
    penalty = gf.close_penalty_cents(money.rent, balance.geo)
    if penalty:
        lines += _paid(RENT, penalty, office.id, money)
    if left:
        lines += _pair(LEASES, RIGHT_OF_USE, left, office.id, money)
    if office.opened_turn == office.lease_start_turn and money.fit_out:
        rest = money.fit_out - gf.amortised_cents(money.fit_out, office.term_months, k)
        if rest:
            lines += _pair(DEPRECIATION, PPE, rest, office.id, money)
    if not lines:
        return ()
    return (_entry(office, turn, f"Office closed: office {office.id}", lines),)


def office_lawyers(state: GameState, firm_id: int, office_id: int, data: GameData) -> int:
    return sum(
        1
        for e in state.staff(firm_id)
        if data.role((p := state.person(e.person_id)).role).kind == "lawyer"
        and person_office_id(state, firm_id, p) == office_id
    )


def insurance_entry(state: GameState, office: Office, data: GameData) -> tuple[LedgerEntry, ...]:
    """Compulsory indemnity insurance where the office's jurisdiction requires it (England and
    Wales: spec 11.1): a twelfth of max(minimum premium, lawyers x premium a lawyer)."""
    from ptk.sim.geo.jurisdictions import office_bar  # PT-M19d: the bar it chose

    rules = data.geo.rules(office_bar(data, office))
    if rules is None or not rules.insurance.compulsory:
        return ()
    ins = rules.insurance
    lawyers = office_lawyers(state, office.firm_id, office.id, data)
    year = max(ins.min_premium_cents, lawyers * ins.premium_per_lawyer_cents)
    month = year // 12  # tunable-exempt: months in a year
    if month <= 0:
        return ()
    return (
        LedgerEntry(
            turn=state.turn,
            firm_id=office.firm_id,
            memo=f"Professional indemnity insurance: office {office.id}",
            lines=(
                LedgerLine(INSURANCE, month, office_id=office.id),
                LedgerLine(CASH, -month, office_id=office.id),
            ),
        ),
    )


def office_costs(
    state: GameState, balance: Balance, data: GameData
) -> tuple[GameState, tuple[LedgerEntry, ...]]:
    """Phase 6: every open office's lease month (renewing a lease at its term's end) and its
    insurance."""
    entries: list[LedgerEntry] = []
    geo = state.geo
    for office in [o for o in geo.offices if o.is_open]:
        money = lease_money(state, data, office)
        office, renewal = renewed(office, state.turn, money)
        if renewal:
            geo = with_office(geo, office)
            entries.extend(renewal)
        entries.extend(month_entries(office, state.turn, money))
        if not balance.risk.enabled:  # PT-M15: the firm's policy covers it (ptk.sim.risk)
            entries.extend(insurance_entry(state, office, data))
    return replace(state, geo=geo), tuple(entries)


def office_pnl(entries: Iterable[LedgerEntry], firm_id: int, data: GameData) -> dict[int, Cents]:
    """Each office's profit (income less expenses) from a month's entries: a line with no
    office is the home office's. The offices' profits sum to the firm's."""
    types = {a.code: a.type for a in data.accounts}
    out: dict[int, Cents] = {}
    for e in entries:
        if e.firm_id != firm_id:
            continue
        for line in e.lines:
            if types.get(line.account) in PNL_TYPES:
                oid = line_office(line)
                oid = HOME_OFFICE_ID if oid is None else oid
                out[oid] = out.get(oid, 0) - reporting_value(line)
    return out


def firm_profit(entries: Iterable[LedgerEntry], firm_id: int, data: GameData) -> Cents:
    types = {a.code: a.type for a in data.accounts}
    return -sum(
        reporting_value(line)
        for e in entries
        if e.firm_id == firm_id
        for line in e.lines
        if types.get(line.account) in PNL_TYPES
    )


def lease_liability(balances: LedgerBalances, firm_id: int) -> Cents:
    """The firm's lease liabilities outstanding (a credit balance, shown positive)."""
    return -reported(balances, firm_id, LEASES)
