"""PT-M25's data and balance models (data/competitors.yaml; balance.yaml `competitors`).

Facts come from `docs/research/big-four-and-alsps.md` (tags S, D, A there). Real firms carry
firm-level facts only (ADR PT-0013): networks, the regions they practise in from when, their
lawyers' counts and the practices they are strong in. With the file empty and no balance
section, nothing in PT-M25 runs and every result is as before (ADR PT-0027 1).
"""

from __future__ import annotations

from itertools import pairwise
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

YM = tuple[int, int]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def interpolate(points: tuple[tuple[int, float], ...], year: float) -> float:
    """Linear between (year, value) points, flat beyond the ends."""
    if year <= points[0][0]:
        return float(points[0][1])
    for (y0, v0), (y1, v1) in pairwise(points):
        if year <= y1:
            return v0 + (v1 - v0) * (year - y0) / (y1 - y0)
    return float(points[-1][1])


def ym_months(ym: YM) -> int:
    return ym[0] * 12 + ym[1] - 1  # tunable-exempt: months in a year


class Presence(_Strict):
    """A Big Four arm practises law in a region from `start` until `end` (exclusive)."""

    region: str
    start: YM
    end: YM | None = None
    note: str = ""  # the dossier's fact, with its tag

    def covers(self, ym: YM) -> bool:
        m = ym_months(ym)
        return ym_months(self.start) <= m and (self.end is None or m < ym_months(self.end))


class ArmDef(_Strict):
    """A Big Four network's legal arm (dossier s1.6)."""

    key: str
    name: str
    network: str  # the accountancy network (PwC, Deloitte, EY, KPMG)
    appeal: float  # base appeal on a client's panel (the logit's units, as rivals' panel_base)
    strong: tuple[str, ...]  # practices it is strong in (practices.yaml keys)
    audit_weight: float = Field(gt=0)  # its share of large companies' audits (relative)
    lawyers: tuple[tuple[int, float], ...]  # (year, lawyers worldwide), ascending: its scale
    presence: tuple[Presence, ...]
    history: tuple[str, ...] = ()  # dated facts with no market in the game (KPMG Law US, 2025)

    def lawyers_at(self, year: float) -> float:
        return interpolate(self.lawyers, year)


class Bar(_Strict):
    """Lane B's own dated bars on Big Four legal practice (ADR PT-0027 5): `arms` empty bars
    every arm. A bar wins over a presence row."""

    region: str
    start: YM
    end: YM | None = None
    arms: tuple[str, ...] = ()
    reason: str

    def covers(self, arm: str, ym: YM) -> bool:
        m = ym_months(ym)
        inside = ym_months(self.start) <= m and (self.end is None or m < ym_months(self.end))
        return inside and (not self.arms or arm in self.arms)


class Provider(_Strict):
    """An ALSP or offshore centre a firm may outsource a matter's exposed tasks to."""

    key: str
    name: str
    kind: Literal["alsp", "centre"]
    start: YM  # first month it takes work
    cost_bp: int = Field(gt=0, le=10000)  # its price per hour, in bp of the firm's junior rate
    lead_months: int = Field(ge=0)  # months before it starts on a matter
    error_bp: int = Field(ge=0, le=10000)  # chance a month of its work has a quality failure


class CentreCity(_Strict):
    """A cheaper city where the firm may build its own centre (dossier s3.5-s3.6)."""

    key: str
    label: str
    region: str
    pay_bp: int = Field(gt=0, le=10000)  # its cost per hour, in bp of the firm's junior rate
    capex_cents: int = Field(gt=0)
    capacity_tenths: int = Field(gt=0)  # exposed hours a month it can do at full size, tenths
    ramp_months: int = Field(ge=1)  # months to full size
    open_months: int = Field(ge=0)  # months from the decision to the first work


class InHouse(_Strict):
    """In-house teams' share of a sector's legal spend over time (dossier s4.6)."""

    sector: str
    points: tuple[tuple[int, float], ...]  # (year, in-house share 0-1), ascending

    def share(self, year: float) -> float:
        return interpolate(self.points, year)


class CompetitorsData(_Strict):
    """data/competitors.yaml (empty: PT-M25 is off)."""

    big_four: tuple[ArmDef, ...] = ()
    bars: tuple[Bar, ...] = ()
    alsp_share: tuple[tuple[int, float], ...] = ()  # (year, ALSPs' share of outside spend)
    providers: tuple[Provider, ...] = ()
    centre_cities: tuple[CentreCity, ...] = ()
    in_house: tuple[InHouse, ...] = ()

    @model_validator(mode="after")
    def _unique(self) -> CompetitorsData:
        for name, keys in (
            ("big_four", [a.key for a in self.big_four]),
            ("providers", [p.key for p in self.providers]),
            ("centre_cities", [c.key for c in self.centre_cities]),
        ):
            if len(keys) != len(set(keys)):
                raise ValueError(f"competitors.yaml {name}: duplicate keys")
        arms = {a.key for a in self.big_four}
        for b in self.bars:
            if set(b.arms) - arms:
                raise ValueError(f"competitors.yaml bar in {b.region}: unknown arm")
        return self

    @property
    def on(self) -> bool:
        return bool(self.big_four or self.providers or self.in_house)

    def arm(self, key: str) -> ArmDef:
        return next(a for a in self.big_four if a.key == key)

    def provider(self, key: str) -> Provider:
        return next(p for p in self.providers if p.key == key)

    def centre_city(self, key: str) -> CentreCity:
        return next(c for c in self.centre_cities if c.key == key)

    def alsp_level(self, year: float) -> float:
        return interpolate(self.alsp_share, year) if self.alsp_share else 0.0


class BigFourBalance(_Strict):
    seat_bp: int = Field(ge=0, le=10000)
    entry_bp: int = Field(ge=0, le=10000)
    scale_weight: float = Field(ge=0)
    scale_ref_lawyers: int = Field(gt=0)
    bid_bp: int = Field(ge=0, le=10000)
    mid_audited_bp: int = Field(ge=0, le=10000)


class OutsourcingBalance(_Strict):
    min_firm_share: float = Field(gt=0, le=1)
    recovery_bp: int = Field(ge=0, le=10000)
    error_relationship: float = Field(ge=0)
    fight_weight: float = Field(ge=0)
    elasticity: float = Field(ge=0)


class CentreBalance(_Strict):
    bill_bp: int = Field(ge=0, le=10000)
    error_bp: int = Field(ge=0, le=10000)
    life_months: int = Field(gt=0)
    from_year: int


class InHouseBalance(_Strict):
    panel_relief: float = Field(ge=0, le=1)
    panel_share: float = Field(ge=0, le=1)
    base_year: int


class CompetitorsBalance(_Strict):
    big_four: BigFourBalance
    outsourcing: OutsourcingBalance
    centre: CentreBalance
    in_house: InHouseBalance
