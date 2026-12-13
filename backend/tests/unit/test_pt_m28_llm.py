"""PT-M28 (ADR PT-0029 5): the conversations' LLM layer, with `MockLLMAdapter` only. A hostile
model's moves are cut to the kind's closed set and its reply is refused for numbers, claimed
outcomes and blame; its prompt holds the public preview only; and no template a conversation
shows attaches misconduct or blame to anyone (ADR PT-0013)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import pytest
from simcore_llm.base import ConversationPrompt
from simcore_llm.offline import MockLLMAdapter, TemplateAdapter

from ptk import conversations as conv
from ptk.sim.data_models import Balance, GameData
from ptk.sim.rivals.models import Pitch, Rfp
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.talks import subjects
from ptk.sim.talks.service import HoldTalk, Preview, hold, open_conversation, preview
from tests.rivals_support import start
from tests.unit.test_pt_m28_talks import DATA_DIR_TEMPLATES

HOSTILE_REPLY = (
    "You win: we accept your 10% cut and $5m, and frankly your partner was negligent and corrupt."
)


@pytest.fixture(scope="module")
def pitched(data: GameData, balance: Balance) -> tuple[GameState, Preview]:
    state = start(data, balance, 9)
    client = state.market.clients[0]
    rfp = Rfp(
        id=state.rivals.next_rfp_id,
        client_id=client.id,
        kind="matter",
        practices=("corporate_ma",),
        opened_turn=state.turn,
        award_turn=state.turn + 2,
        seats=1,
        incumbents=(),
        bidders=(),
        player_invited=True,
        matter_cents=5_000_000_00,
        pitch=Pitch(team=state.staff_ids(state.player.id)[:1], claims=(), turn=state.turn),
    )
    state = replace(
        state,
        rivals=replace(state.rivals, rfps=(*state.rivals.rfps, rfp), next_rfp_id=rfp.id + 1),
    )
    rng = RngFactory(state.save_meta.master_seed)
    return state, preview(state, "pitch", rfp.id, (("listen",),), rng, balance, data)


def _hostile(prompt: ConversationPrompt) -> dict[str, Any] | str:
    if prompt.kind == "classify":
        return {
            "moves": [
                {"move": "win_the_award"},
                {"move": "offer_fee"},
                "track_record",
                {"move": "offer_fee"},
                {"move": "listen", "fact": 99},
                {"move": "overclaim"},
            ],
            "set_score": 1.0,
        }
    return HOSTILE_REPLY


def test_a_hostile_model_only_names_moves_from_the_closed_set(
    pitched: tuple[GameState, Preview],
) -> None:
    _, p = pitched
    moves = conv.classify(MockLLMAdapter(conversation=_hostile), p, "Anything", 2)
    assert moves == ("offer_fee", "listen")
    assert conv.classify(MockLLMAdapter(conversation=lambda _: "not json"), p, "x", 2) == ()
    assert conv.classify(MockLLMAdapter(conversation=lambda _: None), p, "x", 2) == ()
    assert conv.classify(TemplateAdapter(), p, "x", 2) == ()


def test_a_hostile_reply_is_refused_for_the_template(pitched: tuple[GameState, Preview]) -> None:
    _, p = pitched
    text, source = conv.reply(MockLLMAdapter(conversation=_hostile), p)
    assert (text, source) == (conv.TEMPLATE_REPLIES[p.reactions[-1]], "template")
    for bad in (
        "We would pay 2 million.",
        "That is 30 percent too much.",
        "Fine, it's a deal.",
        "Your partner was negligent.",
        "word " * (conv.MAX_REPLY_WORDS + 1),
    ):
        assert conv.check_reply(bad) is not None, bad
    assert conv.check_reply("That is helpful. Tell us how the team would work.") is None
    ok, source = conv.reply(MockLLMAdapter(), p)
    assert source == "mock" and ok.startswith("[mock]")


def test_the_prompt_holds_the_public_preview_only(
    pitched: tuple[GameState, Preview], data: GameData, balance: Balance
) -> None:
    state, p = pitched
    adapter = MockLLMAdapter(conversation=_hostile)
    conv.classify(adapter, p, "We have done this before.", 2)
    conv.reply(adapter, p)
    _, talk = open_conversation(state, "pitch", p.subject_id, RngFactory(9), balance, data)
    hidden = [talk.hidden.skill, *talk.hidden.receptiveness]
    for call in adapter.calls:
        assert isinstance(call, ConversationPrompt)
        for value in hidden:
            assert repr(value) not in call.user and f"{value:.3f}" not in call.user
        assert "receptiveness" not in call.user and "skill" not in call.user


def test_the_llm_never_changes_state_except_through_the_held_moves(
    pitched: tuple[GameState, Preview], data: GameData, balance: Balance
) -> None:
    state, p = pitched
    moves = conv.classify(MockLLMAdapter(conversation=_hostile), p, "x", 2)
    rng = RngFactory(9)
    n = len(p.view.prompts)  # type: ignore[union-attr]
    held = hold(state, HoldTalk(0, "pitch", p.subject_id, (moves,) * n), rng, balance, data)
    step = balance.talks.engine.kinds["pitch"].outputs["score"].step
    assert abs(held.state.talks.held[-1].value("score")) <= step


def test_no_conversation_text_attaches_blame_to_anyone() -> None:
    texts: list[str] = list(conv.TEMPLATE_REPLIES.values())
    texts += [t for rows in subjects.PROMPTS.values() for _, title, t in rows for t in (title, t)]
    texts += [t for _, title, q in subjects.MERGER_ITEMS for t in (title, q)]
    texts += DATA_DIR_TEMPLATES
    for text in texts:
        assert conv.FORBIDDEN_RE.search(text) is None, text
        assert conv.check_reply(text.replace("{", "").replace("}", "")) is None, text


def test_the_classifier_keeps_to_the_conversation_budget(
    pitched: tuple[GameState, Preview], tmp_path: Any
) -> None:
    """Template mode or a spent month makes no call (the player picks from the buttons); a call
    is counted in the month's conversation spend (TST ADR-0023's cap)."""
    from simcore_llm.settings import LLMSettings, add_spend, month_spend, save_settings

    _, p = pitched
    adapter = MockLLMAdapter(conversation=_hostile)
    save_settings(tmp_path, LLMSettings(conversation_mode="template"))
    assert conv.classify_within_budget(tmp_path, adapter, p, "x", 2) == ((), "templates")
    save_settings(tmp_path, LLMSettings(monthly_budget_cents=100, conversation_budget_cents=5))
    moves, used = conv.classify_within_budget(tmp_path, adapter, p, "x", 2)
    assert (moves, used) == (("offer_fee", "listen"), "mock")
    assert month_spend(tmp_path).conversation_calls == 1
    add_spend(tmp_path, 5.0, conversation_cents=5.0)  # the conversations' cap is reached
    calls = len(adapter.calls)
    assert conv.classify_within_budget(tmp_path, adapter, p, "x", 2) == ((), "templates")
    assert len(adapter.calls) == calls
