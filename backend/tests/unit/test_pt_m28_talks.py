"""PT-M28 (ADR PT-0029): conversations on sim-core's `simcore.talks`. Each of the six kinds is
held through `HoldTalk`, moves only its own lever, within its data's bounds; holding one twice,
or with the wrong number of answers, is refused; the same answers give the same result; the
screen's preview carries no hidden value; and a game that holds none plays as before."""

from __future__ import annotations

from dataclasses import replace

import pytest
import yaml
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from simcore.kernel.calendar import ym_to_turn
from simcore.kernel.errors import HiddenValueError
from simcore.kernel.hidden import check_public

from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.mergers.models import Terms
from ptk.sim.partnership.common import put
from ptk.sim.partnership.laterals import accept_probability
from ptk.sim.partnership.models import Approach, LateralCandidate, with_approach, with_lateral
from ptk.sim.player_actions import action_from_payload, action_payload
from ptk.sim.rivals.models import Pitch, Rfp
from ptk.sim.rivals.rfp import player_score
from ptk.sim.state import GameState
from ptk.sim.streams import STREAM_IDS, RngFactory
from ptk.sim.talks import subjects
from ptk.sim.talks.models import talk_value
from ptk.sim.talks.service import HoldTalk, hold, open_conversation, preview
from tests.conftest import DATA_DIR
from tests.events_support import open_event
from tests.mergers_support import forced, targets
from tests.rivals_support import start

SEED = 5
_INBOX = yaml.safe_load((DATA_DIR / "inbox_templates.yaml").read_text())["templates"]["talk_held"]
DATA_DIR_TEMPLATES = [_INBOX["title"], _INBOX["body"]]


@pytest.fixture(scope="module")
def base(data: GameData, balance: Balance) -> GameState:
    return start(data, balance, SEED)


def _rng(state: GameState) -> RngFactory:
    return RngFactory(state.save_meta.master_seed)


def _hold(
    state: GameState, kind: str, sid: int, moves: tuple[str, ...], data: GameData, b: Balance
) -> GameState:
    _, talk = open_conversation(state, kind, sid, _rng(state), b, data)
    rounds = tuple(moves for _ in talk.prompts)
    action = HoldTalk(actor_id=0, talk=kind, subject_id=sid, rounds=rounds)
    return hold(state, action, _rng(state), b, data).state


def _with_rfp(state: GameState, kind: str = "matter") -> tuple[GameState, Rfp]:
    client = state.market.clients[0]
    team = state.staff_ids(state.player.id)[:1]
    rfp = Rfp(
        id=state.rivals.next_rfp_id,
        client_id=client.id,
        kind=kind,  # type: ignore[arg-type]
        practices=("corporate_ma",),
        opened_turn=state.turn,
        award_turn=state.turn + 2,
        seats=1,
        incumbents=(),
        bidders=(),
        player_invited=True,
        matter_cents=5_000_000_00,
        pitch=Pitch(team=team, claims=(), turn=state.turn),
    )
    rivals = replace(
        state.rivals, rfps=(*state.rivals.rfps, rfp), next_rfp_id=state.rivals.next_rfp_id + 1
    )
    return replace(state, rivals=rivals), rfp


def _equity(state: GameState) -> int:
    fp = state.partnership.of(state.player.id)
    assert fp is not None
    return next(p.person_id for p in fp.partners if p.equity and p.person_id != fp.mp_id)


def _december(state: GameState) -> GameState:
    y = state.save_meta.start_ym[0]
    return replace(state, turn=ym_to_turn(y, 12, state.save_meta.start_ym))


def test_streams_are_registered() -> None:
    assert (STREAM_IDS["talk_open"], STREAM_IDS["talk_delegate"], STREAM_IDS["talk_meeting"]) == (
        340,
        341,
        342,
    )


def test_a_pitch_meeting_moves_the_award_score_within_its_step(
    base: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _with_rfp(base)
    before = player_score(state, rfp, data, balance)
    good = _hold(state, "pitch", rfp.id, ("track_record", "offer_fee"), data, balance)
    bad = _hold(state, "pitch", rfp.id, ("overclaim",), data, balance)
    term = talk_value(good.talks, state.player.id, "pitch", rfp.id, "score")
    assert 0 < term <= 0.4
    assert player_score(good, rfp, data, balance) == pytest.approx(before + term)
    assert -0.4 <= talk_value(bad.talks, state.player.id, "pitch", rfp.id, "score") < 0
    # the fee concession: a big matter only, at talks.pitch_fee_cut_bp
    assert talk_value(good.talks, state.player.id, "pitch", rfp.id, "fee_cut") == 0.05
    panel_state, panel = _with_rfp(base, "panel")
    panel_held = _hold(panel_state, "pitch", panel.id, ("offer_fee",), data, balance)
    assert talk_value(panel_held.talks, state.player.id, "pitch", panel.id, "fee_cut") == 0.0
    with pytest.raises(InvalidActionError):  # once per RFP
        _hold(good, "pitch", rfp.id, ("listen",), data, balance)


def test_no_conversation_leaves_every_hook_at_zero(
    base: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _with_rfp(base)
    assert state.talks.held == ()
    for kind, value in (("pitch", "score"), ("lateral", "accept"), ("merger", "goodwill")):
        assert talk_value(state.talks, state.player.id, kind, rfp.id, value) == 0.0


def test_a_lateral_interview_moves_the_terms_within_their_bounds(
    base: GameState, data: GameData, balance: Balance
) -> None:
    fp = base.partnership.of(base.player.id)
    assert fp is not None
    pid = next(p.id for p in base.people if fp.partner(p.id) is None)
    cand = LateralCandidate(
        person_id=pid,
        firm_id=base.player.id,
        search_id=1,
        practice="corporate_ma",
        ask_cents=1_000_000_00,
        guarantee_ask_years=2,
        book_lo_cents=1,
        book_hi_cents=2,
        client_ids=(),
        conflict_ids=(),
        created_turn=base.turn,
        expires_turn=base.turn + 3,
        diligence=True,
    )
    state = put(base, with_lateral(fp, cand))
    held = _hold(state, "lateral", pid, ("sell_platform", "discuss_book"), data, balance)
    after = held.partnership.of(base.player.id)
    assert after is not None
    new = after.lateral(pid)
    assert new is not None
    assert 0.95 * cand.ask_cents <= new.ask_cents <= cand.ask_cents
    assert abs(new.guarantee_ask_years - cand.guarantee_ask_years) <= 1
    term = talk_value(held.talks, base.player.id, "lateral", pid, "accept")
    assert 0 < term <= 0.5
    offered = replace(new, offer_comp_cents=new.ask_cents, offer_guarantee_years=1)
    assert accept_probability(offered, balance, term) > accept_probability(offered, balance)


def test_a_pay_talk_is_held_in_december_and_nudges_confidence(
    base: GameState, data: GameData, balance: Balance
) -> None:
    pid = _equity(base)
    state = _december(base)
    with pytest.raises(InvalidActionError):  # outside December
        _hold(replace(state, turn=state.turn + 1), "pay_talk", pid, ("listen",), data, balance)
    held = _hold(state, "pay_talk", pid, ("recognise", "listen"), data, balance)
    fp = held.partnership.of(base.player.id)
    assert fp is not None and fp.partner(pid) is not None
    nudge = fp.partner(pid).nudge  # type: ignore[union-attr]
    assert 0 < nudge <= 3
    with pytest.raises(InvalidActionError):  # once a month
        _hold(held, "pay_talk", pid, ("listen",), data, balance)


def test_a_retention_talk_nudges_the_approached_partner(
    base: GameState, data: GameData, balance: Balance
) -> None:
    pid = _equity(base)
    fp = base.partnership.of(base.player.id)
    assert fp is not None
    a = Approach(
        id=base.partnership.next_approach_id,
        firm_id=base.player.id,
        person_id=pid,
        suitor_key="x",
        suitor_name="A rival firm",
        suitor_firm_id=None,
        offer_comp_cents=2_000_000_00,
        guarantee_years=2,
        made_turn=base.turn,
        respond_by_turn=base.turn + 1,
    )
    state = put(base, with_approach(fp, a))
    held = _hold(state, "rainmaker", a.id, ("call_bluff",), data, balance)
    after = held.partnership.of(base.player.id)
    assert after is not None
    assert -3 <= after.partner(pid).nudge < 0  # type: ignore[union-attr]


def test_a_client_crisis_answers_the_event_and_moves_the_relationship(
    base: GameState, data: GameData, balance: Balance
) -> None:
    client = base.market.clients[0]
    state, event = open_event(base, party_id=client.id, severity="critical")
    state = replace(
        state,
        events=replace(
            state.events,
            events=tuple(
                replace(e, trigger="client_walkout") if e.id == event.id else e
                for e in state.events.events
            ),
        ),
    )
    held = _hold(state, "client_crisis", event.id, ("fee_holiday", "senior_time"), data, balance)
    answered = next(e for e in held.events.events if e.id == event.id)
    assert answered.chosen in ("A", "B")
    rel = talk_value(held.talks, base.player.id, "client_crisis", event.id, "relationship")
    assert 0 < rel <= 5


def test_merger_talks_move_the_answer_within_goodwill_step(
    data: GameData, balance: Balance
) -> None:
    from tests.mergers_support import played

    state, _ = played(data, balance, 2, months=1)
    firm = targets(state, data, balance)[0]
    terms = Terms(5_000, "ours", "ours", "lockstep", "ours")
    state, deal = forced(state, firm, terms, data, balance, stage="talks")
    rng = _rng(state)
    from ptk.sim.talks.service import open_merger

    m = open_merger(state, deal.id, rng, balance, data)
    action = HoldTalk(0, "merger", deal.id, tuple(("make_case", "listen") for _ in m.items))
    held = hold(state, action, rng, balance, data).state
    goodwill = talk_value(held.talks, state.player.id, "merger", deal.id, "goodwill")
    assert 0 < goodwill <= balance.talks.goodwill_step


def test_the_wrong_number_of_answers_is_refused_and_unknown_moves_are_neutral(
    base: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _with_rfp(base)
    with pytest.raises(InvalidActionError):
        hold(state, HoldTalk(0, "pitch", rfp.id, (("listen",),)), _rng(state), balance, data)
    held = _hold(state, "pitch", rfp.id, ("shout", "bribe"), data, balance)
    h = held.talks.held[-1]
    assert set(h.moves) == {"neutral"} and h.value("score") == 0.0


def test_the_same_answers_give_the_same_result_and_replay_from_the_log(
    base: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _with_rfp(base)
    action = HoldTalk(0, "pitch", rfp.id, (("listen",), ("offer_fee",), ("named_team",)))
    a = hold(state, action, _rng(state), balance, data).state
    b = hold(state, action, _rng(state), balance, data).state
    assert a == b
    assert action_from_payload(action_payload(action)) == action


def test_the_preview_carries_no_hidden_value(
    base: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _with_rfp(base)
    p = preview(state, "pitch", rfp.id, (("listen",),), _rng(state), balance, data)
    check_public(p)
    assert len(p.reactions) == 1 and p.view.outcome is None
    with pytest.raises(HiddenValueError):
        check_public(subjects.opening(state, "pitch", rfp.id, balance, data))


PAY_MOVES = ("explain_round", "recognise", "promise_points", "move_up", "hold_gate", "warn")


@settings(
    max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    moves=st.lists(
        st.lists(st.sampled_from((*PAY_MOVES, "listen", "ghost")), max_size=4).map(tuple),
        min_size=3,
        max_size=3,
    )
)
def test_a_pay_talk_never_moves_confidence_beyond_its_step(
    base: GameState, data: GameData, balance: Balance, moves: list[tuple[str, ...]]
) -> None:
    state = _december(base)
    pid = _equity(state)
    action = HoldTalk(0, "pay_talk", pid, tuple(moves))
    held = hold(state, action, _rng(state), balance, data).state
    fp = held.partnership.of(state.player.id)
    assert fp is not None
    step = balance.talks.engine.kinds["pay_talk"].outputs["confidence"].step
    assert abs(fp.partner(pid).nudge) <= step  # type: ignore[union-attr]
