"""PT-M30a sub-task 6 (ADR PT-0032 7; CLAUDE.md section 10): the Case view and the Trial
endpoints, on the `pt-cases` practice save. The merit, each side's error, a ruling's chance, a
step's swing and an offer's share of the stakes never leave the engine: not as a schema field,
not as a key in a body, not as a value."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from ptk import loader
from ptk.api.app import create_app
from ptk.config import get_settings
from ptk.db import saves
from tests.integration.test_matters_api import FORBIDDEN
from tests.integration.test_people_api import _keys, _schema_closure

ROOTS = ("MatterOut", "CaseViewOut", "TrialOut", "TrialRowOut")
CASE_HIDDEN = FORBIDDEN | {
    "merit",
    "other_error",
    "client_error",
    "funder_error",
    "narrow",
    "chance",
    "swing",
    "fraction_bp",
    "ceiling_bp",
    "floor_bp",
}


@pytest.fixture(autouse=True)
def merit_on(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """PT-M30a ships merit off (the product manager, 2026-12-13): these tests turn it on, as
    the e2e does (PTK_CASE_MERIT), and leave the cached settings and balance as they found them."""
    monkeypatch.setenv("PTK_CASE_MERIT", "1")
    get_settings.cache_clear()
    loader.balance.cache_clear()
    yield
    monkeypatch.delenv("PTK_CASE_MERIT")
    get_settings.cache_clear()
    loader.balance.cache_clear()


def test_case_schemas_carry_no_hidden_value(save_dir: Path) -> None:
    schema = TestClient(create_app()).get("/openapi.json").json()
    for name in _schema_closure(schema, ROOTS):
        props = schema["components"]["schemas"][name].get("properties", {})
        assert not CASE_HIDDEN & set(props), (name, CASE_HIDDEN & set(props))


def _values(body: Any) -> list[float]:
    if isinstance(body, dict):
        return [v for x in body.values() for v in _values(x)]
    if isinstance(body, list):
        return [v for x in body for v in _values(x)]
    return [float(body)] if isinstance(body, int | float) and not isinstance(body, bool) else []


def test_settle_counter_expert_and_a_trial_to_its_verdict(save_dir: Path) -> None:
    client = TestClient(create_app())
    assert client.post("/api/practice/pt-cases?slug=cs").status_code == 200
    trials = client.get("/api/saves/cs/trials").json()
    listed = [t for t in trials if t["status"] == "listed"]
    assert len(listed) == 1
    trial_id = listed[0]["matter_id"]
    rows = client.get("/api/saves/cs/matters").json()
    bodies: list[Any] = [trials]
    offered = None
    for r in rows:
        m = client.get(f"/api/saves/cs/matters/{r['id']}").json()
        bodies.append(m)
        if m["case"] and m["settlement"] and r["id"] != trial_id:
            offered = m
    assert offered is not None
    case = offered["case"]
    assert case["can_counter"] and case["offers"][-1]["by"] == "other_side"
    offer = offered["settlement"]["offer_cents"]
    assert case["offers"][-1]["amount_cents"] == offer

    # a counter must ask for more than the offer
    low = client.post(f"/api/saves/cs/matters/{offered['id']}/counter", json={"amount_cents": 1})
    assert low.status_code >= 400
    # an expert narrows the range; a second is refused
    if case["can_instruct_expert"]:
        out = client.post(f"/api/saves/cs/matters/{offered['id']}/expert")
        assert out.status_code == 200, out.text
        after = out.json()["case"]
        assert after["expert"] and after["expert_fee_cents"] > 0
        assert after["chance_lo_pct"] is not None and after["chance_hi_pct"] is not None
        assert 0 <= after["chance_lo_pct"] <= after["chance_hi_pct"] <= 100
        bodies.append(out.json())
        again = client.post(f"/api/saves/cs/matters/{offered['id']}/expert")
        assert again.status_code >= 400
    # accept: settled at the offer
    took = client.post(f"/api/saves/cs/matters/{offered['id']}/settlement", json={"accept": True})
    assert took.status_code == 200, took.text
    done = took.json()
    assert done["status"] == "closed" and done["outcome"] == "settled"
    assert done["case"]["offers"][-1]["result"] == "accepted"
    bodies.append(done)

    # the trial: play steady to the verdict
    t = client.get(f"/api/saves/cs/trials/{trial_id}").json()
    assert t["can_step"] and t["next_step"] == "openings" and len(t["steps"]) == 5
    for _ in range(5):
        r = client.post(f"/api/saves/cs/trials/{trial_id}/step", json={"approach": "steady"})
        assert r.status_code == 200, r.text
        t = r.json()
        bodies.append(t)
        if t["result"] is not None:
            break
    assert t["result"] in ("won", "lost") and t["status"] == "verdict" and not t["can_step"]
    assert (
        client.post(f"/api/saves/cs/trials/{trial_id}/step", json={"approach": "press"}).status_code
        >= 400
    )
    bodies.append(client.get("/api/saves/cs/trials").json())

    for body in bodies:
        assert not set(_keys(body)) & CASE_HIDDEN
    # and no hidden value appears as a number in any body
    state = saves.read_state(saves.open_save(get_settings().resolved_save_dir(), "cs"))[0]
    secrets: set[float] = set()
    for f in state.cases.files:
        m = state.market.matter(f.matter_id)
        assert m is not None
        secrets |= {m.merits, f.other_error, f.client_error, f.funder_error}
        for s in f.trial.steps if f.trial else ():
            secrets.add(s.swing)
            secrets |= {r.chance for r in s.rulings}
    secrets -= {0.0, 1.0}
    shown = {v for body in bodies for v in _values(body)}
    assert not shown & secrets
