"""PT-M22 sub-task 6: the Offices API for the Gulf. Each city lists its jurisdictions with the
presence types open now, its court and seat, and whether its courts need a local advocate; an
office opened in a centre shows the jurisdiction it chose, and its rules are that bar's."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from ptk.api.app import create_app


def _client() -> TestClient:
    client = TestClient(create_app())
    made = client.post("/api/saves", json={"slug": "gulf", "firm_name": "Acme LLP", "seed": 4})
    assert made.status_code == 200, made.text
    return client


def _city(body: dict, key: str) -> dict:
    return next(c for c in body["cities"] if c["key"] == key)


def test_each_gulf_city_lists_its_jurisdictions(save_dir: Path) -> None:
    body = _client().get("/api/saves/gulf/offices").json()
    dubai = _city(body, "dubai")
    assert dubai["jurisdictions"] == ["ae", "ae_difc"]
    onshore, difc = dubai["choices"]
    assert (onshore["label"], onshore["court"], onshore["advocate"]) == (
        "UAE (onshore)",
        "UAE courts (onshore)",
        True,
    )
    assert onshore["presence"] == ["licensed_firm"]
    # January 2005: the DIFC Courts do not sit before 2006, so no office may open there yet
    assert (difc["label"], difc["presence"], difc["court"], difc["advocate"]) == (
        "DIFC",
        [],
        "DIFC Courts",
        False,
    )
    assert difc["arbitration"] == "DIFC-LCIA arbitration (DIAC from 2021)"
    assert [j["key"] for j in _city(body, "abu_dhabi")["choices"]] == ["ae", "ae_adgm"]
    assert [j["key"] for j in _city(body, "doha")["choices"]] == ["qa", "qa_qfc"]
    riyadh = _city(body, "riyadh")["choices"]
    assert [(j["key"], j["presence"]) for j in riyadh] == [("sa", ["association"])]
    assert _city(body, "riyadh")["currency"] == "SAR"
    london = _city(body, "london")
    assert [j["key"] for j in london["choices"]] == ["ew"] and not london["choices"][0]["advocate"]


def test_an_office_shows_the_jurisdiction_it_chose_and_its_rules(save_dir: Path) -> None:
    client = _client()
    for _ in range(12):  # to January 2006, when the DIFC opens
        assert client.post("/api/saves/gulf/advance").status_code == 200
    opened = client.post(
        "/api/saves/gulf/offices",
        json={
            "city": "dubai",
            "seats": 10,
            "how": "lateral_group",
            "practice": "commercial_litigation",
            "partners": 1,
            "associates": 1,
            "jurisdiction": "ae_difc",
        },
    )
    assert opened.status_code == 200, opened.text
    body = opened.json()
    row = next(o for o in body["offices"] if o["label"] == "Dubai")
    assert (row["jurisdiction"], row["jurisdiction_label"]) == ("ae_difc", "DIFC")
    assert (row["presence"], row["currency"]) == ("licensed_firm", "AED")
    rules = {r["jurisdiction"] for r in body["rules"]}
    assert "ae_difc" in rules and "ae" not in rules  # the bar it chose, not the city's default
    home = next(o for o in body["offices"] if o["presence"] == "home")
    assert home["jurisdiction_label"] == ""
