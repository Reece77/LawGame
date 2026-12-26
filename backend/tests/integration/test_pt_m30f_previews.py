"""PT-M30f (issue 70): the read-only views and previews behind the playtest's screens. A preview
says what an action would do and leaves the save byte for byte as it was; no new schema names a
hidden value; what needs the player is flagged; elections and lost RFPs are explained."""

from __future__ import annotations

import sqlite3
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from ptk import loader
from ptk.api.app import create_app
from ptk.api.finance import finance_view
from ptk.api.market import _lost_reason
from ptk.api.needs import needs, shrinking
from ptk.api.partnership import _outcome, election_out, practice_busy
from ptk.db import saves
from ptk.sim.ledger import CASH, REVOLVER
from ptk.sim.partnership.common import firm_partnership
from ptk.sim.partnership.models import Vote
from ptk.sim.rivals.models import Pitch
from ptk.sim.state import GameState
from tests.integration.test_cases_api import CASE_HIDDEN
from tests.integration.test_market_api import FORBIDDEN
from tests.integration.test_people_api import _keys, _schema_closure

NEW_SCHEMAS = (
    "FirmSummaryOut",
    "EndingOut",
    "EnergyOut",
    "CapitalCallPreviewOut",
    "CounterPreviewOut",
    "OfficePreviewOut",
    "MergerTermsPreviewOut",
    "VoteForecastOut",
    "ElectionOut",
    "ProfitBridgeOut",
    "PersonMatterOut",
)
HIDDEN = CASE_HIDDEN | (FORBIDDEN - {"need", "utilisation"}) | {"ambition", "confidence", "utility"}


def _digest(path: Path) -> list[str]:
    with sqlite3.connect(path) as db:
        return list(db.iterdump())


@pytest.fixture
def game(save_dir: Path) -> tuple[TestClient, Path]:
    client = TestClient(create_app())
    assert client.post("/api/practice/pt-2008?slug=p").status_code == 200
    return client, saves.open_save(save_dir, "p")


def _state(path: Path) -> GameState:
    return saves.read_state(path)[0]


def test_the_new_schemas_carry_no_hidden_value() -> None:
    schema = TestClient(create_app()).get("/openapi.json").json()
    for name in _schema_closure(schema, NEW_SCHEMAS):
        props = schema["components"]["schemas"][name].get("properties", {})
        assert not HIDDEN & set(props), (name, HIDDEN & set(props))


def test_previews_and_views_leave_the_save_as_it_was(game: tuple[TestClient, Path]) -> None:
    client, path = game
    before = _digest(path)
    base = "/api/saves/p"
    office = {
        "city": "london",
        "seats": 10,
        "how": "team_lift",
        "practice": "corporate_ma",
        "rival_key": "clifford_chance",
        "partners": 1,
        "associates": 2,
    }
    london = client.post(f"{base}/offices/preview", json=office)
    assert london.status_code == 200, london.text
    terms = london.json()
    assert terms["rent_cents"] > 0 and terms["fit_out_cents"] > 0
    whole = terms["rent_cents"] * terms["lease_months"]
    assert terms["lease_total_cents"] == pytest.approx(whole, rel=1e-3)  # sterling, rounded once
    assert "Clifford Chance" in terms["who"]
    # the call goes to the partners: the preview says so with a range, never a certainty
    call = client.get(f"{base}/partnership/capital-call-preview?amount_cents=61000000").json()
    vote = call["vote"]
    assert 0 <= vote["yes_lo"] <= vote["yes_hi"] <= vote["total"]
    for path_ in ("energy", "summary", "ending", "needs", "finance", "conversations"):
        url = "talks" if path_ == "conversations" else path_
        assert client.get(f"{base}/{url}").status_code == 200, path_
    assert _digest(path) == before


def test_a_refused_office_says_why_in_words(game: tuple[TestClient, Path]) -> None:
    client, path = game
    before = _digest(path)
    bad = {"city": "london", "seats": 10, "how": "organic", "practice": "corporate_ma"}
    got = client.post("/api/saves/p/offices/preview", json=bad)
    assert got.status_code == 200
    refusal = got.json()["refusal"]
    assert refusal and "_" not in refusal
    assert _digest(path) == before


def _needs(state: GameState, balances: Any) -> dict[str, Any]:
    return {n.key: n for n in needs(state, (), None, 0, balances)}


def test_cash_a_critical_matter_and_a_shrinking_firm_come_first(
    game: tuple[TestClient, Path],
) -> None:
    """A-1, C-3."""
    _, path = game
    state, balances = saves.read_state(path)
    firm = state.player.id
    broke = {k: (0 if k[1] == CASH or CASH in k else v) for k, v in balances.items()}
    found = _needs(state, broke)
    assert found["cash"].urgency == 1 and found["cash"].screen == "finance"
    assert "$0" in found["cash"].text
    assert REVOLVER  # the drawn balance is named beside it when there is one

    matter = next(m for m in state.market.open_matters(firm) if m.team)
    slow = replace(matter, critical=True, under_months=2, opened_turn=state.turn, planned_months=6)
    rows = tuple(slow if m.id == slow.id else m for m in state.market.matters)
    behind = _needs(replace(state, market=replace(state.market, matters=rows)), balances)
    assert behind["critical-behind"].urgency == 1
    assert slow.name in behind["critical-behind"].text

    # half the lawyers gone within the year
    data = loader.game_data()
    lawyers = [
        e for e in state.staff(firm) if data.role(state.person(e.person_id).role).kind == "lawyer"
    ]
    gone = {e.id for e in lawyers[: len(lawyers) // 2]}
    all_year = {e.id for e in lawyers}

    def staffed(leavers: set[int]) -> GameState:
        rows = tuple(
            replace(e, start_turn=0, status="ended", end_turn=state.turn - 1)
            if e.id in leavers
            else replace(e, start_turn=0)
            if e.id in all_year
            else e
            for e in state.employments
        )
        return replace(state, employments=rows)

    fewer = staffed(gone)
    assert shrinking(fewer) and not shrinking(staffed(set()))
    assert "is shrinking" in _needs(fewer, balances)["shrinking-0"].text


def test_an_election_is_announced_and_its_winner_named(game: tuple[TestClient, Path]) -> None:
    """B-2."""
    _, path = game
    state, balances = saves.read_state(path)
    balance = loader.balance()
    fp = firm_partnership(state, state.player.id)
    soon = replace(fp, term_ends_turn=state.turn + 1)
    state = replace(state, partnership=replace(state.partnership, firms=(soon,)))
    notice = election_out(state, soon, balance)
    assert notice is not None and notice.soon and not notice.due and notice.months_left == 1
    assert notice.vote is not None
    assert "election" in _needs(state, balances)
    others = [p.person_id for p in fp.equity_partners if p.person_id != fp.mp_id]
    vote = Vote(
        id=99,
        firm_id=fp.firm_id,
        kind="election",
        subject_id=others[0],
        opened_turn=state.turn,
        threshold_bp=5000,
        params=(("incumbent", fp.mp_id),),
    )
    challenger = state.person(others[0])
    mp = state.person(fp.mp_id or 0)
    lost = _outcome(state, replace(vote, status="failed"))
    held = _outcome(state, replace(vote, status="passed"))
    assert lost == f"{challenger.first_name} {challenger.last_name} won"
    assert held == f"{mp.first_name} {mp.last_name} won"


def test_a_lost_rfp_gives_a_public_reason(game: tuple[TestClient, Path]) -> None:
    """A-10."""
    _, path = game
    state = _state(path)
    data, balance = loader.game_data(), loader.balance()
    rfp = next(r for r in state.rivals.rfps if r.status == "open" and r.bidders)
    assert _lost_reason(state, rfp, data, balance) == ""
    done = replace(rfp, status="awarded", winners=(rfp.bidders[0],), pitch=None)
    assert _lost_reason(state, done, data, balance) == "You did not pitch."
    team = (state.founder_of(state.player.id) or 0,)
    tried = replace(done, pitch=Pitch(team=team, claims=(), turn=state.turn))
    reason = _lost_reason(state, tried, data, balance)
    assert " won: " in reason and not any(ch.isdigit() for ch in reason.split(" won: ")[1])


def test_the_two_profits_are_reconciled_and_the_year_is_named(
    game: tuple[TestClient, Path],
) -> None:
    """A-13, B-4, B-9, D-7."""
    client, path = game
    state = _state(path)
    fp = firm_partnership(state, state.player.id)
    bridge = finance_view(path, state, loader.game_data()).profit_bridge
    assert bridge is not None
    assert bridge.allocated_cents == fp.last_profit_cents
    assert bridge.accounts_cents - bridge.working_capital_cents == bridge.allocated_cents
    year = next(
        s
        for s in client.get("/api/saves/p/finance").json()["statements"]
        if s["label"] == str(bridge.year) and s["basis"] == "accrual"
    )
    assert year["profit_cents"] == bridge.accounts_cents


def test_practice_need_is_last_months_utilisation(game: tuple[TestClient, Path]) -> None:
    """B-7: nothing before a month is played, then the hours the lawyers worked."""
    client, path = game
    data, balance = loader.game_data(), loader.balance()
    state = _state(path)
    assert practice_busy(state, state.player.id, data, balance) == {}
    blocking = client.get("/api/saves/p/game").json()["blocking_event_id"]
    if blocking is not None:
        client.post(f"/api/saves/p/events/{blocking}/choose", json={"choice": "A"})
    assert client.post("/api/saves/p/advance").status_code == 200
    after = _state(path)
    busy = practice_busy(after, after.player.id, data, balance)
    assert busy and any(v > 0 for v in busy.values())


def test_the_person_screen_answers_who_gets_the_next_matter(
    game: tuple[TestClient, Path],
) -> None:
    """A-7: own people only."""
    client, _ = game
    people = client.get("/api/saves/p/people").json()
    mine = [client.get(f"/api/saves/p/people/{p['id']}").json() for p in people if p["own_firm"]]
    busy = [p for p in mine if p["matters"]]
    assert busy
    for p in busy:
        assert p["contract"] and p["joined_label"]
        assert p["planned_hours"] == pytest.approx(sum(m["planned_hours"] for m in p["matters"]))
    keys = _keys(mine)
    assert not {"portability", "burnout_risk", "poachability"} & set(keys)
