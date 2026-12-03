"""PT-M21 sub-task 3: Asia-Pacific's demand series (dossier s5; ADR PT-0022 18).

The region's series reach each save's world, seeded after 2025, and Hong Kong's capital-markets
demand shows the capital-markets cycle the dossier reads (2007's peak, 2008's fall, 2015's
high and 2016's fall, 2021's high and 2022-2023's slump), printed on seeds 1-40.
"""

from __future__ import annotations

from functools import cache
from statistics import mean

from simcore.kernel.calendar import ym_to_turn

from ptk.balance import state_cache as m30
from ptk.balance.game import start_game
from ptk.balance.report import SCENARIO
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.markets import city_demand, local_factor
from ptk.sim.macro_seed import world_data
from ptk.sim.streams import RngFactory

SERIES = ("hk", "cn", "sg", "jp", "au")
SEEDS = range(1, 41)
YEARS = range(2005, 2026)


@cache
def _loaded() -> tuple[GameData, Balance]:
    return load_game_data(m30.DATA), load_balance(m30.DATA)


def test_the_region_series_reach_the_world_and_are_seeded_after_2025() -> None:
    data, balance = _loaded()
    assert balance.macro.seeded is not None
    assert set(SERIES) <= set(balance.macro.seeded.regional.series)
    hk = data.geo.city("hong_kong")
    cm = next(p for p in data.practices if p.key == "capital_markets")
    a, a2, b = (
        world_data(data, balance, 1),
        world_data(data, balance, 1),
        world_data(data, balance, 2),
    )
    assert set(SERIES) <= set(a.macro.regions)
    for ym in ((2008, 7), (2015, 7), (2025, 7)):  # history is every save's
        assert local_factor(cm, hk, ym, a) == local_factor(cm, hk, ym, b)
    later = [(y, 7) for y in range(2026, 2035)]
    assert [local_factor(cm, hk, ym, a) for ym in later] == [
        local_factor(cm, hk, ym, a2) for ym in later
    ]  # seeded: the same seed, the same path
    assert [local_factor(cm, hk, ym, a) for ym in later] != [
        local_factor(cm, hk, ym, b) for ym in later
    ]


def test_each_region_driver_moves_only_its_practices() -> None:
    data, balance = _loaded()
    world = world_data(data, balance, 1)
    for region in data.regions.regions:
        if region.key not in SERIES:
            continue
        city = data.geo.city(region.hub)
        for p in world.practices:
            f = local_factor(p, city, (2012, 7), world)
            size = city.demand * city.mix.get(p.key, 1.0)
            if p.key in region.drivers:
                assert f != size, (region.key, p.key)
            else:
                assert f == size, (region.key, p.key)


def _hk_capital_markets_by_year(seed: int) -> dict[int, float]:
    data, balance = _loaded()
    g = start_game(data, balance, seed, SCENARIO)
    state, rng = g.state, RngFactory(seed)
    index = [p.key for p in g.data.practices].index("capital_markets")
    start = state.save_meta.start_ym
    out = {}
    for y in YEARS:
        months = [
            city_demand(rng, ym_to_turn(y, m, start), state, "hong_kong", g.data, balance)[index]
            for m in range(1, 13)
        ]
        out[y] = float(sum(months))
    return out


def test_hong_kong_shows_the_capital_markets_cycle_on_seeds_1_to_40() -> None:
    rows = [_hk_capital_markets_by_year(s) for s in SEEDS]
    base = mean(r[2005] for r in rows)
    by_year = {y: mean(r[y] for r in rows) / base for y in YEARS}
    print("\nHong Kong capital-markets demand, mean of seeds 1-40 (2005 = 1.00):")
    print("  " + "  ".join(f"{y}: {v:.2f}" for y, v in by_year.items()))
    assert by_year[2007] > 1.3 and by_year[2008] < 0.7 * by_year[2007]  # the peak, the fall
    assert by_year[2015] > by_year[2014] and by_year[2016] < 0.8 * by_year[2015]
    assert by_year[2021] > 1.5 and by_year[2023] < 0.3 * by_year[2021]  # the slump after 2021
    assert by_year[2025] > 2 * by_year[2023]  # 2025's rebound
