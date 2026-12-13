"""PT-M24's acceptance readings (sub-task 6).

The runs themselves are the nightly's: `capital`, `capital-pe` and their base `london-lift` on
seeds 1-40 to December 2034, played as pseudo-runs in the balance shards
(`ptk.balance.report.play_capital`) and judged by the balance summary's rows (gates):

- the brief's trade: `capital` grows faster than its base, loses more equity partners, and is
  the better of the two on no more than 60% of seeds;
- T22 (docs/balance-targets.md, 2026-12-08): every game listing at 1.3-3.0x trailing revenue
  and 7-18x trailing profit; history plus game, 30-70% of listed firms below their offer or
  gone five years on.

Here the readings are checked on made-up runs, so a gate's arithmetic is tested in `check`.
"""

from __future__ import annotations

import pytest

from ptk.balance.capital import CapitalRun, Listing, capital_rows, readings


def _run(script: str, seed: int, growth: float, leavers: int, comp: int) -> CapitalRun:
    r = CapitalRun(script, seed)
    r.revenue = {2013: 100, 2025: round(100 * (1 + growth))}
    r.leavers = {2015: leavers}
    r.partner_months = {2015: 120}
    r.founder_comp = comp
    return r


def test_the_trade_and_t22_rows() -> None:
    runs = []
    for seed in range(1, 6):
        runs.append(_run("london-lift", seed, 1.0, 1, 100))
        cap = _run("capital", seed, 1.5, 3, 120 if seed <= 3 else 80)
        cap.converted_ym = (2014, 7)
        cap.listing = Listing((2017, 1), 2.0, 12.0, 1_000, (((2021, 12), 900), ((2022, 12), 950)))
        runs.append(cap)
    rows = {r.label: r for r in readings(runs)}
    assert rows["PT-M24.growth"].ok and rows["PT-M24.leavers"].ok
    assert rows["PT-M24.best"].ok  # 3 of 5 <= 60%
    assert rows["T22.revenue"].ok and rows["T22.earnings"].ok
    # history 6 of 10 below; game 5 of 5 below: 11 of 15 = 73%, above the band
    assert rows["T22.five_year"].ok is False
    assert all(r.gate for r in capital_rows(runs) if r.ok is not None)
    # PT-M30: known misses' scores (higher is worse): passing rows score below 0
    assert rows["PT-M24.growth"].score == pytest.approx(-0.5)
    assert rows["PT-M24.leavers"].score is not None and rows["PT-M24.leavers"].score < 0
    assert rows["T22.five_year"].score == pytest.approx(11 / 15 - 0.70)
    assert {r.target: r.score for r in capital_rows(runs)}["PT-M24.growth"] == pytest.approx(-0.5)


def test_the_trade_reads_only_seeds_where_capital_converted() -> None:
    runs = []
    for seed in range(1, 7):
        runs.append(_run("london-lift", seed, 1.0, 1, 100))
        converted = seed <= 2
        cap = _run("capital", seed, 1.5 if converted else 0.5, 3 if converted else 0, 100)
        cap.converted_ym = (2014, 7) if converted else None
        runs.append(cap)
    rows = {r.label: r for r in readings(runs)}
    # four unconverted seeds grow slower and lose no one; the two converted seeds decide
    assert rows["PT-M24.growth"].ok and rows["PT-M24.leavers"].ok
    assert "the 2 seeds where capital converted" in rows["PT-M24.growth"].value


def test_a_dominant_capital_fails_the_gate() -> None:
    runs = []
    for seed in range(1, 6):
        runs.append(_run("london-lift", seed, 1.0, 1, 100))
        runs.append(_run("capital", seed, 1.5, 3, 200))
    rows = {r.label: r for r in readings(runs)}
    assert rows["PT-M24.best"].ok is False


def test_five_year_reading() -> None:
    gone = Listing((2017, 1), 2.0, 12.0, 1_000, (), delisted_ym=(2020, 5))
    assert gone.five_year() == "below"
    young = Listing((2023, 1), 2.0, 12.0, 1_000, (((2025, 12), 1_200),))
    assert young.five_year() == ""
    up = Listing((2017, 1), 2.0, 12.0, 1_000, (((2021, 12), 1_500), ((2022, 12), 1_100)))
    assert up.five_year() == "above"
