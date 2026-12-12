"""PT-M27a: CI's workflows and the Makefile agree (docs/testing.md).

- every job has a limit (`timeout-minutes`);
- each sharded job's matrix lists exactly the shards its `make` call deals (`SHARDS=N`), and
  the nightly's check that every test is in one shard counts the same N;
- every pytest call in the Makefile but the golden re-record has a per-test timeout.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

REPO = Path(__file__).resolve().parents[3]
WORKFLOWS = REPO / ".github" / "workflows"


def _jobs() -> list[tuple[str, str, dict[str, Any]]]:
    out = []
    for path in sorted(WORKFLOWS.glob("*.yml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        out += [(path.name, name, job) for name, job in doc["jobs"].items()]
    return out


def test_every_job_has_a_limit() -> None:
    missing = [f"{f}:{n}" for f, n, job in _jobs() if "timeout-minutes" not in job]
    assert not missing, missing


def test_each_sharded_job_runs_every_shard_once() -> None:
    checked = 0
    for f, name, job in _jobs():
        shards = job.get("strategy", {}).get("matrix", {}).get("shard")
        runs = " ".join(str(s.get("run", "")) for s in job.get("steps", []))
        dealt = re.search(r"(?:BALANCE_|NIGHTLY_|E2E_)?SHARDS=(\d+)", runs)
        if shards is None or dealt is None:
            continue
        n = int(dealt.group(1))
        expected = list(range(1, n + 1)) if "E2E_SHARDS" in runs else list(range(n))
        assert shards == expected, (f, name, shards, n)
        for k in re.findall(r"--nightly-shard \$k/(\d+)", runs):
            assert int(k) == n, (f, name, k, n)
        for k in re.findall(r"for k in ([\d ]+);", runs):
            assert [int(x) for x in k.split()] == list(range(n)), (f, name, k, n)
        checked += 1
    assert checked >= 4  # check's tests, e2e, the balance and the nightly's test shards


def test_every_makefile_pytest_call_has_a_per_test_timeout() -> None:
    text = (REPO / "Makefile").read_text(encoding="utf-8")
    calls = [ln for ln in text.splitlines() if "pytest" in ln and ln.startswith("\t")]
    bare = [ln for ln in calls if "TIMEOUT)" not in ln and "--update-golden" not in ln]
    assert calls and not bare, bare
    shard_tool = (REPO / "tools" / "test_shard.py").read_text(encoding="utf-8")
    assert '"--test-timeout"' in shard_tool
