"""Schemas for PT-M28's tunables, the `talks:` keys of balance.yaml (ADR PT-0029). Model
definitions only; sim-core's `TalksConfig` and `MeetingsConfig` hold the kinds' moves, tables
and steps."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator
from simcore.talks.config import MeetingsConfig, TalksConfig

from ptk.sim.talks.kinds import MEETING_KINDS, OUTPUTS, TALK_KINDS


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class TalksBalance(_Strict):
    engine: TalksConfig  # the five two-sided kinds (pitch, lateral, pay_talk, crisis, rainmaker)
    meetings: MeetingsConfig  # merger talks with the other partnership's leadership
    skill_weights: dict[str, float]  # skill -> weight in the speaker's factor (sums to 1)
    pitch_fee_cut_bp: int = Field(ge=0, le=1_000)  # offer_fee on a big-matter RFP: bp off its rate
    goodwill_step: float = Field(gt=0)  # utility points; most merger talks move the answer's mean
    crisis_choices: dict[str, str]  # a crisis move -> the walkout event's choice it answers with
    keep_months: int = Field(ge=1)  # months a held conversation's record is kept

    @model_validator(mode="after")
    def _check(self) -> TalksBalance:
        if set(self.engine.kinds) != set(TALK_KINDS):
            raise ValueError(f"talks.engine.kinds needs exactly {list(TALK_KINDS)}")
        if set(self.meetings.kinds) != set(MEETING_KINDS):
            raise ValueError(f"talks.meetings.kinds needs exactly {list(MEETING_KINDS)}")
        for kind, names in OUTPUTS.items():
            if set(self.engine.kinds[kind].outputs) != set(names):
                raise ValueError(f"talks.engine.kinds.{kind}.outputs needs exactly {list(names)}")
        if abs(sum(self.skill_weights.values()) - 1) > 1e-9:  # tunable-exempt: float tolerance
            raise ValueError("talks.skill_weights must sum to 1")
        crisis = self.engine.kinds["client_crisis"].moves
        if not set(self.crisis_choices) <= set(crisis):
            raise ValueError("talks.crisis_choices names a move outside client_crisis's moves")
        if self.goodwill_step < self.meetings.kinds["merger"].step:
            raise ValueError("talks.goodwill_step is at least the merger kind's step")
        return self
