"""PT-M30e N-1 and N-2: the player's levers in a downturn, and dated crises as news."""

from __future__ import annotations

from dataclasses import replace

import pytest
from simcore.hiring import phases as hiring
from simcore.hiring.models import Candidate, Offer
from simcore.kernel.calendar import turn_to_ym

from ptk.sim import news
from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.ledger import CASH, INCOME_PARTNER_SALARIES, SALARIES
from ptk.sim.matters.staffing import fee_earners
from ptk.sim.recruitment.actions import LayOff
from ptk.sim.recruitment.capacity import (
    DeferClass,
    SetShortTime,
    incoming_class,
    morale_term,
    short_time_bp,
)
from ptk.sim.recruitment.phases import PTRecruiting
from ptk.sim.recruitment.rules import campus_start_turn
from ptk.sim.state import GameState
from tests.partnership_support import Game, start
from tests.seats_support import staged


def _game(data: GameData, balance: Balance) -> Game:
    g = start(data, balance, 5)
    grown = staged(data, balance, lawyers=40, stage=2)
    g.state = grown
    g.seed = grown.save_meta.master_seed
    g.balances = {k: v for k, v in g.balances.items()}
    return g


def _rep(state: GameState) -> float:
    return sum(e.value for e in state.standing.reputation.entries if e.firm_id == 1)


def test_short_time_cuts_hours_pay_morale_and_reputation(data: GameData, balance: Balance) -> None:
    g = _game(data, balance)
    before = g.state
    full = {e.id: e.capacity for e in fee_earners(before, 1, data, balance)}
    ctx = PTRecruiting(balance, data)
    paid = {c.account: c.amount for c in hiring.monthly_cost_lines(before, ctx, 1)}
    g.act(SetShortTime(g.founder, 8000))
    assert short_time_bp(g.state, 1) == 8000
    for e in fee_earners(g.state, 1, data, balance):
        cut = e.person.level not in PARTNER_LEVELS
        assert e.capacity == pytest.approx(full[e.id] * (0.8 if cut else 1.0), abs=1)
    now = {c.account: c.amount for c in hiring.monthly_cost_lines(g.state, ctx, 1)}
    assert now[SALARIES] == pytest.approx(paid[SALARIES] * 0.8, abs=2)
    assert now.get(INCOME_PARTNER_SALARIES) == paid.get(INCOME_PARTNER_SALARIES)
    assert morale_term(g.state, 1, "associate_3", balance) == -4.0
    assert morale_term(g.state, 1, "equity_partner", balance) == 0.0
    assert _rep(g.state) < _rep(before)
    g.act(SetShortTime(g.founder, 10_000))
    assert {e.id: e.capacity for e in fee_earners(g.state, 1, data, balance)} == full
    with pytest.raises(InvalidActionError):
        g.act(SetShortTime(g.founder, 5000))


def test_a_lay_off_costs_morale_and_reputation(data: GameData, balance: Balance) -> None:
    g = _game(data, balance)
    before = g.state
    e = next(e for e in before.staff(1) if before.person(e.person_id).level == "associate_3")
    g.act(LayOff(g.founder, e.person_id))
    after = g.state.employment_of(e.person_id)
    assert after is not None and after.status == "notice"
    assert _rep(g.state) < _rep(before)
    other = next(
        x.person_id
        for x in before.staff(1)
        if x.person_id != e.person_id and before.person_state(x.person_id).morale is not None
    )
    assert (g.state.person_state(other).morale or 0) < (before.person_state(other).morale or 0)


def test_deferring_the_class_moves_it_once_and_pays_stipends(
    data: GameData, balance: Balance
) -> None:
    g = _game(data, balance)
    state = g.state
    pid = max(p.id for p in state.people) + 1
    person = next(p for p in state.people if p.level == "associate_1")
    signed = replace(person, id=pid)
    begins = campus_start_turn(state.turn, state.save_meta.start_ym, balance)
    offer = Offer(
        id=9001, entity_id=1, candidate_id=pid, actor_id=g.founder, salary_cents=12_000_000,
        made_turn=state.turn, start_turn=begins, status="accepted",
    )  # fmt: skip
    cand = Candidate(pid, 1, 9001, "campus", 12_000_000, state.turn, begins, status="signed")
    g.state = replace(
        state, people=(*state.people, signed), offers=(*state.offers, offer),
        candidates=(*state.candidates, cand),
    )  # fmt: skip
    g.balances = {**g.balances}
    g.post([])
    cash = g.bal(CASH)
    assert len(incoming_class(g.state, 1, balance)) == 1
    g.act(DeferClass(g.founder, 6))
    moved = next(o for o in g.state.offers if o.id == 9001)
    assert moved.start_turn == begins + 6
    stipend = 12_000_000 // 12 * 6 * balance.capacity.deferral.stipend_bp // 10_000
    assert cash - g.bal(CASH) == stipend
    assert _rep(g.state) < _rep(state)
    with pytest.raises(InvalidActionError):  # once
        g.act(DeferClass(g.founder, 6))


def _turn(state: GameState, ym: tuple[int, int]) -> int:
    first = state.save_meta.start_ym
    return (ym[0] - first[0]) * 12 + ym[1] - first[1]


@pytest.mark.parametrize(
    ("ym", "words", "event"),
    [
        ((2007, 8), "Credit", "shock_credit_crunch"),
        ((2008, 9), "Lehman", "shock_lehman"),
        ((2010, 5), "euro", "shock_euro"),
        ((2016, 6), "European Union", "shock_brexit"),
    ],
)
def test_a_dated_crisis_is_a_headline_and_an_event(
    data: GameData, balance: Balance, ym: tuple[int, int], words: str, event: str
) -> None:
    """N-2: the Lehman month read "nothing is on fire". Fails before the fix: no such news."""
    state = start(data, balance, 5).state
    state = replace(state, turn=_turn(state, ym))
    assert turn_to_ym(state.turn, state.save_meta.start_ym) == ym
    after, logs = news.month(state, data)
    [item] = logs
    assert item.kind == "world_news" and words in str(dict(item.params)["headline"])
    assert after.events.queued[-1].template_id == event
    quiet, none = news.month(replace(state, turn=state.turn + 1), data)
    assert not none and quiet.events.queued == state.events.queued


def test_the_news_changes_no_index(data: GameData) -> None:
    assert data.macro.model_copy(update={"news": ()}).points == data.macro.points
