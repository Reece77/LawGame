"""PT-M19e: ADR PT-0013's rules registered as sim-core content rules (`ptk.sim.firmevents.content`):
a restricted template is never about a person flagged real, and `resign` and `reveal_tag` never
land on one; every other subject and effect passes."""

from __future__ import annotations

from dataclasses import replace

from simcore.hiring.records import with_people

from ptk.sim.data_models import Balance, GameData
from ptk.sim.firmevents.content import CONTENT
from tests.events_support import played


def test_real_people_rules(data: GameData, balance: Balance) -> None:
    state = played(data, balance, seed=3, turns=2)
    pid = next(p.id for p in state.people if not p.is_founder)
    restricted = next(t for t in data.event_templates if t.restricted)
    plain = next(t for t in data.event_templates if not t.restricted)
    before = CONTENT.bind(state)
    assert before.allows_subject(restricted, (pid,))
    assert before.refuse_effect("resign", f"person:{pid}") is None
    real = CONTENT.bind(with_people(state, [replace(state.person(pid), real=True)]))
    assert not real.allows_subject(restricted, (pid,))
    assert real.allows_subject(plain, (pid,))
    for effect in ("resign", "reveal_tag"):
        reason = real.refuse_effect(effect, f"person:{pid}")
        assert reason == f"{effect} may not target a real person (ADR PT-0013)"
    assert real.refuse_effect("morale_delta", f"person:{pid}") is None
    assert real.refuse_effect("resign", f"firm:{state.player.id}") is None
    assert real.refuse_texts(("anything",)) is None
