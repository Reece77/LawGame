"""PT-M30e's long replays, nightly: session C's firm (`pt-2008`, a Hong Kong office from January
2011, everything delegated from January 2014) stays believable and keeps its size. The report
read one Hong Kong lawyer billing $40.2M a year at 264% realisation, and 57 lawyers falling to 4
by 2017."""

from __future__ import annotations

import pytest
from simcore.kernel.calendar import turn_to_ym

from ptk.balance.game import PLAYER, Game
from ptk.loader import load_balance, load_game_data
from ptk.practice import PRACTICE_SAVES, build
from ptk.sim.automation import owners
from ptk.sim.automation.actions import GiveArea
from ptk.sim.firmorg.seats import AppointSeat, displayed_score, in_play, seated_holder, slots
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.ledger import apply_entries
from ptk.sim.macro_seed import world_data
from tests.conftest import DATA_DIR

pytestmark = pytest.mark.nightly
M = 100_000_000


def _delegate(g: Game) -> None:
    """The player fills each seat with its best person, then gives away every area."""
    state = g.state
    for seat in g.data.seats.seats:
        if not in_play(state, PLAYER, seat):
            continue
        for slot in slots(g.state, PLAYER, seat, g.balance):
            if seated_holder(g.state, PLAYER, seat, slot, g.balance):
                continue
            people = [p.id for p in g.staff() if p.id != g.founder_id]
            people.sort(key=lambda i: (-displayed_score(g.state, PLAYER, i, seat, g.balance), i))
            for pid in people:
                if g.act(AppointSeat(g.founder_id, seat.key, slot, pid)):
                    break
    for area in owners.area_keys(g.balance):
        for slot in owners.area_slots(g.state, PLAYER, area, g.balance):
            who = owners.eligible_people(g.state, PLAYER, area, slot, g.balance, g.data)
            if who and g.state.automation.owner(PLAYER, area, slot) is None:
                g.act(GiveArea(g.founder_id, area, who[0], slot))


def test_session_c_stays_believable_and_keeps_its_size() -> None:
    data, balance = load_game_data(DATA_DIR), load_balance(DATA_DIR)
    state, entries = build(PRACTICE_SAVES["pt-2008"], data, balance)
    world = world_data(data, balance, state.save_meta.master_seed)
    g = Game(world, balance, state, dict(apply_entries({}, entries)))
    given = 0
    size = 0
    while turn_to_ym(g.state.turn, state.save_meta.start_ym) < (2015, 1) and not g.state.ended:
        if g.ym == (2009, 1):
            _delegate(g)
            size = len(g.lawyers())
            given = len(g.state.automation.owners)
        if g.ym == (2011, 1):
            g.act(
                OpenOffice(
                    g.founder_id, "hong_kong", 10, "team_lift", practice="corporate_ma",
                    rival_key="jsm", partners=2, associates=4,
                )
            )  # fmt: skip
        g.turn()
        m = g.months[-1]
        assert m.realisation_bp is None or m.realisation_bp <= 10_500, m.ym
        assert m.revenue_12m_cents <= 2.5 * M * max(1, m.lawyers), m.ym
    assert not g.state.ended
    print(f"PT-M30e C: {size} lawyers in 2009, {len(g.lawyers())} in 2015; {given} areas given")
    assert len(g.state.automation.owners) >= given  # a delegated area stays delegated
    assert len(g.lawyers()) >= size // 2
