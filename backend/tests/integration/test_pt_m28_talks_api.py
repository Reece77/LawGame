"""PT-M28 sub-task 5: the Conversation endpoints. No schema names a hidden value; on the
practice save (a 60-lawyer firm in June 2008) the player pitches an RFP and holds its pitch
meeting, and by December holds a partner's pay talk, both from template moves without an LLM;
the classifier, under the mock adapter, offers only the kind's closed moves."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.db import saves
from tests.integration.test_matters_api import FORBIDDEN
from tests.integration.test_people_api import _schema_closure

ROOTS = ("TalksOut", "TalkPreviewOut", "TalkClassifyOut")
SLUG = "talks"
HIDDEN = FORBIDDEN | {"receptive", "skill", "trait", "priorit", "outcome", "value", "factor"}
PITCH = ["track_record", "listen"]
PAY = ["recognise", "explain_round"]


def test_no_talks_schema_names_a_hidden_value(save_dir: Path) -> None:
    spec = create_app().openapi()
    names = _schema_closure(spec, ROOTS)
    assert "TalkPromptOut" in names and "HeldTalkOut" in names
    for name in names:
        props = spec["components"]["schemas"][name].get("properties", {})
        for field in props:
            assert not any(word in field.lower() for word in HIDDEN), (name, field)


def _hold(client: TestClient, kind: str, sid: int, moves: list[str]) -> dict[str, Any]:
    base = f"/api/saves/{SLUG}/talks"
    first = client.post(f"{base}/preview", json={"kind": kind, "subject_id": sid})
    assert first.status_code == 200, first.text
    view = first.json()
    assert view["answers"] == [] and not view["complete"] and view["reaction"] == "level"
    keys = {m["key"] for m in view["moves"]}
    assert set(moves) <= keys
    rounds = [moves for _ in view["prompts"]]
    seen = client.post(
        f"{base}/preview", json={"kind": kind, "subject_id": sid, "rounds": rounds}
    ).json()
    assert seen["complete"] and len(seen["answers"]) == len(view["prompts"])
    assert seen["reaction"] in ("strong", "warm")  # positive moves read well
    held = client.post(f"{base}/hold", json={"kind": kind, "subject_id": sid, "rounds": rounds})
    assert held.status_code == 200, held.text
    again = client.post(f"{base}/hold", json={"kind": kind, "subject_id": sid, "rounds": rounds})
    assert again.status_code == 400  # once
    out: dict[str, Any] = held.json()
    return out


def test_pitch_a_client_and_hold_a_pay_talk(save_dir: Path) -> None:
    client = TestClient(create_app())
    assert client.post(f"/api/practice/pt-2008?slug={SLUG}").status_code == 200
    path = saves.open_save(save_dir, SLUG)
    pitched = None
    for _ in range(6):  # June to December 2008
        state = saves.read_state(path)[0]
        if pitched is None:
            rfp = next(
                (
                    r
                    for r in state.rivals.rfps
                    if r.player_invited
                    and r.status == "open"
                    and r.pitch is None
                    and r.award_turn > state.turn
                ),
                None,
            )
            if rfp is not None:
                fp = state.partnership.of(state.player.id)
                assert fp is not None and fp.mp_id is not None
                made = client.post(
                    f"/api/saves/{SLUG}/rfps/{rfp.id}/pitch", json={"team": [fp.mp_id]}
                )
                assert made.status_code == 200, made.text
                talks = client.get(f"/api/saves/{SLUG}/talks").json()
                assert {"kind": "pitch", "subject_id": rfp.id} in [
                    {"kind": t["kind"], "subject_id": t["subject_id"]} for t in talks["available"]
                ]
                cls = client.post(
                    f"/api/saves/{SLUG}/talks/classify",
                    json={"kind": "pitch", "subject_id": rfp.id, "text": "We know your business."},
                )
                assert cls.status_code == 200, cls.text
                assert set(cls.json()["moves"]) <= {
                    "track_record", "relationship", "offer_fee", "named_team", "listen",
                    "overclaim", "neutral",
                }  # fmt: skip
                out = _hold(client, "pitch", rfp.id, PITCH)
                assert out["held"][0]["kind"] == "pitch" and not out["held"][0]["delegated"]
                assert ("pitch", rfp.id) not in [
                    (t["kind"], t["subject_id"]) for t in out["available"]
                ]
                pitched = rfp.id
        game = client.get(f"/api/saves/{SLUG}/game").json()
        if game["blocking_event_id"] is not None:
            client.post(
                f"/api/saves/{SLUG}/events/{game['blocking_event_id']}/choose",
                json={"choice": "A"},
            )
        assert client.post(f"/api/saves/{SLUG}/advance").status_code == 200
    assert pitched is not None, "no RFP to pitch from June to November 2008"
    talks = client.get(f"/api/saves/{SLUG}/talks").json()
    pay = [t for t in talks["available"] if t["kind"] == "pay_talk"]
    assert pay, "December: an equity partner's pay talk"
    out = _hold(client, "pay_talk", pay[0]["subject_id"], PAY)
    assert [h["kind"] for h in out["held"]][:2] == ["pay_talk", "pitch"]
    # a merger talk on a deal that does not exist is refused, not a server error
    missing = client.post(
        f"/api/saves/{SLUG}/talks/preview", json={"kind": "merger", "subject_id": 999}
    )
    assert missing.status_code in (400, 404)
