"""PT-M30's data and balance models (data/careers.yaml; balance.yaml `careers`).

Facts and bands come from `docs/research/people-pack.md` (tags S, D, A there; data rows cite
its parts and sections, "A s1.3"). Institutions only (ADR PT-0013): administrations, agencies
and courts, never a named person. With no balance section PT-M30 is off: nothing in it runs
and every result is as before (ADR PT-0031 1).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

YM = tuple[int, int]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def ym_months(ym: YM) -> int:
    return ym[0] * 12 + ym[1] - 1  # tunable-exempt: months in a year


# --- Data (careers.yaml) ----------------------------------------------------------------------


class Weights(_Strict):
    """Destination weights (relative) for departures that are not already placed."""

    firm: float = Field(ge=0)
    in_house: float = Field(ge=0)
    government: float = Field(ge=0)
    public: float = Field(ge=0)
    out: float = Field(ge=0)
    retired: float = Field(default=0.0, ge=0)


class DestinationTable(_Strict):
    """A s1.3-1.6 and A bands (a)-(b): one country's weights by group."""

    associate: Weights
    partner: Weights


class Government(_Strict):
    """An administration (US) or government (UK) (B s3.6-3.7)."""

    country: str = Field(pattern=r"^[a-z]{2}$")  # bar_rules.yaml countries
    start: YM
    label: str
    change: bool  # a change of governing party (the revolving door turns)


class Agency(_Strict):
    key: str
    label: str
    country: str = Field(pattern=r"^[a-z]{2}$")  # bar_rules.yaml countries
    practices: tuple[str, ...]  # practices.yaml keys whose partners it draws on


class BenchCourt(_Strict):
    court: str  # courts.yaml key
    country: str = Field(pattern=r"^[a-z]{2}$")  # bar_rules.yaml countries
    weight: float = Field(gt=0)


class CareersData(_Strict):
    # by country (bar_rules.yaml's ISO codes); a country with no row uses `fallback`'s
    destinations: dict[str, DestinationTable] = Field(default_factory=dict)
    fallback: str | None = None  # the destinations row for a country with none
    # the country whose new administrations turn over senior legal posts (B s3.6-3.7): its
    # changes of government open the revolving door's window, and its elections after the
    # record are drawn; elsewhere partners leave for posts at the steady rate only
    turnover_country: str | None = None
    governments: tuple[Government, ...] = ()
    agencies: tuple[Agency, ...] = ()
    bench_courts: tuple[BenchCourt, ...] = ()
    regulatory: tuple[str, ...] = ()  # practices the revolving door favours (B s3.2)
    bench_practices: tuple[str, ...] = ()  # litigation practices the bench draws on (B s4.1)
    public_labels: tuple[str, ...] = ()  # where "public" alumni go (labels only)

    @model_validator(mode="after")
    def _sorted(self) -> CareersData:
        if self.fallback is not None and self.fallback not in self.destinations:
            raise ValueError("careers.yaml fallback must name a destinations row")
        for country in sorted({g.country for g in self.governments}):
            starts = [ym_months(g.start) for g in self.governments if g.country == country]
            if starts != sorted(starts):
                raise ValueError(f"careers.yaml governments ({country}) must be in date order")
        return self

    def government_at(self, country: str, ym: YM) -> Government | None:
        m = ym_months(ym)
        out = None
        for g in self.governments:
            if g.country == country and ym_months(g.start) <= m:
                out = g
        return out

    def table(self, country: str | None) -> DestinationTable | None:
        """The destinations row for a country (the fallback's where it has none)."""
        row = self.destinations.get(country) if country is not None else None
        if row is None and self.fallback is not None:
            row = self.destinations.get(self.fallback)
        return row

    def agency(self, key: str) -> Agency:
        return next(a for a in self.agencies if a.key == key)


# --- Balance (balance.yaml `careers`) ---------------------------------------------------------


class AlumniBalance(_Strict):
    active_age: int = Field(gt=0)
    retire_min_age: int = Field(gt=0)
    affinity_start: dict[str, float]
    affinity_other: float = Field(ge=0, le=100)
    affinity_floor: float = Field(ge=0, le=100)
    affinity_decay: float = Field(ge=0)
    referral_bp: dict[str, int]
    referral_score: tuple[float, float]
    client_share: float = Field(ge=0, le=1)
    rival_share: float = Field(ge=0, le=1)
    in_house_drift: float = Field(ge=0)
    rfp_points: float = Field(ge=0)
    rfp_cap: float = Field(ge=0)
    poach_points: float = Field(ge=0)
    poach_cap: float = Field(ge=0)


class ProgrammeBalance(_Strict):
    cost_tiers: tuple[tuple[int, int], ...]  # (lawyers from, cents a year), ascending
    affinity_gain: float = Field(ge=0)
    affinity_cap: float = Field(ge=0, le=100)
    referral_mult: float = Field(ge=1)

    def cost_cents(self, lawyers: int) -> int:
        out = self.cost_tiers[0][1]
        for n, cents in self.cost_tiers:
            if lawyers >= n:
                out = cents
        return out


class RevolvingBalance(_Strict):
    window_before: int = Field(ge=0)
    window_after: int = Field(ge=0)
    change_mean: float = Field(ge=0)
    second_term: float = Field(ge=0)
    reference_partners: int = Field(gt=0)
    steady_bp_year: int = Field(ge=0)
    regulatory_weight: float = Field(ge=0)
    other_weight: float = Field(ge=0)
    min_age: int = Field(gt=0)
    max_age: int = Field(gt=0)
    years: tuple[float, float]
    return_bp: int = Field(ge=0, le=10_000)
    to_firm_bp: int = Field(ge=0, le=10_000)
    familiarity_gain: float = Field(ge=0)
    book_gain: float = Field(ge=0)
    contacts: tuple[int, int]
    contact_score: tuple[float, float]
    elections_from: int
    change_bp: int = Field(ge=0, le=10_000)


class BenchBalance(_Strict):
    min_age: int = Field(gt=0)
    max_age: int = Field(gt=0)
    partner_bp_year: int = Field(ge=0)
    litigator_weight: float = Field(ge=0)
    other_weight: float = Field(ge=0)
    founder_bp_year: int = Field(ge=0)
    founder_min_age: int = Field(gt=0)
    founder_max_age: int = Field(gt=0)
    offer_months: int = Field(gt=0)
    retire_age: int = Field(gt=0)
    legacy_points: float = Field(ge=0)


class SecondmentBalance(_Strict):
    min_months: int = Field(gt=0)
    max_months: int = Field(gt=0)
    levels: tuple[str, ...]
    score_a_month: float = Field(ge=0)
    skill_a_month: float = Field(ge=0)
    skills: tuple[str, ...]
    return_score: float = Field(ge=0)
    join_bp: int = Field(ge=0, le=10_000)
    max_share_bp: int = Field(ge=0, le=10_000)

    @model_validator(mode="after")
    def _months(self) -> SecondmentBalance:
        if self.min_months > self.max_months:
            raise ValueError("careers.secondment: min_months above max_months")
        return self


class CareersBalance(_Strict):
    alumni: AlumniBalance
    programme: ProgrammeBalance
    revolving: RevolvingBalance
    bench: BenchBalance
    secondment: SecondmentBalance
