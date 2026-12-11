"""Advances against WIP and receivables (PT-M26 sub-task 3; ADR PT-0028 3).

A lender advances up to the lower of the facility's limit and its borrowing base:
`receivables_bp` of the firm's open bills no older than `max_age_months`, plus `wip_bp` of its
unbilled WIP on the books (a contingency case's WIP is off the books and outside the base). The
advances are a **recourse** liability (2810): the firm owes them whatever its clients pay.
Interest is prime plus `spread_bp` a year, no lower than `floor_bp`, paid monthly (6810).

- The base falls as bills are paid: a drawn balance above the base is paid down from cash at
  once (recourse), as far as cash allows; above it for more than `cure_months` running, the
  lender calls the facility, adds `default_spread_bp` and is repaid in equal parts over
  `call_months`, from cash or, if cash runs short, the bank revolver (phase 7).
- The collateral the drawn balance needs is pledged to this lender and leaves the revolver's
  borrowing base (`pledged_cents`, the hook in `ptk.sim.partnership.phase.financing`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from simcore.kernel.money import BP_DENOMINATOR, pct_of, round_half_even

from ptk.sim.billing.kpis import wip_cents as on_book_wip
from ptk.sim.finance.models import Facility

if TYPE_CHECKING:
    from ptk.sim.billing.models import BillingState
    from ptk.sim.data_models import Balance, GameData
    from ptk.sim.finance.config import FacilityBalance
    from ptk.sim.state import GameState

MONTHS_PER_YEAR = 12  # tunable-exempt: months in a year


@dataclass(frozen=True, slots=True)
class Collateral:
    receivables_cents: int  # eligible receivables (bills no older than max_age_months)
    wip_cents: int  # unbilled WIP on the books

    def base_cents(self, f: Facility) -> int:
        return pct_of(self.receivables_cents, f.receivables_bp) + pct_of(self.wip_cents, f.wip_bp)


def collateral(billing: BillingState, firm_id: int, turn: int, cfg: FacilityBalance) -> Collateral:
    ar = sum(
        b.outstanding_cents
        for b in billing.bills
        if b.firm_id == firm_id and b.is_open and turn - b.issued_turn <= cfg.max_age_months
    )
    return Collateral(receivables_cents=ar, wip_cents=on_book_wip(billing, firm_id))


def available_cents(f: Facility, c: Collateral) -> int:
    """What may be drawn in all: the lower of the limit and the base; nothing once called."""
    if f.status != "open":
        return 0
    return max(0, min(f.limit_cents, c.base_cents(f)))


def _ceil_div(a: int, b: int) -> int:
    return -(-a // b)


def pledged_split(f: Facility, c: Collateral) -> tuple[int, int]:
    """The receivables and WIP that back the drawn balance: receivables first, then WIP, each
    at its advance rate (so a drawn balance of `d` pledges `d / rate`), never more than there
    is. All of both once the drawn balance exceeds the base."""
    d = f.drawn_cents
    if d <= 0:
        return 0, 0
    ar = c.receivables_cents
    if f.receivables_bp > 0:
        ar = min(ar, _ceil_div(d * BP_DENOMINATOR, f.receivables_bp))
    rest = max(0, d - pct_of(ar, f.receivables_bp))
    wip = 0
    if rest > 0:
        wip = c.wip_cents
        if f.wip_bp > 0:
            wip = min(wip, _ceil_div(rest * BP_DENOMINATOR, f.wip_bp))
    return ar, wip


def pledged_cents(state: GameState, firm_id: int, balance: Balance) -> tuple[int, int]:
    """The revolver's hook (ADR PT-0028 3): the receivables and WIP a firm's facility holds as
    collateral, to come out of the bank's borrowing base. (0, 0) when nothing is drawn, so the
    revolver's base and every result are unchanged without a facility."""
    f = state.finance.facility_of(firm_id)
    if f is None or f.drawn_cents <= 0:
        return 0, 0
    return pledged_split(
        f, collateral(state.billing, firm_id, state.turn, balance.finance.facility)
    )


def rate_bp(f: Facility, year: int, cfg: FacilityBalance, data: GameData) -> int:
    rate = max(cfg.floor_bp, data.finance.prime_bp(year) + f.spread_bp)
    return rate + (cfg.default_spread_bp if f.status == "called" else 0)


def monthly_interest_cents(drawn: int, rate: int) -> int:
    return round_half_even(max(drawn, 0) * rate, BP_DENOMINATOR * MONTHS_PER_YEAR)


def trailing_fees_cents(billing: BillingState, firm_id: int) -> int:
    return sum(m.fees_cents for m in billing.months if m.firm_id == firm_id)
