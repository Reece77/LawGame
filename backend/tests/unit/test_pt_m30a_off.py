"""PT-M30a (the brief's criterion "with merit off, results are identical"): with balance.yaml's
`cases` section off, every result is identical to `main` before PT-M30a. The baseline is the
state cache as recorded on `main` before PT-M30a (tests/fixtures/pt_m30a_off_hashes.json); it is
never re-recorded by PT-M30a's own changes. A later milestone that changes results on purpose
re-records it with PT-M30a off (`ptk.balance.cases_off.off_hashes`), with its reason in
CHANGELOG.md."""

from __future__ import annotations

import pytest

from ptk.balance import cases_off as co
from ptk.balance import state_cache as m30


def test_two_years_with_merit_off_hash_as_before_pt_m30a() -> None:
    want = co.off_recorded()[m30.key("steady", 1)][:24]
    got = co.off_hashes(("steady", 1), turns=24)
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)


@pytest.mark.nightly
@pytest.mark.parametrize(("name", "seed"), m30.jobs(), ids=lambda v: str(v))
def test_with_merit_off_every_month_hashes_as_before_pt_m30a(name: str, seed: int) -> None:
    want = co.off_recorded()[m30.key(name, seed)]
    got = co.off_hashes((name, seed))
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)
