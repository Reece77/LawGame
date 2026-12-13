"""PT-M30's month (ADR PT-0031): in phase 1, after notices end, the month's leavers become
alumni; in phase 8, after the people phase, alumni send work and the programme is paid, and
partners leave for and return from government posts; secondees learn and come back.
Nothing runs while `balance.careers` is absent (PT-M30 off)."""

from __future__ import annotations

from dataclasses import replace

from ptk.sim.careers import alumni, bench, revolving, secondments
from ptk.sim.careers.alumni import Step
from ptk.sim.data_models import Balance, GameData
from ptk.sim.ledger import LedgerBalances
from ptk.sim.log import LogItem
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory


def phase_one(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance
) -> tuple[GameState, tuple[LogItem, ...]]:
    if balance.careers is None:
        return state, ()
    return alumni.after_notices(state, rng, data, balance)


def phase_eight(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, balances: LedgerBalances
) -> Step:
    """Alumni's month; the revolving door (posts end and partners take new ones); secondments;
    the bench
    (an accepted offer is carried out, the firm's partners are appointed, the founder may be
    offered a seat)."""
    c = balance.careers
    if c is None:
        return Step(state)
    steps: list[Step] = []
    step = alumni.month(state, rng, data, balance)
    steps.append(step)
    step = revolving.month(step.state, rng, data, balance)
    steps.append(step)
    step = secondments.month(step.state, rng, balance)
    steps.append(step)
    step, personal = bench.accepted(step.state, rng, data, balance, balances, c)
    steps.append(replace(step, personal=personal))
    if data.careers.bench_courts:
        step = bench.appointments(step.state, rng, data, balance, c)
        steps.append(step)
        step = bench.founder_offers(step.state, rng, data, balance, c)
        steps.append(step)
    return Step(
        step.state,
        tuple(e for s in steps for e in s.entries),
        tuple(i for s in steps for i in s.log),
        tuple(p for s in steps for p in s.personal),
    )
