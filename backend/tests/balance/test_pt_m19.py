"""PT-M19's T19 (the product manager's decisions, 2026-11-29; docs/balance-targets.md): currency
risk is real. `london-lift` on seeds 1-40; for each of sterling's falls (from July 2008, from
July 2016), over the next twelve months, on the London-heavy seeds (London's share of the
firm's dollar profit, at the pre-episode rate, at least 20%; at least 10 of them): the pound's
effect on the firm's dollar profit is negative on at least 90%, and the median of effect /
expected (share times the pound's average change, fx_history.yaml) is 0.8-1.2.
Nightly: forty plays to June 2017 (`ptk.balance.fx_target`)."""

from __future__ import annotations

import pytest

from ptk.balance import fx_target

SEEDS = range(1, 41)


@pytest.fixture(scope="module")
def readings() -> list[fx_target.Reading]:
    return fx_target.run(SEEDS)


@pytest.mark.nightly
@pytest.mark.parametrize("episode", sorted(fx_target.EPISODES))
def test_t19_sterling_moves_dollar_pep(readings: list[fx_target.Reading], episode: str) -> None:
    (verdict,) = [v for v in fx_target.verdicts(readings) if v.episode == episode]
    assert verdict.passes, fx_target.report([r for r in readings if r.episode == episode])


def test_t19_expected_uses_the_pound_s_average_change() -> None:
    """The expected move is the pound's average change over the window against the month
    before (fx_history.yaml), not the peak-to-trough fall."""
    (v2008, v2016) = sorted(fx_target.verdicts([]), key=lambda v: v.episode)
    assert -0.25 < v2008.pound_change < -0.15  # Jul 2008-Jun 2009 against Jun 2008's $1.9664
    assert -0.13 < v2016.pound_change < -0.07  # Jul 2016-Jun 2017 against Jun 2016's $1.4197
    assert not v2008.passes  # no seeds read: no pass
