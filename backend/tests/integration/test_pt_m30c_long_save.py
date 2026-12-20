"""PT-M30c: the long save `pt-2034` (ptk/long_save.py) keeps what a played save keeps (the inbox,
the turn log, a snapshot a month, the ledger) and loads through the API like any save. Played
here to March 2005 only; the e2e (frontend/e2e/m30c.spec.ts) builds the full December 2034
save."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.db import saves
from ptk.loader import load_balance, load_game_data
from ptk.long_save import create_long_save
from tests.conftest import DATA_DIR


def test_the_long_save_keeps_a_played_saves_history(save_dir: Path) -> None:
    data, balance = load_game_data(DATA_DIR), load_balance(DATA_DIR)
    path = create_long_save(save_dir, data, balance, "long", until_ym=(2005, 3))
    state = saves.read_state(path)[0]
    assert state.turn == 2  # March 2005, to play
    db = sqlite3.connect(path)
    snaps = {t for (t,) in db.execute("select distinct turn from turn_snapshot")}
    assert snaps == {0, 1}
    assert db.execute("select count(*) from inbox_item").fetchone()[0] > 0
    assert db.execute("select count(*) from ledger_entry").fetchone()[0] > 0
    client = TestClient(create_app())
    game = client.get("/api/saves/long/game")
    assert game.status_code == 200, game.text
    assert game.json()["date_label"] == "Mar 2005"
    assert client.get("/api/saves/long/history").status_code == 200
    assert client.get("/api/saves/long/inbox").json()
