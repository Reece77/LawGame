"""PT-M24: the Capital screen's API. No hidden value (a quote's sentiment or value, fair value,
any chance) in any schema or response; the actions round-trip; the history reads to the save's
month."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient
from simcore.markets.quote import Quote
from simcore.markets.register import Holding

from ptk.api.app import create_app
from ptk.db import saves
from ptk.db.capital_io import write_capital
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.sim.capital.models import DealOffer, Entity, with_entity
from tests.integration.test_people_api import _keys, _schema_closure

FORBIDDEN = {"sentiment", "value_cents", "fair_value_cents", "chance", "chance_bp"}
ROOTS = ("CapitalScreenOut",)


def _client(save_dir: Path) -> TestClient:
    client = TestClient(create_app())
    made = client.post("/api/saves", json={"slug": "cp", "firm_name": "Capital LLP", "seed": 7})
    assert made.status_code == 200, made.text
    assert client.post("/api/saves/cp/advance").status_code == 200
    path = saves.open_save(save_dir, "cp")
    state, _ = saves.read_state(path)
    firm = state.player.id
    founder = state.founder_of(firm)
    assert founder is not None
    quote = Quote(
        entity_id=1,
        listed_turn=state.turn,
        shares=1_250_000,
        listing_price_cents=1_000,
        price_cents=1_100,
        sentiment=0.4321,
        value_cents=987_654_321,
        history=(1_050, 1_100),
    )
    e = Entity(
        id=1,
        firm_id=firm,
        route="company",
        bar="us_ny",
        jurisdiction="us",
        proposed_turn=state.turn,
        effective_turn=state.turn,
        status="active",
        holdings=(
            Holding("person", founder, 1_000_000),
            Holding("public", 0, 250_000),
        ),
        quote=quote,
        listed_turn=state.turn,
    )
    offer = DealOffer(
        id=1,
        entity_id=1,
        kind="take_private",
        name="Halden Bridge Capital",
        price_cents=1_400,
        shares=250_000,
        seats=0,
        veto=False,
        margin_target_bp=0,
        horizon_months=60,
        made_turn=state.turn,
        expires_turn=state.turn + 3,
    )
    cs = with_entity(state.capital, e)
    cs = replace(cs, offers=(offer,), next_offer_id=2)
    with make_sessionmaker(shared_engine(path))() as session, session.begin():
        write_capital(session, cs)
    return client


def test_no_hidden_value_in_any_capital_schema_or_response(save_dir: Path) -> None:
    client = _client(save_dir)
    spec = client.get("/openapi.json").json()
    schemas = _schema_closure(spec, ROOTS)
    assert {
        "CapitalEntityOut",
        "CapitalOfferOut",
        "CapitalListedFirmOut",
        "CapitalOptionOut",
    } <= schemas
    for name in schemas:
        props = set(spec["components"]["schemas"][name].get("properties", {}))
        assert not props & FORBIDDEN, (name, props & FORBIDDEN)
    body = client.get("/api/saves/cp/capital").json()
    assert not set(_keys(body)) & FORBIDDEN
    text = str(body)
    assert "0.4321" not in text and "987654321" not in text
    (e,) = body["entities"]
    assert e["price_cents"] == 1_100 and e["prices"] == [1_050, 1_100] and e["listed"]
    assert [h["bp"] for h in e["holders"]] == [8_000, 2_000]
    # January 2005: no listed law firm yet, and New York forbids outside owners
    assert body["comparables"] == [] and body["news"] == []
    assert body["options"] and not any(o["allowed"] for o in body["options"])
    assert all(o["reason"] for o in body["options"])


def test_capital_actions_round_trip(save_dir: Path) -> None:
    client = _client(save_dir)
    r = client.post("/api/saves/cp/capital/offers/1/answer", json={"accept": False})
    assert r.status_code == 200, r.text
    assert r.json()["offers"] == []
    refused = client.post(
        "/api/saves/cp/capital/convert", json={"route": "company", "bar": "us_ny"}
    )
    assert refused.status_code in (400, 409, 422)
    missing = client.post("/api/saves/cp/capital/offers/9/answer", json={"accept": True})
    assert missing.status_code in (400, 404, 409)


def _unblock(client: TestClient, slug: str) -> None:
    """Answer a blocking critical event with its first choice (the e2e's `answerBlocking`)."""
    game = client.get(f"/api/saves/{slug}/game").json()
    if game["blocking_event_id"] is not None:
        r = client.post(
            f"/api/saves/{slug}/events/{game['blocking_event_id']}/choose", json={"choice": "A"}
        )
        assert r.status_code == 200, r.text


def test_a_london_abs_takes_a_private_equity_stake(save_dir: Path) -> None:
    """The e2e's path (pt-capital): put the offer to the partners, play on, an investor holds
    a stake in the London ABS."""
    client = TestClient(create_app())
    made = client.post("/api/practice/pt-capital?slug=pe")
    assert made.status_code == 200, made.text
    body = client.get("/api/saves/pe/capital").json()
    (offer,) = body["offers"]
    (e,) = body["entities"]
    assert e["route"] == "abs" and e["status"] == "active" and e["outside_bp"] == 0
    r = client.post(f"/api/saves/pe/capital/offers/{offer['id']}/answer", json={"accept": True})
    assert r.status_code == 200, r.text
    # the MP canvasses the equity partners before the vote (PT-M4's lobbying, as m13's e2e)
    pship = client.get("/api/saves/pe/partnership").json()
    for p in pship["partners"]:
        if p["klass"] == "equity" and not p["is_you"]:
            lobbied = client.post(
                "/api/saves/pe/partnership/lobby", json={"person_id": p["person_id"]}
            )
            assert lobbied.status_code == 200, lobbied.text
    for _ in range(3):
        _unblock(client, "pe")
        assert client.post("/api/saves/pe/advance").status_code == 200
        body = client.get("/api/saves/pe/capital").json()
        if body["investors"]:
            break
    (inv,) = body["investors"]
    assert inv["name"] == offer["name"] and inv["seats"] == offer["seats"]
    assert body["entities"][0]["outside_bp"] > 0
    assert body["comparables"]  # by 2017 the listed firms' history shows


def test_london_converts_to_an_abs(save_dir: Path) -> None:
    """The e2e's other path (pt-london): an ABS in England and Wales is open to the London
    office; proposing it opens the partners' vote."""
    client = TestClient(create_app())
    assert client.post("/api/practice/pt-london?slug=ld").status_code == 200
    body = client.get("/api/saves/ld/capital").json()
    abs_ew = next(o for o in body["options"] if o["route"] == "abs" and o["bar"] == "ew")
    assert abs_ew["allowed"], abs_ew
    r = client.post("/api/saves/ld/capital/convert", json={"route": "abs", "bar": "ew"})
    assert r.status_code == 200, r.text
