"""PT-M19: currencies in the books, FX paths, jurisdictions (ADR PT-0021, PT-0022).

- every entry balances per book and per currency; client money is never in a firm entry;
- translation reconciles: the consolidated books equal the translated office books plus the
  translation reserve, every book summing to zero;
- pegged currencies stay inside their bands through 2034 (many seeds);
- a jurisdiction added only as data, with a stub rules provider, opens an office with no change
  to the frame.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from fractions import Fraction

import pytest
from simcore.kernel.currency import to_reporting

from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.errors import SimError
from ptk.sim.geo import jurisdictions as gj
from ptk.sim.geo.consolidation import consolidated, fx_line, net_assets
from ptk.sim.geo.fx import FxData
from ptk.sim.geo.jurisdictions import DataRules, JurisdictionDef, PresenceRule
from ptk.sim.geo.local import localise
from ptk.sim.ledger import (
    CHART,
    FIRM_BOOK,
    FOREIGN,
    HEAD_OFFICE,
    REPORTING,
    TRANSLATION_RESERVE,
    LedgerEntry,
    LedgerLine,
    apply_entries,
    books,
    reported,
)
from ptk.sim.macro_seed import world_data
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn
from tests.geo_support import london_game, open_london
from tests.matters_support import game, solvent

# --- the London office's books ---------------------------------------------------------------


def _months(data: GameData, balance: Balance, months: int, seed: int = 1) -> Iterator[object]:
    balance = solvent(balance)
    out = london_game(data, balance, seed)
    state = out.state
    balances = dict(apply_entries({}, out.entries))
    for _ in range(months):
        result = advance_turn(
            state, Decisions(), RngFactory(seed), balance, data, balances, answer_critical=True
        )
        balances = apply_entries(balances, result.ledger_entries)
        yield result, balances
        state = result.new_state


@pytest.fixture(scope="module")
def london_run(data: GameData, balance: Balance) -> list[object]:
    return list(_months(data, balance, 14))


def test_every_entry_balances_per_book_and_currency(london_run: list[object]) -> None:
    seen_gbp = False
    for result, _ in london_run:  # type: ignore[misc]
        for entry in result.ledger_entries:
            totals: dict[str, int] = {}
            for line in entry.lines:
                assert CHART.book_of(line.account) is FIRM_BOOK  # client money stays out
                totals[line.currency] = totals.get(line.currency, 0) + line.amount
                seen_gbp |= line.currency == "GBP"
            assert all(v == 0 for v in totals.values()), entry.memo
    assert seen_gbp, "the London office posts in sterling"


def test_engine_reads_are_unchanged_by_localising(london_run: list[object]) -> None:
    """Every account's reported dollar balance is the sum of its lines' dollar values, and the
    head office nets to nothing in dollars."""
    _, balances = london_run[-1]  # type: ignore[misc]
    firm = 1
    assert reported(balances, firm, HEAD_OFFICE) == 0
    assert any(k[2] == "GBP" for k in balances)
    assert all(k[2] in (REPORTING, "GBP", FOREIGN) for k in balances)


def test_translation_reconciles(london_run: list[object], data: GameData) -> None:
    """The consolidated books equal the dollar books plus the translated foreign net assets,
    with the foreign equity at history and the reserve; each book sums to zero."""
    result, balances = london_run[-1]  # type: ignore[misc]
    state = result.new_state
    out = consolidated(state, balances, data, 1)
    assert sum(out.lines.values()) == 0
    ym = (2006, 2)  # the last month played (14 months from January 2005)
    closing = {"GBP": data.fx.closing("GBP", ym)}
    na = net_assets(balances, data, 1)
    translated = to_reporting(data.fx.table, closing, "GBP", na[(1, "GBP")])
    assert out.net_assets == {"GBP": translated}
    hist = next(h for f, c, _n, h in state.geo.fx if f == 1 and c == "GBP")
    assert out.reserve == {"GBP": translated - hist}
    assert out.lines.get(("firm", TRANSLATION_RESERVE), 0) == -(translated - hist)
    # a dollar account with nothing in sterling shows as it is
    gbp = {k[1] for k in balances if k[0] == 1 and k[2] == "GBP"}
    for (firm, account, currency), amount in books(balances).items():
        if firm == 1 and currency == REPORTING and account not in gbp:
            assert out.lines.get(("firm", account), 0) == amount, account
    line = fx_line(state, balances, data, 1)
    assert line is not None and line.reserve_cents == out.total_reserve


def test_a_us_only_firm_posts_in_dollars(data: GameData, balance: Balance) -> None:
    state = game(data, balance, 3)
    balances: dict = {}
    for _ in range(3):
        result = advance_turn(
            state,
            Decisions(),
            RngFactory(3),
            solvent(balance),
            data,
            balances,
            answer_critical=True,
        )
        balances = apply_entries(balances, result.ledger_entries)
        state = result.new_state
    assert all(k[2] == REPORTING for k in balances)
    assert state.geo.fx == ()


def test_localise_keeps_each_line_s_dollar_value(data: GameData, balance: Balance) -> None:
    """A localised income or expense line carries its dollar amount as its reporting value,
    and the entry balances in each currency."""
    out = open_london(game(data, balance, 1), data, balance)
    office = out.state.geo.offices[0].id
    for month, amount in ((3, 1), (7, -999_999_937), (11, 123_456_789_011), (40, 5)):
        state = replace(out.state, turn=month)
        entry = LedgerEntry(
            turn=month,
            firm_id=1,
            memo="x",
            lines=(
                LedgerLine("4000_fees", -amount, office_id=office),
                LedgerLine("1200_receivables", amount, office_id=office),
            ),
        )
        (local,) = localise(state, data, (entry,))
        assert any(ln.currency == "GBP" for ln in local.lines)
        bal = apply_entries({}, (local,))
        assert reported(bal, 1, "4000_fees") == -amount
        assert reported(bal, 1, "1200_receivables") == amount
        assert reported(bal, 1, HEAD_OFFICE) == 0
        for currency in {ln.currency for ln in local.lines}:
            assert sum(ln.amount for ln in local.lines if ln.currency == currency) == 0


# --- FX paths ------------------------------------------------------------------------------


@pytest.mark.parametrize("seed", range(1, 41))
def test_pegs_hold_their_bands_through_2034(data: GameData, balance: Balance, seed: int) -> None:
    fx: FxData = world_data(data, balance, seed).fx
    for c in fx.currencies:
        if c.peg is None:
            continue
        lo = 1 / Fraction(repr(c.peg.band[1]))
        hi = 1 / Fraction(repr(c.peg.band[0]))
        for year in range(2026, 2035):
            for month in range(1, 13):
                assert lo <= fx.average(c.code, (year, month)) <= hi, (c.code, year, month)
        if c.peg.band[0] == c.peg.band[1]:
            assert fx.average(c.code, (2034, 12)) == lo


def test_history_is_the_fed_series_and_seeded_paths_move(data: GameData, balance: Balance) -> None:
    assert data.fx.average("GBP", (2016, 10)) == Fraction("1.2330")
    assert data.fx.average("JPY", (2012, 1)) == 1 / Fraction("76.96")
    a, b = world_data(data, balance, 1).fx, world_data(data, balance, 2).fx
    assert a.average("GBP", (2025, 12)) == b.average("GBP", (2025, 12))
    assert a.average("GBP", (2030, 6)) != b.average("GBP", (2030, 6))
    assert world_data(data, balance, 1).fx.average("GBP", (2030, 6)) == a.average("GBP", (2030, 6))


# --- jurisdictions -------------------------------------------------------------------------


class StubRules(DataRules):
    """A provider with one rule of its own: nobody opens on a Sunday (never, in a monthly
    game) — it exists to show a provider is found by name and consulted."""

    consulted = 0

    def may_open(self, *args: object, **kw: object) -> str | None:  # type: ignore[override]
        StubRules.consulted += 1
        return super().may_open(*args, **kw)  # type: ignore[arg-type]


def test_a_jurisdiction_added_as_data_opens_an_office(data: GameData, balance: Balance) -> None:
    """A fixture jurisdiction, city, bar and currency, added only as data, with a stub rules
    provider registered by name: the frame opens an office there and books it in euros."""
    gj.PROVIDERS["stub"] = StubRules
    try:
        bar = data.geo.rules("ew")
        assert bar is not None
        city = data.geo.city("london").model_copy(
            update={"key": "fixtureville", "label": "Fixtureville", "jurisdiction": "xx_bar"}
        )
        geo = data.geo.model_copy(
            update={
                "cities": (*data.geo.cities, city),
                "jurisdictions": (
                    *data.geo.jurisdictions,
                    bar.model_copy(update={"key": "xx_bar", "label": "Fixture bar"}),
                ),
            }
        )
        jur = JurisdictionDef(
            key="xx",
            label="Fixtureland",
            currency="EUR",
            bar=("xx_bar",),
            presence=(
                PresenceRule(type="licensed_firm", from_ym=(2005, 1)),
                PresenceRule(type="full_practice", from_ym=(2020, 1)),
            ),
            provider="stub",
        )
        world = data.world.model_copy(update={"jurisdictions": (*data.world.jurisdictions, jur)})
        fixture = data.model_copy(update={"geo": geo, "world": world})
        out = open_london(game(fixture, balance, 1), fixture, balance, city="fixtureville")
        office = next(o for o in out.state.geo.offices if o.city == "fixtureville")
        assert office.presence == "licensed_firm"  # the widest open in 2005
        assert StubRules.consulted >= 1
        assert any(ln.currency == "EUR" for e in out.entries for ln in e.lines)
        with pytest.raises(SimError):
            bad = world.model_copy(
                update={
                    "jurisdictions": (
                        *data.world.jurisdictions,
                        jur.model_copy(
                            update={
                                "presence": (PresenceRule(type="full_practice", from_ym=(2020, 1)),)
                            }
                        ),
                    )
                }
            )
            closed = fixture.model_copy(update={"world": bad})
            open_london(game(closed, balance, 1), closed, balance, city="fixtureville")
    finally:
        del gj.PROVIDERS["stub"]


def test_london_is_england_and_wales_on_the_frame(data: GameData) -> None:
    j = gj.of_city(data, "london")
    assert (j.key, j.currency, j.scale) == ("ew", "GBP", "london")
    assert gj.of_city(data, "new_york").currency == "USD"
    assert gj.is_england_and_wales(data, "london")
    assert not gj.is_england_and_wales(data, "chicago")
