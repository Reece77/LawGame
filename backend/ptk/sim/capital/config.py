"""Schemas for PT-M24 (ADR-0008): `capital.*` in balance.yaml (ADR PT-0026). Model definitions
only (no imports from the rest of the sim), so `ptk.sim.data_models` can import them.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from simcore.markets.config import (
    Bounds,
    DealBalance,
    DemandBalance,
    FirstDayBalance,
    MultipleBalance,
    SentimentBalance,
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class DatedRate(_Strict):
    from_ym: tuple[int, int]
    bp: int = Field(ge=0, le=10_000)


class ConversionBalance(_Strict):
    """The partners' vote to convert (ADR PT-0026 5) and what converting costs."""

    vote_bp: int = Field(ge=5_000, le=10_000)  # bp of votes cast needed
    utility_base: float  # a partner's utility before noise, before their confidence
    confidence_weight: float  # utility points from confidence 0 to 100 (centred on 50)
    near_retirement_years: int = Field(ge=0)  # partners this close to retirement favour it
    near_retirement_bonus: float  # utility points for them (a cash-out)
    company_salary_bp: int = Field(ge=0, le=10_000)  # a shareholder-employee's salary: bp of comp
    payout_bp: int = Field(ge=0, le=10_000)  # a company's dividends: bp of profit after tax
    shares_issued: int = Field(gt=0)  # shares a new entity issues to its owners
    good_leaver_bp: int = Field(ge=0)  # a good leaver's shares bought back at bp of nominal
    bad_leaver_bp: int = Field(ge=0)  # a bad leaver's, bp of nominal


class PrivateEquityBalance(_Strict):
    """Private equity's offers for a stake (ADR PT-0026 14; dossier C)."""

    min_months: int = Field(ge=0)  # an entity's months of results before an offer
    offer_chance_bp: int = Field(ge=0, le=10_000)  # a month's chance of an offer at pe index 1
    stake: Bounds  # the share of the enlarged register offered for, drawn uniformly
    discount_bp: int = Field(ge=0, le=10_000)  # the offer's price under fair value
    veto_from_bp: int = Field(ge=0, le=10_000)  # a stake this large brings a veto
    seats_per_10pct: float = Field(ge=0)  # board seats for each 10% held
    margin_uplift_bp: int = Field(ge=0)  # the target: the entity's margin plus this
    horizon_months: tuple[int, int]  # exit after a draw in this range
    offer_months: int = Field(ge=1)  # an offer lapses unanswered after this
    max_outside_bp: int = Field(ge=0, le=10_000)  # no offer once outsiders hold this much


class ListingBalance(_Strict):
    """A listing and later placings (ADR PT-0026 15; simcore.markets)."""

    float_bp: tuple[int, int]  # the free float a listing may offer, bp of the enlarged register
    fee: float = Field(ge=0, lt=1)  # the sponsor's fee, a share of the gross
    prospectus_cents: int = Field(ge=0)  # fixed costs of a prospectus
    lock_months: int = Field(ge=0)  # former partners may not sell for this long
    place_max_bp: int = Field(ge=0, le=10_000)  # a placing's most new shares, bp of the register
    base_rate_pct: float  # the multiple's base rate (held at its pivot: rates are not modelled)
    multiple: MultipleBalance  # a revenue multiple for a services business (T22)
    min_margin_bp: int = Field(ge=0, le=10_000)  # a listing needs a year at this margin or more
    growth_cap: float = Field(gt=0)  # the growth the multiple reads, at most this either way
    max_list_growth: float = Field(gt=0)  # a sponsor lists no year with fees up by more
    min_issuance: float = Field(ge=0)  # a sponsor lists only at this issuance index or more
    sentiment: SentimentBalance
    demand: DemandBalance
    first_day: FirstDayBalance
    deals: DealBalance
    bid_below_bp: int = Field(ge=0, le=10_000)  # price under this share of fair value per share ...
    bid_months: int = Field(ge=1)  # ... for this many months invites a take-private bid
    bid_chance_bp: int = Field(ge=0, le=10_000)  # a month's chance of a bid once invited
    mso_fee_bp: int = Field(ge=0, le=10_000)  # an MSO's management fee, bp of the firm's fees


class PeopleBalance(_Strict):
    """Lock-ins, earn-outs, shareholder pressure and share grants (ADR PT-0026 18-21)."""

    lock_months: int = Field(ge=0)  # partners are bound this long after a stake or a listing
    lock_leave_bp: int = Field(ge=0)  # their monthly chance to leave, bp of the usual
    release_months: int = Field(ge=0)  # after the lock ends, partners leave more for this long
    release_leave_bp: int = Field(ge=0)  # ... their chance to leave, bp of the usual
    earn_out_bp: int = Field(ge=0, le=10_000)  # of the cash a deal raises, paid to partners ...
    earn_out_months: int = Field(ge=1)  # ... vesting monthly over this long
    pressure_months: int = Field(ge=1)  # months under an investor's margin target ...
    pressure_cut_bp: int = Field(ge=0, le=10_000)  # ... cut a company's salaries this much
    pressure_leave_bp: int = Field(ge=0)  # and scale partners' chance to leave, bp
    grant_bp: int = Field(ge=0, le=10_000)  # new shares for a partner admitted to a company
    vote_cash_weight: float = Field(ge=0)  # deal votes: utility per year's pay of cash a partner
    vote_cash_cap: float = Field(ge=0)  # ... at most this many utility points


class HistoryBalance(_Strict):
    """`capital.history`: how the real firms still listed at the history's end move on."""

    drift: float  # a year's mean log change in price
    volatility: float = Field(ge=0)  # a year's standard deviation of the log change
    take_private_bp: int = Field(ge=0, le=10_000)  # a year's chance of a take-private
    premium: Bounds  # a take-private's premium to the price
    delist_below_bp: int = Field(ge=0)  # a price under this share of the offer ends in delisting


class RivalCapitalBalance(_Strict):
    """`capital.rivals` (PT-M27 work item 2; PT-M24's follow-up): rivals taking outside capital
    after 2025, by their home bar's ownership rule (`ptk.sim.rivals.capital`)."""

    from_year: int  # the first January a rival may take outside capital (free play from 2026)
    investors_bp: int = Field(ge=0, le=10_000)  # a year's chance where the home bar allows owners
    mso_bp: int = Field(ge=0, le=10_000)  # a year's chance where it allows only an MSO
    growth_bp: int = Field(ge=0)  # extra demand growth a year after investors' money, bp
    mso_growth_bp: int = Field(ge=0)  # ... after an MSO's (systems and staff, not capital)
    growth_years: int = Field(ge=0)  # years the extra growth lasts
    investor_share_bp: int = Field(ge=0, le=10_000)  # investors' share of profit (PEP's cut)
    mso_cost_bp: int = Field(ge=0)  # an MSO's fee: bp on cost per lawyer (cost-plus)


class OutsideCapitalBalance(_Strict):
    conversion: ConversionBalance
    people: PeopleBalance
    private_equity: PrivateEquityBalance
    listing: ListingBalance
    history: HistoryBalance
    rivals: RivalCapitalBalance  # PT-M27: rivals' outside capital after 2025
    # corporation tax by jurisdiction (jurisdictions.yaml key), dated; a converted entity's
    # offices pay it instead of the transparent partnership's 0 (ADR PT-0003 4)
    corporation_tax: dict[str, list[DatedRate]]

    @model_validator(mode="after")
    def _check(self) -> OutsideCapitalBalance:
        for key, rows in self.corporation_tax.items():
            if [r.from_ym for r in rows] != sorted(r.from_ym for r in rows) or not rows:
                raise ValueError(f"capital.corporation_tax.{key}: rows in date order")
        return self

    def tax_bp(self, jurisdiction: str, ym: tuple[int, int]) -> int | None:
        rows = self.corporation_tax.get(jurisdiction)
        if not rows:
            return None
        rate = rows[0].bp
        for r in rows:
            if r.from_ym <= ym:
                rate = r.bp
        return rate


class HistoryNote(_Strict):
    ym: tuple[int, int]
    text: str = Field(min_length=1)


Outcome = Literal["listed", "lenders", "insolvent", "taken_private"]
FiveYear = Literal["above", "below", "insolvent"]


class ListedFirm(_Strict):
    """A real listed law firm's path to the history's end: firm-level facts only, no person
    (dossier Parts B and C). Prices are an index of the offer price in bp."""

    key: str
    name: str
    exchange: str
    currency: str
    listed_ym: tuple[int, int]
    offer_minor: int = Field(gt=0)  # the offer price in the currency's minor unit
    market_cap_m: float | None = None  # at the offer price, millions of the currency
    revenue_m: float | None = None  # trailing revenue at listing, millions
    earnings_m: float | None = None  # trailing profit at listing, millions
    path: tuple[tuple[int, int, int], ...]  # (year, month, price as bp of the offer)
    outcome: Outcome
    outcome_ym: tuple[int, int] | None = None
    outcome_bp: int | None = None  # a take-private's price, bp of the offer
    five_year: FiveYear  # five years after listing (dossier C4; T22)
    events: tuple[HistoryNote, ...] = ()
    src: str

    @model_validator(mode="after")
    def _check(self) -> ListedFirm:
        yms = [(y, m) for y, m, _ in self.path]
        if yms != sorted(yms) or any(ym < self.listed_ym for ym in yms):
            raise ValueError(f"capital history {self.key}: path points in date order, from listing")
        if (self.outcome == "listed") != (self.outcome_ym is None):
            raise ValueError(f"capital history {self.key}: an outcome date unless still listed")
        if (self.outcome == "taken_private") != (self.outcome_bp is not None):
            raise ValueError(f"capital history {self.key}: a take-private carries its price")
        return self


class CapitalData(_Strict):
    """`data/capital.yaml` (PT-M24): generated investor names (never a real house), and the real
    listed firms' history as capital-market comparables, never rivals (sub-task 5)."""

    investors: tuple[str, ...] = ()
    history_end_ym: tuple[int, int] = (2025, 12)
    history: tuple[ListedFirm, ...] = ()
    deals: tuple[HistoryNote, ...] = ()
    src: str = ""

    @model_validator(mode="after")
    def _check(self) -> CapitalData:
        keys = [f.key for f in self.history]
        if len(keys) != len(set(keys)):
            raise ValueError("capital history: duplicate keys")
        for f in self.history:
            if f.path and (f.path[-1][0], f.path[-1][1]) > self.history_end_ym:
                raise ValueError(f"capital history {f.key}: a point after history_end_ym")
        return self
