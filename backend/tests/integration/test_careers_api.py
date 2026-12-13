"""PT-M30: the Alumni screen's API. No hidden value (whether a partner in government will come
back, a judge's traits) in any schema or response; the actions round-trip; the test-only route
exists only with PTK_DEBUG_ROUTES."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.db import saves
from ptk.db.careers_io import write_careers
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.sim.careers.models import GovPost, with_post
from tests.integration.test_people_api import _keys, _schema_closure

FORBIDDEN = {"returns", "traits", "traits_json", "chance", "chance_bp"}
ROOTS = ("CareersOut",)


def _client(save_dir: Path, slug: str = "ca") -> TestClient:
    client = TestClient(create_app())
    made = client.post(f"/api/practice/pt-2008?slug={slug}")
    assert made.status_code == 200, made.text
    game = client.get(f"/api/saves/{slug}/game").json()
    if game["blocking_event_id"] is not None:
        r = client.post(
            f"/api/saves/{slug}/events/{game['blocking_event_id']}/choose", json={"choice": "A"}
        )
        assert r.status_code == 200, r.text
    return client


def test_no_hidden_value_in_any_careers_schema_or_response(save_dir: Path) -> None:
    client = _client(save_dir)
    path = saves.open_save(save_dir, "ca")
    state, _ = saves.read_state(path)
    partner = next(
        p
        for p in state.staff_ids(state.player.id)
        if not state.person(p).is_founder and not state.person(p).real
    )
    post = GovPost(
        person_id=partner,
        firm_id=state.player.id,
        agency="sec",
        country="us",
        noticed_turn=state.turn,
        end_turn=state.turn + 48,
        returns=True,
    )
    with make_sessionmaker(shared_engine(path))() as session, session.begin():
        write_careers(session, with_post(state.careers, post))
    spec = client.get("/openapi.json").json()
    schemas = _schema_closure(spec, ROOTS)
    assert {"AlumOut", "PostOut", "SecondmentOut", "CareersOptionOut"} <= schemas
    for name in schemas:
        props = set(spec["components"]["schemas"][name].get("properties", {}))
        assert not props & FORBIDDEN, (name, props & FORBIDDEN)
    body = client.get("/api/saves/ca/careers").json()
    assert body["on"]
    assert not set(_keys(body)) & FORBIDDEN
    (shown,) = body["posts"]
    assert shown["agency"] and shown["status"] == "notice"
    assert body["alumni"], "the 2008 practice save has an alum"
    assert all(0 <= a["affinity"] <= 100 for a in body["alumni"])


def test_careers_actions_round_trip(save_dir: Path) -> None:
    client = _client(save_dir)
    body = client.get("/api/saves/ca/careers").json()
    assert not body["programme"]["running"]
    body = client.post("/api/saves/ca/careers/programme").json()
    assert body["programme"]["running"] and body["programme"]["cost_cents_year"] > 0
    again = client.post("/api/saves/ca/careers/programme")
    assert again.status_code in (400, 409, 422)
    body = client.post("/api/saves/ca/careers/programme/stop").json()
    assert not body["programme"]["running"]

    person, cid = body["secondable"][0]["id"], body["clients"][0]["id"]
    bad = client.post(
        "/api/saves/ca/careers/secondments",
        json={"person_id": person, "client_id": cid, "months": body["max_months"] + 1},
    )
    assert bad.status_code in (400, 409, 422)
    r = client.post(
        "/api/saves/ca/careers/secondments",
        json={"person_id": person, "client_id": cid, "months": body["min_months"]},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    (sec,) = body["secondments"]
    assert sec["status"] == "out" and sec["person_id"] == person and body["seconded_now"] == 1
    assert person not in {o["id"] for o in body["secondable"]}
    body = client.post(f"/api/saves/ca/careers/secondments/{sec['id']}/recall").json()
    assert body["secondments"][0]["status"] == "back" and body["seconded_now"] == 0
    missing = client.post("/api/saves/ca/careers/bench-offers/9/accept")
    assert missing.status_code in (400, 404, 409)


def test_the_test_only_route_needs_debug_routes(
    save_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("PTK_DEBUG_ROUTES", raising=False)
    client = _client(save_dir)
    assert client.post("/api/saves/ca/debug/alum-refers").status_code in (404, 405)
    monkeypatch.setenv("PTK_DEBUG_ROUTES", "1")
    debug = TestClient(create_app())
    r = debug.post("/api/saves/ca/debug/alum-refers")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["referral_total"] == 1 and body["referrals"]
    inbox = debug.get("/api/saves/ca/inbox").json()
    assert any(i["link_kind"] == "alumni" for i in inbox)
