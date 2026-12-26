"""PT-M30e P-3 and P-6, P-7: agreed fees are earned by work, a late matter keeps its people, and
nobody resigns in the month they join."""

from __future__ import annotations

from dataclasses import replace

from hypothesis import given
from hypothesis import strategies as st

from ptk.sim.automation.limits import commitment
from ptk.sim.billing import formulas as fx
from ptk.sim.billing.actions import WriteDownMatter
from ptk.sim.billing.phase import billing_month
from ptk.sim.data_models import Balance, GameData
from ptk.sim.ledger import CASH, DEFERRED_FEES
from ptk.sim.matters.intake import with_matter
from ptk.sim.matters.staffing import default_team, fee_earners
from ptk.sim.recruitment.phases import PTRecruiting, new_joiners
from ptk.sim.streams import RngFactory
from tests.billing_support import played
from tests.unit.test_billing import _open_matter, _with_engagement


@given(
    progress=st.floats(0, 1),
    elapsed=st.integers(0, 200),
    planned=st.integers(1, 120),
    pace=st.floats(0, 1),
)
def test_a_finished_matter_always_kept_pace(
    progress: float, elapsed: int, planned: int, pace: float
) -> None:
    assert fx.kept_pace(1.0, elapsed, planned, pace)
    if fx.kept_pace(progress, elapsed, planned, pace):  # monotone in the work done
        assert fx.kept_pace(min(1.0, progress + 0.1), elapsed, planned, pace)


def test_a_retainer_is_not_earned_on_a_matter_nobody_works(
    data: GameData, balance: Balance
) -> None:
    """P-3's cause: agreed fees billed in full on matters far behind their plan (one Hong Kong
    lawyer's $40.2M at 264% realisation). Fails before the fix: $5,000 a month for no work."""
    game = played(data, balance, 24, 4, seed=3)
    mid = _open_matter(game.state)
    e = game.state.billing.engagement(mid)
    m = game.state.market.matter(mid)
    assert e is not None and m is not None
    idle = replace(m, phase_progress=0.0, opened_turn=game.state.turn - 20, planned_months=24)
    state = replace(game.state, market=with_matter(game.state.market, idle))
    state = _with_engagement(
        state,
        replace(
            e,
            model="retainer",
            price_cents=500_000,
            term_months=1,
            wip_cents=0,
            advance_turn=state.turn,
        ),
    )
    state = replace(state, billing=replace(state.billing, deferred_cents=500_000))
    month = billing_month(state, RngFactory(3), data, balance)
    moved = [x for x in month.entries if any(ln.account == DEFERRED_FEES for ln in x.lines)]
    returned = sum(ln.amount for x in moved for ln in x.lines if ln.account == CASH)
    assert returned == -500_000  # the term is over with nothing done: it goes back
    assert month.state.billing.deferred_cents == 0


def test_default_staffing_keeps_the_people_on_a_late_matter(
    data: GameData, balance: Balance
) -> None:
    """P-6: on a critical, overdue matter it dropped the most familiar lawyers and planned the
    lead one hour. Fails before the fix."""
    game = played(data, balance, 24, 4, seed=3)
    state = game.state
    m = next(m for m in state.market.open_matters(1) if m.lead_id is not None and len(m.team) >= 2)
    earners = fee_earners(state, 1, data, balance)
    # the lead's month is already planned in full, everyone else's by half
    busy = {e.id: e.capacity if e.id == m.lead_id else e.capacity // 2 for e in earners}
    lead, team = default_team(
        replace(m, critical=True), earners, busy, data, balance, state.founder_of(1), priority=True
    )
    assert lead == m.lead_id
    hours = {t.person_id: t.planned_tenths for t in team}
    assert hours[lead] > 10  # more than an hour
    kept = {t.person_id for t in m.team} & set(hours)
    assert len(kept) >= min(2, len(m.team))


def test_nobody_resigns_in_the_month_they_join(data: GameData, balance: Balance) -> None:
    """P-7: Luis Martinez accepted and resigned in April 2005, with the $31,000 fee paid."""
    state = played(data, balance, 24, 1, seed=3).state
    e = next(e for e in state.staff(1) if state.person(e.person_id).level.startswith("associate"))
    now = replace(e, start_turn=state.turn)
    fresh = replace(state, employments=tuple(now if x.id == e.id else x for x in state.employments))
    joined = new_joiners(fresh)
    assert e.person_id in joined
    ctx = PTRecruiting(balance, data, joined)
    assert not ctx.resigns(state.person(e.person_id))
    assert PTRecruiting(balance, data, new_joiners(state)).resigns(state.person(e.person_id)) or (
        e.start_turn == state.turn
    )


def test_a_delegated_write_down_has_a_commitment(data: GameData, balance: Balance) -> None:
    """Found on the replay of session C: the billing area crashed the month."""
    state = played(data, balance, 24, 4, seed=3).state
    mid = _open_matter(state)
    assert commitment(state, WriteDownMatter(1, mid, 1000), balance, data) >= 0
