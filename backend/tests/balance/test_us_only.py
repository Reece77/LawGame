"""PT-M19 acceptance: a US-only firm's results are unchanged by the world framework (ADR
PT-0021). The `steady` strategy on seeds 1-3, 360 months each: every month's cash, revenue,
trailing revenue and profit, PEP and every firm's balance by account equal, by value, those of
the build before PT-M19 (`tests/fixtures/us_only_values.json.gz`, recorded by
`ptk.balance.us_only --write` on that build and never re-recorded). Nightly: three long runs."""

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
    got = us_only.record(seed)
    diff = us_only.first_difference(recorded[str(seed)], got)
    assert diff is None, f"seed {seed}: {diff}"


def test_the_fixture_round_trips(recorded: dict[str, list[us_only.MonthValues]]) -> None:
    assert sorted(recorded) == [str(s) for s in us_only.SEEDS]
    assert all(len(months) == 360 for months in recorded.values())
    assert us_only.unpack(us_only.pack(recorded)) == recorded
