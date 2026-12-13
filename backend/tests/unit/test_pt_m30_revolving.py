"""PT-M30 sub-task 3 (ADR PT-0031 3): the revolving door: windows, posts, returns."""

from __future__ import annotations

from dataclasses import replace

from simcore.kernel.calendar import ym_to_turn

from ptk.sim.careers import revolving
from ptk.sim.careers.models import CareersState, GovPost, with_post
from ptk.sim.data_models import PARTNER_LEVELS, Balance
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from tests.unit.test_pt_m30_alumni import _loaded, _state

START = (2005, 1)


def _rv(balance: Balance, **changes: object) -> Balance:
    c = balance.careers
    assert c is not None
    rv = c.revolving.model_copy(update=changes)
    return balance.model_copy(update={"careers": c.model_copy(update={"revolving": rv})})


def test_windows_follow_the_calendar() -> None:
    data, balance = _loaded()
    c = balance.careers
    assert c is not None
    rng = RngFactory(1)

    def at(y: int, m: int) -> float:
        return revolving.turnover_window(ym_to_turn(y, m, START), START, rng, data.careers, c)

    assert at(2009, 1) == 1.0 and at(2008, 11) == 1.0 and at(2009, 6) == 1.0
    assert at(2009, 7) == 0.0 and at(2008, 10) == 0.0
    assert at(2007, 5) == 0.0
    assert at(2013, 1) == c.revolving.second_term
    assert at(2017, 3) == 1.0 and at(2021, 2) == 1.0 and at(2025, 1) == 1.0
    drawn = at(2029, 1)
    assert drawn in (1.0, c.revolving.second_term)
    assert at(2029, 1) == drawn  # seeded by the year at turn 0, whenever it is asked
    assert (
        revolving.turnover_window(ym_to_turn(2029, 1, START), START, RngFactory(1), data.careers, c)
        == drawn
    )


def _partners(state: GameState) -> list[int]:
    out = []
    for i in state.staff_ids(state.player.id):
        p = state.person(i)
        if p.level in PARTNER_LEVELS and not p.is_founder and not p.real:
            out.append(i)
    return out


def test_a_partner_takes_a_post_through_the_departure_hook() -> None:
    data, balance = _loaded()
    state = _state()
    partners = _partners(state)
    assert partners, "the steady firm has partners by its fourth year"
    # every eligible partner leaves this month (the chance above 1)
    sure = _rv(balance, steady_bp_year=10_000 * 24, min_age=18, max_age=99)
    c = sure.careers
    assert c is not None
    step = revolving.departures(state, RngFactory(4), data, sure, c)
    posts = step.state.careers.posts
    assert posts
    for post in posts:
        person = step.state.person(post.person_id)
        assert not person.real and not person.is_founder
        e = step.state.employment_of(post.person_id)
        assert e is not None and e.status == "notice" and e.end_reason == "government"
        assert post.status == "notice" and post.end_turn > state.turn
        assert data.careers.agency(post.agency).country == post.country
    assert any(i.kind == "government_post" for i in step.log)
    # nobody is drawn twice while a post is open
    again = revolving.departures(step.state, RngFactory(4), data, sure, c)
    assert len(again.state.careers.posts) == len(posts)


def test_real_partners_and_the_founder_never_take_posts() -> None:
    data, balance = _loaded()
    state = _state()
    reals = set(_partners(state))
    state = replace(
        state, people=tuple(replace(p, real=True) if p.id in reals else p for p in state.people)
    )
    sure = _rv(balance, steady_bp_year=10_000 * 24, min_age=18, max_age=99)
    c = sure.careers
    assert c is not None
    step = revolving.departures(state, RngFactory(4), data, sure, c)
    assert not step.state.careers.posts


def _serving(state: GameState, pid: int, *, returns: bool) -> GameState:
    """The partner left for a post that ends this month."""
    e = state.employment_of(pid)
    assert e is not None
    ended = replace(e, status="ended", end_turn=state.turn - 30, end_reason="government")
    state = replace(state, employments=tuple(ended if x is e else x for x in state.employments))
    post = GovPost(
        person_id=pid,
        firm_id=state.player.id,
        agency="doj",
        country="us",
        noticed_turn=state.turn - 33,
        end_turn=state.turn,
        returns=returns,
        status="serving",
        start_turn=state.turn - 30,
    )
    return replace(state, careers=with_post(CareersState(), post))


def test_a_returning_partner_comes_back_with_a_raised_profile_and_contacts() -> None:
    data, balance = _loaded()
    state = _state()
    pid = _partners(state)[0]
    before = state.person(pid)
    rels = sum(1 for r in state.market.relationships if r.firm_id == state.player.id)
    state = _serving(state, pid, returns=True)
    home = _rv(balance, to_firm_bp=10_000)
    c = home.careers
    assert c is not None
    step = revolving.posts_month(state, RngFactory(2), data, home, c)
    back = step.state.person(pid)
    e = step.state.employment_of(pid)
    assert e is not None and e.entity_id == state.player.id and e.status == "active"
    assert back.book_cents >= before.book_cents
    post = step.state.careers.post(pid)
    assert post is not None and post.status == "returned" and post.returned_turn == state.turn
    after = sum(1 for r in step.state.market.relationships if r.firm_id == state.player.id)
    assert after >= rels + c.revolving.contacts[0]
    assert any(i.kind == "government_return" for i in step.log)


def test_one_who_does_not_return_stays_out() -> None:
    data, balance = _loaded()
    state = _state()
    pid = _partners(state)[0]
    state = _serving(state, pid, returns=False)
    c = balance.careers
    assert c is not None
    step = revolving.posts_month(state, RngFactory(2), data, balance, c)
    assert step.state.employment_of(pid) is None
    post = step.state.careers.post(pid)
    assert post is not None and post.status == "out"


def test_a_lawyer_with_no_partnership_record_leaves_by_notice() -> None:
    """leave_for: a partner on the partnership's books departs through PT-M4's hook; anyone
    else (here an associate standing in for a partner-level lawyer with no partnership record,
    as events' scale tests build) gives notice with the reason, never an error."""
    from ptk.sim.careers.leaving import leave_for
    from tests.unit.test_pt_m30_alumni import _lawyer, _loaded, _state

    data, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    gen = RngFactory(1).stream(state.turn, "revolving", pid)
    state, entries, leave = leave_for(state, pid, "government", gen, balance, data)
    e = state.employment_of(pid)
    assert e is not None and e.status == "notice" and e.end_reason == "government"
    assert leave == state.turn + 1 and entries == ()
