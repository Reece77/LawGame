"""The state cache (PT-M7; TST M30's check). Ported from tests/balance/test_m30_state_cache.py
@ 121d318a (Tech Startup Tycoon): seeds 1-3 under three strategies, 132 months each, every
month's full-state digest equal to the recorded one (tests/fixtures/state_hashes.json).
Nightly: the nine runs.

`--update-state-cache` re-records the fixture instead of comparing with it, by the rule
`--update-golden` follows: only for an intentional change of results, with the reason in
CHANGELOG.md. The digest's own checks run with or without it:

    uv run pytest tests/balance/test_state_cache.py --update-state-cache
"""

from __future__ import annotations

import os

import pytest

from ptk.balance import state_cache as m30
from ptk.balance.game import start_game
from ptk.balance.report import SCENARIO


def _updating(request: pytest.FixtureRequest) -> bool:
    return bool(request.config.getoption("--update-state-cache"))


def test_update_the_fixture(request: pytest.FixtureRequest) -> None:
    """With --update-state-cache: play the nine runs and write the fixture."""
    if not _updating(request):
        pytest.skip("only with --update-state-cache")
    m30.write(m30.all_hashes(os.cpu_count() or 1))


@pytest.mark.nightly
@pytest.mark.parametrize(("name", "seed"), m30.jobs(), ids=lambda v: str(v))
def test_360_months_identical_to_the_fixture(
    name: str, seed: int, request: pytest.FixtureRequest
) -> None:
    if _updating(request):
        pytest.skip("re-recording the fixture (test_update_the_fixture)")
    want = m30.recorded()[m30.key(name, seed)]
    got = m30.run_hashes((name, seed))
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)


def test_the_digest_is_canonical_and_sees_every_change() -> None:
    """Sets and mappings hash alike whatever their order; tuples, floats and fields do not."""
    d = m30.Digester()
    assert d.digest(frozenset({"a", "b", "c"})) == d.digest(frozenset({"c", "b", "a"}))
    assert d.digest({"x": 1, "y": 2}) == d.digest({"y": 2, "x": 1})
    assert d.digest((1, 2)) != d.digest((2, 1))
    assert d.digest(0.1 + 0.2) != d.digest(0.3)
    assert d.digest(1) != d.digest(1.0) != d.digest("1")
    assert m30.first_difference(["a", "b"], ["a", "c"]) == "first differs after turn 1: b != c"
    assert m30.first_difference(["a"], ["a", "b"]) == "1 months played, 2 recorded"


def test_a_short_run_repeats_and_its_memo_matches_a_fresh_digest(
    request: pytest.FixtureRequest,
) -> None:
    """The same seed gives the same digests; the identity memo gives what a digester with no
    memo gives for the same state."""
    first = m30.run_hashes(("steady", 1), turns=6)
    assert first == m30.run_hashes(("steady", 1), turns=6)
    if not _updating(request) and m30.HASH_FILE.exists():  # it may be being re-recorded
        assert first == m30.recorded()[m30.key("steady", 1)][:6]
    data, balance = m30.loaded()
    game = start_game(data, balance, 1, SCENARIO)
    script, running = m30.strategy("steady"), m30.Digester()
    for _ in range(4):
        script(game)
        game.turn()
        memoised = m30.month_digest(running, game)
    assert memoised == m30.month_digest(m30.Digester(), game) == first[3]


def test_lifted_classes_keep_their_recorded_names_one_to_one() -> None:
    """PT-M19b: each lifted sim-core class has exactly one recorded ptk name, no two share
    one, no live ptk class carries one, and every other class is digested by its own name."""
    import dataclasses
    import importlib
    import inspect
    import pkgutil

    import ptk.sim

    assert len(set(m30.LIFTED.values())) == len(m30.LIFTED)
    lifted = []
    for name in m30.LIFTED:
        module, _, qualname = name.rpartition(".")
        cls = getattr(importlib.import_module(module), qualname)
        assert dataclasses.is_dataclass(cls) and module.startswith(("simcore.", "ptk.sim.")), name
        lifted.append(cls)
        assert m30.class_label(cls) == f"dc:{m30.LIFTED[name]}".encode()
    live = {
        f"{obj.__module__}.{obj.__qualname__}"
        for info in pkgutil.walk_packages(ptk.sim.__path__, "ptk.sim.")
        for _, obj in inspect.getmembers(importlib.import_module(info.name), inspect.isclass)
        if dataclasses.is_dataclass(obj)
    }
    assert not live & set(m30.LIFTED.values())
    d = m30.Digester()
    a, b = lifted[0], lifted[1]  # distinct classes still digest apart
    assert m30.class_label(a) != m30.class_label(b)
    assert m30.class_label(m30.Digester) == b"dc:ptk.balance.state_cache.Digester"
    assert d.digest(1) == m30.Digester().digest(1)
