"""PT-M30c sub-task 4: "Needs you now" on the `pt-cases` practice save (a settlement offer open,
a case listed for trial this month). Items come most urgent first, each links to a screen the
front end serves, the inbox's items link too, and neither schema carries a hidden value."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ptk import loader
from ptk.api.app import create_app
from ptk.config import get_settings
from tests.integration.test_cases_api import CASE_HIDDEN
from tests.integration.test_people_api import _schema_closure
from tests.unit.test_pt_m30c_inbox_links import _routes, _served


@pytest.fixture(autouse=True)
def merit_on(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """The pt-cases save needs case merit on (PTK_CASE_MERIT), as the e2e runs."""
    monkeypatch.setenv("PTK_CASE_MERIT", "1")
    get_settings.cache_clear()
    loader.balance.cache_clear()
    yield
    monkeypatch.delenv("PTK_CASE_MERIT")
    get_settings.cache_clear()
    loader.balance.cache_clear()


def test_needs_come_most_urgent_first_and_link_to_their_screens(save_dir: Path) -> None:
    client = TestClient(create_app())
    assert client.post("/api/practice/pt-cases?slug=needs").status_code == 200
    items = client.get("/api/saves/needs/needs").json()["items"]
    urgencies = [i["urgency"] for i in items]
    assert urgencies == sorted(urgencies)
    assert {"press", "settlement"} <= {i["key"] for i in items}
    trial = next(i for i in items if i["key"].startswith("trial-"))
    assert trial["urgency"] == 1 and trial["screen"].startswith("trials/")
    settle = next(i for i in items if i["key"] == "settlement")
    assert settle["screen"].startswith("matters/")
    routes = _routes() | {"inbox"}
    for item in items:
        assert _served(item["screen"], routes), item
    for row in client.get("/api/saves/needs/inbox").json():
        assert _served(row["screen"], routes), row


def test_the_new_schemas_carry_no_hidden_value() -> None:
    schema = TestClient(create_app()).get("/openapi.json").json()
    for name in _schema_closure(schema, ("NeedsOut", "InboxItemOut", "GlossaryTermOut")):
        props = schema["components"]["schemas"][name].get("properties", {})
        assert not CASE_HIDDEN & set(props), (name, CASE_HIDDEN & set(props))
