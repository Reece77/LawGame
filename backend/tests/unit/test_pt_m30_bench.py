"""PT-M30 sub-task 4 (ADR PT-0031 4): the bench: appointments, recusal, the founder's offer."""

from __future__ import annotations

from dataclasses import replace

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from simcore.kernel.calendar import MONTHS_PER_YEAR

from ptk.sim.careers import bench
from ptk.sim.careers.actions import AcceptBench, DeclineBench
from ptk.sim.careers.models import BenchOffer, with_offer
from ptk.sim.data_models import Balance
from ptk.sim.errors import InvalidActionError
from ptk.sim.family.succession import candidates, player_id
from ptk.sim.founder.legacy import legacy_of
from ptk.sim.founder.models import with_life
from ptk.sim.founder.persona import new_life
from ptk.sim.matters.models import Matter
from ptk.sim.matters.progress import assign_judge
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from tests.unit.test_pt_m30_alumni import _act, _loaded, _state
from tests.unit.test_pt_m30_revolving import _partners


def _b(balance: Balance, **changes: object) -> Balance:
    c = balance.careers
    assert c is not None
    b = c.bench.model_copy(update=changes)
    return balance.model_copy(update={"careers": c.model_copy(update={"bench": b})})


def _appointed() -> tuple[GameState, GameState]:
    data, balance = _loaded()
    state = _state()
    sure = _b(balance, partner_bp_year=10_000 * 24, other_weight=1.0, min_age=18, max_age=99)
    c = sure.careers
    assert c is not None
    step = bench.appointments(state, RngFactory(9), data, sure, c)
    return state, step.state


def test_partners_are_appointed_through_the_departure_hook() -> None:
    data, _ = _loaded()
    before, after = _appointed()
    appts = after.careers.appointments
    assert appts
    for a in appts:
        person = after.person(a.person_id)
        assert not person.real and not person.is_founder
        e = after.employment_of(a.person_id)
        assert e is not None and e.status == "notice" and e.end_reason == "bench"
        judge = after.market.judge(a.judge_id)
        assert judge.id > bench.APPOINTED_BASE and not judge.real
        assert judge.firm_id == before.player.id and judge.person_id == a.person_id
        assert judge.from_turn == a.sits_turn == e.end_turn
        assert judge.court in {b.court for b in data.careers.bench_courts}
        assert (judge.first_name, judge.last_name) == (person.first_name, person.last_name)
    assert len({a.judge_id for a in appts}) == len(appts)
    # every judge made at creation is untouched
    assert after.market.judges[: len(before.market.judges)] == before.market.judges


def _case(state: GameState, court: str) -> Matter:
    m = next(m for m in state.market.matters if m.firm_id == state.player.id)
    return replace(m, court=court, judge_id=None, opened_turn=state.turn + 24)


@settings(max_examples=200, deadline=None)
@given(u=st.floats(0.0, 0.999999))
def test_a_judge_from_the_firm_never_sits_on_its_cases(u: float) -> None:
    data, balance = _loaded()
    _, after = _appointed()
    for a in after.careers.appointments:
        matter = _case(after, a.court)
        out = assign_judge(matter, after.market, u, data, balance)
        assert out.judge_id is not None
        judge = after.market.judge(out.judge_id)
        assert judge.firm_id != matter.firm_id
        # another firm's case may draw them (they recuse only from their own firm's)
        other = replace(matter, firm_id=matter.firm_id + 999)
        sitting = [
            j for j in after.market.judges if j.court == a.court and j.sits(matter.opened_turn)
        ]
        picked = assign_judge(other, after.market, u, data, balance)
        assert picked.judge_id == sitting[min(int(u * len(sitting)), len(sitting) - 1)].id


def test_with_no_appointed_judge_the_draw_is_as_before() -> None:
    data, balance = _loaded()
    state = _state()
    m = _case(state, "sdny")
    sitting = [j for j in state.market.judges if j.court == "sdny" and j.sits(m.opened_turn)]
    for u in (0.0, 0.3, 0.77, 0.999):
        out = assign_judge(m, state.market, u, data, balance)
        assert out.judge_id == sitting[min(int(u * len(sitting)), len(sitting) - 1)].id


# --- The founder -------------------------------------------------------------------------------


def _founder_aged(state: GameState, age: int) -> GameState:
    you = player_id(state)
    assert you is not None
    p = state.person(you)
    birth = state.turn - age * MONTHS_PER_YEAR - 1
    return replace(
        state,
        people=tuple(replace(p, birth_turn=birth) if x.id == you else x for x in state.people),
    )


def _offered(state: GameState) -> tuple[GameState, int]:
    you = player_id(state)
    assert you is not None
    offer = BenchOffer(1, you, state.player.id, "sdny", state.turn, state.turn + 2)
    return replace(state, careers=with_offer(state.careers, offer)), you


def test_the_founder_is_offered_a_seat_in_the_age_band() -> None:
    data, balance = _loaded()
    sure = _b(balance, founder_bp_year=10_000 * 24)
    c = sure.careers
    assert c is not None
    young = _founder_aged(_state(), c.bench.founder_min_age - 1)
    assert not bench.founder_offers(young, RngFactory(1), data, sure, c).state.careers.offers
    ripe = _founder_aged(_state(), c.bench.founder_min_age + 2)
    step = bench.founder_offers(ripe, RngFactory(1), data, sure, c)
    offers = step.state.careers.offers
    assert len(offers) == 1 and offers[0].status == "open"
    assert any(i.kind == "bench_offer" for i in step.log)
    # one open offer at a time; it lapses after offer_months
    again = bench.founder_offers(step.state, RngFactory(1), data, sure, c)
    assert len(again.state.careers.offers) == 1
    later = replace(step.state, turn=offers[0].expires_turn + 1)
    lapsed = bench.founder_offers(later, RngFactory(2), data, _b(balance, founder_bp_year=0), c)
    assert lapsed.state.careers.offers[0].status == "lapsed"


def test_accepting_needs_a_successor_and_hands_over() -> None:
    data, balance = _loaded()
    state, you = _offered(_state())
    with pytest.raises(InvalidActionError):
        _act(state, AcceptBench(you, 1), balance, data)
    heirs = candidates(state)
    assert heirs, "the steady firm has equity partners to succeed"
    life = state.founder_life.life(you) or new_life(you, state.turn, balance)
    state = replace(
        state, founder_life=with_life(state.founder_life, replace(life, successor_plan=heirs[0]))
    )
    accepted = _act(state, AcceptBench(you, 1), balance, data)
    assert accepted.careers.offer(1).status == "accepted"  # type: ignore[union-attr]
    c = balance.careers
    assert c is not None
    step, _ = bench.accepted(accepted, RngFactory(3), data, balance, {}, c)
    after = step.state
    assert player_id(after) == heirs[0]
    appt = next(a for a in after.careers.appointments if a.person_id == you)
    assert appt.founder
    judge = after.market.judge(appt.judge_id)
    assert judge.firm_id == after.player.id and not judge.real
    e = after.employment_of(you)
    assert e is not None and e.status == "notice" and e.end_reason == "bench"
    assert after.careers.offer(1).status == "done"  # type: ignore[union-attr]
    assert legacy_of(after, you, balance).bench == c.bench.legacy_points
    assert legacy_of(state, you, balance).bench == 0.0
    old = after.founder_life.life(you)
    assert old is not None and old.status == "retired"
    assert not after.ended


def test_declining_and_answering_rules() -> None:
    data, balance = _loaded()
    state, you = _offered(_state())
    declined = _act(state, DeclineBench(you, 1), balance, data)
    assert declined.careers.offer(1).status == "declined"  # type: ignore[union-attr]
    with pytest.raises(InvalidActionError):
        _act(declined, DeclineBench(you, 1), balance, data)
    other = _partners(state)[0]
    with pytest.raises(InvalidActionError):
        _act(state, DeclineBench(other, 1), balance, data)
    with pytest.raises(InvalidActionError):
        _act(state, AcceptBench(you, 99), balance, data)
