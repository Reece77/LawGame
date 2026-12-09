"""Frozen litigation-finance models (PT-M26; ADR PT-0028). Never mutate.

- `Portfolio`: a funder's deal over a set of one firm's contingency cases in one jurisdiction,
  cross-collateralised: the funder is owed its multiple on everything it has advanced (or, in
  England and Wales, the greater of that and a share of the recoveries), paid from the fees of
  whichever cases recover first; what it has not recovered when the last case closes, it bears.
- `PortfolioOffer`: a funder's terms waiting for the managing partner.
- `Facility`: a lender's advances against the firm's receivables and WIP, recourse.
- `Arm`, `Tranche`: a firm's own funding arm, held by one of its PT-M24 entities, and the
  tranches of others' cases it has bought.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from simcore.kernel.hidden import hidden_field

type FacilityStatus = Literal["open", "called", "closed"]
type TrancheStatus = Literal["open", "won", "lost"]


@dataclass(frozen=True, slots=True)
class PortfolioOffer:
    id: int
    firm_id: int
    jurisdiction: str
    funder: str  # data/finance.yaml funders key
    funded_bp: int
    return_bp: int  # multiple on advances, bp
    share_bp: int  # England and Wales: bp of gross recoveries ("greater of"); 0 elsewhere
    matter_ids: tuple[int, ...]  # the open cases it would cover, sorted
    made_turn: int
    expires_turn: int


@dataclass(frozen=True, slots=True)
class Portfolio:
    id: int
    firm_id: int
    jurisdiction: str
    funder: str
    funded_bp: int
    return_bp: int
    share_bp: int
    signed_turn: int
    window_end_turn: int  # new contingency cases in the jurisdiction join until this turn
    matter_ids: tuple[int, ...] = ()  # every case it has covered, sorted
    advanced_cents: int = 0  # everything advanced, over all its cases
    repaid_cents: int = 0  # advances repaid to the funder (2800 cleared)
    paid_cents: int = 0  # everything paid to the funder (repaid plus its return, 6750)
    fees_cents: int = 0  # the firm's fees from its closed cases
    recoveries_cents: int = 0  # gross recoveries of its closed cases
    renegotiated: bool = False  # PACCAR: its share terms fell away (multiple only)
    closed_turn: int | None = None
    released_cents: int = 0  # advances the funder bore at the end (4400)

    @property
    def outstanding_cents(self) -> int:
        """Advances not yet repaid (on 2800)."""
        return self.advanced_cents - self.repaid_cents - self.released_cents

    @property
    def is_open(self) -> bool:
        return self.closed_turn is None


@dataclass(frozen=True, slots=True)
class Facility:
    id: int
    firm_id: int
    opened_turn: int
    limit_cents: int
    receivables_bp: int
    wip_bp: int
    spread_bp: int
    drawn_cents: int = 0
    status: FacilityStatus = "open"
    over_months: int = 0  # consecutive months drawn above the base
    called_turn: int | None = None
    interest_cents: int = 0  # paid to date

    @property
    def is_open(self) -> bool:
        return self.status != "closed"


@dataclass(frozen=True, slots=True)
class Tranche:
    id: int
    arm_id: int
    bought_turn: int
    cost_cents: int
    matures_turn: int
    # what it will pay at maturity, drawn when bought: hidden until then (SC-0008)
    proceeds_cents: int = hidden_field(default=0)
    status: TrancheStatus = "open"


@dataclass(frozen=True, slots=True)
class Arm:
    id: int
    firm_id: int
    entity_id: int  # the PT-M24 entity that holds it
    opened_turn: int
    commitment_cents: int
    declined: int = 0  # tranches declined as adverse to a client (independence)
    closed_turn: int | None = None

    @property
    def is_open(self) -> bool:
        return self.closed_turn is None


@dataclass(frozen=True, slots=True)
class FinanceState:
    offers: tuple[PortfolioOffer, ...] = ()  # sorted by id
    portfolios: tuple[Portfolio, ...] = ()  # sorted by id
    facilities: tuple[Facility, ...] = ()  # sorted by id
    arms: tuple[Arm, ...] = ()  # sorted by id
    tranches: tuple[Tranche, ...] = ()  # sorted by id
    next_id: int = 1

    def portfolio(self, pid: int) -> Portfolio | None:
        return next((p for p in self.portfolios if p.id == pid), None)

    def portfolio_of(self, matter_id: int) -> Portfolio | None:
        return next((p for p in self.portfolios if matter_id in p.matter_ids), None)

    def facility_of(self, firm_id: int) -> Facility | None:
        return next((f for f in self.facilities if f.firm_id == firm_id and f.is_open), None)

    def arm_of(self, firm_id: int) -> Arm | None:
        return next((a for a in self.arms if a.firm_id == firm_id and a.is_open), None)


EMPTY_FINANCE = FinanceState()
