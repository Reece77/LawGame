"""Schemas for PT-M26 (ADR-0008): `finance.*` in balance.yaml and `data/finance.yaml` (ADR
PT-0028). Model definitions only (no imports from the rest of the sim), so
`ptk.sim.data_models` can import them.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator

type YM = tuple[int, int]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class PortfolioBalance(_Strict):
    """A funder's portfolio deal over a set of the firm's contingency cases (ADR PT-0028 2)."""

    min_cases: int = Field(ge=1)  # open, unfunded contingency cases needed for an offer
    window_months: int = Field(ge=0)  # new contingency cases join the deal for this long
    funded_bp: tuple[int, int]  # bp of the cases' WIP the funder advances, uniform
    return_bp: tuple[int, int]  # the multiple on its advances (bp), uniform
    share_bp: tuple[int, int]  # E&W only: bp of the gross recoveries ("greater of"), uniform
    offer_months: int = Field(ge=1)  # an offer stands this long once drawn
    # the most a funder advances on one case: bp of the fee the case would pay if won (its
    # stakes x billing.recovery_bp x its fee share); a funder budgets by the claim (ADR
    # PT-0028 2, amended 2026-12-10)
    budget_bp: int = Field(ge=0, le=10_000)
    # PT-M27: the funder's diligence: a case whose hidden merits (logit points) fall below
    # this is not funded (dossier A s2.4: as few as 1 in 20 claims considered are funded);
    # None funds every case
    min_merits: float | None = None


class FacilityBalance(_Strict):
    """Advances against WIP and receivables (ADR PT-0028 3)."""

    receivables_bp: int = Field(ge=0, le=10_000)  # advance rate on bills no older than max_age
    max_age_months: int = Field(ge=0)  # bills older than this are not eligible
    wip_bp: int = Field(ge=0, le=10_000)  # advance rate on unbilled WIP (on the books)
    spread_bp: int = Field(ge=0)  # the rate over prime, a year
    floor_bp: int = Field(ge=0)  # the rate's floor, a year
    limit_of_revenue_bp: int = Field(ge=0)  # the limit: bp of the trailing year's fees
    cure_months: int = Field(ge=0)  # months an excess over the base may run before default
    default_spread_bp: int = Field(ge=0)  # the extra rate once in default
    call_months: int = Field(ge=1)  # a called facility is repaid over this many months


class AteBalance(_Strict):
    """After-the-event insurance on England and Wales cases (ADR PT-0028 4)."""

    adverse_costs_bp: int = Field(ge=0, le=10_000)  # the other side's costs: bp of the stakes
    premium_bp: int = Field(ge=0, le=10_000)  # the premium: bp of the cover (deferred, contingent)


class ArmBalance(_Strict):
    """An owned funding arm (ADR PT-0028 5): third-party case tranches."""

    min_commit_cents: int = Field(ge=0)
    max_commit_of_capital_bp: int = Field(ge=0)  # cap: bp of the partners' capital (or equity)
    tranche_bp: int = Field(ge=1, le=10_000)  # a quarter deploys bp of the commitment
    months: tuple[int, int]  # a tranche's life, uniform (dossier A s2.4: 2-4.5 years)
    loss_bp: int = Field(ge=0, le=10_000)  # chance a tranche is lost (dossier: 10-20%)
    recovery_bp: tuple[int, int]  # a lost tranche's recovery of its cost, uniform
    multiple_bp: tuple[int, int]  # a won tranche's proceeds over cost, uniform
    conflict_bp: int = Field(ge=0, le=10_000)  # chance a tranche is adverse to the firm's client


class PaccarBalance(_Strict):
    """PACCAR's reversal after 2026, a seeded-world event (ADR PT-0028 6; PT-0015)."""

    reversal_from: YM  # earliest month of the forward-only reversal
    reversal_to: YM  # latest month
    never_bp: int = Field(ge=0, le=10_000)  # chance it never passes


class FinanceBalance(_Strict):
    portfolio: PortfolioBalance
    facility: FacilityBalance
    ate: AteBalance
    arm: ArmBalance
    paccar: PaccarBalance

    @model_validator(mode="after")
    def _check(self) -> FinanceBalance:
        for lo, hi in (
            self.portfolio.funded_bp,
            self.portfolio.return_bp,
            self.portfolio.share_bp,
            self.arm.months,
            self.arm.recovery_bp,
            self.arm.multiple_bp,
        ):
            if lo > hi:
                raise ValueError("finance: a range's low end is above its high end")
        if self.paccar.reversal_from > self.paccar.reversal_to:
            raise ValueError("finance.paccar: reversal_from is after reversal_to")
        return self


# --- data/finance.yaml ---------------------------------------------------------------------


class FundingRule(_Strict):
    """Where and when funding exists, by jurisdiction (a `jurisdictions.yaml` key)."""

    jurisdiction: str
    single_from: YM  # single-case funding of contingency cases
    portfolio_from: YM  # portfolio deals
    dba_from: YM | None = None  # contingency fees are DBAs (a capped share of damages) from;
    # before it a contingency case is a conditional fee (no win, no fee) on PT-M12's terms, uncapped
    contingency_cap_bp: dict[str, int] = {}  # by practice ("*": the rest), bp of the recovery
    share_void_from: YM | None = None  # share-based terms unenforceable from (PACCAR) until the
    # seeded reversal (finance.paccar), for deals signed before it
    ate_recoverable_to: YM | None = None  # ATE premiums recoverable from the loser until then
    ate: bool = False  # cases here carry ATE insurance
    src: str = ""


class ArmRule(_Strict):
    """Where a firm's entity may own a funding arm."""

    bar: str  # bar_rules.yaml key of the entity's bar
    from_ym: YM
    routes: tuple[str, ...] = ("abs", "company")
    src: str = ""


class Funder(_Strict):
    """A real funder, firm-level facts only (ADR PT-0013)."""

    key: str
    name: str
    jurisdictions: tuple[str, ...]
    from_ym: YM  # first month it writes new deals
    to_ym: YM | None = None  # last month it writes new deals (wind-down, run-off)
    facts: str = ""  # firm-level history for the funding panel
    src: str = ""


class PrimeRate(_Strict):
    year: int
    bp: int = Field(ge=0)  # the year's average prime rate


class FinanceData(_Strict):
    rules: tuple[FundingRule, ...] = ()
    arms: tuple[ArmRule, ...] = ()
    funders: tuple[Funder, ...] = ()
    prime: tuple[PrimeRate, ...] = ()

    def rule(self, jurisdiction: str) -> FundingRule | None:
        return next((r for r in self.rules if r.jurisdiction == jurisdiction), None)

    def prime_bp(self, year: int) -> int:
        """The year's prime rate; after the series, its last year's (ADR PT-0028 3)."""
        rows = sorted(self.prime, key=lambda p: p.year)
        if not rows:
            return 0
        before = [p for p in rows if p.year <= year]
        return (before[-1] if before else rows[0]).bp
