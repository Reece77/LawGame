"""PT-M30e's replays on the practice save `pt-2008`: P-4 and P-5 (its money and the crisis), B-4
(one profit in parts), and the API of the capacity levers. The report's figures: 2007 fees of
$3.28M for 60 lawyers, a partner projected at $9,582, a -$3.95M allocation in January 2009 after
a +$4.21M P&L, and 2009 beating 2008. Each fails on the save as PT-M7 built it."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.balance.game import PLAYER, Game
from ptk.loader import load_balance, load_game_data
from ptk.practice import PRACTICE_SAVES, build
from ptk.sim.ledger import apply_entries
from ptk.sim.macro_seed import world_data
from ptk.sim.partnership.flight import firm_comp_cents
from tests.conftest import DATA_DIR

M = 100_000_000  # $1M


@pytest.fixture(scope="module")
def played() -> tuple[list, list[int]]:  # type: ignore[type-arg]
    """The save's first month, then to December 2009 with nothing done but an answer to
    critical events: the month ends, and each month's least-paid full-year partner."""
    data, balance = load_game_data(DATA_DIR), load_balance(DATA_DIR)
    state, entries = build(PRACTICE_SAVES["pt-2008"], data, balance)
    world = world_data(data, balance, state.save_meta.master_seed)
    g = Game(world, balance, state, dict(apply_entries({}, entries)))
    least = []
    for _ in range(19):
        g.turn()
        fp = g.state.partnership.of(PLAYER)
        assert fp is not None
        least.append(min(firm_comp_cents(p) for p in fp.equity_partners))
    return g.months, least


def test_the_money_of_a_sixty_lawyer_firm_is_believable(played) -> None:  # type: ignore[no-untyped-def]
    months, _ = played
    first = months[0]
    assert 55 <= first.lawyers <= 65
    assert 30 * M <= first.revenue_12m_cents <= 75 * M  # $0.5M-1.25M a lawyer
    assert first.profit_12m_cents >= 10 * M


def test_the_crisis_reaches_the_firm(played) -> None:  # type: ignore[no-untyped-def]
    months, _ = played
    before = months[0].revenue_12m_cents
    bottom = months[-1]
    assert bottom.ym == (2009, 12)
    assert bottom.revenue_12m_cents <= 0.9 * before


def test_no_partner_is_seen_as_paid_nothing_in_the_crisis(played) -> None:  # type: ignore[no-untyped-def]
    _, least = played
    assert min(least) >= 40_000_000  # $400k: the report's save read one cent in January 2009


def test_realisation_and_revenue_a_lawyer_stay_believable(played) -> None:  # type: ignore[no-untyped-def]
    months, _ = played
    for m in months:
        assert m.realisation_bp is None or m.realisation_bp <= 10_500
        assert m.revenue_12m_cents <= 2 * M * max(1, m.lawyers)


def test_finance_and_partnership_show_one_profit_and_the_levers_work(save_dir: Path) -> None:
    from ptk.db import saves

    data, balance = load_game_data(DATA_DIR), load_balance(DATA_DIR)
    client = TestClient(create_app())
    base = "/api/saves/pt-2008"
    assert client.post("/api/practice/pt-2008").status_code == 200
    partnership = client.get(f"{base}/partnership").json()
    finance = client.get(f"{base}/finance").json()
    split = partnership["last_split"]
    assert split == finance["last_split"]
    assert partnership["last_profit_cents"] == split["profit_cents"]
    year = next(
        s for s in finance["statements"] if s["label"] == "2007" and s["basis"] == "accrual"
    )
    assert year["profit_cents"] == split["profit_cents"]
    parts = ("working_capital_cents", "retained_cents", "departed_cents")
    assert split["shared_cents"] == split["profit_cents"] - sum(split[k] for k in parts)

    before = client.get(f"{base}/capacity").json()
    assert before["short_time_bp"] == 10_000 and before["people"]
    who = before["people"][0]
    after = client.post(f"{base}/capacity/lay-off/{who['person_id']}").json()
    assert who["person_id"] not in {p["person_id"] for p in after["people"]}
    cut = client.put(f"{base}/capacity/short-time", json={"pct_bp": 8000}).json()
    assert cut["short_time_bp"] == 8000
    assert client.put(f"{base}/capacity/short-time", json={"pct_bp": 100}).status_code >= 400
    refused = client.post(f"{base}/capacity/defer-class", json={"months": 6})
    assert (refused.status_code < 400) == (before["class_size"] > 0)
    path = saves.open_save(save_dir, "pt-2008")
    saves.run_turn(path, balance, data, answer_critical=True)  # the levers survive a save
    assert client.get(f"{base}/capacity").json()["short_time_bp"] == 8000


def test_the_state_round_trips_the_new_fields(save_dir: Path) -> None:
    from ptk.db import automation_io, partnership_io  # noqa: F401
    from ptk.sim.automation.models import AreaOwner, AutomationState

    owner = AreaOwner(PLAYER, "billing", 0, 5, 1, 2, 0, 3, True, (("a", 1),))
    state = AutomationState(waiting=(owner,))
    from dataclasses import asdict

    assert automation_io.from_dict(AutomationState, asdict(state)) == state
    assert replace(state, waiting=()) == AutomationState()
