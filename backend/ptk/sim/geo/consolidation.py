"""The firm's monthly consolidation to US dollars (PT-M19; ADR PT-0021 §7; sim-core SC-0013).

Each month end (`fx_month`) rolls every firm's translation history: the change in the net assets
it holds in each foreign currency (its asset and liability balances in that currency, read from
the books) at the month's average rate is added to their historical value (`GeoState.fx`).
`consolidated` then shows a firm's books in dollars: dollar balances as they are, foreign
assets and liabilities at the month's closing rate, the foreign equity, income and expenses at
their history, and the translation reserve (closing value less history) on
`3900_translation_reserve` (sim-core's `consolidate`). The firm's books in dollars therefore
equal the translated office books plus the reserve, and every book sums to zero.

A firm with no foreign balances has no rows: its consolidation is its dollar books.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from typing import Final

from simcore.kernel.currency import Consolidated, TranslationHistory, consolidate, to_reporting
from simcore.kernel.money import Cents, pct_of

from ptk.sim.data_models import GameData
from ptk.sim.geo.jurisdictions import of_office, provider
from ptk.sim.geo.local import month_of
from ptk.sim.geo.offices import office_pnl
from ptk.sim.ledger import (
    CASH,
    CHART,
    FIRM_BOOK,
    FOREIGN,
    HEAD_OFFICE,
    LOCAL_TAX,
    REPORTING,
    TRANSLATION_RESERVE,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    books,
)
from ptk.sim.state import GameState

NET_ASSET_TYPES: Final = frozenset({"asset", "liability"})
PNL_TYPES: Final = frozenset({"income", "expense"})

type YM = tuple[int, int]


def _types(data: GameData) -> dict[str, str]:
    return {a.code: a.type for a in data.accounts}


def net_assets(
    balances: LedgerBalances, data: GameData, firm_id: int | None = None
) -> dict[tuple[int, str], int]:
    """(firm, foreign currency) -> its asset and liability balances in that currency."""
    types = _types(data)
    out: dict[tuple[int, str], int] = {}
    for (firm, account, currency), amount in balances.items():
        if currency in (REPORTING, FOREIGN) or (firm_id is not None and firm != firm_id):
            continue
        if types.get(account) in NET_ASSET_TYPES:
            out[(firm, currency)] = out.get((firm, currency), 0) + amount
    return out


def fx_month(state: GameState, balances: LedgerBalances, data: GameData) -> GameState:
    """Roll every firm's translation history over the month (module docstring)."""
    now = net_assets(balances, data)
    if not now and not state.geo.fx:
        return state
    ym = month_of(state)
    rows = {(f, c): (n, h) for f, c, n, h in state.geo.fx}
    for key in sorted(set(now) | set(rows)):
        native, hist = rows.get(key, (0, 0))
        moved = now.get(key, 0) - native
        if moved:
            code = key[1]
            hist += to_reporting(data.fx.table, {code: data.fx.average(code, ym)}, code, moved)
        rows[key] = (now.get(key, 0), hist)
    fx = tuple((f, c, n, h) for (f, c), (n, h) in sorted(rows.items()) if n or h)
    if fx == state.geo.fx:
        return state
    return replace(state, geo=replace(state.geo, fx=fx))


def history(state: GameState) -> TranslationHistory:
    return TranslationHistory(tuple((f, FIRM_BOOK.code, c, h) for f, c, _n, h in state.geo.fx))


def consolidated(
    state: GameState,
    balances: LedgerBalances,
    data: GameData,
    firm_id: int,
    ym: YM | None = None,
) -> Consolidated:
    """The firm's books in dollars at the month's closing rates (module docstring). `ym`
    defaults to the last month played."""
    if ym is None:
        ym = month_of(replace(state, turn=state.turn - 1))
    types = _types(data)
    return consolidate(
        CHART,
        data.fx.table,
        books(balances),
        firm_id,
        data.fx.closings(ym),
        history(state),
        lambda account: types.get(account) in NET_ASSET_TYPES,
        historical_account={FIRM_BOOK.code: HEAD_OFFICE},
        reserve_account={FIRM_BOOK.code: TRANSLATION_RESERVE},
    )


@dataclass(frozen=True, slots=True)
class FxLine:
    """The Finance screen's FX line for one firm (ADR PT-0021 §7)."""

    reserve_cents: Cents  # the translation reserve (positive: a gain on net assets abroad)
    net_assets_cents: dict[str, Cents]  # each foreign currency's net assets at the closing rate
    rates: dict[str, tuple[float, float]]  # currency -> (this month's average, a year before)


def fx_line(
    state: GameState, balances: LedgerBalances, data: GameData, firm_id: int
) -> FxLine | None:
    """The FX line, or None for a firm with nothing abroad."""
    if not any(f == firm_id for f, *_ in state.geo.fx) and not net_assets(balances, data, firm_id):
        return None
    ym = month_of(replace(state, turn=state.turn - 1))
    out = consolidated(state, balances, data, firm_id, ym)
    year_before = (ym[0] - 1, ym[1])
    codes = sorted({c for f, c, *_ in state.geo.fx if f == firm_id} | set(out.net_assets))
    return FxLine(
        reserve_cents=out.total_reserve,
        net_assets_cents=dict(out.net_assets),
        rates={
            c: (float(data.fx.average(c, ym)), float(data.fx.average(c, year_before)))
            for c in codes
        },
    )


def local_tax_entries(
    state: GameState, entries: Iterable[LedgerEntry], data: GameData
) -> tuple[LedgerEntry, ...]:
    """ADR PT-0022 5: each office abroad pays its jurisdiction's firm-level tax rate on its
    month's profit (in dollars, as the engine reads it; a loss pays none). Zero for the US and
    England and Wales (transparent partnerships), so no entry."""
    if not state.geo.offices or not data.world.jurisdictions:
        return ()
    ym = month_of(state)
    from ptk.sim.ownership import hook

    owners = hook()
    out: list[LedgerEntry] = []
    by_firm: dict[int, list[LedgerEntry]] = {}
    for e in entries:
        by_firm.setdefault(e.entity_id, []).append(e)
    for office in state.geo.offices:
        if not office.is_open or office.firm_id not in by_firm:
            continue
        jur = of_office(data, office)  # PT-M19d: the jurisdiction it chose
        bp = provider(jur).tax_bp(jur, ym)
        bp = owners.tax_bp(state, office, jur, ym, bp)  # PT-M24 (ADR PT-0026 3): by entity type
        if bp <= 0:
            continue
        profit = office_pnl(by_firm[office.firm_id], office.firm_id, data).get(office.id, 0)
        tax = pct_of(profit, bp) if profit > 0 else 0
        if tax:
            out.append(
                LedgerEntry(
                    turn=state.turn,
                    firm_id=office.firm_id,
                    memo=f"Local tax on profit: office {office.id}",
                    lines=(
                        LedgerLine(LOCAL_TAX, tax, office_id=office.id),
                        LedgerLine(CASH, -tax, office_id=office.id),
                    ),
                )
            )
    return tuple(out)
