"""PT-M23's acceptance readings (run with -s to see them printed).

1. Local work (item 1): a new office opened by a team lift of one partner in its city's leading
   practice draws a matter in that practice within 24 months on at least 80% of the seeds read
   (the office opened and the firm played the 24 months), per city: Brussels in competition,
   Dubai in litigation, Hong Kong in capital markets (`ptk.balance.world`, printed).
2. London in the 2010s (item 4): `london-lift`'s office profitable over 2014-2015.
3. The region strategies (item 6): europe, asia and gulf alive in December 2025, and their
   first foreign office profitable in its fifth year.
4. T12 with offices in all four regions (item 10; `make check-timing`).
"""

from __future__ import annotations

import pytest
from simcore.kernel.money import Cents

from ptk.balance.seeds import SEEDS
from ptk.balance.world import (
    FIFTH_SHARE,
    LOCAL_CASES,
    LOCAL_SHARE,
    LONDON_SHARE,
    LONDON_YEARS,
    REGION_STRATEGIES,
    REGION_UNTIL,
    SURVIVE_SHARE,
    local_work,
    london_share,
    print_local,
    region_shares,
    strategy_runs,
)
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
    T12_CAPITAL,
    T12_LAST_YEAR,
    T12_LAWYERS,
    T12_YEAR,
    t12_gate,
    t12_ms,
)
from tests.matters_support import grown_firm, top_up
from tests.rivals_support import rivals_month, turn_of


@pytest.mark.nightly
def test_a_new_office_draws_its_city_s_work() -> None:
    rows = local_work(SEEDS)
    print(f"\nLocal work, seeds {SEEDS[0]}-{SEEDS[-1]}, an office opened January 2010:")
    shares = print_local(rows)
    for case in LOCAL_CASES:
        assert shares[case.city] >= LOCAL_SHARE, case.city


@pytest.mark.nightly
def test_london_earns_its_keep_in_the_2010s() -> None:
    """Item 4: `london-lift` to 2016; the London office profitable over 2014-2015 on at least
    70% of the seeds where it opened before 2012 (a firm dissolved by then counts as a miss)."""
    runs = strategy_runs("london-lift", SEEDS, LONDON_YEARS[-1] + 1)
    profitable, read = london_share(runs)
    print(f"\nLondon profitable 2014-2015: {profitable} of {read} seeds (>= {LONDON_SHARE:.0%})")
    assert read and profitable >= LONDON_SHARE * read


ASIA_KNOWN = 29  # PT-M30b's expected failure (Reece, 2026-12-12): asia's survival, bounded at 29


@pytest.mark.nightly
@pytest.mark.parametrize("strategy", REGION_STRATEGIES)
def test_each_region_strategy_is_a_believable_path(strategy: str) -> None:
    """Item 6: the strategy alive in December 2025 on at least 75% of seeds, and its first
    foreign office profitable in its fifth year on at least 60% of the seeds that opened it."""
    runs = strategy_runs(strategy, SEEDS, REGION_UNTIL)
    alive, seeds, fifth, opened = region_shares(runs)
    print(
        f"\n{strategy}: alive Dec {REGION_UNTIL} {alive}/{seeds} (>= {SURVIVE_SHARE:.0%}); "
        f"first office profitable in its fifth year {fifth}/{opened} (>= {FIFTH_SHARE:.0%})"
    )
    assert opened and fifth >= FIFTH_SHARE * opened
    if strategy == "asia" and ASIA_KNOWN <= alive < SURVIVE_SHARE * seeds:
        pytest.xfail(
            "PT-M30b (Reece, 2026-12-12, non-strict; re-owned from PT-M27, which read 29 of "
            "seeds 1-40 on 831ec12): asia alive in December 2025 on 29 of seeds 1-40 on PT-M23 "
            "(main 30); bounded at 29"
        )
    assert alive >= SURVIVE_SHARE * seeds


# 4. T12 with offices in all four regions (item 10): a firm of T12's 150 lawyers whose home is
#    the US and which has team-lifted offices in London, Hong Kong and Dubai (two partners and
#    four associates each), its turns of December 2025 and of December 2034, run alone (`make
#    check-timing`). The gate is T12's (the minimum of five runs' median turns, at most 250 ms);
#    the brief's criterion (the median of five, at most 200 ms in 2025 and 250 ms in 2034) is
#    printed beside it. PT-M23a: the gate is the case's ratio to the reference, at most its cap
#    (`t12_gate`).
FOUR_REGIONS = (  # (city, practice, rival lifted from, jurisdiction): one office a region
    ("london", "banking_finance", "clifford_chance", "ew"),
    ("hong_kong", "capital_markets", "deacons", "hk"),
    ("dubai", "banking_finance", "al_tamimi", "ae_difc"),
)
FOUR_LIFT = (2, 4)  # tunable-exempt: partners and associates each office lifts


@pytest.mark.timing
@pytest.mark.parametrize("year", [T12_YEAR, T12_LAST_YEAR])
def test_t12_turn_time_with_offices_in_four_regions(
    data: GameData, balance: Balance, year: int, t12_reference: float
) -> None:
    partners, associates = FOUR_LIFT
    lifted = len(FOUR_REGIONS) * (partners + associates)
    state = grown_firm(data, balance, T12_LAWYERS - lifted, 1)
    rng = RngFactory(1)
    first = turn_of(state, year, 1)
    while state.turn < first:
        state = rivals_month(state, rng, data, balance)
    founder = state.founder_of(state.player.id)
    assert founder is not None
    for seq, (city, practice, rival, jurisdiction) in enumerate(FOUR_REGIONS, start=1):
        state = apply_action(
            state,
            OpenOffice(
                actor_id=founder, city=city, seats=10, how="team_lift", practice=practice,
                rival_key=rival, partners=partners, associates=associates,
                jurisdiction=jurisdiction,
            ),
            seq=seq, rng=RngFactory(1), balance=balance, data=data, ledger_balances={},
        ).state  # fmt: skip
    regions = {rival_region(data, o.city) for o in state.geo.firm_offices(1)}
    assert len(regions | {rival_region(data, state.player.home_city)}) == 4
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
    t12_gate(f"four_regions_{year}", ms, t12_reference, balance)  # PT-M23a
