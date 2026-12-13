"""PT-M29 sub-tasks 4-6: challenge rankings, a save's mode and the tutorial, through saves and
the API. The tutorial is a row outside the game's state: on or off, the game is the same."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.db import challenge_rankings, saves, tutorial_io
from ptk.db.challenge_rankings import ChallengeRow
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.sim.data_models import Balance, GameData
from ptk.sim.modes.models import ModesState


def _row(save: str, result: str = "success", score: int = 1000, year: int = 2016) -> ChallengeRow:
    return ChallengeRow(
        save=save,
        firm_name="Firm LLP",
        challenge="back_from_the_brink",
        start="ny_2010_boutique",
        difficulty="standard",
        result=result,  # type: ignore[arg-type]
        year=year,
        month=4,
        score=score,
    )


def test_rankings_keep_each_challenge_s_best_rows(tmp_path: Path) -> None:
    for i, score in enumerate((900, 1200, 1000)):
        assert challenge_rankings.record(tmp_path, _row(f"s{i}", score=score), keep=2)
    assert not challenge_rankings.record(tmp_path, _row("s1", score=5000), keep=2)  # once a save
    assert challenge_rankings.record(tmp_path, _row("f", "failure", 0), keep=3)
    rows = challenge_rankings.read_rankings(tmp_path)
    assert [(r.save, r.score) for r in rows] == [("s1", 1200), ("s2", 1000), ("f", 0)]
    raw = json.loads((tmp_path / challenge_rankings.RANKINGS_FILE).read_text())
    assert raw["version"] == 1 and len(raw["rows"]) == 3


def test_an_unreadable_rankings_file_is_no_rows(tmp_path: Path) -> None:
    (tmp_path / challenge_rankings.RANKINGS_FILE).write_text("{not json")
    assert challenge_rankings.read_rankings(tmp_path) == []
    assert challenge_rankings.record(tmp_path, _row("s"), keep=5)
    assert len(challenge_rankings.read_rankings(tmp_path)) == 1


def test_a_judged_challenge_writes_its_row_once(
    save_dir: Path, data: GameData, balance: Balance
) -> None:
    saves.create_save(
        save_dir,
        "ch",
        firm_name="Crash LLP",
        scenario_id="biglaw_spinout",
        difficulty="standard",
        data=data,
        balance=balance,
        seed=4,
        challenge="through_the_crash",
    )
    path = saves.open_save(save_dir, "ch")
    state, _ = saves.read_state(path)
    mode = state.modes.mode
    assert mode is not None and mode.challenge == "through_the_crash" and mode.result is None
    # judged in this month, as the turn's judge records a verdict
    done = replace(state, modes=ModesState(replace(mode, result="failure", result_turn=0)))
    saves._record_challenge(path, state, done, balance)
    saves._record_challenge(path, done, done, balance)  # already judged: nothing more
    rows = challenge_rankings.read_rankings(save_dir)
    assert [(r.save, r.challenge, r.result, r.year, r.month) for r in rows] == [
        ("ch", "through_the_crash", "failure", 2005, 1)
    ]


@pytest.fixture
def client(save_dir: Path) -> TestClient:
    return TestClient(create_app())


def test_challenges_and_meta_for_new_game(client: TestClient) -> None:
    meta = client.get("/api/meta").json()
    ny = next(s for s in meta["scenarios"] if s["id"] == "ny_2010_boutique")
    assert ny["founding_label"] == "Jan 2010"
    spin = next(s for s in meta["scenarios"] if s["id"] == "biglaw_spinout")
    assert spin["founding_label"] == "Jan 2005"
    challenges = {c["id"]: c for c in client.get("/api/challenges").json()}
    brink = challenges["back_from_the_brink"]
    assert brink["starts"] == ["ny_2010_boutique"] and brink["deadline_label"] == "April 2016"
    assert brink["goals"] == ["Place in the top 200 of the revenue table for fiscal 2015"]
    assert challenges["through_the_crash"]["limits"] == ["no lay-offs"]


def test_a_challenge_the_start_cannot_play_is_refused(client: TestClient) -> None:
    made = client.post(
        "/api/saves",
        json={"slug": "bad", "firm_name": "Bad LLP", "seed": 1, "challenge": "founders_firm"},
    )
    assert made.status_code == 400 and made.json()["code"] == "invalid_mode"


def test_mode_and_tutorial_round_trip(client: TestClient, save_dir: Path) -> None:
    made = client.post(
        "/api/saves",
        json={
            "slug": "tut",
            "firm_name": "Tutorial LLP",
            "seed": 2,
            "challenge": "through_the_crash",
            "tutorial": True,
        },
    )
    assert made.status_code == 200, made.text
    mode = client.get("/api/saves/tut/mode").json()
    assert mode["kind"] == "challenge" and mode["start_label"] == "Jan 2005"
    assert mode["challenge"]["id"] == "through_the_crash" and mode["result"] is None
    t = client.get("/api/saves/tut/tutorial").json()
    assert t["on"] and not t["skipped"] and t["month"] == 1 and t["current"] == "welcome"
    assert [s["key"] for s in t["steps"]][:2] == ["welcome", "first_hire"]
    assert client.post("/api/saves/tut/advance").status_code == 200
    t = client.get("/api/saves/tut/tutorial").json()
    assert t["month"] == 2 and t["steps"][0]["done"] and t["current"] != "welcome"
    skipped = client.post("/api/saves/tut/tutorial/skip").json()
    assert skipped["skipped"] and skipped["current"] is None
    again = client.post("/api/saves/tut/tutorial", json={"on": True}).json()
    assert again["on"] and not again["skipped"] and again["steps"][0]["done"]
    off = client.post("/api/saves/tut/tutorial", json={"on": False}).json()
    assert not off["on"] and off["current"] is None
    rankings = client.get("/api/challenge-rankings").json()
    assert {r["challenge"] for r in rankings} >= {"back_from_the_brink", "through_the_crash"}
    assert all(r["rows"] == [] for r in rankings)  # nothing judged yet


def test_a_save_without_the_tutorial_has_it_off(
    save_dir: Path, data: GameData, balance: Balance
) -> None:
    saves.create_save(
        save_dir,
        "plain",
        firm_name="Plain LLP",
        scenario_id="biglaw_spinout",
        difficulty="standard",
        data=data,
        balance=balance,
        seed=3,
    )
    path = saves.open_save(save_dir, "plain")
    saves.run_turn(path, balance, data, answer_critical=True)
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session:
        assert tutorial_io.load_tutorial(session) == tutorial_io.OFF


def test_the_tutorial_changes_no_result(save_dir: Path, data: GameData, balance: Balance) -> None:
    """The first year (to the first December's end) with the tutorial on and off: every
    month's snapshot, entries and log, and the final state, are the same."""
    results = {}
    for on in (False, True):
        slug = f"t{int(on)}"
        saves.create_save(
            save_dir,
            slug,
            firm_name="Same LLP",
            scenario_id="biglaw_spinout",
            difficulty="standard",
            data=data,
            balance=balance,
            seed=5,
            tutorial=on,
        )
        path = saves.open_save(save_dir, slug)
        months = []
        for _ in range(13):
            r = saves.run_turn(path, balance, data, answer_critical=True)
            months.append((r.snapshot, r.ledger_entries, r.log_items))
        state, balances = saves.read_state(path)
        meta = replace(state.save_meta, name="same")
        results[on] = (months, replace(state, save_meta=meta), balances)
        with make_sessionmaker(shared_engine(path))() as session:
            done = tutorial_io.load_tutorial(session).done
        assert ("first_december" in done) == on
    assert results[False] == results[True]


def test_a_judged_challenge_keeps_its_name_and_verdict(client: TestClient, save_dir: Path) -> None:
    from ptk.db.modes_io import write_modes
    from ptk.sim.modes.models import GameMode

    made = client.post(
        "/api/saves",
        json={"slug": "done", "firm_name": "Done LLP", "seed": 6, "challenge": "through_the_crash"},
    )
    assert made.status_code == 200, made.text
    path = saves.open_save(save_dir, "done")
    judged = GameMode(
        kind="challenge",
        challenge="through_the_crash",
        result="success",
        result_turn=71,
        score=1200,
    )
    with make_sessionmaker(shared_engine(path))() as session, session.begin():
        write_modes(session, ModesState(judged))
    mode = client.get("/api/saves/done/mode").json()
    assert mode["challenge"]["name"] == "Through the crash"
    assert (mode["result"], mode["result_label"], mode["score"]) == ("success", "Dec 2010", 1200)
