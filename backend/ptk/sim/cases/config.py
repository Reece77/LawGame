"""Schemas for PT-M30a (ADR-0008): `cases.*` in balance.yaml and `data/cases.yaml` (ADR PT-0032).

Model definitions only (no imports from the rest of the sim), so `ptk.sim.data_models` can
import them. Without a `cases` section, or with `enabled: false`, merit, settlement, funders'
screen and trial weeks are off and every result is what it was before PT-M30a.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

type Side = Literal["claimant", "defendant"]
type KindSide = Literal["claimant", "defendant", "either"]
type Approach = Literal["steady", "press"]

# The stages of a court case at which evidence arrives and offers are made (practices.yaml's
# `case` phases, then the trial's listing). tunable-exempt: names, not numbers.
CASE_STAGES: tuple[str, ...] = ("pleadings", "discovery", "motions", "trial")
# A trial week's steps (dossier E s4). tunable-exempt: names.
TRIAL_STEPS: tuple[str, ...] = (
    "openings",
    "claimant_witnesses",
    "defence_witnesses",
    "experts",
    "closings",
)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class EvidenceBalance(_Strict):
    """How the firm's range narrows (ADR PT-0032 2)."""

    first_half: float = Field(gt=0)  # logit points: a range's half-width when discovery opens it
    centre_share: float = Field(ge=0, lt=1)  # the centre lies within this share of the half-width
    narrow: dict[str, float]  # by step (stage or "expert"): the half-width's factor, 0-1

    @model_validator(mode="after")
    def _check(self) -> EvidenceBalance:
        for key, f in self.narrow.items():
            if key not in (*CASE_STAGES, "expert") or not 0 < f <= 1:
                raise ValueError(f"cases.evidence.narrow: {key!r} must be a stage, 0-1")
        return self


class ViewsBalance(_Strict):
    """The sides' beliefs (ADR PT-0032 3): errors in logit points, Normal(0, sd) at opening,
    shrinking with the evidence's factors."""

    other_sd: float = Field(ge=0)  # the other side's view of the merit
    client_sd: float = Field(ge=0)  # the client's own view, before the firm's range
    funder_sd: float = Field(ge=0)  # a funder's diligence


class OffersBalance(_Strict):
    """Offers and counter-offers by stage (ADR PT-0032 3)."""

    stage_bp: dict[str, int]  # chance of an offer as the stage ends (trial: when listed)
    month_bp: int = Field(ge=0, le=10_000)  # chance a month in discovery or motions
    arbitration_mult: float = Field(ge=0)  # offers in an arbitration, x
    discount: float = Field(ge=0, lt=1)  # the other side opens this far below its view
    costs_bp: dict[str, int]  # each side's costs still to come, bp of the stakes, by stage
    client_margin_bp: int = Field(ge=0, le=10_000)  # a client's risk aversion below its view
    window_turns: int = Field(ge=1)  # an offer stands this many months
    counter_max: int = Field(ge=0)  # counter-offers the firm may make to one offer

    @model_validator(mode="after")
    def _check(self) -> OffersBalance:
        for table in (self.stage_bp, self.costs_bp):
            for key, bp in table.items():
                if key not in CASE_STAGES or not 0 <= bp <= 10_000:
                    raise ValueError(f"cases.offers: {key!r} must be a stage, 0-10000")
        return self


class ExpertBalance(_Strict):
    """An outside expert (ADR PT-0032 2, 5): a disbursement that narrows the range and speaks
    at trial."""

    fee_bp: int = Field(ge=0, le=10_000)  # bp of the stakes
    min_cents: int = Field(ge=0)
    max_cents: int = Field(ge=0)
    trial: float = Field(ge=0)  # logit points at the trial's expert step with one; minus without


class TrialBalance(_Strict):
    """A trial week (ADR PT-0032 5). Every number is the same for every judge."""

    swing: dict[str, float]  # by approach: a step's swing sd, logit points
    press_skill: float  # logit points per 10 of the lead's advocacy over 10, pressing
    press_at: float = Field(ge=1, le=20)  # a delegated lead presses from this advocacy
    ruling_bp: int = Field(ge=0, le=10_000)  # chance of a contested ruling at a step
    ruling_k: float = Field(ge=0)  # logit points per craft point of the movant over the other
    ruling_swing: float = Field(ge=0)  # logit points a granted ruling moves toward its movant
    jmol_bp: int = Field(ge=0, le=10_000)  # chance a defence motion ends the trial, at most

    @model_validator(mode="after")
    def _check(self) -> TrialBalance:
        if set(self.swing) != {"steady", "press"}:
            raise ValueError("cases.trial.swing: steady and press")
        return self


class FundersBalance(_Strict):
    """A funder's screen (ADR PT-0032 4): acceptance, price and budget from its own estimate."""

    min_p_bp: int = Field(ge=0, le=10_000)  # funds only at this chance of a win or better
    full_p_bp: int = Field(ge=0, le=10_000)  # its best terms from this chance
    budget_floor_bp: int = Field(ge=0, le=10_000)  # the budget at min_p, bp of the full budget

    @model_validator(mode="after")
    def _check(self) -> FundersBalance:
        if self.full_p_bp <= self.min_p_bp:
            raise ValueError("cases.funders: full_p_bp must be above min_p_bp")
        return self


class DismissalBalance(_Strict):
    """PT-M30b: a motion to dismiss as pleadings end (court cases only; ADR PT-0032 13). Like
    every ruling it takes no judge and no side: weaker claims are dismissed more often."""

    bp: int = Field(ge=0, le=5_000)  # chance of a dismissal at an even claim (claimant's 50%)


class CasesBalance(_Strict):
    enabled: bool
    energy: dict[str, int]  # the player's energy each case action spends (counter, expert, trial)
    evidence: EvidenceBalance
    views: ViewsBalance
    offers: OffersBalance
    expert: ExpertBalance
    trial: TrialBalance
    funders: FundersBalance
    dismissal: DismissalBalance = DismissalBalance(bp=0)  # PT-M30b; 0: none (PT-M30a)

    @model_validator(mode="after")
    def _check(self) -> CasesBalance:
        if set(self.energy) != {"counter", "expert", "trial"}:
            raise ValueError("cases.energy: counter, expert and trial")
        return self


# --- data/cases.yaml ---------------------------------------------------------------------------


class CaseKind(_Strict):
    """A contested matter kind (practices.yaml `matter_kinds` key) and its merit."""

    side: KindSide  # the side the firm's client takes ("either": drawn)
    claimant_mean: float  # the claimant's merit mean, logit points (the defendant's is minus)
    sd: float = Field(gt=0)  # logit points
    trial_days: tuple[int, int] = (3, 10)  # court days of a trial, uniform
    src: str = ""

    @model_validator(mode="after")
    def _check(self) -> CaseKind:
        if not 1 <= self.trial_days[0] <= self.trial_days[1]:
            raise ValueError("cases.yaml: trial_days must be 1 <= lo <= hi")
        return self


class CasesData(_Strict):
    kinds: dict[str, CaseKind] = {}
