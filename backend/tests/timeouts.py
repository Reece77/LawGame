"""A per-test timeout (PT-M27a sub-task 1; loaded by tests/conftest.py).

A hang used to cost a whole CI job: the nightly's shards ran to their 120-minute limit and were
cancelled with no test named, because pytest's output is buffered and nothing ever failed. Now
each test (setup, call and teardown together) has a limit, and when it passes:

1. the test's own process prints `TIMEOUT <node id>` and every thread's stack to the job's log;
2. every process-pool child the test started is stopped, so a pool that never returns breaks
   (`BrokenProcessPool`) instead of waiting for ever;
3. `TestTimeout` is raised in the test, which fails by name, and the run goes on.

If the test still has not returned `--test-timeout-grace` seconds later (a hang that holds the
interpreter or blocks the alarm), `faulthandler` prints the stacks and ends the process: under
xdist the controller reports "worker crashed while running <node id>", fails that test and
starts a fresh worker, so the other tests of the shard still run.

The limit, in seconds: a `@pytest.mark.timeout(seconds)` marker if the test has one; otherwise
`--test-timeout`, raised to `--test-timeout-factor` times the test's recorded duration
(`tests/nightly_durations.json`) when that is longer, and capped at `--test-timeout-cap`.
`--test-timeout 0` (the default) turns the watchdog off. The values CI uses are in the
Makefile (`docs/testing.md`).
"""

from __future__ import annotations

import faulthandler
import io
import multiprocessing
import os
import signal
import sys
import tempfile
import threading
from collections.abc import Generator, Mapping
from types import FrameType
from typing import IO, Any

import pytest

from tests.nightly_shards import load_durations

GRACE_SECONDS = 120.0  # tunable-exempt: the default --test-timeout-grace


class TestTimeout(Exception):
    """A test ran past its limit (tests/timeouts.py)."""

    __test__ = False  # not a test class


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("timeouts", "PT-M27a: per-test timeouts")
    group.addoption(
        "--test-timeout",
        type=float,
        default=0.0,
        metavar="SECONDS",
        help="fail a test that runs longer than SECONDS (setup, call and teardown); 0 is off",
    )
    group.addoption(
        "--test-timeout-factor",
        type=float,
        default=0.0,
        metavar="F",
        help="raise a test's limit to F times its duration in tests/nightly_durations.json",
    )
    group.addoption(
        "--test-timeout-cap",
        type=float,
        default=0.0,
        metavar="SECONDS",
        help="no limit above SECONDS (0: no cap); keep it inside the CI job's own limit",
    )
    group.addoption(
        "--test-timeout-grace",
        type=float,
        default=GRACE_SECONDS,
        metavar="SECONDS",
        help="after a timeout, end the process if the test has not returned in SECONDS",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "timeout(seconds): this test's own limit, in place of --test-timeout (tests/timeouts.py)",
    )


def limit_for(
    nodeid: str,
    marker_seconds: float | None,
    base: float,
    factor: float,
    cap: float,
    durations: Mapping[str, float],
) -> float:
    """A test's limit in seconds; 0 when the watchdog is off."""
    if marker_seconds is not None:
        return float(marker_seconds)
    if base <= 0:
        return 0.0
    seconds = max(base, factor * durations.get(nodeid, 0.0))
    return min(seconds, cap) if cap > 0 else seconds


def _real_stderr(config: pytest.Config) -> IO[str]:
    """The job's log, past pytest's capture (fd 2 itself points at a capture file)."""
    capman: Any = config.pluginmanager.getplugin("capturemanager")
    try:
        fd = capman._global_capturing.err.targetfd_save
        return open(os.dup(fd), "w", buffering=1, closefd=True)
    except Exception:
        return sys.__stderr__ if sys.__stderr__ is not None else sys.stderr


def stacks() -> str:
    """Every thread's stack, as faulthandler prints them."""
    with tempfile.TemporaryFile("w+") as f:
        faulthandler.dump_traceback(file=f, all_threads=True)
        f.seek(0)
        return f.read()


def stop_children() -> int:
    """Stop this process's multiprocessing children (a test's pool workers); their number."""
    children = multiprocessing.active_children()
    for child in children:
        child.terminate()
    for child in children:
        child.join(5)
        if child.is_alive():
            child.kill()
    return len(children)


class _Watchdog:
    def __init__(self, config: pytest.Config) -> None:
        self.config = config
        self.base = float(config.getoption("--test-timeout"))
        self.factor = float(config.getoption("--test-timeout-factor"))
        self.cap = float(config.getoption("--test-timeout-cap"))
        self.grace = float(config.getoption("--test-timeout-grace"))
        self.durations = load_durations() if self.factor > 0 else {}
        self.log: IO[str] | None = None
        self.nodeid = ""
        self.seconds = 0.0

    def limit(self, item: pytest.Item) -> float:
        marker = item.get_closest_marker("timeout")
        own = float(marker.args[0]) if marker is not None and marker.args else None
        return limit_for(item.nodeid, own, self.base, self.factor, self.cap, self.durations)

    def write(self, text: str) -> None:
        if self.log is None:
            self.log = _real_stderr(self.config)
        try:
            self.log.write(text)
            self.log.flush()
        except (OSError, ValueError):
            pass

    def on_alarm(self, signum: int, frame: FrameType | None) -> None:
        where = stacks()
        self.write(f"\nTIMEOUT {self.nodeid} after {self.seconds:.0f} s (tests/timeouts.py)\n")
        self.write(where)
        stopped = stop_children()
        if stopped:
            self.write(f"TIMEOUT {self.nodeid}: stopped {stopped} pool processes\n")
        raise TestTimeout(
            f"{self.nodeid} ran past its {self.seconds:.0f} s limit; stopped {stopped} pool "
            f"processes (tests/timeouts.py). The stacks:\n{where}"
        )


_KEY = pytest.StashKey[_Watchdog]()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item: pytest.Item, nextitem: pytest.Item | None) -> Generator[None]:
    dog = item.config.stash.get(_KEY, None)
    if dog is None:
        dog = item.config.stash[_KEY] = _Watchdog(item.config)
    seconds = dog.limit(item)
    on_main = threading.current_thread() is threading.main_thread()
    if seconds <= 0 or not on_main or not hasattr(signal, "setitimer"):
        yield
        return
    dog.nodeid, dog.seconds = item.nodeid, seconds
    if dog.log is None:
        dog.log = _real_stderr(item.config)
    previous = signal.signal(signal.SIGALRM, dog.on_alarm)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        faulthandler.dump_traceback_later(seconds + dog.grace, exit=True, file=dog.log)
    except (io.UnsupportedOperation, ValueError, OSError):
        faulthandler.dump_traceback_later(seconds + dog.grace, exit=True)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        faulthandler.cancel_dump_traceback_later()
        signal.signal(signal.SIGALRM, previous)
