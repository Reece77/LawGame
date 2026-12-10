"""PT-M25 (ADR PT-0027 1, the product manager's decision 1): with no competitor in the game,
every result is identical to `main` before PT-M25. The baseline is the state cache as recorded
on `main` before PT-M25 (tests/fixtures/pt_m25_off_hashes.json); it is never re-recorded by
PT-M25's own changes. A later milestone that changes results on purpose re-records it with
the PT-M25 data off (`ptk.balance.competitors.off_hashes`), with its reason in CHANGELOG.md."""

from __future__ import annotations

import pytest

from ptk.balance import competitors as pc
from ptk.balance import state_cache as m30


def test_two_years_with_pt_m25_off_hash_as_before_it() -> None:
    want = pc.off_recorded()[m30.key("steady", 1)][:24]
    got = pc.off_hashes(("steady", 1), turns=24)
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)


@pytest.mark.nightly
@pytest.mark.parametrize(("name", "seed"), m30.jobs(), ids=lambda v: str(v))
def test_with_pt_m25_off_every_month_hashes_as_before_it(name: str, seed: int) -> None:
    want = pc.off_recorded()[m30.key(name, seed)]
    got = pc.off_hashes((name, seed))
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)
