"""Leaving the firm for a government post or the bench (ADR PT-0031 3, 4): shared by the
revolving door and the bench."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Literal

import numpy as np
from simcore.hiring.records import with_employment

from ptk.sim.data_models import Balance, GameData
from ptk.sim.ledger import LedgerEntry
from ptk.sim.state import GameState


def fixed(gen: np.random.Generator) -> Callable[[], np.random.Generator]:
    """A hook's `draws` that always hands back the caller's generator."""
    return lambda: gen


def leave_for(
    state: GameState,
    person_id: int,
    reason: Literal["government", "bench"],
    gen: np.random.Generator,
    balance: Balance,
    data: GameData,
) -> tuple[GameState, tuple[LedgerEntry, ...], int]:
    """The person gives notice for a post or the bench: a partner on the partnership's books
    through PT-M4's departure; anyone else (a retired founder's notice, a partner-level lawyer
    with no partnership record) by a notice with the reason. Returns the month they leave."""
    from ptk.sim.interfaces import partner_account, partner_flight

    entries: tuple[LedgerEntry, ...] = ()
    e = state.employment_of(person_id)
    if e is None:
        return state, entries, state.turn
    account = partner_account(state, e.entity_id, person_id)
    if e.status == "active" and account is not None and account.partner:
        res = partner_flight().depart(
            state,
            person_id,
            None,
            reason,
            draws=fixed(gen),
            balance=balance,
            data=data,
            balances={},
        )
        state, entries = res.state, res.entries
        e = state.employment_of(person_id)
    elif e is not None:
        end = e.end_turn if e.status == "notice" and e.end_turn else state.turn + 1
        state = with_employment(state, replace(e, status="notice", end_turn=end, end_reason=reason))
        e = state.employment_of(person_id)
    leave = e.end_turn if e is not None and e.end_turn is not None else state.turn + 1
    return state, entries, leave
