"""PT-M28 sub-task 4 (note Part E): the executive committee holds conversations by rule.

The Conversations area was off by default (`opt_in`) until PT-M30b turned it on (the product
manager, 2026-12-20): "every area" now includes it. Given, its owner holds the pitch meeting for
each RFP the firm pitched, interviews lateral candidates after diligence and, in December,
holds pay talks with the partners whose share of last year's allocation is below their share of
this year's work, each a delegated `HoldTalk` (the holder's skill, stream `talk_delegate`).
Merger talks, client crises and rainmaker talks are never delegated, and the player cannot
claim a delegated talk."""

from __future__ import annotations

from dataclasses import replace

import pytest
from simcore.kernel.calendar import ym_to_turn

from ptk.sim.automation import owners
from ptk.sim.automation.rules import PAY_MOVES, PITCH_MOVES, conversations
from ptk.sim.automation.run import AutoRun, area_gen
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.partnership.common import put
from ptk.sim.partnership.models import with_partner
from ptk.sim.player_actions import apply_action
from ptk.sim.rivals.models import Pitch, Rfp
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.talks.models import talk_value
from ptk.sim.talks.service import HoldTalk, open_conversation
from tests.automation_support import automate_all, give
from tests.seats_support import funded, led_firm, mp

AREA = "conversations"


@pytest.fixture(scope="module")
def firm(data: GameData, balance: Balance) -> GameState:
    return led_firm(data, balance, seed=2, lawyers=60)


@pytest.fixture(scope="module")
def given(firm: GameState, data: GameData, balance: Balance) -> GameState:
    people = owners.eligible_people(firm, firm.player.id, AREA, 0, balance, data)
    assert people, "an executive committee member may own the area"
    return give(firm, data, balance, AREA, people[0])


def _rng(state: GameState) -> RngFactory:
    return RngFactory(state.save_meta.master_seed)


def _run(state: GameState, data: GameData, b: Balance, *, right: bool = True) -> GameState:
    o = state.automation.owner(state.player.id, AREA, 0)
    assert o is not None
    gen = area_gen(_rng(state), state.turn, owners.area_index(b, AREA), o.firm_id, o.slot)
    run = AutoRun(state, _rng(state), b, data, funded(state), o, gen, right)
    conversations(run)
    return run.state


def _pitched(state: GameState, kind: str = "matter") -> tuple[GameState, Rfp]:
    client = state.market.clients[0]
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
        pitch=Pitch(team=state.staff_ids(state.player.id)[:1], claims=(), turn=state.turn),
    )
    rivals = replace(
        state.rivals, rfps=(*state.rivals.rfps, rfp), next_rfp_id=state.rivals.next_rfp_id + 1
    )
    return replace(state, rivals=rivals), rfp


def _december(state: GameState) -> GameState:
    y = state.save_meta.start_ym[0]
    return replace(state, turn=ym_to_turn(y + 1, 12, state.save_meta.start_ym))


def test_the_area_is_on_by_default(firm: GameState, data: GameData, balance: Balance) -> None:
    a = balance.automation.areas[AREA]
    assert not a.opt_in and a.seat == "executive_committee"  # PT-M30b: on by default
    assert AREA in owners.area_keys(balance)
    assert AREA in owners.default_area_keys(balance)
    # it is the last area, so every other area keeps its stream key (`auto_quality`)
    assert owners.area_keys(balance)[-1] == AREA


def test_an_opt_in_area_is_left_by_every_area(
    firm: GameState, data: GameData, balance: Balance
) -> None:
    """`opt_in` still works: an opt-in area is not given by "automate every area"."""
    areas = dict(balance.automation.areas)
    areas[AREA] = areas[AREA].model_copy(update={"opt_in": True})
    bal = balance.model_copy(
        update={"automation": balance.automation.model_copy(update={"areas": areas})}
    )
    assert AREA not in owners.default_area_keys(bal)
    every = automate_all(firm, data, bal)
    assert every.automation.owners
    assert every.automation.owner(every.player.id, AREA, 0) is None


def test_the_owner_holds_each_pitched_rfps_meeting(
    given: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _pitched(given)
    after = _run(state, data, balance)
    held = after.talks.latest(after.player.id, "pitch", rfp.id)
    assert held is not None and held.delegated
    assert set(held.moves) == set(PITCH_MOVES)
    score = talk_value(after.talks, after.player.id, "pitch", rfp.id, "score")
    assert 0 < score <= 0.4  # two positive moves, within the kind's step
    # no fee concession unless the guardrail allows it
    assert talk_value(after.talks, after.player.id, "pitch", rfp.id, "fee_cut") == 0.0
    # held once: the next month's run leaves it
    again = _run(after, data, balance)
    assert len(again.talks.held) == len(after.talks.held)
    # the same month and seed hold it the same way
    assert _run(state, data, balance).talks == after.talks


def test_a_fee_concession_only_under_its_guardrail(
    given: GameState, data: GameData, balance: Balance
) -> None:
    from ptk.sim.automation.actions import SetAreaSettings, apply_automation_action

    o = given.automation.owner(given.player.id, AREA, 0)
    assert o is not None
    out = apply_automation_action(
        given,
        SetAreaSettings(
            mp(given), AREA, 0, o.limit_cents, o.monthly_cents, guardrails=(("fee_move", 1),)
        ),
        seq=1,
        rng=_rng(given),
        b=balance,
        data=data,
        ledger_balances=funded(given),
    )
    state, rfp = _pitched(out.state)
    after = _run(state, data, balance)
    assert talk_value(after.talks, after.player.id, "pitch", rfp.id, "fee_cut") == 0.05
    panel_state, panel = _pitched(out.state, "panel")  # a panel review offers no fee move
    held = _run(panel_state, data, balance).talks.latest(after.player.id, "pitch", panel.id)
    assert held is not None and "offer_fee" not in held.moves


def test_a_mistake_holds_with_the_first_move_only(
    given: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _pitched(given)
    held = _run(state, data, balance, right=False).talks.latest(state.player.id, "pitch", rfp.id)
    assert held is not None and set(held.moves) == {PITCH_MOVES[0]}


def _gapped(state: GameState) -> tuple[GameState, list[int]]:
    """Equity partners with last year's allocation and this year's work set so the first two
    (widest gap first) are under-paid for their work and the rest are not."""
    fp = state.partnership.of(state.player.id)
    assert fp is not None
    eq = [p for p in fp.partners if p.equity and p.person_id != fp.mp_id]
    assert len(eq) >= 3
    under = [eq[1].person_id, eq[0].person_id]
    for i, p in enumerate(eq):
        comp = {0: 80, 1: 50}.get(i, 120)
        work = {0: 120, 1: 150}.get(i, 100)
        fp = with_partner(
            fp, replace(p, comp_last_cents=comp * 1_000_000, working_ytd_cents=work * 1_000_000)
        )
    return put(state, fp), under


def test_december_pay_talks_go_to_the_under_paid_partners(
    given: GameState, data: GameData, balance: Balance
) -> None:
    state, under = _gapped(_december(given))
    after = _run(state, data, balance)
    pay = [h for h in after.talks.held if h.kind == "pay_talk"]
    assert [h.subject_id for h in pay] == under  # widest gap first
    fp, fp0 = after.partnership.of(after.player.id), state.partnership.of(state.player.id)
    assert fp is not None and fp0 is not None
    for h in pay:
        assert h.delegated and set(h.moves) == set(PAY_MOVES)
        p, p0 = fp.partner(h.subject_id), fp0.partner(h.subject_id)
        assert p is not None and p0 is not None
        moved = dict(h.values)["confidence"]
        assert 0 < moved <= 3.0  # within the step
        assert p.nudge == pytest.approx(p0.nudge + moved)  # through Partner.nudge alone
    # outside December: no pay talk
    off, _ = _gapped(given)
    assert not [h for h in _run(off, data, balance).talks.held if h.kind == "pay_talk"]


def test_pay_talks_stop_at_the_guardrail(
    given: GameState, data: GameData, balance: Balance
) -> None:
    from ptk.sim.automation.actions import SetAreaSettings, apply_automation_action

    o = given.automation.owner(given.player.id, AREA, 0)
    assert o is not None
    out = apply_automation_action(
        given,
        SetAreaSettings(
            mp(given), AREA, 0, o.limit_cents, o.monthly_cents, guardrails=(("pay_talks", 1),)
        ),
        seq=1,
        rng=_rng(given),
        b=balance,
        data=data,
        ledger_balances=funded(given),
    )
    state, under = _gapped(_december(out.state))
    pay = [h for h in _run(state, data, balance).talks.held if h.kind == "pay_talk"]
    assert [h.subject_id for h in pay] == under[:1]


def test_the_delegate_draw_is_seeded_and_uses_the_holders_skill(
    given: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _pitched(given)
    holder = owners.eligible_people(state, state.player.id, AREA, 0, balance, data)[0]
    a = open_conversation(
        state, "pitch", rfp.id, _rng(state), balance, data, delegated=True, holder=holder
    )[1]
    b = open_conversation(
        state, "pitch", rfp.id, _rng(state), balance, data, delegated=True, holder=holder
    )[1]
    own = open_conversation(state, "pitch", rfp.id, _rng(state), balance, data)[1]
    assert a == b
    band = balance.talks.engine.skill
    assert band.lo <= a.hidden.skill <= band.hi
    # the prompts and receptiveness come from `talk_open` alone; only the skill is the delegate's
    assert a.prompts == own.prompts and a.hidden.receptiveness == own.hidden.receptiveness


@pytest.mark.parametrize("kind", ["merger", "client_crisis", "rainmaker"])
def test_one_offs_and_crises_are_never_delegated(
    given: GameState, data: GameData, balance: Balance, kind: str
) -> None:
    with pytest.raises(InvalidActionError, match="never delegated"):
        open_conversation(given, kind, 1, _rng(given), balance, data, delegated=True)


def test_the_player_cannot_claim_a_delegated_talk(
    given: GameState, data: GameData, balance: Balance
) -> None:
    state, rfp = _pitched(given)
    _, talk = open_conversation(state, "pitch", rfp.id, _rng(state), balance, data)
    rounds = tuple(("listen",) for _ in talk.prompts)
    with pytest.raises(InvalidActionError):
        apply_action(
            state,
            HoldTalk(mp(state), "pitch", rfp.id, rounds, delegated=True),
            seq=1,
            rng=_rng(state),
            balance=balance,
            data=data,
            ledger_balances=funded(state),
        )
