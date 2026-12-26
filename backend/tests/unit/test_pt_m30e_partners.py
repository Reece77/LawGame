"""PT-M30e P-1: what the firm is seen to pay a partner, so a lowball offer fails and a fair
counter keeps them (playtest: $268k won Caleb Cook from $1.35M; counters kept 0 of 8)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from ptk.sim.data_models import Balance, GameData
from ptk.sim.interfaces import ApproachRequest, CounterOffer, Suitor, partner_flight
from ptk.sim.partnership.common import put
from ptk.sim.partnership.comp import allocate_year
from ptk.sim.partnership.flight import FLIGHT_HOOK, firm_comp_cents
from ptk.sim.partnership.models import with_partner
from tests.partnership_support import Game, add_partner, start

COMP = 135_000_000  # $1.35M, Caleb Cook's
SEEDS = range(1, 41)


def _stay(g: Game, pid: int, offer: int, counter: int | None, years: int = 0) -> float:
    """The chance a partner stays under a suitor's offer, countered or not."""
    hook = partner_flight()
    res = hook.approach(
        g.state,
        ApproachRequest(pid, Suitor("cravath", "Cravath"), offer_comp_cents=offer),
        balance=g.balance,
        data=g.data,
    )
    state = res.state
    fp = state.partnership.of(1)
    assert fp is not None
    a = next(a for a in fp.approaches if a.person_id == pid and a.status == "open")
    if counter is not None:
        state = FLIGHT_HOOK.counter(
            state, CounterOffer(a.id, counter, 0.0, years, False), balance=g.balance, data=g.data
        ).state
        fp = state.partnership.of(1)
        assert fp is not None
        a = next(x for x in fp.approaches if x.id == a.id)
    return FLIGHT_HOOK.stay_probability(state, a, g.balance)


def _joined_in_november(data: GameData, balance: Balance, seed: int) -> tuple[Game, int]:
    """A lateral on $1.35M who joins in November 2005, after December's allocation of a year's
    $3M profit (allocated directly: forty seeds of a played year would take minutes)."""
    g = start(data, balance, seed)
    g.state = replace(g.state, turn=10)
    pid = add_partner(g, "corporate_ma", COMP, clients=2, n=1)
    g.state = replace(g.state, turn=11)
    fp = g.fp
    state, fp, _ = allocate_year(
        g.state,
        fp,
        fp.pnl_closed_revenue_cents + 300_000_000,
        fp.pnl_closed_costs_cents,
        fp.wc_closed_cents,
        balance,
        data,
    )
    p = fp.partner(pid)
    assert p is not None
    # middling confidence, so that the pay is what is measured
    g.state = put(state, with_partner(fp, replace(p, confidence=50.0)))
    return g, pid


def test_a_part_years_share_is_not_a_years_pay(data: GameData, balance: Balance) -> None:
    """The replay's cause: a lateral who joined in November is allocated two months' share in
    December, and was then seen as paid that. Fails before the fix."""
    g, pid = _joined_in_november(data, balance, 7)
    p = g.fp.partner(pid)
    assert p is not None and p.comp_last_cents < COMP // 2
    assert firm_comp_cents(p) >= COMP
    assert _stay(g, pid, 26_819_400, None) > 0.5  # the report's lowball


def test_a_year_with_profit_but_no_cash_to_share_is_not_seen_as_no_pay(
    data: GameData, balance: Balance
) -> None:
    """`pt-2008` in January 2009: a $4.2M P&L profit, all of it in unpaid work. Fails before
    the fix: every partner was seen at one cent."""
    g = start(data, balance, 3)
    g.state = replace(g.state, turn=11)
    fp = g.fp
    months = max(fp.months, 1)
    profit = 400_000_000
    _, after, _ = allocate_year(
        g.state,
        replace(fp, months=months),
        fp.pnl_closed_revenue_cents + profit + 100,
        fp.pnl_closed_costs_cents + 100,
        fp.wc_closed_cents + 2 * profit,
        balance,
        data,
    )
    assert after.last_profit_cents == -profit
    split = after.last_split
    assert split is not None
    assert split.profit_cents == profit and split.working_capital_cents == 2 * profit
    total = sum(firm_comp_cents(p) for p in after.equity_partners)
    assert total == pytest.approx(profit, rel=0.05)


def test_a_fair_counter_keeps_and_a_lowball_fails_on_seeds_1_to_40(
    data: GameData, balance: Balance, capsys: pytest.CaptureFixture[str]
) -> None:
    """The brief's criterion, in the replayed months: a lateral on $1.35M, two months in, sought
    at 25% of their pay (no counter), and at 130% with a counter that matches it."""
    low, fair, unanswered = [], [], []
    for seed in SEEDS:
        g, pid = _joined_in_november(data, balance, seed)
        offer = COMP * 130 // 100
        low.append(_stay(g, pid, COMP // 4, None))
        fair.append(_stay(g, pid, offer, offer - COMP, years=2))
        unanswered.append(_stay(g, pid, offer, None))
    with capsys.disabled():
        print("\nPT-M30e P-1, seeds 1-40: the chance the partner stays")
        for label, xs in (("lowball", low), ("fair counter", fair), ("no counter", unanswered)):
            kept = sum(x > 0.5 for x in xs)
            print(f"  {label}: {kept}/40 likelier than not, mean {sum(xs) / len(xs):.2f}")
    assert sum(x > 0.5 for x in low) >= 32
    assert sum(x > 0.5 for x in fair) >= 24
    assert all(f > u for f, u in zip(fair, unanswered, strict=True))
