"""PT-M24's invariants (ADR PT-0026 7-11):

- no entity is allowed, and so no outside owner, where the bar's rule on the date forbids it;
- converting to a company balances: share capital equals what the partners' capital becomes
  less overdrafts set off, every share is issued to a partner, every entry balances and no
  entry touches the client book (no client-money account).
"""

from __future__ import annotations

from dataclasses import replace

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from ptk.sim.capital.conversion import _to_company
from ptk.sim.capital.models import Entity, Holding
from ptk.sim.capital.rules import OUTSIDE_RULES, refusal, rule_on
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.models import Office
from ptk.sim.ledger import PARTNER_CURRENT, SHARE_CAPITAL, apply_entries
from ptk.sim.partnership.common import put
from ptk.sim.partnership.models import with_partner
from tests.partnership_support import start

SETTINGS = settings(
    max_examples=40,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow],
)
CITIES = ("new_york", "london", "phoenix", "salt_lake_city", "sydney", "washington_dc")
ROUTES = ("abs", "company", "mso")


def _office(firm: int, oid: int, city: str) -> Office:
    return Office(
        id=oid,
        firm_id=firm,
        city=city,
        seats=10,
        opened_turn=0,
        how="organic",
        term_months=60,
        rent_cents=0,
        fit_out_cents=0,
        lease_start_turn=0,
    )


@SETTINGS
@given(
    year=st.integers(2005, 2034),
    month=st.integers(1, 12),
    home=st.sampled_from(CITIES),
    abroad=st.sets(st.sampled_from(CITIES), max_size=3),
    route=st.sampled_from(ROUTES),
    data_bar=st.integers(0, 10_000),
)
def test_no_entity_where_the_rule_forbids_it(
    data: GameData,
    balance: Balance,
    year: int,
    month: int,
    home: str,
    abroad: set[str],
    route: str,
    data_bar: int,
) -> None:
    g = start(data, balance, seed=1, scenario="biglaw_spinout")
    firm = g.state.player.id
    known = [c.key for c in data.geo.cities]
    if home not in known:
        return
    offices = tuple(
        _office(firm, i + 1, c) for i, c in enumerate(sorted(abroad)) if c in known and c != home
    )
    firms = tuple(replace(f, home_city=home) if f.id == firm else f for f in g.state.firms)
    state = replace(g.state, firms=firms, geo=replace(g.state.geo, offices=offices))
    bars = sorted(j.key for j in data.geo.jurisdictions)
    bar = bars[data_bar % len(bars)]
    if refusal(state, data, firm, route, bar, (year, month)) is not None:  # type: ignore[arg-type]
        return
    rule = rule_on(data, bar, (year, month))
    assert rule is not None
    if route == "mso":
        assert rule.mso
    else:
        assert rule.rule in OUTSIDE_RULES and rule.new_entities


@SETTINGS
@given(
    accounts=st.lists(
        st.tuples(st.integers(0, 5_000_000_00), st.integers(-3_000_000_00, 3_000_000_00)),
        min_size=1,
        max_size=6,
    )
)
def test_a_company_conversion_balances(
    data: GameData, balance: Balance, accounts: list[tuple[int, int]]
) -> None:
    g = start(data, balance, seed=1, scenario="biglaw_spinout")
    fp = g.fp
    equity = fp.equity_partners
    for p, (cap, cur) in zip(equity, accounts, strict=False):
        fp = with_partner(fp, replace(p, capital_cents=cap, current_cents=cur))
    state = put(g.state, fp)
    shares = balance.capital.conversion.shares_issued
    e = Entity(
        id=1,
        firm_id=state.player.id,
        route="company",
        bar="ew",
        jurisdiction="ew",
        proposed_turn=state.turn,
        effective_turn=state.turn,
        status="active",
        holdings=(Holding("firm", 0, shares),),
    )
    before = {p.person_id: p for p in fp.equity_partners}
    state2, e2, entries = _to_company(state, e, balance)
    for en in entries:
        assert sum(ln.amount for ln in en.lines) == 0
        assert all(not ln.account.startswith("C") for ln in en.lines)  # no client-money account
    books = apply_entries({}, entries)
    firm = state.player.id
    share_capital = -sum(v for k, v in books.items() if k[0] == firm and k[1] == SHARE_CAPITAL)
    assert share_capital == e2.nominal_cents >= 0
    assert e2.total_shares == shares
    assert all(h.kind == "person" for h in e2.holdings) or not before
    fp2 = state2.partnership.of(firm)
    assert fp2 is not None
    current_moved = sum(v for k, v in books.items() if k[0] == firm and k[1] == PARTNER_CURRENT)
    sub_moved = sum(
        before[p.person_id].current_cents - p.current_cents
        for p in fp2.partners
        if p.person_id in before
    )
    assert current_moved == sub_moved  # a debit reduces what the firm owes them
    assert all(p.capital_cents == 0 for p in fp2.equity_partners)
