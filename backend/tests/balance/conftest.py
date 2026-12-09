"""PT-M23a: T12's reference, timed once in the job (`make check-timing`) and shared by every
timing case's ratio gate (`tests.balance.test_pt_m5.t12_gate`)."""

from __future__ import annotations

import pytest

from ptk.sim.data_models import Balance, GameData


@pytest.fixture(scope="session")
def t12_reference(data: GameData, balance: Balance) -> float:
    """Plain T12 at December 2025 (a 150-lawyer firm, `_year_turns`): the fastest of five runs'
    median turns, in ms, on this runner."""
    from tests.balance.test_pt_m5 import T12_YEAR, _year_turns, t12_ms

    turns, rng = _year_turns(T12_YEAR, data, balance)
    return t12_ms(turns, rng, data, balance)
