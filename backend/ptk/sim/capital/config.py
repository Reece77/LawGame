"""Schemas for PT-M24 (ADR-0008): `capital.*` in balance.yaml (ADR PT-0026). Model definitions
only (no imports from the rest of the sim), so `ptk.sim.data_models` can import them.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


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


class OutsideCapitalBalance(_Strict):
    conversion: ConversionBalance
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
