"""PT-M30 sub-task 2 (ADR PT-0031 2): alumni: leaving, destinations, referrals, the programme,
and their terms in panel reviews and rivals' approaches."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from functools import cache

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from simcore.people.models import Employment

from ptk.balance.game import Game, start_game
from ptk.balance.report import SCENARIO
from ptk.balance.seats import fill_seats
from ptk.balance.strategies import steady
from ptk.config import get_settings
from ptk.loader import load_balance, load_game_data
from ptk.sim.careers import alumni
from ptk.sim.careers.actions import StartProgramme, StopProgramme
from ptk.sim.careers.models import Alum, CareersState, with_alum
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.player_actions import apply_action
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory


@cache
def _loaded() -> tuple[GameData, Balance]:
    d = get_settings().data_dir
    return load_game_data(d), load_balance(d)


@cache
def _game_at(months: int) -> Game:
    data, balance = _loaded()
    g = start_game(data, balance, 1, SCENARIO)
    for _ in range(months):
        fill_seats(g)
        steady(g)
        g.turn()
    return g


def _state() -> GameState:
    """A steady firm in its fourth year, before any alumni (tests add their own)."""
    return replace(_game_at(36).state, careers=CareersState())


def _lawyer(state: GameState, balance: Balance, *, partner: bool = False) -> int:
    """A generated, non-founder lawyer on the player's books."""
    for pid in state.staff_ids(state.player.id):
        p = state.person(pid)
        lv = balance.people.levels[p.level]
        if p.is_founder or p.real or lv.kind != "lawyer":
            continue
        if partner == (p.level in alumni.SENIOR_LEVELS):
            return pid
    raise LookupError("no such lawyer")


def _leave(state: GameState, pid: int, reason: str) -> GameState:
    """The person's employment ends this month (as phase 1's notices end)."""
    e = state.employment_of(pid)
    assert e is not None
    ended = replace(e, status="ended", end_turn=state.turn, end_reason=reason)
    return replace(state, employments=tuple(ended if x is e else x for x in state.employments))


def _with_rate(balance: Balance, **bp: int) -> Balance:
    c = balance.careers
    assert c is not None
    rates = {**c.alumni.referral_bp, **bp}
    return balance.model_copy(
        update={
            "careers": c.model_copy(
                update={"alumni": c.alumni.model_copy(update={"referral_bp": rates})}
            )
        }
    )


# --- Leaving -----------------------------------------------------------------------------------


def test_a_resigning_associate_becomes_an_alum_with_a_destination() -> None:
    data, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    state = _leave(state, pid, "resigned")
    out, _ = alumni.after_notices(state, RngFactory(7), data, balance)
    alum = out.careers.alum(pid)
    assert alum is not None
    assert alum.left_turn == state.turn and alum.group == "associate"
    assert alum.reason == "resigned"
    assert alum.affinity == balance.careers.alumni.affinity_start["resigned"]  # type: ignore[union-attr]
    assert alum.destination in ("firm", "rival", "in_house", "government", "public", "out")
    if alum.destination == "in_house":
        assert alum.client_id is not None
    # seeded: the same draw again
    again, _ = alumni.after_notices(state, RngFactory(7), data, balance)
    assert again.careers.alum(pid) == alum


def test_the_founder_and_real_people_never_become_alumni() -> None:
    data, balance = _loaded()
    state = _state()
    founder = state.founder_of(state.player.id)
    assert founder is not None
    pid = _lawyer(state, balance)
    real = replace(state.person(pid), real=True)
    state = replace(state, people=tuple(real if p.id == pid else p for p in state.people))
    state = _leave(_leave(state, pid, "resigned"), founder, "retired")
    out, _ = alumni.after_notices(state, RngFactory(7), data, balance)
    assert out.careers.alum(pid) is None and out.careers.alum(founder) is None


def test_government_bench_and_retirement_place_the_alum() -> None:
    data, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    for reason, dest in (("government", "government"), ("bench", "bench"), ("retired", "retired")):
        out, _ = alumni.after_notices(_leave(state, pid, reason), RngFactory(3), data, balance)
        alum = out.careers.alum(pid)
        assert alum is not None and alum.destination == dest


@settings(max_examples=40, deadline=None)
@given(seed=st.integers(1, 10_000))
def test_destinations_follow_the_table_and_never_retire_the_young(seed: int) -> None:
    """Every drawn destination is one the table allows; an alum below retire_min_age never
    retires; an in-house alum is at a company of the universe."""
    data, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    out, _ = alumni.after_notices(_leave(state, pid, "resigned"), RngFactory(seed), data, balance)
    alum = out.careers.alum(pid)
    assert alum is not None
    c = balance.careers
    assert c is not None
    if state.person(pid).age(state.turn) < c.alumni.retire_min_age:
        assert alum.destination != "retired"
    if alum.destination == "in_house":
        assert alum.client_id is not None and state.market.client(alum.client_id)
    if alum.destination == "rival":
        assert alum.rival_id is not None and state.rivals.firm(alum.rival_id) is not None


def test_destination_shares_follow_the_associate_table() -> None:
    """Over many seeds the drawn shares sit near the table's (in-house drift aside)."""
    data, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    left = _leave(state, pid, "resigned")
    seen: Counter[str] = Counter()
    n = 600
    for seed in range(1, n + 1):
        out, _ = alumni.after_notices(left, RngFactory(seed), data, balance)
        alum = out.careers.alum(pid)
        assert alum is not None
        seen["firm" if alum.destination == "rival" else alum.destination] += 1
    table = data.careers.table(alumni.country_of(state.person(pid), data))
    assert table is not None
    w = table.associate
    total = w.firm + w.in_house + w.government + w.public + w.out
    assert abs(seen["firm"] / n - w.firm / total) < 0.08  # tunable-exempt: sampling tolerance
    assert abs(seen["in_house"] / n - w.in_house / total) < 0.08  # tunable-exempt
    assert seen["retired"] == 0


# --- Work and terms ----------------------------------------------------------------------------


def _alum_at(state: GameState, client_id: int, pid: int, affinity: float = 80.0) -> GameState:
    alum = Alum(
        person_id=pid,
        firm_id=state.player.id,
        left_turn=state.turn - 1,
        level=state.person(pid).level,
        group="associate",
        reason="resigned",
        destination="in_house",
        client_id=client_id,
        affinity=affinity,
    )
    state = _leave(state, pid, "resigned")
    return replace(state, careers=with_alum(state.careers, alum))


def test_terms_are_zero_with_no_alumni() -> None:
    _, balance = _loaded()
    state = _state()
    for c in state.market.clients[:50]:
        assert alumni.rfp_term(state, c.id, balance) == 0.0
    for f in state.rivals.firms[:20]:
        assert alumni.poach_term(state, f.id, balance) == 0.0


def test_an_alum_in_the_legal_team_tilts_the_rfp_score() -> None:
    _, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    client = state.market.clients[0].id
    with_one = _alum_at(state, client, pid, affinity=100.0)
    c = balance.careers
    assert c is not None
    assert alumni.rfp_term(with_one, client, balance) == pytest.approx(c.alumni.rfp_points)
    assert alumni.rfp_term(with_one, client + 1, balance) == 0.0


def test_an_in_house_alum_opens_a_relationship_or_introduces_a_practice() -> None:
    data, balance = _loaded()
    balance = _with_rate(balance, in_house=10_000)  # always refers this month
    state = _state()
    pid = _lawyer(state, balance)
    ours = {r.client_id for r in state.market.relationships if r.firm_id == state.player.id}
    stranger = next(c.id for c in state.market.clients if c.id not in ours and c.revenue_bn > 0)
    state = _alum_at(state, stranger, pid, affinity=50.0)
    step = alumni.month(state, RngFactory(5), data, balance)
    refs = step.state.careers.referrals
    assert len(refs) == 1 and refs[0].client_id == stranger and refs[0].new_client
    rel = step.state.market.relationship(stranger, state.player.id)
    assert rel is not None and refs[0].practice in rel.practices
    assert step.state.careers.alum(pid).referrals == 1  # type: ignore[union-attr]
    assert any(i.kind == "alumni_referral" for i in step.log)
    # next month the same alum introduces another practice to the now-client
    nxt = replace(step.state, turn=step.state.turn + 1)
    again = alumni.month(nxt, RngFactory(5), data, balance)
    if again.state.careers.referrals[-1:] != refs:
        last = again.state.careers.referrals[-1]
        assert not last.new_client and last.client_id == stranger


def test_no_rate_no_work() -> None:
    data, balance = _loaded()
    balance = _with_rate(balance, in_house=0, firm=0, rival=0)
    state = _state()
    pid = _lawyer(state, balance)
    state = _alum_at(state, state.market.clients[0].id, pid)
    step = alumni.month(state, RngFactory(5), data, balance)
    assert step.state.market == state.market and not step.state.careers.referrals


# --- The programme -----------------------------------------------------------------------------


def _act(state: GameState, action: object, balance: Balance, data: GameData) -> GameState:
    out = apply_action(
        state, action, seq=1, rng=RngFactory(1), balance=balance, data=data, ledger_balances={}
    )  # type: ignore[arg-type]
    return out.state


def test_the_programme_costs_its_tier_and_lifts_regard() -> None:
    data, balance = _loaded()
    state = _state()
    founder = state.founder_of(state.player.id)
    assert founder is not None
    pid = _lawyer(state, balance)
    state = _alum_at(state, state.market.clients[0].id, pid, affinity=40.0)
    quiet = alumni.month(state, RngFactory(5), data, _with_rate(balance, in_house=0))
    assert not quiet.entries
    assert quiet.state.careers.alum(pid).affinity < 40.0  # type: ignore[union-attr]
    running = _act(state, StartProgramme(founder), balance, data)
    with pytest.raises(InvalidActionError):
        _act(running, StartProgramme(founder), balance, data)
    step = alumni.month(running, RngFactory(5), data, _with_rate(balance, in_house=0))
    assert len(step.entries) == 1
    entry = step.entries[0]
    assert sum(line.amount for line in entry.lines) == 0
    monthly = alumni.programme_cost_cents(running, balance) // 12  # tunable-exempt: months
    assert max(line.amount for line in entry.lines) == monthly
    assert step.state.careers.alum(pid).affinity > 40.0  # type: ignore[union-attr]
    stopped = _act(running, StopProgramme(founder), balance, data)
    assert stopped.careers.programme(state.player.id) is None
    with pytest.raises(InvalidActionError):
        _act(stopped, StopProgramme(founder), balance, data)


def test_off_means_nothing_runs() -> None:
    data, balance = _loaded()
    off = balance.model_copy(update={"careers": None})
    state = _state()
    pid = _lawyer(state, balance)
    left = _leave(state, pid, "resigned")
    out, logs = alumni.after_notices(left, RngFactory(1), data, off)
    assert out is left and not logs
    assert alumni.month(left, RngFactory(1), data, off).state is left


def test_an_ended_employment_from_an_earlier_month_is_not_a_leaver() -> None:
    _, balance = _loaded()
    state = _state()
    pid = _lawyer(state, balance)
    e = state.employment_of(pid)
    assert e is not None
    old: Employment = replace(e, status="ended", end_turn=state.turn - 1, end_reason="resigned")
    state = replace(state, employments=tuple(old if x is e else x for x in state.employments))
    assert pid not in {x.person_id for x in alumni.leavers(state)}
