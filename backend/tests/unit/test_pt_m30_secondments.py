"""PT-M30 sub-task 5 (ADR PT-0031 5): secondments: the checks, the lost hours, the client's
regard and the associate's skills, the return (or joining the client), recall, and the cap."""

from __future__ import annotations

from dataclasses import replace

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from simcore.hiring.records import with_people

from ptk.sim.careers import alumni, secondments
from ptk.sim.careers.actions import CareersAction, RecallSecondee, SecondAssociate
from ptk.sim.careers.models import CareersState
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.matters.staffing import fee_earners
from ptk.sim.player_actions import apply_action
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from tests.unit.test_pt_m30_alumni import _game_at, _loaded


def _state() -> GameState:
    return replace(_game_at(36).state, careers=CareersState())


def _associate(state: GameState, balance: Balance) -> int:
    c = balance.careers
    assert c is not None
    for pid in state.staff_ids(state.player.id):
        p = state.person(pid)
        if p.level in c.secondment.levels and not p.real and not p.is_founder:
            return pid
    raise LookupError("no associate")


def _client(state: GameState) -> int:
    return min(r.client_id for r in state.market.relationships if r.firm_id == state.player.id)


def _act(state: GameState, action: CareersAction, data: GameData, balance: Balance) -> GameState:
    out = apply_action(
        state, action, seq=1, rng=RngFactory(1), balance=balance, data=data, ledger_balances={}
    )
    return out.state


def _with(balance: Balance, **kw: object) -> Balance:
    c = balance.careers
    assert c is not None
    return balance.model_copy(
        update={"careers": c.model_copy(update={"secondment": c.secondment.model_copy(update=kw)})}
    )


def _second(months: int = 3, balance: Balance | None = None) -> tuple[GameState, int, int]:
    data, loaded = _loaded()
    balance = balance or loaded
    state = _state()
    pid, cid = _associate(state, balance), _client(state)
    state = _act(state, SecondAssociate(_founder(state), pid, cid, months), data, balance)
    return state, pid, cid


def _founder(state: GameState) -> int:
    return next(p for p in state.staff_ids(state.player.id) if state.person(p).is_founder)


def _score(state: GameState, cid: int) -> float:
    rel = state.market.relationship(cid, state.player.id)
    assert rel is not None
    return rel.score


def test_a_secondee_does_no_billable_work_for_the_firm() -> None:
    data, balance = _loaded()
    state, pid, _ = _second()
    (sec,) = state.careers.secondments
    assert sec.status == "out" and sec.person_id == pid
    assert pid in state.careers.seconded_ids()
    earner = next(
        f for f in fee_earners(state, state.player.id, data, balance) if f.person.id == pid
    )
    assert earner.other == earner.capacity  # every hour is spent at the client
    before = next(
        f for f in fee_earners(_state(), state.player.id, data, balance) if f.person.id == pid
    )
    assert before.other < before.capacity


def test_while_out_the_client_warms_and_the_associate_learns() -> None:
    _data, balance = _loaded()
    c = balance.careers
    assert c is not None
    state, pid, cid = _second(months=3)
    score0, person0 = _score(state, cid), state.person(pid)
    state = replace(state, turn=state.turn + 1)
    step = secondments.month(state, RngFactory(1), balance)
    assert _score(step.state, cid) == pytest.approx(min(100.0, score0 + c.secondment.score_a_month))
    for k in c.secondment.skills:
        assert step.state.person(pid).skills[k] == pytest.approx(
            min(20.0, person0.skills[k] + c.secondment.skill_a_month)
        )
    assert step.state.careers.secondments[0].status == "out"


def test_at_the_end_they_come_back_and_the_client_thinks_better_of_the_firm() -> None:
    _data, balance = _loaded()
    balance = _with(balance, join_bp=0)
    state, pid, cid = _second(months=3, balance=balance)
    state = replace(state, turn=state.careers.secondments[0].end_turn)
    score0 = _score(state, cid)
    step = secondments.month(state, RngFactory(1), balance)
    (sec,) = step.state.careers.secondments
    assert sec.status == "back"
    assert _score(step.state, cid) == pytest.approx(min(100.0, score0 + 5.0))
    assert pid not in step.state.careers.seconded_ids()
    assert any(i.template == "secondee_back" for i in step.log)


def test_one_who_joins_the_client_becomes_an_alum_in_its_legal_team() -> None:
    data, balance = _loaded()
    balance = _with(balance, join_bp=10_000)
    state, pid, cid = _second(months=3, balance=balance)
    state = replace(state, turn=state.careers.secondments[0].end_turn)
    step = secondments.month(state, RngFactory(1), balance)
    assert step.state.careers.secondments[0].status == "joined"
    e = step.state.employment_of(pid)
    assert e is not None and e.status == "notice" and e.end_reason == "client"
    assert pid in step.state.careers.seconded_ids()  # no billable work in the notice month
    # next month, phase 1 ends the notice and the alumni engine places them at the client
    assert e.end_turn is not None
    later = replace(step.state, turn=e.end_turn)
    ended = replace(e, status="ended")
    later = replace(later, employments=tuple(ended if x is e else x for x in later.employments))
    after, _ = alumni.after_notices(later, RngFactory(1), data, balance)
    alum = after.careers.alum(pid)
    assert alum is not None
    assert (alum.destination, alum.client_id, alum.to_client) == ("in_house", cid, True)


def test_the_return_draw_is_seeded() -> None:
    _, balance = _loaded()
    balance = _with(balance, join_bp=5_000)
    outcomes = []
    for seed in (1, 1, 2, 3, 4, 5, 6):
        state, _, _ = _second(months=3, balance=balance)
        state = replace(state, turn=state.careers.secondments[0].end_turn)
        outcomes.append(
            secondments.month(state, RngFactory(seed), balance).state.careers.secondments[0].status
        )
    assert outcomes[0] == outcomes[1]
    assert {"back", "joined"} == set(outcomes)


def test_recall_brings_them_back_early() -> None:
    data, balance = _loaded()
    state, pid, _ = _second(months=6)
    sid = state.careers.secondments[0].id
    state = _act(state, RecallSecondee(_founder(state), sid), data, balance)
    assert state.careers.secondments[0].status == "back"
    assert pid not in state.careers.seconded_ids()
    with pytest.raises(InvalidActionError):
        _act(state, RecallSecondee(_founder(state), sid), data, balance)


def test_the_checks() -> None:
    data, balance = _loaded()
    state = _state()
    you = _founder(state)
    pid, cid = _associate(state, balance), _client(state)
    for months in (2, 13):
        with pytest.raises(InvalidActionError):
            _act(state, SecondAssociate(you, pid, cid, months), data, balance)
    with pytest.raises(InvalidActionError):  # the founder is not an associate
        _act(state, SecondAssociate(you, you, cid, 3), data, balance)
    real = with_people(state, [replace(state.person(pid), real=True)])
    with pytest.raises(InvalidActionError):  # ADR PT-0013: never a real person
        _act(real, SecondAssociate(you, pid, cid, 3), data, balance)
    stranger = next(
        c.id
        for c in state.market.clients
        if state.market.relationship(c.id, state.player.id) is None
    )
    with pytest.raises(InvalidActionError):  # no relationship with the client
        _act(state, SecondAssociate(you, pid, stranger, 3), data, balance)
    once = _act(state, SecondAssociate(you, pid, cid, 3), data, balance)
    with pytest.raises(InvalidActionError):
        _act(once, SecondAssociate(you, pid, cid, 3), data, balance)


def test_at_most_the_share_cap_are_out_at_once() -> None:
    data, balance = _loaded()
    c = balance.careers
    assert c is not None
    state = _state()
    you, cid = _founder(state), _client(state)
    cap = max(
        1, secondments.associates(state, state.player.id, c) * c.secondment.max_share_bp // 10_000
    )
    pool = [
        p
        for p in state.staff_ids(state.player.id)
        if state.person(p).level in c.secondment.levels and not state.person(p).real
    ]
    assert len(pool) > cap
    for pid in pool[:cap]:
        state = _act(state, SecondAssociate(you, pid, cid, 3), data, balance)
    with pytest.raises(InvalidActionError):
        _act(state, SecondAssociate(you, pool[cap], cid, 3), data, balance)


@settings(max_examples=25, deadline=None)
@given(months=st.integers(3, 12), extra=st.integers(0, 14), seed=st.integers(1, 10_000))
def test_scores_and_skills_stay_in_range(months: int, extra: int, seed: int) -> None:
    _, balance = _loaded()
    c = balance.careers
    assert c is not None
    big = _with(balance, score_a_month=40.0, skill_a_month=6.0)
    state, pid, cid = _second(months=months, balance=big)
    for _ in range(months + extra):
        state = replace(state, turn=state.turn + 1)
        state = secondments.month(state, RngFactory(seed), big).state
        assert 0.0 <= _score(state, cid) <= 100.0
        for k in c.secondment.skills:
            assert 1.0 <= state.person(pid).skills[k] <= 20.0
    assert state.careers.secondments[0].status in ("back", "joined")
