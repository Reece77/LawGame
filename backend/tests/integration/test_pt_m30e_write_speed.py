"""PT-M30e: a click's cost does not grow with the bills a save holds, or with the other saves
the API keeps in memory (m14's and m30f's e2e waited more than 5 seconds for one)."""

from __future__ import annotations

import gc
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from ptk.api.app import create_app
from ptk.db import saves
from ptk.db.billing_io import write_billing
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.state_io import load_state, write_people


def _client(slug: str) -> TestClient:
    client = TestClient(create_app())
    made = client.post("/api/saves", json={"slug": slug, "firm_name": "Swift LLP", "seed": 5})
    assert made.status_code == 200, made.text
    return client


def test_writing_a_state_back_reads_its_rows_together(save_dir: Path) -> None:
    client = _client("rows")
    for _ in range(3):
        assert client.post("/api/saves/rows/advance").status_code == 200
    engine = shared_engine(saves.open_save(save_dir, "rows"))
    selects: list[str] = []

    def count(_c: object, _cur: object, sql: str, *_: object) -> None:
        if sql.lstrip().upper().startswith("SELECT"):
            selects.append(sql)

    with make_sessionmaker(engine)() as session, session.begin():
        state = load_state(session)
        rows = len(state.people) + len(state.employments) + len(state.billing.bills)
        event.listen(engine, "before_cursor_execute", count)
        try:
            write_people(session, state)
            write_billing(session, state.billing)
        finally:
            event.remove(engine, "before_cursor_execute", count)
    assert len(selects) < rows  # 11 for 34 rows; it was 45, one or more a row
    with make_sessionmaker(engine)() as session:
        assert load_state(session) == state


def test_a_new_state_does_not_rescan_the_frozen_ones(
    save_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = _client("quiet")
    path = saves.open_save(save_dir, "quiet")
    thawed: list[int] = []
    real = gc.unfreeze
    try:
        saves.forget_cached(path)
        saves.read_state(path)
        saves._settle_collector()
        monkeypatch.setattr(gc, "unfreeze", lambda: (thawed.append(1), real()))
        monkeypatch.setattr(saves, "_frozen_low", gc.get_freeze_count())
        assert client.post("/api/saves/quiet/advance").status_code == 200
        saves.read_state(path)
        assert thawed == []
        assert gc.get_freeze_count() > 0
        # but once the frozen objects have grown by half, everything is scanned
        monkeypatch.setattr(saves, "_frozen_low", gc.get_freeze_count() // 2)
        saves._settle_collector()
        assert thawed == [1]
    finally:
        saves.forget_cached(path)
        real()
