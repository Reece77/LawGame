"""PT-M20's acceptance runs (run with -s to see the printed readings).

T12 with a Brussels office (the brief's acceptance criterion): a firm of steady's size (T12's
150 lawyers) with 12 of them in an EU-institutions office lifted from Stibbe in competition,
its turns of December 2025 and of December 2034, run alone (`make check-timing`). The gate is
T12's (the minimum of five runs' median turns, at most 250 ms); the brief's criterion (the
median of five, at most 200 ms in 2025 and 250 ms in 2034) is read from the printed value.
PT-M23a: the gate is the case's ratio to the reference, at most its cap (`t12_gate`).

T11 extended to Europe: every European rival's revenue within +-15% of its sourced path in
December 2009, 2015, 2020 and 2025 (the points sourced that year, the firms alive then in
history), on seeds 1-40 (CLAUDE.md 12.1; printed; nightly: `check`'s T11 in test_pt_m5.py
checks every pinned rival, these included).
"""

from __future__ import annotations

import pytest
from simcore.kernel.money import Cents

from ptk.balance.seeds import SEEDS
from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.geo.cities import rival_region
from ptk.sim.ledger import CASH, PARTNERS_CAPITAL, BalanceKey, apply_entries
from ptk.sim.player_actions import apply_action
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn
from tests.balance.test_pt_m5 import (
    CHECK_YEARS,
    T12_CAPITAL,
    T12_LAST_YEAR,
    T12_LAWYERS,
    T12_YEAR,
    _pinned,
    t12_gate,
    t12_ms,
)
from tests.matters_support import grown_firm, top_up
from tests.rivals_support import play_until, rivals_month, start, turn_of

REGIONS = ("france", "germany", "benelux")  # one region a country market


def europe_t11(seed: int, data: GameData, balance: Balance) -> tuple[int, float, list[str]]:
    band = balance.rivals.pin.band
    europe = {f.key for f in data.rivals.firms.firms if rival_region(data, f.hq) in REGIONS}
    state = start(data, balance, seed)
    state, _ = play_until(state, data, balance, turn_of(state, CHECK_YEARS[-1] + 1, 1), seed)
    worst, misses, checked = 0.0, [], 0
    for year in CHECK_YEARS:
        for key, revenue in _pinned(data, year).items():
            if key not in europe:
                continue
            firm = state.rivals.by_key(key)
            assert firm is not None
            record = next((h for h in firm.history if h.year == year), None)
            if record is None:
                misses.append(f"{key} {year}: gone")
                continue
            checked += 1
            gap = record.revenue_cents / revenue - 1
            worst = max(worst, abs(gap))
            if abs(gap) > band:
                misses.append(f"{key} {year}: {gap:+.0%}")
    return checked, worst, misses


@pytest.mark.nightly
@pytest.mark.parametrize("seed", SEEDS)
def test_t11_european_rivals_hold_history(seed: int, data: GameData, balance: Balance) -> None:
    checked, worst, misses = europe_t11(seed, data, balance)
    print(f"\nT11 (Europe) seed {seed}: {checked} points, worst gap {worst:.1%}, misses {misses}")
    assert checked >= 20  # tunable-exempt: most European rivals have sourced 2009-2025 points
    assert not misses


BRUSSELS_LIFT = (3, 9)  # tunable-exempt: partners and associates (PT-M11's London lift's size)


@pytest.mark.timing
@pytest.mark.parametrize("year", [T12_YEAR, T12_LAST_YEAR])
def test_t12_turn_time_with_a_brussels_office(
    data: GameData, balance: Balance, year: int, t12_reference: float
) -> None:
    partners, associates = BRUSSELS_LIFT
    state = grown_firm(data, balance, T12_LAWYERS - partners - associates, 1)
    rng = RngFactory(1)
    first = turn_of(state, year, 1)
    while state.turn < first:
        state = rivals_month(state, rng, data, balance)
    founder = state.founder_of(state.player.id)
    assert founder is not None
    state = apply_action(
        state,
        OpenOffice(
            actor_id=founder, city="brussels", seats=25, how="team_lift",
            practice="antitrust", rival_key="stibbe", partners=partners,
            associates=associates, jurisdiction="eu",
        ),
        seq=1, rng=RngFactory(1), balance=balance, data=data, ledger_balances={},
    ).state  # fmt: skip
    office = state.geo.firm_offices(1)[0]
    assert (office.city, office.jurisdiction) == ("brussels", "eu")
    lawyers = sum(
        1 for pid in state.staff_ids(1) if data.role(state.person(pid).role).kind == "lawyer"
    )
    assert lawyers == T12_LAWYERS
    balances: dict[BalanceKey, Cents] = {
        (1, CASH, "USD"): T12_CAPITAL,
        (1, PARTNERS_CAPITAL, "USD"): -T12_CAPITAL,
    }
    turns: list[tuple[GameState, dict[BalanceKey, Cents]]] = []
    end = turn_of(state, year + 1, 1)
    while state.turn < end and not state.ended:
        before = state
        turns.append((state, dict(balances)))
        result = advance_turn(state, Decisions(), rng, balance, data, balances)
        balances = dict(apply_entries(balances, result.ledger_entries))
        state = top_up(result.new_state, data, balance, before)
    ms = t12_ms(turns, rng, data, balance)
    t12_gate(f"brussels_{year}", ms, t12_reference, balance)  # PT-M23a
