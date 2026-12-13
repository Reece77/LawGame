"""PT-M30 (ADR PT-0031 1): with PT-M30 off (no `careers` balance section, no careers data) every
result is identical to `main` before PT-M30: each hook it added (the leavers' step, alumni's
terms in RFPs and approaches, secondees' hours, recusal, the legacy's bench part) is an exact
no-op. The baseline is the state cache as recorded on `main` before PT-M30
(tests/fixtures/pt_m30_off_hashes.json); it is never re-recorded by PT-M30's own changes. A
later milestone that changes results on purpose re-records it with PT-M30 off
(`ptk.balance.careers.off_hashes`), with its reason in CHANGELOG.md."""

from __future__ import annotations

import pytest

from ptk.balance import careers as pc
from ptk.balance import state_cache as m30


def test_two_years_with_pt_m30_off_hash_as_before_it() -> None:
    want = pc.off_recorded()[m30.key("steady", 1)][:24]
    got = pc.off_hashes(("steady", 1), turns=24)
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)


@pytest.mark.nightly
@pytest.mark.parametrize(("name", "seed"), m30.jobs(), ids=lambda v: str(v))
def test_with_pt_m30_off_every_month_hashes_as_before_it(name: str, seed: int) -> None:
    want = pc.off_recorded()[m30.key(name, seed)]
    got = pc.off_hashes((name, seed))
    assert m30.first_difference(got, want) is None, m30.first_difference(got, want)
