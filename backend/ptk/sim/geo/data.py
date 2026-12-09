"""Pydantic schemas for cities.yaml and bar_rules.yaml (PT-M11; spec 8.8, 11.1; ADR PT-0010).

Cities are where a firm may lease an office: each has a region (the macro and reputation
region), a jurisdiction (where a lawyer must be admitted to lead its matters), a local market
sized against the home market's demand, a local rate card and salaries as basis points of the
New York ones, a lease rent per lawyer seat, and the rival keys whose headquarters are there.

Bar rules hold, per jurisdiction: how a lawyer is admitted (by exam, on motion after years in
practice elsewhere, or by qualifying as a solicitor), pro hac vice, compulsory insurance and the
dated ownership rules (ADR PT-0010 1). Values are sourced in docs/research/london-and-us-cities.md.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ptk.sim.risk.config import DisciplineRule

_KEY = r"^[a-z][a-z0-9_]*$"

type Region = str  # a regions.yaml key (PT-M19c; ptk.sim.geo.regions)
type Ownership = Literal["lawyers_only", "limited_non_lawyer", "abs", "any_owner"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class CityDef(_Strict):
    key: str = Field(pattern=_KEY)
    label: str = Field(min_length=1)
    region: Region = Field(pattern=_KEY)  # regions.yaml key
    jurisdiction: str = Field(pattern=_KEY)
    # PT-M19d (ADR PT-0022 12): further bar keys in other jurisdictions (a financial centre
    # beside onshore law); an office chooses one when it opens. Empty: the city has one.
    jurisdictions: tuple[str, ...] = ()
    macro: str | None = None  # PT-M19d: its own macro_history.yaml `regions` series (None:
    # its region's)
    demand: float = Field(ge=0)  # local demand x the home market's D0 (by practice, with mix)
    mix: dict[str, float] = Field(default_factory=dict)  # practice multipliers on that demand
    rate_bp: int = Field(gt=0)  # the local card as bp of the firm's card (New York = 10000)
    pay_bp: int = Field(gt=0)  # local salaries (bands; associates where no local scale)
    rent_per_seat_cents: int = Field(gt=0)  # a lease's rent a lawyer seat a month
    clients: int = Field(default=0, ge=0)  # generated local clients when a firm opens there
    aliases: tuple[str, ...] = ()  # firms.yaml hq keys that mean this city
    src: str = ""


class AdmissionRule(_Strict):
    """How a lawyer is admitted in a jurisdiction (spec 11.1)."""

    exam: bool = True  # a bar exam is offered
    exam_months: tuple[int, ...] = (2, 7)  # months the exam is sat
    results_months: int = Field(default=4, ge=1)  # months from sitting to the result
    exam_cost_cents: int = Field(default=0, ge=0)  # fees and a course (6200), non-billable
    study_hours: int = Field(default=0, ge=0)  # hours a month of study until the exam
    pass_bp: int = Field(default=8000, ge=0, le=10000)  # an experienced lawyer's pass rate
    motion_years: int | None = None  # admission on motion after this many years in practice
    motion_from: tuple[str, ...] = ()  # jurisdictions whose admission counts for the motion
    motion_cost_cents: int = Field(default=0, ge=0)
    motion_months: int = Field(default=3, ge=1)  # months from application to admission
    aptitude: AptitudeRule | None = None  # PT-M19d: a transfer test (None: not offered)


class AptitudeRule(_Strict):
    """PT-M19d (ADR PT-0022 15): an aptitude test, the transfer route for lawyers admitted in
    one of `from_bars` (France's Art. 100 exam, the QLTS): sat once at the cost, the result after
    `months`, passed with `pass_bp`."""

    from_bars: tuple[str, ...] = Field(min_length=1)
    months: int = Field(ge=1)
    cost_cents: int = Field(default=0, ge=0)
    study_hours: int = Field(default=0, ge=0)
    pass_bp: int = Field(default=8000, ge=0, le=10000)
    src: str = ""


class LocalAdvocate(_Strict):
    """PT-M19d (ADR PT-0022 16): a local advocate who appears for the firm in this bar's courts
    when its lead may not: charged once to the case at `fee_bp` of its expected fees.
    `required`: every case in these courts goes through one (onshore Gulf courts)."""

    fee_bp: int = Field(ge=0, le=10000)
    required: bool = False
    src: str = ""


class CourtAccess(_Strict):
    """PT-M19d (ADR PT-0022 15): a court open to lawyers admitted in any of `bars`, dated (the
    EU courts: any EU or EEA bar; England and Wales's to December 2020)."""

    bars: tuple[str, ...] = Field(min_length=1)
    from_ym: tuple[int, int] | None = None
    to_ym: tuple[int, int] | None = None  # the last month it is open to them
    src: str = ""

    def open_on(self, ym: tuple[int, int]) -> bool:
        return (self.from_ym is None or self.from_ym <= ym) and (
            self.to_ym is None or ym <= self.to_ym
        )


class OwnershipRule(_Strict):
    """Who may own a firm here from `from_ym` (ADR PT-0010). PT-M24 (ADR PT-0026): where the
    rule is `abs` or `any_owner`, `outside_max_bp` caps outside holders' share (10,000: no cap),
    `listing` allows a listing, `new_entities` False closes the route to new conversions
    (those made earlier continue), `licence_months` and `licence_cents` are the licence's time
    and cost; `mso` allows outside capital through a management-services company that owns no
    legal practice (under any rule)."""

    from_ym: tuple[int, int]
    rule: Ownership
    outside_max_bp: int = Field(default=10_000, ge=0, le=10_000)
    listing: bool = False
    new_entities: bool = True
    licence_months: int = Field(default=0, ge=0)
    licence_cents: int = Field(default=0, ge=0)
    mso: bool = False
    src: str = ""


class InsuranceRule(_Strict):
    """Compulsory professional indemnity insurance (England and Wales: spec 11.1, 11.3)."""

    compulsory: bool = False
    min_cover_cents: int = Field(default=0, ge=0)  # per claim, a partnership
    llp_min_cover_cents: int = Field(default=0, ge=0)  # per claim, an LLP or company
    premium_per_lawyer_cents: int = Field(
        default=0, ge=0
    )  # a year's premium a lawyer in the office
    min_premium_cents: int = Field(default=0, ge=0)  # a year's minimum premium
    src: str = ""


class JurisdictionRules(_Strict):
    key: str = Field(pattern=_KEY)
    label: str = Field(min_length=1)
    country: str = Field(pattern=r"^[a-z]{2}$")  # ISO 3166-1 alpha-2 that a region lists
    regulator: str = Field(min_length=1)
    regulator_from: tuple[int, int] | None = None  # e.g. the SRA from January 2007
    admission: AdmissionRule = Field(default_factory=AdmissionRule)
    pro_hac_vice_cents: int | None = None  # a lead's one-off fee per case; None: not offered
    foreign_lawyers: str = ""  # what a foreign lawyer may do (the dossier's summary)
    foreign_lead: bool = False  # a registered foreign lawyer may lead non-contentious matters
    # PT-M19c: this bar is a registration in another bar's jurisdiction (ew_rfl in ew), open to
    # lawyers admitted in one of `registration_from`
    registration_of: str | None = None
    registration_from: tuple[str, ...] = ()
    # PT-M19d (ADR PT-0022 15): dated rights. A registration that rests on an admission in a
    # bar listed here lapses after that month for a lawyer with no other qualifying admission
    # (a UK solicitor's EU registration to December 2020)
    registration_until: dict[str, tuple[int, int]] = Field(default_factory=dict)
    registration_cost_cents: int | None = Field(default=None, ge=0)  # None: geo.rfl_cost_cents
    local_advocate: LocalAdvocate | None = None  # PT-M19d: None: no local advocate
    insurance: InsuranceRule = Field(default_factory=InsuranceRule)
    discipline: DisciplineRule = Field(default_factory=DisciplineRule)  # PT-M15 (spec 11.4)
    client_money: str = ""  # the client account rules' name (ADR PT-0003 7 enforces them)
    llp: bool = False  # firms practise as limited liability partnerships
    ownership: tuple[OwnershipRule, ...] = ()
    src: str = ""


class LocalScaleRow(_Strict):
    """A local trainee and associate scale from a date (spec 5.2, 5.4; London's since PT-M11):
    trainees' salaries a year in cents (first and second year), then associates' pay as bp of
    the home scale's class year (a newly qualified solicitor is class 1)."""

    from_ym: tuple[int, int]
    trainee_cents: tuple[int, int]
    associate_bp: int = Field(gt=0)
    src: str = ""


class GeoData(_Strict):
    cities: tuple[CityDef, ...] = ()
    jurisdictions: tuple[JurisdictionRules, ...] = ()
    courts: dict[str, str | None] = Field(default_factory=dict)  # court -> jurisdiction
    scales: dict[str, tuple[LocalScaleRow, ...]] = Field(default_factory=dict)  # PT-M19c
    # PT-M19d: courts open to a group of bars, dated (court -> its access rows)
    court_access: dict[str, tuple[CourtAccess, ...]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check(self) -> GeoData:
        keys = [c.key for c in self.cities]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate city keys")
        rules = {j.key for j in self.jurisdictions}
        if len(rules) != len(self.jurisdictions):
            raise ValueError("duplicate bar_rules jurisdictions")
        for c in self.cities:
            if self.jurisdictions and c.jurisdiction not in rules:
                raise ValueError(f"city {c.key}: no bar rules for {c.jurisdiction!r}")
            if self.jurisdictions and (bad := sorted(set(c.jurisdictions) - rules)):
                raise ValueError(f"city {c.key}: no bar rules for {bad}")
            if c.jurisdiction in c.jurisdictions or len(set(c.jurisdictions)) != len(
                c.jurisdictions
            ):
                raise ValueError(f"city {c.key}: a bar is listed twice")
        for court, cj in self.courts.items():
            if cj is not None and cj not in rules:
                raise ValueError(f"court {court}: no bar rules for {cj!r}")
        for jr in self.jurisdictions:
            if bad := sorted(set(jr.admission.motion_from) - rules):
                raise ValueError(f"{jr.key}: motion_from names unknown jurisdictions {bad}")
            if bad := sorted(set(jr.registration_from) - rules):
                raise ValueError(f"{jr.key}: registration_from names unknown jurisdictions {bad}")
            if jr.registration_of is not None and jr.registration_of not in rules:
                raise ValueError(f"{jr.key}: registration_of {jr.registration_of!r} is unknown")
            if bad := sorted(set(jr.registration_until) - set(jr.registration_from)):
                raise ValueError(f"{jr.key}: registration_until names bars not registered {bad}")
            apt = jr.admission.aptitude
            if apt is not None and (bad := sorted(set(apt.from_bars) - rules)):
                raise ValueError(f"{jr.key}: aptitude from unknown bars {bad}")
            dates = [o.from_ym for o in jr.ownership]
            if dates != sorted(dates):
                raise ValueError(f"{jr.key}: ownership rules must be in date order")
        for court, access in self.court_access.items():
            if court not in self.courts:
                raise ValueError(f"court_access: {court} is not in courts")
            if bad := sorted({b for r in access for b in r.bars} - rules):
                raise ValueError(f"court_access {court}: unknown bars {bad}")
        for key, rows in self.scales.items():
            froms = [r.from_ym for r in rows]
            if not rows or froms != sorted(set(froms)):
                raise ValueError(f"scale {key}: rows must be in strictly increasing date order")
        return self

    def city(self, key: str) -> CityDef:
        for c in self.cities:
            if c.key == key or key in c.aliases:
                return c
        raise KeyError(f"unknown city {key!r}")

    def city_bars(self, key: str) -> tuple[str, ...]:
        """PT-M19d: a city's bars, its default first."""
        c = self.city(key)
        return (c.jurisdiction, *c.jurisdictions)

    def has_city(self, key: str) -> bool:
        return any(c.key == key or key in c.aliases for c in self.cities)

    def city_key(self, key: str) -> str | None:
        """A city key, or a firms.yaml hq alias's city; None if it is not a modelled city."""
        for c in self.cities:
            if c.key == key or key in c.aliases:
                return c.key
        return None

    def rules(self, jurisdiction: str) -> JurisdictionRules | None:
        return next((j for j in self.jurisdictions if j.key == jurisdiction), None)

    def court_jurisdiction(self, court: str | None) -> str | None:
        """The jurisdiction a court sits in; None for arbitration (no admission needed)."""
        if court is None:
            return None
        return self.courts.get(court)

    def scale_row(self, scale: str, ym: tuple[int, int]) -> LocalScaleRow | None:
        """A local scale's row in force at `ym` (its first before it); None for a scale with
        no rows here (the home scale)."""
        rows = self.scales.get(scale, ())
        current = rows[0] if rows else None
        for row in rows:
            if row.from_ym <= ym:
                current = row
        return current

    def registration_for(self, jurisdiction: str) -> JurisdictionRules | None:
        """The registration bar in a jurisdiction (ew_rfl for ew), if it has one."""
        return next((j for j in self.jurisdictions if j.registration_of == jurisdiction), None)


class GeoBalance(_Strict):
    """Offices and the UK path's tunables (balance.yaml `geo:`; PT-M11)."""

    seat_sizes: tuple[int, ...]  # lease sizes, lawyer seats
    lease_months: int = Field(gt=0)  # a lease's term
    fit_out_per_seat_cents: int = Field(ge=0)  # once, to 1500, amortised over the term
    close_penalty_months: int = Field(ge=0)  # months of rent to break a lease
    reach_penalty: float = Field(ge=0)  # appeal logit points without a local office
    lift_portability: tuple[float, float]  # a lifted partner's share of book that follows
    lift_months: int = Field(gt=0)  # a lifted team's clients follow within this many months
    organic_clients: int = Field(ge=0)  # local clients an organic start's partner is introduced to
    organic_relationship: tuple[float, float]  # their relationship's start (0-100)
    omp_appeal: float = Field(ge=0)  # appeal logit points x the office MP's effect, its clients
    lift_associates_per_partner: float = Field(ge=0)
    lift_book_share: float = Field(ge=0, le=1)  # of a lifted partner's book
    # PT-M23: a lifted team's following client's starting relationship (0-100, uniform)
    lift_relationship: tuple[float, float]
    local_client_revenue_bn: tuple[float, float]  # generated local clients' range
    training_contract_cost_cents: int = Field(ge=0)  # a contract's fees (6200)
    trainee_seat_months: int = Field(gt=0)
    training_months: int = Field(gt=0)
    qualify_month: int = Field(ge=1, le=12)
    contract_lead_years: int = Field(ge=0)
    max_contracts: int = Field(gt=0)  # a year's training contracts at most
    rfl_cost_cents: int = Field(ge=0)  # registering a foreign lawyer (6200)
    # PT-M19d (ADR PT-0022 12-16): the frame's hooks' tunables
    order_notice_months: int = Field(ge=0)  # an order's notice where data gives none
    advocate_merits: float  # logit points on a case led through a local advocate
    law_large_factor: float = Field(ge=0)  # a large client's other-law shares x this
