"""Trial weeks (PT-M30a sub-task 5; ADR PT-0032 5; dossier E s4).

A court case whose last phase is done (or whose trial date has come, `matters.max_slip_months`
after its due month) is **listed** for trial in that month's work phase instead of being decided
there: a week of `days` court days (cases.yaml `trial_days`, uniform), in five steps (openings,
the claimant's witnesses, the defence's witnesses, the experts, closings and the verdict). The
player may follow it, choosing each step's approach (steady or press) on the Trial screen, or
leave it to the lead; whatever is left is played by the lead in the next month's work phase.

Each step adds a **swing** (logit points toward the firm's client) to the trial's logit, which
starts at PT-M3a's `p_win` term for the case at its preparation, with the lead's big moments
(`progress.resolve`'s): `swing_sd[approach] x z`, plus `press_skill x (advocacy - 10) / 10` when
pressing; at the experts' step, minus `expert.trial` if the firm instructed no expert of its
own. A step may bring a **contested ruling** (`trial.ruling_bp`): either side moves (an even
draw), and it is granted with `sigmoid(ruling_k x (Q_movant - Q_other))`, moving the logit
`ruling_swing` toward the movant. After the claimant's witnesses the defence may move for
judgment as a matter of law, granted with `jmol_bp x 2 x sigmoid(-claimant's logit)`: the trial
ends for the defence. The verdict is a draw against `sigmoid(logit + swing)`.

**Judges.** No step, ruling or verdict reads the judge: a ruling follows the motion's strength
(the parties' craft) and nothing else, for every judge, real or generated (ADR PT-0013). Draws:
stream `trial_step` (375), keyed (matter, step) in the month the lead plays it, or the action's
draws when the player does; six numbers a step, in a fixed order.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

import numpy as np
from simcore.people.models import Person

from ptk.sim.cases.config import TRIAL_STEPS, Approach, CaseKind, CasesBalance, Side
from ptk.sim.cases.models import CaseFile, Ruling, RulingSubject, TrialStep, TrialWeek
from ptk.sim.data_models import Balance
from ptk.sim.matters import formulas as fx
from ptk.sim.matters.models import Matter, Outcome

STEP_DRAWS = 6  # tunable-exempt: numbers a step draws, used or not
JMOL_STEP = 1  # tunable-exempt: after the claimant's witnesses (TRIAL_STEPS)
EXPERT_STEP = 3  # tunable-exempt: TRIAL_STEPS' experts
SUBJECTS: tuple[RulingSubject, ...] = (
    "objection",
    "objection",
    "objection",
    "expert_scope",
    "objection",
)


def list_trial(matter: Matter, kind: CaseKind, prep: float, u_days: float, turn: int) -> TrialWeek:
    lo, hi = kind.trial_days
    days = min(hi, lo + int(u_days * (hi - lo + 1)))
    return TrialWeek(listed_turn=turn, days=days, prep=min(1.0, max(0.0, prep)))


def craft_us(matter: Matter, prep: float, people: Mapping[int, Person], b: Balance) -> float:
    """Q_us at trial, as `progress.resolve` reads it (the lead's big moments included)."""
    craft = matter.craft_hours / matter.craft_weight if matter.craft_weight > 0 else 10.0
    lead = people.get(matter.lead_id) if matter.lead_id is not None else None
    bm = lead.hidden["big_moments"] if lead is not None else 10.0
    return fx.case_quality(craft, prep, bm, b.outcomes)


def base_logit(matter: Matter, prep: float, people: Mapping[int, Person], b: Balance) -> float:
    from ptk.sim.matters.progress import case_merits

    q = craft_us(matter, prep, people, b)
    return b.outcomes.case_k * (q - matter.opposing_quality) + case_merits(matter, b)


def lead_approach(matter: Matter, people: Mapping[int, Person], cfg: CasesBalance) -> Approach:
    """What a lead left to run the trial does: presses with advocacy of `press_at` or more."""
    lead = people.get(matter.lead_id) if matter.lead_id is not None else None
    adv = lead.skills["advocacy"] if lead is not None else 10.0
    return "press" if adv >= cfg.trial.press_at else "steady"


def grant_chance(movant_craft: float, other_craft: float, cfg: CasesBalance) -> float:
    """A contested motion's chance: its strength alone. It takes no judge and no side, by design
    (ADR PT-0013): every judge, real or generated, rules the same way on the same motion."""
    return fx.sigmoid(cfg.trial.ruling_k * (movant_craft - other_craft))


def _toward(side: Side, ours: Side) -> float:
    return 1.0 if side == ours else -1.0


def play_step(
    matter: Matter,
    f: CaseFile,
    approach: Approach,
    delegated: bool,
    draws: np.ndarray,
    people: Mapping[int, Person],
    b: Balance,
) -> tuple[CaseFile, Outcome | None]:
    """Play the trial's next step with its six draws; the outcome once the trial has ended."""
    cfg = b.cases
    assert cfg is not None and f.trial is not None
    t = f.trial
    i = len(t.steps)
    z, u_ruling, u_movant, u_grant, u_jmol, u_verdict = (float(x) for x in draws)
    tc = cfg.trial
    swing = tc.swing[approach] * z
    lead = people.get(matter.lead_id) if matter.lead_id is not None else None
    if approach == "press":
        adv = lead.skills["advocacy"] if lead is not None else 10.0
        swing += tc.press_skill * (adv - 10.0) / 10.0
    if i == EXPERT_STEP and f.expert_turn is None:
        swing -= cfg.expert.trial
    rulings: list[Ruling] = []
    if u_ruling < tc.ruling_bp / 10_000:
        movant: Side = "claimant" if u_movant < 0.5 else "defendant"  # tunable-exempt: even
        q_us = craft_us(matter, t.prep, people, b)
        q_them = matter.opposing_quality
        ours = movant == f.side
        chance = grant_chance(q_us if ours else q_them, q_them if ours else q_us, cfg)
        granted = u_grant < chance
        rulings.append(
            Ruling(step=i, subject=SUBJECTS[i], movant=movant, granted=granted, chance=chance)
        )
        if granted:
            swing += tc.ruling_swing * _toward(movant, f.side)
    logit = base_logit(matter, t.prep, people, b) + t.swing + swing
    outcome: Outcome | None = None
    if i == JMOL_STEP:
        claimant = logit if f.side == "claimant" else -logit
        granted = u_jmol < tc.jmol_bp / 10_000 * 2.0 * fx.sigmoid(-claimant)
        if granted:
            rulings.append(Ruling(step=i, subject="jmol", movant="defendant", granted=True))
            outcome = "won" if f.side == "defendant" else "lost"
    step = TrialStep(
        step=i, approach=approach, delegated=delegated, swing=swing, rulings=tuple(rulings)
    )
    t = replace(t, steps=(*t.steps, step))
    if outcome is None and len(t.steps) == len(TRIAL_STEPS):
        outcome = "won" if u_verdict < fx.sigmoid(logit) else "lost"
    if outcome is not None:
        t = replace(t, status="verdict")
    return replace(f, trial=t), outcome


def quality(matter: Matter, f: CaseFile, people: Mapping[int, Person], b: Balance) -> float:
    """The result's quality (1-20 craft), as `progress.resolve` gives a case."""
    prep = f.trial.prep if f.trial is not None else 1.0
    return craft_us(matter, prep, people, b)
