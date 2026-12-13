"""Challenges' and the tutorial's data and balance (PT-M29), validated at load.

Ported from backend/tst/sim/modes/config.py @ 9b79e27 (Tech Startup Tycoon), in part: a goal
judged on figures the game publishes, a deadline, the rules' score keys. Changed: Partner
Track's goals (its revenue table, fiscal-year revenue, PEP, lawyers, offices, the founding
partner as managing partner); limits are action kinds refused (with a term's allowed values,
and an end month), as TST's `challenges.RULES` are, but kept as data per challenge; the score
is base plus months to spare, times the difficulty's multiplier. TST's historical scenarios'
start specs (staff, products, fabs, loans), Sandbox and the story and serial balances are not
ported: Partner Track's starts are `scenarios.yaml` rows.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

type GoalKind = Literal[
    "revenue_place",  # the firm's place in the revenue table for `year` at most `value`
    "revenue",  # the firm's revenue in fiscal `year` at least `value` cents
    "pep",  # profit per equity partner in fiscal `year` at least `value` cents
    "lawyers",  # at least `value` people on the firm's books, at the judge's month end
    "offices",  # offices in at least `value` cities in at least `regions` regions
    "founder_mp",  # the player's founding partner is managing partner (a `keep` goal)
]


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def _ym(value: tuple[int, int]) -> tuple[int, int]:
    if not 1 <= value[1] <= 12:  # tunable-exempt: months in a year
        raise ValueError("a month must be 1..12")
    return value


class GoalSpec(_Frozen):
    kind: GoalKind
    value: int = Field(default=0, ge=0)
    year: int | None = None  # the fiscal year a table, revenue or PEP goal reads
    regions: int = Field(default=1, ge=1)  # offices: in at least this many regions

    @model_validator(mode="after")
    def _year_needed(self) -> GoalSpec:
        if self.kind in ("revenue_place", "revenue", "pep") and self.year is None:
            raise ValueError(f"a {self.kind} goal needs its fiscal year")
        return self


class LimitSpec(_Frozen):
    """Actions a challenge refuses: any of `kinds`, or (with `term`) a `propose_terms` on that
    term whose value is not in `allowed`, until `until_ym` (None: the whole game)."""

    kinds: tuple[str, ...] = ()
    term: str | None = None
    allowed: tuple[str, ...] = ()
    until_ym: tuple[int, int] | None = None
    reason: str = Field(min_length=1)  # "no lay-offs", shown in the refusal

    @field_validator("until_ym")
    @classmethod
    def _month(cls, value: tuple[int, int] | None) -> tuple[int, int] | None:
        return value if value is None else _ym(value)


class ChallengeDef(_Frozen):
    id: str
    name: str
    description: str
    starts: tuple[str, ...] = ()  # scenarios.yaml ids it may be played from; () any
    goals: tuple[GoalSpec, ...] = Field(min_length=1)  # all must hold at once
    keep: tuple[GoalSpec, ...] = ()  # must hold every month: failure at once when one breaks
    deadline_ym: tuple[int, int]
    limits: tuple[LimitSpec, ...] = ()
    ironman_only: bool = False

    @field_validator("deadline_ym")
    @classmethod
    def _month(cls, value: tuple[int, int]) -> tuple[int, int]:
        return _ym(value)


class ScoreBalance(_Frozen):
    base: int = Field(gt=0)  # points for a met goal
    early: int = Field(ge=0)  # up to this many more for months to spare (linear)
    mult: dict[str, float]  # by difficulty id: x the score

    @field_validator("mult")
    @classmethod
    def _positive(cls, value: dict[str, float]) -> dict[str, float]:
        if any(v <= 0 for v in value.values()):
            raise ValueError("score multipliers must be positive")
        return value


class ChallengesBalance(_Frozen):
    score: ScoreBalance
    rankings_kept: int = Field(gt=0)  # rows kept a challenge in rankings.json


# --- The tutorial (sub-task 5) ---------------------------------------------------------------

type StepCheck = Literal[
    "month_played",  # the first month is played
    "hired",  # someone the firm hired joined it
    "staffed",  # the player put a lawyer on a matter
    "bill_paid",  # a client paid one of the firm's bills
    "pitched",  # the firm pitched for an RFP
    "first_december",  # the firm's first December is played
]


class TutorialStep(_Frozen):
    key: str
    title: str
    check: StepCheck
    screen: str  # the front end's screen key the step points to
    control: str  # the decision's control, named as the screen names it
    text: str = Field(min_length=1)  # the coach's lines: written text, never the LLM
    months: tuple[int, int]  # the months (1 = the firm's first) the step is offered in


class TutorialData(_Frozen):
    steps: tuple[TutorialStep, ...] = ()

    @field_validator("steps")
    @classmethod
    def _unique(cls, value: tuple[TutorialStep, ...]) -> tuple[TutorialStep, ...]:
        keys = [s.key for s in value]
        if len(set(keys)) != len(keys):
            raise ValueError("tutorial step keys must be unique")
        return value
