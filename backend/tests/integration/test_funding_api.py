"""PT-M26: the funding panel's API. No hidden value (an arm tranche's proceeds) in any schema or
response; the actions round-trip; the e2e's path (pt-funding) signs a portfolio deal and draws
an advance against receivables."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.db import saves
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.finance_io import write_finance
from ptk.sim.finance.models import Arm, Tranche
from tests.integration.test_people_api import _keys, _schema_closure

FORBIDDEN = {"proceeds_cents", "proceeds", "chance_bp", "reversal"}
ROOTS = ("FundingOut",)


def test_no_hidden_value_in_any_funding_schema_or_response(save_dir: Path) -> None:
    client = TestClient(create_app())
    made = client.post("/api/saves", json={"slug": "fd", "firm_name": "Funding LLP", "seed": 7})
    assert made.status_code == 200, made.text
    assert client.post("/api/saves/fd/advance").status_code == 200
    path = saves.open_save(save_dir, "fd")
    state, _ = saves.read_state(path)
    firm = state.player.id
    arm = Arm(id=1, firm_id=firm, entity_id=1, opened_turn=0, commitment_cents=100_000_000)
    tranche = Tranche(
        id=2,
        arm_id=1,
        bought_turn=0,
        cost_cents=12_345_000,
        matures_turn=30,
        proceeds_cents=98_765_432,
    )
    fs = replace(state.finance, arms=(arm,), tranches=(tranche,), next_id=3)
    with make_sessionmaker(shared_engine(path))() as session, session.begin():
        write_finance(session, fs)
    spec = client.get("/openapi.json").json()
    schemas = _schema_closure(spec, ROOTS)
    assert {"FundingRuleOut", "PortfolioOut", "FacilityOut", "FundingArmOut"} <= schemas
    for name in schemas:
        props = set(spec["components"]["schemas"][name].get("properties", {}))
        assert not props & FORBIDDEN, (name, props & FORBIDDEN)
    body = client.get("/api/saves/fd/finance/funding").json()
    assert not set(_keys(body)) & FORBIDDEN
    assert "98765432" not in str(body)
    assert body["arm"]["invested_cents"] == 12_345_000 and body["arm"]["open_tranches"] == 1
    # February 2005 in New York: no portfolio funding yet (the US market from 2010)
    (us,) = [r for r in body["rules"] if r["jurisdiction"] == "us"]
    assert not us["portfolio"] and us["contingency"] == "open"
    refused = client.post(
        "/api/saves/fd/finance/funding/portfolio/seek", json={"jurisdiction": "us"}
    )
    assert refused.status_code == 409


def test_the_e2e_path_signs_a_portfolio_and_draws_an_advance(save_dir: Path) -> None:
    client = TestClient(create_app())
    made = client.post("/api/practice/pt-funding?slug=pf")
    assert made.status_code == 200, made.text
    game = client.get("/api/saves/pf/game").json()
    if game["blocking_event_id"] is not None:
        r = client.post(
            f"/api/saves/pf/events/{game['blocking_event_id']}/choose", json={"choice": "A"}
        )
        assert r.status_code == 200, r.text
    r = client.post("/api/saves/pf/finance/funding/portfolio/seek", json={"jurisdiction": "us"})
    assert r.status_code == 200, r.text
    (offer,) = r.json()["offers"]
    assert offer["cases"] >= 3 and 15_000 <= offer["return_bp"] <= 25_000
    r = client.post(
        f"/api/saves/pf/finance/funding/offers/{offer['id']}/answer", json={"accept": True}
    )
    assert r.status_code == 200, r.text
    (deal,) = r.json()["portfolios"]
    assert deal["cases"] == offer["cases"] and deal["window_open"]
    r = client.post("/api/saves/pf/finance/funding/facility")
    assert r.status_code == 200, r.text
    room = r.json()["facility"]["available_cents"]
    assert room > 0
    too_much = client.post(
        "/api/saves/pf/finance/funding/facility/draw", json={"amount_cents": room + 1}
    )
    assert too_much.status_code == 409
    r = client.post("/api/saves/pf/finance/funding/facility/draw", json={"amount_cents": room // 2})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["facility"]["drawn_cents"] == room // 2
    assert body["facility"]["pledged_receivables_cents"] > 0
    assert body["exposure_cents"] >= room // 2
    r = client.post(
        "/api/saves/pf/finance/funding/facility/repay", json={"amount_cents": room // 2}
    )
    assert r.status_code == 200 and r.json()["facility"]["drawn_cents"] == 0
