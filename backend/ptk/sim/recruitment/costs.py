"""Partner Track's hiring costs and energy (TST formulas.md 6 and 8; spec 5.7, 8.3).

PT-M19b (ADR PT-0020): the offer, morale and resignation formulas are sim-core's
(`simcore.hiring.formulas`, lifted from this module); what stays is Partner Track's: the
energy table, the recruiter's fee by seniority, and benefits and rent.
"""

from __future__ import annotations

from simcore.kernel.money import Cents, pct_of

from ptk.sim.data_models import LEVELS, Balance, HiringBalance, PayBalance

# --- Section 6: energy ----------------------------------------------------------------------


def energy_cost(action: str, balance: Balance) -> int:
    return balance.energy.cost[action]


# --- Section 8: fees, benefits and rent ------------------------------------------------------


def recruiter_fee_cents(annual_salary_cents: Cents, level: str, hiring: HiringBalance) -> Cents:
    """20% of first-year salary, 25% from `recruiter_senior_from` up (spec 5.7)."""
    senior = LEVELS.index(level) >= LEVELS.index(hiring.recruiter_senior_from)
    fee = hiring.recruiter_fee_bp.senior if senior else hiring.recruiter_fee_bp.junior
    return pct_of(annual_salary_cents, fee)


def benefits_cents(monthly_salary: Cents, pay: PayBalance) -> Cents:
    return pct_of(monthly_salary, pay.benefits_bp)


def rent_cents(heads: int, city: str, pay: PayBalance) -> Cents:
    """Rent a month for `heads` people on the books in a city (spec 8.3)."""
    return heads * pct_of(pay.rent_per_head_cents, pay.city(city))
