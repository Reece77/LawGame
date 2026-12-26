"""PT-M19 acceptance: a US-only firm's results are unchanged by the world framework (ADR
PT-0021). The `steady` strategy on seeds 1-3, 360 months each: every month's cash, revenue,
trailing revenue and profit, PEP and every firm's balance by account equal, by value, those of
the build before PT-M19 (`tests/fixtures/us_only_values.json.gz`, recorded by
`ptk.balance.us_only --write` on that build; re-recorded once on PT-M23's build, the product
manager's decision of 2026-12-03, for its rival economics and history fixes). Nightly: three
long runs.

PT-M22 (the product manager's decision, Reece, 2026-12-01): compared over the firms the fixture
holds, through December 2025. A new region's rivals are excluded by key (their own ledgers are
new rows), and from 2026 rivals' free play legitimately moves every firm once they exist
(cross-region mergers and the collapse hazard; PT-M22's brief, decision 10). Currency
correctness after 2025 stays covered by PT-M19's property tests; PT-M23 brought cross-region
rival mergers.

PT-M30 (the product manager's decision, Reece, 2026-12-13): played with PT-M30's careers off
(`ptk.balance.us_only.record`): careers move a US firm's results on purpose."""

from __future__ import annotations

import pytest

from ptk.balance import us_only


@pytest.fixture(scope="module")
def recorded() -> dict[str, list[us_only.MonthValues]]:
    return us_only.unpack(us_only.FIXTURE.read_bytes())


@pytest.mark.nightly
@pytest.mark.parametrize("seed", us_only.SEEDS)
def test_a_us_only_firm_is_unchanged_month_by_month(
    seed: int, recorded: dict[str, list[us_only.MonthValues]]
) -> None:
    got = us_only.record(seed)  # to December 2025
    want = us_only.fixture_months(recorded[str(seed)])
    assert len(got) == len(want)  # 252 months, unless the firm dissolved
    diff = us_only.first_difference(want, us_only.compared(want, got))
    assert diff is None, f"seed {seed}: {diff}"


def test_the_fixture_round_trips(recorded: dict[str, list[us_only.MonthValues]]) -> None:
    assert sorted(recorded) == [str(s) for s in us_only.SEEDS]
    # PT-M30e: a run stops when its firm fails (seed 3 in December 2009); the others play 360 months
    assert {s: len(months) for s, months in recorded.items()} == {"1": 360, "2": 360, "3": 60}
    assert us_only.unpack(us_only.pack(recorded)) == recorded


def test_the_comparison_excludes_new_firms_and_months_after_2025(
    recorded: dict[str, list[us_only.MonthValues]],
) -> None:
    """PT-M22: a new firm's rows are left out; a change to a held firm is still found."""
    want = us_only.fixture_months(recorded["1"])
    assert want[-1]["turn"] == 251 and len(want) == 252  # January 2005 to December 2025
    extra = [{**m, "balances": {**m["balances"], "99999:4000_fees": -1}} for m in want[:3]]  # type: ignore[dict-item]
    assert us_only.first_difference(want[:3], us_only.compared(want[:3], extra)) is None
    key = next(iter(want[2]["balances"]))  # type: ignore[call-overload]
    moved = [*extra[:2], {**extra[2], "balances": {**extra[2]["balances"], key: 1}}]  # type: ignore[dict-item]
    assert us_only.first_difference(want[:3], us_only.compared(want[:3], moved)) is not None
