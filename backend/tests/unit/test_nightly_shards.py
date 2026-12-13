"""PT-M18 sub-task 2: the nightly's shards (tests/nightly_shards.py) and the balance runner's
seed ranges (ptk.balance.report.seed_range): every test or seed in exactly one shard."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from ptk.balance.report import seed_range
from tests.nightly_shards import deal


@given(st.integers(1, 60), st.integers(1, 12))
def test_seed_ranges_cover_every_seed_once(count: int, n: int) -> None:
    seeds = list(range(1, count + 1))
    ranges = [seed_range(seeds, k, n) for k in range(n)]
    assert [s for r in ranges for s in r] == seeds  # contiguous, in order, each once
    sizes = [len(r) for r in ranges]
    assert max(sizes) - min(sizes) <= 1


@given(
    st.dictionaries(
        st.text("abcdef", min_size=1, max_size=4),
        st.lists(st.text("xyz", min_size=1, max_size=3), min_size=1, max_size=3, unique=True),
        min_size=1,
        max_size=30,
    ),
    st.integers(1, 8),
)
def test_deal_puts_every_group_in_one_shard(groups: dict[str, list[str]], n: int) -> None:
    durations = {i: float(len(i)) for ids in groups.values() for i in ids}
    shards = deal(groups, durations, n)
    assert sorted(g for s in shards for g in s) == sorted(groups)
    assert deal(groups, durations, n) == shards  # the same deal in every job


def test_deal_balances_by_duration() -> None:
    groups = {f"t{i}": [f"t{i}"] for i in range(6)}
    durations = {"t0": 100.0, "t1": 60.0, "t2": 50.0, "t3": 40.0, "t4": 10.0, "t5": 10.0}
    shards = deal(groups, durations, 2)
    loads = [sum(durations[g] for g in s) for s in shards]
    assert sorted(loads) == [130.0, 140.0]


def test_every_target_and_guard_reads_seeds_1_to_40() -> None:
    """PT-M18 sub-task 1 (CLAUDE.md 12.1): the runner, the nightly guards and the readings
    tools judge on seeds 1-40."""
    import importlib
    import inspect

    from ptk.balance import report
    from ptk.balance.seeds import SEEDS, at_least, at_most
    from ptk.standing_pace import run_all as pace

    assert tuple(SEEDS) == tuple(range(1, 41))
    assert inspect.signature(report.run_all).parameters["seeds"].default == SEEDS
    for name in ("test_pt_m5", "test_pt_m7a", "test_pt_m8", "test_pt_m9", "test_pt_m11",
                 "test_pt_m13", "test_pt_m15"):  # fmt: skip
        module = importlib.import_module(f"tests.balance.{name}")
        assert tuple(module.SEEDS) == SEEDS, name
    from tests.unit import test_partnership_flight as flight  # PT-M4's exodus guard

    assert tuple(flight.SEEDS) == SEEDS
    assert inspect.signature(pace).parameters["seeds"].default == SEEDS
    assert (at_least(0.9, 40), at_most(0.6, 40), at_least(0.7, 40), at_most(0.1, 40)) == (
        36,
        24,
        28,
        4,
    )
    assert (at_least(0.9, 10), at_most(0.6, 10)) == (9, 6)  # the old counts, as shares


@given(
    st.lists(st.integers(1, 80), min_size=1, max_size=50, unique=True),
    st.dictionaries(st.integers(1, 80), st.floats(1, 10_000), max_size=50),
    st.integers(1, 12),
)
def test_seed_shards_play_every_seed_once(
    seeds: list[int], costs: dict[int, float], n: int
) -> None:
    """PT-M27a: the balance seeds dealt by cost (tests/balance_shards.py), each in one shard,
    the same deal in every job; a seed without a recorded cost still lands somewhere."""
    from tests.balance_shards import seed_shard

    shards = [seed_shard(seeds, k, n, costs) for k in range(n)]
    assert sorted(s for shard in shards for s in shard) == sorted(seeds)
    assert [seed_shard(seeds, k, n, costs) for k in range(n)] == shards


def test_recorded_seed_costs_balance_the_nightly() -> None:
    """PT-M27a sub-task 3: every balance seed has a recorded cost, and the nightly's twelve
    shards dealt on it carry within 10% of the mean (contiguous ranges were 0.5x to 1.8x)."""
    from ptk.balance.seeds import SEEDS
    from tests.balance_shards import load_seed_costs, seed_shard

    costs = load_seed_costs()
    assert sorted(costs) == list(SEEDS)
    loads = [sum(costs[s] for s in seed_shard(list(SEEDS), k, 12, costs)) for k in range(12)]
    mean = sum(loads) / len(loads)
    assert max(loads) <= 1.1 * mean


def test_seed_costs_sum_each_seeds_runs(tmp_path: object) -> None:
    from pathlib import Path
    from types import SimpleNamespace

    from tests.balance_shards import load_seed_costs, seed_costs, write_seed_costs

    runs = [SimpleNamespace(seed=2, seconds=10.4), SimpleNamespace(seed=1, seconds=3.0),
            SimpleNamespace(seed=2, seconds=5.0)]  # fmt: skip
    assert seed_costs(runs) == {1: 3.0, 2: 15.4}
    path = Path(str(tmp_path)) / "costs.json"
    write_seed_costs(path, seed_costs(runs))
    assert load_seed_costs(path) == {1: 3.0, 2: 15.0}
