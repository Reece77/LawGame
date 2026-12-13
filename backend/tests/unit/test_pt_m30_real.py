"""PT-M30 (ADR PT-0013; the brief's first criterion): no person flagged `real` ever gets a
career event: never an alum, a government post, an appointment, a bench offer or a secondment,
and no employment ends for a post, the bench or a client. A fast property with real flags put
on the firm's own people and every rate raised; the nightly reads 30-year runs."""

from __future__ import annotations

from dataclasses import replace

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from simcore.hiring.records import with_people

from ptk.balance import careers as pc
from ptk.balance import state_cache as m30
from ptk.sim.careers import phase
from ptk.sim.careers.models import CareersState
from ptk.sim.data_models import Balance
from ptk.sim.ledger import LedgerBalances
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from tests.unit.test_pt_m30_alumni import _game_at, _loaded

MONTHS = 14  # from January 2008: the 2009 inauguration's window
AGE = 55  # years


def _eager(balance: Balance) -> Balance:
    """Every career event as likely as it can be."""
    c = balance.careers
    assert c is not None
    return balance.model_copy(
        update={
            "careers": c.model_copy(
                update={
                    "revolving": c.revolving.model_copy(update={"steady_bp_year": 200_000}),
                    "bench": c.bench.model_copy(
                        update={"partner_bp_year": 200_000, "founder_bp_year": 200_000}
                    ),
                    "alumni": c.alumni.model_copy(
                        update={
                            "referral_bp": {"in_house": 10_000, "firm": 10_000, "rival": 10_000}
                        }
                    ),
                }
            )
        }
    )


def _leave(state: GameState, pids: list[int]) -> GameState:
    ends = {e.person_id: e for e in state.employments if e.person_id in pids}
    done = {
        pid: replace(e, status="ended", end_turn=state.turn, end_reason="resigned")
        for pid, e in ends.items()
        if e.status == "active"
    }
    return replace(
        state,
        employments=tuple(
            done.get(e.person_id, e) if e is ends.get(e.person_id) else e for e in state.employments
        ),
    )


def _run(flags: list[bool], seed: int) -> tuple[GameState, int]:
    """Real flags on the firm's people (the founder too, by the last flag), everyone 55, every
    rate raised; two people leave each month; the real-people check after each month."""
    data, loaded = _loaded()
    balance = _eager(loaded)
    state = replace(_game_at(36).state, careers=CareersState())
    staff = [p for p in state.staff_ids(state.player.id) if not state.person(p).is_founder]
    real = [p for i, p in enumerate(staff) if flags[i % len(flags)]]
    founder = state.founder_of(state.player.id)
    assert founder is not None
    if flags[-1]:
        real.append(founder)
    born = state.turn - AGE * 12  # of an age for a post, the bench and the founder's offer
    state = with_people(
        state,
        [replace(state.person(p), real=p in real, birth_turn=born) for p in [*staff, founder]],
    )
    rng = RngFactory(seed)
    balances: LedgerBalances = {}
    for month in range(MONTHS):
        state = replace(state, turn=state.turn + 1)
        state = _leave(state, staff[2 * month : 2 * month + 2])
        state, _ = phase.phase_one(state, rng, data, balance)
        state = phase.phase_eight(state, rng, data, balance, balances).state
        assert pc.real_events(state) == (), month
    cs = state.careers
    return state, len(cs.posts) + len(cs.appointments) + len(cs.offers)


@settings(max_examples=8, deadline=None)
@given(flags=st.lists(st.booleans(), min_size=40, max_size=40), seed=st.integers(1, 10_000))
def test_no_real_person_gets_a_career_event(flags: list[bool], seed: int) -> None:
    _run(flags, seed)


def test_the_property_runs_every_kind_of_event() -> None:
    """With nobody real the same run makes alumni, posts, appointments and an offer, so the
    property is not vacuous."""
    state, _ = _run([False] * 40, 7)
    cs = state.careers
    assert cs.alumni and cs.posts and cs.appointments and cs.offers


@pytest.mark.nightly
@pytest.mark.parametrize(("name", "seed"), m30.jobs(), ids=lambda v: str(v))
def test_thirty_years_move_no_real_person(name: str, seed: int) -> None:
    reading = pc.readings(name, seed)
    assert reading.turns == pc.TURNS or reading.ended  # pyramid 3 dissolves in 2014, as on main
    assert reading.real_moved == ()
