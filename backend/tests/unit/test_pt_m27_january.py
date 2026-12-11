"""PT-M27 work item 5: January's roster generates only the rival members who could have reached
the retirement age (`ptk.sim.rivals.roster._may_retire`), so the skip never changes a result."""

from __future__ import annotations

from dataclasses import replace

from simcore.kernel.calendar import ym_to_turn

from ptk.sim.data_models import Balance, GameData
from ptk.sim.rivals.economy import Month
from ptk.sim.rivals.people import person_of
from ptk.sim.rivals.roster import _may_retire
from tests.rivals_support import start


def test_a_skipped_member_is_never_old_enough_to_retire(data: GameData, balance: Balance) -> None:
    state = start(data, balance, 2)
    retire = balance.rivals.retire_age
    skipped = 0
    for year in (2006, 2016, 2030):
        s = replace(state, turn=ym_to_turn(year, 1, state.save_meta.start_ym))
        month = Month(turn=s.turn, start=s.save_meta.start_ym, data=data, balance=balance)
        for m in s.rivals.members:
            if not _may_retire(m, month):
                skipped += 1
                assert person_of(s, m, data, balance).age(s.turn) < retire
    assert skipped > len(state.rivals.members)  # most members are skipped in early years
