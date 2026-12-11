"""PT-M27 work item 2: rivals take outside capital after 2025 by their home bar's rule
(`ptk.sim.rivals.capital`; stream `rival_capital`, ADR PT-0012)."""

from __future__ import annotations

from dataclasses import replace

from simcore.kernel.calendar import ym_to_turn

from ptk.sim.data_models import Balance, GameData
from ptk.sim.rivals import capital
from ptk.sim.rivals.economy import Month, capital_growth
from ptk.sim.rivals.phase import year_record
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from tests.rivals_support import start


def _at(state: GameState, year: int, month: int = 1) -> GameState:
    return replace(state, turn=ym_to_turn(year, month, state.save_meta.start_ym))


def _month(state: GameState, data: GameData, balance: Balance) -> Month:
    return Month(turn=state.turn, start=state.save_meta.start_ym, data=data, balance=balance)


def _with_rates(balance: Balance, investors_bp: int, mso_bp: int) -> Balance:
    rivals = balance.capital.rivals.model_copy(
        update={"investors_bp": investors_bp, "mso_bp": mso_bp}
    )
    capital_cfg = balance.capital.model_copy(update={"rivals": rivals})
    return balance.model_copy(update={"capital": capital_cfg})


def test_the_route_follows_the_home_bar_by_date(data: GameData, balance: Balance) -> None:
    state = start(data, balance, 1)
    london = next(f for f in state.rivals.active if f.hq == "london")
    new_york = next(f for f in state.rivals.active if f.hq == "new_york")
    paris = next(f for f in state.rivals.active if f.hq == "paris")
    assert capital.route(data, london, (2026, 1)) == "investors"  # an ABS since 2011
    assert capital.route(data, new_york, (2026, 1)) == "mso"  # MSOs from 2024
    assert capital.route(data, new_york, (2020, 1)) is None  # lawyers only before
    assert capital.route(data, paris, (2026, 1)) is None  # lawyers only
    assert capital.route(data, replace(london, hq="elsewhere"), (2026, 1)) is None


def test_no_rival_takes_capital_before_2026_or_off_january(
    data: GameData, balance: Balance
) -> None:
    sure = _with_rates(balance, 10_000, 10_000)
    state = start(data, balance, 1)
    for year, month in ((2025, 1), (2026, 2)):
        s = _at(state, year, month)
        after, moves = capital.january(s, RngFactory(1), _month(s, data, sure))
        assert moves == () and after.rivals == s.rivals


def test_every_open_rival_takes_it_at_a_sure_chance_and_none_at_zero(
    data: GameData, balance: Balance
) -> None:
    state = _at(start(data, balance, 1), 2026)
    after, moves = capital.january(
        state, RngFactory(1), _month(state, data, _with_rates(balance, 10_000, 10_000))
    )
    month = _month(state, data, balance)
    open_ = [f for f in state.rivals.active if capital.route(data, f, month.ym) is not None]
    assert open_ and len(moves) == len(open_)
    for f in open_:
        g = after.rivals.firm(f.id)
        assert g is not None
        assert g.ownership == capital.route(data, f, month.ym) and g.capital_turn == state.turn
        if g.ownership == "mso":
            assert g.cost_per_lawyer_cents > f.cost_per_lawyer_cents
        else:
            assert g.cost_per_lawyer_cents == f.cost_per_lawyer_cents
    closed = [f for f in state.rivals.active if capital.route(data, f, month.ym) is None]
    assert all(
        g.ownership == "partners" for g in after.rivals.firms if g.id in {f.id for f in closed}
    )
    none, moves = capital.january(
        state, RngFactory(1), _month(state, data, _with_rates(balance, 0, 0))
    )
    assert moves == () and none.rivals.firms == state.rivals.firms


def test_the_draw_is_seeded(data: GameData, balance: Balance) -> None:
    """Same seed, same deals; the draws are each rival's own (stream `rival_capital`)."""
    state = _at(start(data, balance, 3), 2027)
    half = _with_rates(balance, 5_000, 5_000)
    a = capital.january(state, RngFactory(3), _month(state, data, half))[0]
    b = capital.january(state, RngFactory(3), _month(state, data, half))[0]
    c = capital.january(state, RngFactory(4), _month(state, data, half))[0]
    own = [f.ownership for f in a.rivals.firms]
    assert own == [f.ownership for f in b.rivals.firms]
    assert own != [f.ownership for f in c.rivals.firms]
    assert {"partners", "investors", "mso"} <= set(own)


def test_extra_growth_lasts_its_years_and_investors_cut_pep(
    data: GameData, balance: Balance
) -> None:
    cfg = balance.capital.rivals
    state = _at(start(data, balance, 1), 2026)
    firm = next(f for f in state.rivals.active if f.hq == "london")
    assert capital_growth(firm, _month(state, data, balance)) == 0.0
    funded = replace(firm, ownership="investors", capital_turn=state.turn)
    assert capital_growth(funded, _month(state, data, balance)) == cfg.growth_bp / 10_000
    late = replace(state, turn=state.turn + cfg.growth_years * 12)
    assert capital_growth(funded, _month(late, data, balance)) == 0.0
    mso = replace(funded, ownership="mso")
    assert capital_growth(mso, _month(state, data, balance)) == cfg.mso_growth_bp / 10_000
    profit = replace(firm, profit=(1_000_000_00,) * 12)
    plain = year_record(profit, 2026, cfg.investor_share_bp).history[-1].pep_cents
    owned = replace(profit, ownership="investors", capital_turn=state.turn)
    cut = year_record(owned, 2026, cfg.investor_share_bp).history[-1].pep_cents
    assert cut == round(plain * (1 - cfg.investor_share_bp / 10_000))
    assert (
        year_record(replace(profit, ownership="mso"), 2026, cfg.investor_share_bp)
        .history[-1]
        .pep_cents
        == plain
    )
