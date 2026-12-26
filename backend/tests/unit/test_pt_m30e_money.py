"""PT-M30e P-3, P-6 and P-7: an office takes the work its people can do, a late matter keeps its
people, and nobody resigns in the month they join."""

from __future__ import annotations

from dataclasses import replace

from ptk.balance.game import start_game
from ptk.sim.automation.limits import commitment
from ptk.sim.billing.actions import WriteDownMatter
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.cities import matter_office_id, person_office_id
from ptk.sim.ledger import LedgerEntry, apply_entries
from ptk.sim.matters.staffing import default_team, fee_earners, monthly_need
from ptk.sim.recruitment.phases import PTRecruiting, new_joiners
from tests.billing_support import played
from tests.geo_support import london_game
from tests.unit.test_billing import _open_matter

REFUSED = "matter_refused"


def cash_in(cents: int) -> LedgerEntry:
    return LedgerEntry.transfer(
        turn=0, firm_id=1, memo="Capital", debit="1000_cash", credit="3000_partners_capital",
        amount=cents,
    )  # fmt: skip


def test_an_office_turns_work_away_when_its_people_are_booked(
    data: GameData, balance: Balance
) -> None:
    """P-3's cause: every matter a client awarded was opened, so four Hong Kong lawyers held 155
    open matters and billed their agreed fees ($40.2M a year for one lawyer, 264% realisation).
    Fails before the fix: the London office's open matters outgrow its people."""
    g = start_game(data, balance, 1)
    opened = london_game(data, balance)
    g.state = opened.state
    g.balances = dict(apply_entries({}, [cash_in(20_000_000_00), *opened.entries]))
    refused = 0
    for _ in range(12):
        g.turn()
        refused += sum(1 for i in g.logs if i.turn == g.months[-1].turn and i.kind == REFUSED)
    state = g.state
    office = state.geo.firm_offices(1)[0]
    at_office = [m for m in state.market.open_matters(1) if matter_office_id(state, m) == office.id]
    hours = sum(
        e.capacity
        for e in fee_earners(state, 1, data, balance)
        if person_office_id(state, 1, e.person) == office.id
    )
    need = sum(monthly_need(m) for m in at_office)
    # it takes work up to 1.5 x its people's hours, then one matter more; people may leave after
    assert need <= 3 * hours
    assert refused > 0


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
