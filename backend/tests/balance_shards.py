"""The nightly's balance seeds dealt over shards by recorded cost (PT-M27a sub-task 3).

`tools/balance_runner.py --shard K/N` plays the K-th (0-based) of N shards of the seeds. Contiguous
ranges (`ptk.balance.report.seed_range`) left the shards up to three times apart, because a
seed's 26 runs cost from about 500 to 9,000 seconds (how large the firms grow on that seed), and
the expensive seeds bunch: seeds 1-4 took 74-87 minutes of a 120-minute limit while seeds 9-12
took 24. Here seeds are dealt as the nightly's tests are (`tests.nightly_shards.deal`): by
recorded cost, longest first, each to the least loaded shard.

The recorded costs are `tests/balance_seed_costs.json`: each seed's runs' summed `seconds`,
written by the summary job (`--costs-out`) and uploaded as the `balance-seed-costs` artifact;
refresh the file from it when the shards drift. A seed missing from it counts as the median.
The deal depends only on the seeds and that file, so every job computes the same shards and
each seed is played in exactly one (`tests/unit/test_nightly_shards.py`).
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Protocol

from tests.nightly_shards import deal

COSTS = Path(__file__).resolve().parent / "balance_seed_costs.json"


class _Run(Protocol):
    seed: int
    seconds: float


def load_seed_costs(path: Path = COSTS) -> dict[int, float]:
    if not path.exists():
        return {}
    return {int(k): float(v) for k, v in json.loads(path.read_text()).items()}


def seed_costs(runs: Iterable[_Run]) -> dict[int, float]:
    """Each seed's recorded cost: its runs' seconds, summed."""
    out: defaultdict[int, float] = defaultdict(float)
    for run in runs:
        out[run.seed] += run.seconds
    return dict(sorted(out.items()))


def write_seed_costs(path: Path, costs: Mapping[int, float]) -> None:
    path.write_text(json.dumps({str(k): round(v) for k, v in sorted(costs.items())}, indent=1))


def seed_shard(seeds: Sequence[int], k: int, n: int, costs: Mapping[int, float]) -> list[int]:
    """The K-th (0-based) of n shards of `seeds`, dealt by recorded cost (sorted)."""
    if not 0 <= k < n:
        raise ValueError(f"shard {k} is not in 0..{n - 1}")
    groups = {str(s): [str(s)] for s in seeds}
    durations = {str(s): costs[s] for s in seeds if s in costs}
    return sorted(int(s) for s in deal(groups, durations, n)[k])
