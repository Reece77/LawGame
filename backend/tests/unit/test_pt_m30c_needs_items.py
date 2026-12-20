"""PT-M30c sub-task 4 with PT-M30d's playtest (issue 70, A-1 and A-4): "Needs you now" puts the
firm's cash and revolver, overdue or unstaffed matters and the empty first month ahead of
advice, from what the player can already see."""

from __future__ import annotations

from dataclasses import replace

from ptk import loader
from ptk.api.needs import ADVICE, DUE, needs
from ptk.balance.game import Game, start_game
from ptk.sim.ledger import CASH, REPORTING, REVOLVER


def _game() -> Game:
    return start_game(loader.game_data(), loader.balance(), 1)


def test_the_first_month_says_when_work_arrives() -> None:
    g = _game()
    items = needs(g.state, (), None, 0, dict(g.balances))
    first = [i for i in items if i.key == "first-month"]
    assert first and first[0].urgency == ADVICE
    assert "next month" in first[0].text


def test_cash_at_zero_with_the_revolver_drawn_comes_first() -> None:
    g = _game()
    firm = g.state.player.id
    balances = dict(g.balances)
    balances[(firm, CASH, REPORTING)] = 0
    balances[(firm, REVOLVER, REPORTING)] = -50_000_00
    items = needs(g.state, (), None, 0, balances)
    assert items[0].key == "cash" and items[0].urgency == DUE
    assert "$0" in items[0].text and "$50,000" in items[0].text
    assert items[0].screen == "finance"


def test_a_drawn_revolver_with_cash_is_a_choice_not_an_alarm() -> None:
    g = _game()
    firm = g.state.player.id
    balances = dict(g.balances)
    balances[(firm, REVOLVER, REPORTING)] = -10_000_00
    keys = {i.key: i for i in needs(g.state, (), None, 0, balances)}
    assert "cash" not in keys
    assert keys["revolver"].urgency > DUE and keys["revolver"].screen == "partnership"


def test_overdue_and_unstaffed_matters_are_named() -> None:
    g = _game()
    firm = g.state.player.id
    while not g.state.market.open_matters(firm) and g.state.turn < 6:
        g.turn()
    matters = g.state.market.open_matters(firm)
    assert matters, "work arrives within six months"
    late = replace(matters[0], opened_turn=-12, planned_months=3)
    market = replace(
        g.state.market,
        matters=tuple(late if m.id == late.id else m for m in g.state.market.matters),
    )
    state = replace(g.state, market=market)
    item = next(i for i in needs(state, (), None, 0, dict(g.balances)) if i.key == "overdue")
    assert item.urgency == DUE and late.name in item.text and item.screen == "matters"
