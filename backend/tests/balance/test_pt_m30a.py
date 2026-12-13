"""PT-M30a's readings (ADR PT-0032; docs/research/case-merit.md).

With merit on (PT-M30a ships it off; PT-M30b turns it on), the nightly's long runs (every
script, seeds 1-40, to December 2034) carry each run's case files (`RunResult.cases`,
`ptk.balance.cases.read_cases`), and the balance summary prints T26 (bands approved by the
product manager, 2026-12-13; printed until PT-M30b judges them) and gates **PT-M30a.judges**:
across the 30-year runs, real judges' rulings show no side bias (granted minus expected, by the
movant's side, within `MAX_Z` standard errors; ADR PT-0013). Here the arithmetic is checked on
made-up rulings, so the gate itself is tested in `check`.
"""

from __future__ import annotations

from ptk.balance.cases import MAX_Z, CasesRun, RulingRow, report_rows, side_bias
from ptk.sim.streams import RngFactory


def _rulings(n: int, tilt: float = 0.0, seed: int = 1) -> list[RulingRow]:
    gen = RngFactory(seed).stream(0, "misc")
    out = []
    for i in range(n):
        chance = 0.2 + 0.6 * float(gen.random())
        side = "claimant" if i % 2 else "defendant"
        p = min(1.0, chance + (tilt if side == "claimant" else -tilt))
        out.append(RulingRow(7, True, side, float(gen.random()) < p, chance))
    return out


def test_craft_alone_shows_no_bias() -> None:
    bias = side_bias(_rulings(4000))
    assert [side for side, *_ in bias] == ["claimant", "defendant"]
    assert all(n == 2000 and abs(z) <= MAX_Z for _, n, _, z in bias)
    rows = {r.target: r for r in report_rows([CasesRun("steady", 1, rulings=_rulings(4000))])}
    assert rows["PT-M30a.judges"].ok and rows["PT-M30a.judges"].gate
    assert rows["T26.settled"].ok is None  # printed, not judged (PT-M30b judges T26)


def test_a_judge_who_favoured_claimants_fails() -> None:
    bias = side_bias(_rulings(4000, tilt=0.1))
    assert bias[0][3] > MAX_Z and bias[1][3] < -MAX_Z
    rows = {r.target: r for r in report_rows([CasesRun("steady", 1, rulings=_rulings(4000, 0.1))])}
    assert rows["PT-M30a.judges"].ok is False


def test_generated_judges_are_not_counted() -> None:
    rows = [RulingRow(None, False, "claimant", True, 0.1) for _ in range(500)]
    assert all(n == 0 for _, n, _, _ in side_bias(rows))
