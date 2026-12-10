"""PT-M25's month: before intake, the Big Four's audits and seats; after work, providers'
hours, disbursements and the own centre (`outsourcing.after_work`)."""

from __future__ import annotations

from collections.abc import Mapping

from ptk.sim.competitors import bigfour, outsourcing
from ptk.sim.competitors.models import open_or_closed
from ptk.sim.data_models import Balance, GameData
from ptk.sim.ledger import LedgerEntry
from ptk.sim.log import LogItem
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory


def before_intake(state: GameState, rng: RngFactory, data: GameData, balance: Balance) -> GameState:
    return bigfour.assign(state, rng, data, balance)


def worked_before(state: GameState) -> Mapping[int, int]:
    """Outsourced matters' hours worked so far (empty, at no cost, while nothing is)."""
    out = state.competitors.outsourced
    if not out:
        return {}
    return {o.matter_id: open_or_closed(state.market, o.matter_id).worked_tenths for o in out}


def after_work(
    state: GameState,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
    before: Mapping[int, int],
) -> tuple[GameState, tuple[LedgerEntry, ...], tuple[LogItem, ...]]:
    worked = {
        mid: open_or_closed(state.market, mid).worked_tenths - tenths
        for mid, tenths in before.items()
    }
    return outsourcing.after_work(state, rng, data, balance, worked)
