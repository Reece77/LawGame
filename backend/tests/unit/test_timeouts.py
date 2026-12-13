"""PT-M27a sub-task 1: a planted hang fails only its own test, by name (tests/timeouts.py).

Each case runs pytest in a subprocess, under xdist as CI does, on planted tests beside one that
passes: a process pool whose workers never return, a test that sleeps, and a test that blocks
the alarm (only the faulthandler backstop can end it). Every hang fails by name within seconds
of its limit, and the passing test still passes.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from tests.timeouts import limit_for

BACKEND = Path(__file__).resolve().parents[2]

PLANTED = """
import multiprocessing
import signal
import threading
import time
from concurrent.futures import ProcessPoolExecutor


def _never(_: int) -> None:
    threading.Event().wait()


def test_a_pool_whose_workers_never_return() -> None:
    with ProcessPoolExecutor(2, mp_context=multiprocessing.get_context("forkserver")) as pool:
        list(pool.map(_never, range(4)))


def test_a_sleep() -> None:
    time.sleep(3600)


def test_a_hang_that_blocks_the_alarm() -> None:
    signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGALRM])
    time.sleep(3600)


def test_fine() -> None:
    assert True
"""


def _run(tmp_path: Path, *args: str) -> tuple[subprocess.CompletedProcess[str], float]:
    (tmp_path / "test_planted.py").write_text(PLANTED)
    env = {**os.environ, "PYTHONPATH": str(BACKEND)}
    cmd = [sys.executable, "-m", "pytest", "-p", "tests.timeouts", "-p", "no:cacheprovider"]
    cmd += ["--rootdir", str(tmp_path), "-o", "addopts=", "-rA", *args, "test_planted.py"]
    start = time.monotonic()
    done = subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=300)
    return done, time.monotonic() - start


def test_each_planted_hang_fails_by_name_and_the_rest_run(tmp_path: Path) -> None:
    done, seconds = _run(tmp_path, "-n", "2", "--test-timeout", "3", "--test-timeout-grace", "5")
    out = done.stdout + done.stderr
    assert done.returncode == 1, out
    assert "PASSED test_planted.py::test_fine" in out, out
    for name in ("test_a_pool_whose_workers_never_return", "test_a_sleep"):
        assert f"FAILED test_planted.py::{name}" in out, out
        assert f"TIMEOUT test_planted.py::{name} after 3 s" in out, out
    assert "ran past its 3 s limit" in out, out
    assert "stopped 2 pool processes" in out, out
    # the backstop: the worker ends, and xdist fails the test it was running, by name
    assert "test_planted.py::test_a_hang_that_blocks_the_alarm" in out, out
    assert "crashed while running" in out, out
    assert "1 passed" in out and "3 failed" in out, out
    assert seconds < 120, seconds


def test_without_xdist_a_hang_fails_by_name(tmp_path: Path) -> None:
    done, _ = _run(
        tmp_path, "-k", "never_return or fine", "--test-timeout", "3", "--test-timeout-grace", "5"
    )
    out = done.stdout + done.stderr
    assert done.returncode == 1, out
    assert "FAILED test_planted.py::test_a_pool_whose_workers_never_return" in out, out
    assert "PASSED test_planted.py::test_fine" in out, out


def test_the_watchdog_is_off_by_default_and_a_marker_wins() -> None:
    assert limit_for("t", None, 0.0, 3.0, 0.0, {"t": 100.0}) == 0.0
    assert limit_for("t", 7.0, 0.0, 0.0, 0.0, {}) == 7.0
    assert limit_for("t", 7.0, 900.0, 3.0, 5400.0, {"t": 4000.0}) == 7.0


def test_a_recorded_duration_raises_the_limit_up_to_the_cap() -> None:
    durations = {"slow": 1000.0, "fast": 10.0}
    assert limit_for("fast", None, 900.0, 3.0, 5400.0, durations) == 900.0
    assert limit_for("unrecorded", None, 900.0, 3.0, 5400.0, durations) == 900.0
    assert limit_for("slow", None, 900.0, 3.0, 5400.0, durations) == 3000.0
    assert limit_for("slow", None, 900.0, 10.0, 5400.0, durations) == 5400.0
    assert limit_for("slow", None, 900.0, 10.0, 0.0, durations) == 10_000.0
