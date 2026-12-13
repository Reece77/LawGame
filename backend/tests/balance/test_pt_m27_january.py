"""PT-M27 work item 5: January's turn, printed (run alone in `make check-timing`, beside T12).

PT-M23 found a new firm's first January took about 5 s (3.7 s of it the rivals' roster
regenerating about 4,950 key people). PT-M27 makes the roster proportional to what changes
(`ptk.sim.rivals.roster._may_retire`, identical results). The reading is printed, with a target
proposed for v3's close (PT-M32): January 2006 at most 1,000 ms on CI's runner, fastest of five,
from a fresh memo (a new process's first January)."""

from __future__ import annotations

import statistics
import time

import pytest

from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.ledger import BalanceKey, apply_entries
from ptk.sim.rivals import people as rival_people
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn
from tests.matters_support import solvent
from tests.rivals_support import start

RUNS = 5  # tunable-exempt: timed replays of the same January
PROPOSED_MS = 1_000  # tunable-exempt: the target proposed for PT-M32 (printed, not gated)


@pytest.mark.timing
def test_january_turn_time_is_printed(
    data: GameData, balance: Balance, t12_reference: float
) -> None:
    bal = solvent(balance)
    state = start(data, bal, 1)
    rng = RngFactory(1)
    balances: dict[BalanceKey, int] = {}
    while state.turn < 12 and not state.ended:  # to January 2006
        result = advance_turn(state, Decisions(), rng, bal, data, balances)
        balances = dict(apply_entries(balances, result.ledger_entries))
        state = result.new_state
    ms = []
    for _ in range(RUNS):
        rival_people._MADE.clear()  # a fresh process: nothing generated yet
        t = time.perf_counter()
        advance_turn(state, Decisions(), rng, bal, data, dict(balances))
        ms.append((time.perf_counter() - t) * 1000)
    print(
        f"\nJanuary 2006's turn: fastest {min(ms):.0f} ms, median {statistics.median(ms):.0f} ms "
        f"({len(state.rivals.members)} rival key people; T12's reference {t12_reference:.0f} ms, "
        f"ratio {min(ms) / t12_reference:.2f}); proposed for PT-M32: at most {PROPOSED_MS} ms"
    )
    assert state.turn == 12  # January 2006 was the turn timed
