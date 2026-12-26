"""PT-M30e P-2, C-1, D-3: delegated hiring replaces leavers, pricing may be run by a
partner before its seat opens, and the areas that crashed or were refused now act."""

from __future__ import annotations

from dataclasses import replace

import pytest

from ptk.sim.automation import owners
from ptk.sim.automation.rules import hiring
from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.state import GameState
from tests.automation_support import auto_run, give
from tests.seats_support import appoint, mp, staged, steady

FIRM = 1


@pytest.fixture(scope="module")
def firm(data: GameData, balance: Balance) -> tuple[GameState, Balance]:
    """A stage-2 firm, before practice groups: its CHRO seat held by an equity partner."""
    b = steady(balance)
    return staged(data, b, lawyers=60, stage=2), b


def _chro(state: GameState, data: GameData, b: Balance) -> GameState:
    people = owners.eligible_people(state, FIRM, "hiring", 0, b, data)
    if not people:
        pid = next(
            e.person_id
            for e in state.staff(FIRM)
            if state.person(e.person_id).level == "equity_partner" and e.person_id != mp(state)
        )
        state = appoint(state, data, b, "chro", pid)
        people = owners.eligible_people(state, FIRM, "hiring", 0, b, data)
    return give(state, data, b, "hiring", people[0])


def test_before_its_seat_opens_a_partner_can_run_pricing(
    firm: tuple[GameState, Balance], data: GameData
) -> None:
    """Pricing's seat opens at stage 3; from stage 2 an equity partner may run it. Fails before
    the fix. Lateral partners and knowledge stay the player's until their seats open (delegated
    earlier, laterals cost steady-automated a third of its 2015 revenue)."""
    state, b = firm
    people = owners.eligible_people(state, FIRM, "pricing", 0, b, data)
    assert people and mp(state) not in people
    assert all(state.person(p).level == "equity_partner" for p in people)
    assert owners.cant_automate(state, FIRM, "pricing", 0, b, data) is None
    state = give(state, data, b, "pricing", people[0])
    owner = state.automation.owner(FIRM, "pricing")
    assert owner is not None and owner.person_id == people[0]
    first = replace(
        state, firms=tuple(replace(f, stage=1) if f.id == FIRM else f for f in state.firms)
    )
    assert owners.eligible_people(first, FIRM, "pricing", 0, b, data) == ()
    for area in ("laterals", "knowledge"):
        assert owners.eligible_people(state, FIRM, area, 0, b, data) == ()
        assert "opens at stage" in (owners.cant_automate(state, FIRM, area, 0, b, data) or "")


def test_delegated_hiring_replaces_leavers(firm: tuple[GameState, Balance], data: GameData) -> None:
    """P-2: New York went from 57 lawyers to 4 under delegation. The CHRO's plans were refused
    (a plan's owner had to lead a unit), and nothing asked for the people who left. Fails
    before the fix: no plan."""
    state, b = firm
    state = _chro(state, data, b)
    state = replace(state, turn=state.turn + b.automation.replace_months + 1)
    old = state.turn - b.automation.replace_months - 1
    state = replace(
        state,
        employments=tuple(
            replace(e, start_turn=min(e.start_turn, old)) if e.entity_id == FIRM else e
            for e in state.employments
        ),
    )
    associates = [
        e
        for e in state.staff(FIRM)
        if (p := state.person(e.person_id)).level not in PARTNER_LEVELS
        and data.role(p.role).kind == "lawyer"
        and data.role(p.role).practice == "corporate_ma"
    ][:4]
    assert len(associates) >= 3
    gone = {e.id for e in associates}

    def left(reason: str) -> GameState:
        return replace(
            state,
            employments=tuple(
                replace(e, status="ended", end_turn=state.turn - 1, end_reason=reason)
                if e.id in gone
                else e
                for e in state.employments
            ),
        )

    # utilisation between the two guardrails: too quiet to grow, busy enough to replace
    rails = (("busy_bp", 11_000), ("replace_bp", 0))

    def plans(s: GameState) -> int:
        owner = s.automation.owner(FIRM, "hiring")
        assert owner is not None
        auto = replace(
            s.automation,
            owners=tuple(
                replace(o, guardrails=rails) if o.area == "hiring" else o
                for o in s.automation.owners
            ),
        )
        run = auto_run(replace(s, automation=auto), data, b, "hiring")
        run.right = True
        hiring(run)
        role = data.practice_role("corporate_ma").key
        return sum(p.target for p in run.state.org.entity_plans(FIRM) if p.role == role)

    assert plans(left("resigned")) == len(associates)
    assert plans(left("fired")) == 0  # a lay-off is a decision, not a vacancy
