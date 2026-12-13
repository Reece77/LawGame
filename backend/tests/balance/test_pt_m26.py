"""PT-M26's acceptance readings (sub-task 6).

The runs themselves are the nightly's: `funded` and its base `mass-torts` on seeds 1-40 to
December 2025, played as pseudo-runs in the balance shards (`ptk.balance.report.play_funded`)
and judged by the balance summary's rows (gates):

- the brief's trade: `funded` smooths cash and takes more cases but gives up a share of
  recoveries, and it is the better of the two on no more than 60% of seeds;
- T24 (docs/balance-targets.md, 2026-12-09): prices, funders' return and loss rate, duration,
  the advance rate and the lending rate; the funded share of commercial litigation printed.

Here the readings are checked on made-up runs, so a gate's arithmetic is tested in `check`.
"""

from __future__ import annotations

from ptk.balance.funded import Case, FundedRun, funded_rows, readings


def _run(script: str, seed: int, swing: int, cases: int, comp: int) -> FundedRun:
    r = FundedRun(script, seed)
    r.cash = [1_000 + (swing if i % 2 else -swing) for i in range(24)]
    r.fees = [500] * 24
    r.cases_opened = cases
    r.founder_comp = comp
    return r


def _funded(seed: int, comp: int) -> FundedRun:
    r = _run("funded", seed, 50, 30, comp)
    # a 2x deal: 100 advanced, 85 repaid, 200 paid, 1,000 recovered; closed
    r.portfolios = [(20_000, 0, 100, 85, 200, 1_000, 15, True)]
    r.cases = {1: Case(1, True, 0, 20_000, 100, 36), 2: Case(2, False, 0, 25_000, 50, 30)}
    r.advance_bp = 7_500
    r.spreads = [4.0, 4.0]
    r.litigation_opened = {2010: 50, 2025: 40}
    r.funded_opened = {2010: 1, 2025: 2}
    return r


def test_the_trade_and_t24_rows() -> None:
    runs = []
    for seed in range(1, 6):
        runs += [_run("mass-torts", seed, 200, 20, 100), _funded(seed, 120 if seed <= 3 else 80)]
    rows = {r.label: r for r in readings(runs)}
    assert rows["PT-M26.cash"].ok and rows["PT-M26.cases"].ok and rows["PT-M26.share"].ok
    assert rows["PT-M26.cases"].score == -10  # PT-M30: mass-torts' 20 cases less funded's 30
    assert rows["PT-M26.best"].ok  # 3 of 5 <= 60%
    for label in ("single", "portfolio", "return", "loss", "duration", "advance", "rate"):
        assert rows[f"T24.{label}"].ok, label
    assert rows["T24.funded_share"].ok is None  # printed, not gated (PT-M27)
    assert "2010 5/250 = 2.0%" in rows["T24.funded_share"].value
    assert rows["T24.recovered"].ok is None  # printed (PT-M30a; PT-M30b tunes)
    assert all(r.gate for r in funded_rows(runs) if r.ok is not None)


def test_recovered_counts_concluded_funded_cases() -> None:
    """PT-M30a: the share of concluded funded cases that won or settled for something."""
    f = _funded(1, 100)
    f.cases[1].recovered = True
    f.cases[2].recovered = False
    f.cases[3] = Case(3, True, 0, 20_000, 10, None, recovered=None)  # open: not counted
    rows = {r.label: r for r in readings([_run("mass-torts", 1, 200, 20, 100), f])}
    assert rows["T24.recovered"].value.startswith("50% of 2 concluded funded cases")


def test_a_dominant_or_costless_funded_fails() -> None:
    runs = []
    for seed in range(1, 6):
        f = _funded(seed, 200)  # best on every seed
        f.portfolios = [(20_000, 0, 100, 100, 100, 1_000, 0, True)]  # paid only its advances
        runs += [_run("mass-torts", seed, 200, 20, 100), f]
    rows = {r.label: r for r in readings(runs)}
    assert rows["PT-M26.best"].ok is False
    assert rows["PT-M26.share"].ok is False
    assert rows["T24.return"].ok is False  # 0% realised
    assert rows["T24.loss"].ok is False  # 0% lost


def test_prices_outside_the_band_fail() -> None:
    f = _funded(1, 100)
    f.portfolios = [(35_000, 4_000, 100, 85, 200, 1_000, 15, True)]
    f.spreads = [8.0]
    rows = {r.label: r for r in readings([_run("mass-torts", 1, 200, 20, 100), f])}
    assert rows["T24.portfolio"].ok is False
    assert rows["T24.rate"].ok is False
