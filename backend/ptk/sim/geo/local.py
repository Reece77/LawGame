"""Offices' books in their own currency (PT-M19; ADR PT-0021 §4-6).

The engine computes in US dollars. An office abroad keeps its income and expenses in its own
currency, and its lease in it from the start (`ptk.sim.geo.offices`); the treasury (cash,
receivables, WIP, the revolver, partners' accounts) stays in dollars. `localise` rewrites a
posted entry's dollar income and expense lines that name an office abroad into that office's
currency at the month's average rate (half to even, once), each keeping its dollar amount as its
reporting value, so every engine read (`ptk.sim.ledger.reported`) is unchanged to the cent.
`with_head_office` balances each currency of a mixed entry through the head office account:
the local lines against a local head-office line, the dollar lines against a dollar one.

A firm with no office abroad posts every entry unchanged (the US-only firm is the pre-PT-M19
firm to the cent).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from fractions import Fraction
from typing import Final

from simcore.kernel.calendar import turn_to_ym
from simcore.kernel.currency import from_reporting, to_reporting
from simcore.kernel.ledger import LedgerLine as CoreLine
from simcore.kernel.money import Cents

from ptk.sim.data_models import GameData
from ptk.sim.geo.jurisdictions import city_currency, office_currency
from ptk.sim.geo.models import Office
from ptk.sim.ledger import (
    HEAD_OFFICE,
    REPORTING,
    LedgerEntry,
    LedgerLine,
    line_office,
    line_practice,
    reporting_value,
)
from ptk.sim.state import GameState

LOCAL_TYPES: Final = frozenset({"income", "expense"})

type YM = tuple[int, int]


def foreign_offices(state: GameState, data: GameData) -> dict[tuple[int, int], str]:
    """(firm, office id) -> currency for every office (open or closed) not in dollars."""
    out: dict[tuple[int, int], str] = {}
    for office in state.geo.offices:
        code = office_currency(data, office)
        if code != REPORTING:
            out[(office.firm_id, office.id)] = code
    return out


def month_of(state: GameState) -> YM:
    return turn_to_ym(state.turn, state.save_meta.start_ym)


def local_amount(data: GameData, code: str, ym: YM, cents: Cents) -> int:
    """A dollar amount in `code`'s minor units at the month's average rate."""
    return from_reporting(data.fx.table, {code: data.fx.average(code, ym)}, code, cents)


def dollars(data: GameData, code: str, rate: Fraction, amount: int) -> Cents:
    """`amount` minor units of `code` in US cents at `rate` (US dollars per unit)."""
    return to_reporting(data.fx.table, {code: rate}, code, amount)


def with_head_office(lines: Iterable[CoreLine]) -> tuple[CoreLine, ...]:
    """`lines` with head-office lines added so each currency balances: for each (currency,
    office) of the foreign lines, a local head-office line taking the opposite of their sum (and
    of their reporting value) and a dollar one taking their reporting value."""
    out = list(lines)
    groups: dict[tuple[str, int | None], list[int]] = {}
    for line in out:
        if line.currency != REPORTING:
            g = groups.setdefault((line.currency, line_office(line)), [0, 0])
            g[0] += line.amount
            g[1] += reporting_value(line)
    for (code, office), (amount, value) in sorted(
        groups.items(), key=lambda kv: (kv[0][0], -1 if kv[0][1] is None else kv[0][1])
    ):
        if amount or value:
            out.append(
                LedgerLine(HEAD_OFFICE, -amount, office_id=office, currency=code, reporting=-value)
            )
            out.append(LedgerLine(HEAD_OFFICE, value, office_id=office))
    return tuple(out)


def localise(
    state: GameState, data: GameData, entries: Iterable[LedgerEntry]
) -> tuple[LedgerEntry, ...]:
    """The entries with each dollar income or expense line of an office abroad in its currency
    at the month's average rate (module docstring). Entries with no such line are unchanged
    (the same objects)."""
    entries = tuple(entries)
    abroad = foreign_offices(state, data)
    if not abroad:
        return entries
    types = _types(data)
    ym = month_of(state)
    out: list[LedgerEntry] = []
    for entry in entries:
        lines: list[CoreLine] = []
        changed = False
        for line in entry.lines:
            office = line_office(line)
            code = None if office is None else abroad.get((entry.entity_id, office))
            if (
                code is not None
                and line.currency == REPORTING
                and types.get(line.account) in LOCAL_TYPES
            ):
                lines.append(
                    LedgerLine(
                        line.account,
                        local_amount(data, code, ym, line.amount),
                        line_practice(line),
                        office,
                        currency=code,
                        reporting=line.amount,
                    )
                )
                changed = True
            else:
                lines.append(line)
        if not changed:
            out.append(entry)
            continue
        out.append(
            LedgerEntry(
                turn=entry.turn,
                firm_id=entry.entity_id,
                memo=entry.memo,
                lines=with_head_office(lines),
            )
        )
    return tuple(out)


_TYPES: dict[int, tuple[object, Mapping[str, str]]] = {}  # id -> (accounts, types)


def _types(data: GameData) -> Mapping[str, str]:
    hit = _TYPES.get(id(data.accounts))
    if hit is None or hit[0] is not data.accounts:
        hit = _TYPES[id(data.accounts)] = (data.accounts, {a.code: a.type for a in data.accounts})
    return hit[1]


def city_rate_index(data: GameData, city: str, ym: YM) -> float:
    """A city's local prices' dollar value this month over 2005's (1.0 in dollars)."""
    code = city_currency(data, city)
    if code == REPORTING:
        return 1.0
    return float(data.fx.index(code, ym))


def office_rate_index(data: GameData, office: Office | None, ym: YM) -> float:
    """A local price's dollar value this month over 2005's (1.0 in dollars): cities' rates and
    rents are 2005 dollars, set in local currency at 2005's average (ADR PT-0021 §6)."""
    code = office_currency(data, office)
    if code == REPORTING:
        return 1.0
    return float(data.fx.index(code, ym))
