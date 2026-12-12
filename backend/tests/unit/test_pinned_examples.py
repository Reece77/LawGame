"""PT-M27a sub-task 2: examples a milestone fixed, pinned as explicit tests (docs/testing.md).

Every CI job draws Hypothesis's derandomised examples (the `ci` profile), so a failing example
that a milestone fixed would otherwise be checked again only if a draw happened to reach it.
Each is pinned here, apart from its property test, so the property's own examples stay as they
are. PT-M26's merger-clearance example is pinned in `tests/unit/test_mergers.py`.
"""

from __future__ import annotations

import pytest

from ptk.sim.data_models import Balance, GameData
from tests.property.test_pt_m12_funding import check_contingency


# PT-M23 decision 18: on these seeds of 3401-3500 the grown firm wins no contingency case in 30
# months, so nothing was funded and the property's last check failed. The run now plays on until
# a case is funded (at most 96 months): seed 3424's first case arrives in month 60.
@pytest.mark.parametrize("seed", [3424, 3430, 3470])
def test_contingency_funding_plays_on_until_a_case_is_funded(
    data: GameData, balance: Balance, seed: int
) -> None:
    check_contingency(data, balance, seed)
