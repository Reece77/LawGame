"""Hiring rules shared by actions, turn phases and previews (TST formulas.md 7; spec 5.7).

Ported from backend/tst/sim/hiring/rules.py @ 02fba2aa (Tech Startup Tycoon); changed: no
option pool, equity or mission; the fit term counts interests the candidate's home practice
favours; the firm's prestige term (PT-M16); the campus calendar; the offer
dialog's hint reads the firm's revealed ranges only. PT-M19d (sim-core 0.4, SC-0015): the
fit count, the offer pitch, the floor and the offer dialog's hint are sim-core's
(`simcore.hiring.rules`, read through `PTRecruiting`); what stays is Partner Track's: the
firm's standing in offer scores and the campus calendar.
"""

from __future__ import annotations

from simcore.hiring.models import Candidate
from simcore.kernel.calendar import turn_to_ym

from ptk.sim.data_models import Balance
from ptk.sim.state import GameState


def prestige(
    state: GameState,
    firm_id: int,
    balance: Balance,
    role: str | None = None,
    campus: bool = False,
) -> float:
    """The firm's prestige term in offer scores (PT-M16, spec 12.1 and 12.3): its prestige
    times `reputation.prestige.offer_weight`, plus the directory band in the candidate's
    practice and, for campus offers, a Best places to work place (`rankings.recruiting_term`);
    plus (PT-M7a, spec 7.8) the recruiting appeal of the firm's pro bono hours a lawyer."""
    from ptk.sim.matters.pro_bono import recruiting_appeal
    from ptk.sim.rankings.effects import recruiting_term
    from ptk.sim.reputation.formulas import prestige_term

    firm = next((f for f in state.firms if f.id == firm_id), None)
    pro_bono = recruiting_appeal(firm.pro_bono_avg_tenths, balance) if firm is not None else 0.0
    standing = prestige_term(state, firm_id, balance) + recruiting_term(
        state, firm_id, role, campus, balance
    )
    return standing + pro_bono


# --- The campus calendar (spec 5.7, ADR PT-0002 section 3) -----------------------------------


def month_of(state: GameState) -> int:
    return turn_to_ym(state.turn, state.save_meta.start_ym)[1]


def campus_registration_open(state: GameState, balance: Balance) -> bool:
    months = balance.campus.register_months
    return months.lo <= month_of(state) <= months.hi


def campus_offers_open(state: GameState, balance: Balance) -> bool:
    return month_of(state) == balance.campus.offer_month


def campus_start_turn(turn: int, start_ym: tuple[int, int], balance: Balance) -> int:
    """The turn of the class's start: start_month of the year after `turn`'s year."""
    month = turn_to_ym(turn, start_ym)[1]
    return turn + (12 - month) + balance.campus.start_month  # tunable-exempt: months a year


def offer_allowed(state: GameState, candidate: Candidate, balance: Balance) -> bool:
    return candidate.channel != "campus" or campus_offers_open(state, balance)
