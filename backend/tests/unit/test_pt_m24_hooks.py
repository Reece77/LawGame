"""PT-M24 (ADR PT-0026; the product manager's decisions of 2026-12-08): the ownership hooks.
Each is inert at its default (golden snapshots and the state cache prove it for whole runs);
here each is shown to reach the system it extends when a hook uses it."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace

import pytest

from ptk.sim import ownership
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.consolidation import local_tax_entries
from ptk.sim.geo.models import Office
from ptk.sim.interfaces import partner_flight
from ptk.sim.ledger import CASH, FEES, LedgerEntry, LedgerLine
from ptk.sim.ownership import OwnershipHook, VoteKindSpec, set_hook
from ptk.sim.partnership.governance import count_vote, open_vote, threshold_for, vote_title
from tests.partnership_support import Game, depart, start


@pytest.fixture(autouse=True)
def _restore() -> Iterator[None]:
    before = ownership.hook()
    yield
    set_hook(before)


def _draws(g: Game) -> int:
    return sum(1 for e in g.entries if e.memo == "Partner draws")


def _run(data: GameData, balance: Balance, h: OwnershipHook, months: int = 13) -> Game:
    set_hook(h)
    g = start(data, balance, seed=3, scenario="biglaw_spinout")
    g.advance(months)
    return g


def test_the_installed_hook_is_inert_without_a_conversion(data: GameData, balance: Balance) -> None:
    """A year under the installed hook (ptk.sim.capital's, once imported) posts exactly what
    the bare default does."""
    installed = ownership.hook()
    a = _run(data, balance, OwnershipHook())
    b = _run(data, balance, installed)
    assert a.entries == b.entries
    assert a.state.partnership == b.state.partnership


def test_financing_skips_stop_a_companys_draws_and_allocation(
    data: GameData, balance: Balance
) -> None:
    class Company(OwnershipHook):
        def financing_skips(self, state: object, firm_id: int) -> frozenset[str]:
            return ownership.FINANCING_STEPS

    plain = _run(data, balance, OwnershipHook())
    company = _run(data, balance, Company())
    assert _draws(plain) > 0 and _draws(company) == 0
    assert any(e.memo == "Profit allocated to partners" for e in plain.entries)
    assert not any(e.memo == "Profit allocated to partners" for e in company.entries)


def test_year_end_entries_come_out_of_the_partners_pool(data: GameData, balance: Balance) -> None:
    share = 1_000_000_00

    class Outside(OwnershipHook):
        def year_end_entries(
            self, state: object, firm_id: int, balances: object
        ) -> tuple[LedgerEntry, ...]:
            return (
                LedgerEntry.transfer(
                    turn=state.turn,  # type: ignore[attr-defined]
                    firm_id=firm_id,
                    memo="Outside holders' share",
                    debit="6900_general_admin",
                    credit=CASH,
                    amount=share,
                ),
            )

    plain = _run(data, balance, OwnershipHook(), 12)
    outside = _run(data, balance, Outside(), 12)
    assert outside.fp.last_profit_cents == plain.fp.last_profit_cents - share


def test_flight_reads_the_multiplier_retention_and_departure(
    data: GameData, balance: Balance
) -> None:
    calls: list[tuple[int, str]] = []

    class Locked(OwnershipHook):
        def leave_multiplier(self, state: object, person_id: int) -> float:
            return 0.0

        def retention_cents(self, state: object, person_id: int) -> int:
            return 10_000_000_00

        def on_departure(
            self, state: object, firm_id: int, person_id: int, reason: str
        ) -> tuple[object, tuple[LedgerEntry, ...]]:
            calls.append((person_id, reason))
            return state, ()

    g = start(data, balance, seed=3, scenario="biglaw_spinout")
    flight = partner_flight()
    other = next(p.person_id for p in g.fp.partners if p.person_id != g.founder)
    set_hook(OwnershipHook())
    free = flight.leave_chance_bp(g.state, other, balance, data)
    set_hook(Locked())
    assert free > 0
    assert flight.leave_chance_bp(g.state, other, balance, data) == 0
    depart(g, other)
    assert calls == [(other, "approach")]


def test_tax_by_entity_type(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=3, scenario="biglaw_spinout")
    office = Office(
        id=7,
        firm_id=g.state.player.id,
        city="london",
        seats=10,
        opened_turn=0,
        how="organic",
        term_months=60,
        rent_cents=0,
        fit_out_cents=0,
        lease_start_turn=0,
    )
    state = replace(g.state, geo=replace(g.state.geo, offices=(office,)))
    fee = LedgerEntry(
        turn=state.turn,
        firm_id=office.firm_id,
        memo="fees",
        lines=(
            LedgerLine(CASH, 100_000_00, office_id=7),
            LedgerLine(FEES, -100_000_00, office_id=7),
        ),
    )
    set_hook(OwnershipHook())
    assert local_tax_entries(state, (fee,), data) == ()  # England and Wales: transparent

    class Company(OwnershipHook):
        def tax_bp(
            self, state: object, office: Office, jurisdiction: object, ym: object, default_bp: int
        ) -> int:
            return 2_500

    set_hook(Company())
    (tax,) = local_tax_entries(state, (fee,), data)
    assert max(ln.amount for ln in tax.lines) == 25_000_00


def test_registered_vote_kinds_and_vetoes(data: GameData, balance: Balance) -> None:
    g = start(data, balance, seed=3, scenario="biglaw_spinout")
    spec = VoteKindSpec(
        threshold=lambda fp, params: 7_500,
        utility=lambda state, fp, vote, p: 5.0,
        title=lambda state, vote: "convert to a company",
        effect=lambda state, vote: (state, [], []),
    )
    real = ownership._KINDS.get("conversion")  # capital.conversion's, registered at import
    ownership._KINDS["conversion"] = spec
    try:
        with pytest.raises(ValueError):
            ownership.register_vote_kind("terms", spec)
        assert threshold_for(g.fp, "conversion", {}) == 7_500
        state, vote = open_vote(g.state, g.state.player.id, "conversion", None, {})
        assert vote_title(state, vote) == "convert to a company"
        fp = state.partnership.of(state.player.id)
        assert fp is not None
        assert count_vote(state, fp, vote, g.rng, balance, data).status == "passed"

        class Veto(OwnershipHook):
            def veto(self, state: object, vote: object) -> str | None:
                return "the investor's seat"

        set_hook(Veto())
        assert count_vote(state, fp, vote, g.rng, balance, data).status == "failed"
    finally:
        if real is None:
            ownership._KINDS.pop("conversion", None)
        else:  # put the real kind back: later tests on this worker convert firms
            ownership._KINDS["conversion"] = real


def test_the_new_cities_come_last_so_every_city_keeps_its_streams(data: GameData) -> None:
    """A city's position keys its demand and client streams (`city_index`). Phoenix and Salt
    Lake City sat before London once, and every London game drew differently from main's."""
    from ptk.sim.geo.markets import city_index

    keys = [c.key for c in data.geo.cities]
    assert keys[-2:] == ["phoenix", "salt_lake_city"]
    assert city_index(data, "london") < city_index(data, "phoenix")
