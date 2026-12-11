"""PT-M27: a funder's diligence (`finance.portfolio.min_merits`) and a case kind's own stakes
multiple (`stakes_mult` on a matter kind)."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest
from pydantic import ValidationError

from ptk.sim.data_models import Balance, GameData, MatterKindDef
from ptk.sim.finance.portfolio import eligible_cases
from ptk.sim.finance.rules import matter_jurisdiction
from ptk.sim.matters.intake import new_matter, with_matter
from tests.billing_support import played
from tests.unit.test_billing import _open_matter, _with_engagement


def test_a_funder_screens_out_cases_below_its_merits_bar(data: GameData, balance: Balance) -> None:
    game = played(data, balance, 24, 4, seed=3)
    mid = _open_matter(game.state)
    e = game.state.billing.engagement(mid)
    m = game.state.market.matter(mid)
    assert e is not None and m is not None
    state = replace(game.state, market=with_matter(game.state.market, replace(m, merits=0.5)))
    state = _with_engagement(state, replace(e, model="contingency", share_bp=3000))
    where = matter_jurisdiction(state, m, data)
    firm = m.firm_id

    def ids(bar: float | None) -> list[int]:
        return [x.matter_id for x in eligible_cases(state, firm, where, data, bar)]

    assert mid in ids(None)  # no diligence: every case
    assert mid in ids(0.5)  # at the bar
    assert mid not in ids(0.6)  # below it


def _kind(**kw: object) -> MatterKindDef:
    base: dict[str, object] = {
        "key": "k",
        "label": "K",
        "kind": "case",
        "weight": 1.0,
        "median_cents": 100,
        "sigma": 1.0,
        "months": (1, 2),
        "critical_bp": 0,
        "forums": {"sdny": 1.0},
    }
    return MatterKindDef.model_validate(base | kw)


def test_a_kinds_stakes_multiple_is_a_cases_and_ordered() -> None:
    assert _kind(stakes_mult=(10.0, 30.0)).stakes_mult == (10.0, 30.0)
    with pytest.raises(ValidationError):
        _kind(stakes_mult=(30.0, 10.0))
    with pytest.raises(ValidationError):
        _kind(kind="deal", forums={}, stakes_mult=(10.0, 30.0))


@pytest.mark.parametrize("seed", [1, 7, 42])
def test_a_kinds_stakes_multiple_replaces_the_default_on_the_same_draw(
    seed: int, data: GameData, balance: Balance
) -> None:
    """The kind's range takes the place of `outcomes.stakes_mult` on the same uniform, so no
    other draw moves."""
    game = played(data, balance, 24, 1, seed=3)
    market = game.state.market
    firm = game.state.player.id
    client = next(c for c in market.clients if market.relationship(c.id, firm) is not None)
    rel = market.relationship(client.id, firm)
    practice = data.practice("mass_torts")
    plain = next(k for k in practice.matter_kinds if k.kind == "case")
    wide = plain.model_copy(update={"stakes_mult": (10.0, 30.0)})

    def made(kind: MatterKindDef) -> tuple[float, object]:
        m = new_matter(
            9_999, firm, client, rel, practice, kind,  # type: ignore[arg-type]
            1_000_000, np.random.default_rng(seed), market, 0, data, balance,
        )  # fmt: skip
        return m.stakes_cents / 1_000_000, replace(m, stakes_cents=0)

    lo, hi = balance.outcomes.stakes_mult.lo, balance.outcomes.stakes_mult.hi
    (a, rest_a), (b, rest_b) = made(plain), made(wide)
    assert rest_a == rest_b
    u = (a - lo) / (hi - lo)
    assert b == pytest.approx(10.0 + 20.0 * u, abs=1e-5)
