"""PT-M27a sub-task 3: tests that share an `xdist_group` run on one worker.

pytest-xdist 3.8 tagged a grouped test by rewriting `item._nodeid`, which pytest 9 no longer
reads, so `--dist loadgroup` spread a group over the workers: PT-M15's two nightly tests each
played its 80 cached risk runs (about 40 minutes each on CI). 3.9.0 sends the groups apart from
the node ids. This runs xdist on two planted grouped tests and checks they share a process.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PLANTED = """
import os
import pytest

@pytest.mark.xdist_group("shared")
def test_one():
    print("PID", os.getpid())

@pytest.mark.xdist_group("shared")
def test_two():
    print("PID", os.getpid())

@pytest.mark.parametrize("k", range(6))
def test_other(k):
    pass
"""


def test_a_group_runs_on_one_worker(tmp_path: Path) -> None:
    (tmp_path / "test_grouped.py").write_text(PLANTED)
    cmd = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts="]
    cmd += ["--rootdir", str(tmp_path), "-n", "2", "--dist", "loadgroup", "-rP", "-q"]
    done = subprocess.run(
        [*cmd, "test_grouped.py"],
        cwd=tmp_path,
        env=dict(os.environ),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    pids = {line.split()[1] for line in done.stdout.splitlines() if line.startswith("PID ")}
    assert len(pids) == 1, done.stdout
