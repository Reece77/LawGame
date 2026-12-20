"""PT-M30c: a cached state is frozen out of the cyclic garbage collector's scans (a December
2034 state is some 1.7 million objects, and a full pass over them stalled whichever request it
landed in). Reading through the cache still returns the state a fresh load gives."""

from __future__ import annotations

import gc
from pathlib import Path

from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.db import saves
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.state_io import load_state


def test_a_cached_state_is_not_scanned_and_reads_as_a_fresh_load(save_dir: Path) -> None:
    client = TestClient(create_app())
    made = client.post("/api/saves", json={"slug": "gc", "firm_name": "Frozen LLP", "seed": 5})
    assert made.status_code == 200, made.text
    path = saves.open_save(save_dir, "gc")
    saves.forget_cached(path)
    try:
        state, balances = saves.read_state(path)
        assert gc.get_freeze_count() > 0
        tracked = {id(o) for o in gc.get_objects()}
        assert id(state) not in tracked
        assert all(id(p) not in tracked for p in state.people)

        with make_sessionmaker(shared_engine(path))() as session:
            fresh = load_state(session)
        assert saves.read_state(path)[0] == fresh == state
        assert saves.read_state(path)[1] == balances

        # a turn replaces the cached state: the next read caches and freezes the new one
        assert client.post("/api/saves/gc/advance").status_code == 200
        after = saves.read_state(path)[0]
        assert after.turn == state.turn + 1
        assert id(after) not in {id(o) for o in gc.get_objects()}
    finally:
        saves.forget_cached(path)
        gc.unfreeze()
