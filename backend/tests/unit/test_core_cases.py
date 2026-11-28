"""PT-M19b (ADR PT-0020; sim-core 0.2's per-kind draw policy): sim-core's case machinery with
`UniformSlots` reproduces the draws of PT's three staged cases, using PT's own streams,
stage spans and `risk.formulas.span`: each stage's end and the trial's (or hearing's) side.

The cases themselves stay PT's in 0.2 (ADR PT-0020, cut 3): their records carry more than
sim-core's `Case` and their claimants' drops and offers are monthly events the machinery
does not run; this shows the draw policy needed to move them reproduces what they draw."""

from __future__ import annotations

import pytest
from simcore.cases import CaseKind, OutcomeDef, StageDef, UniformSlots, advance, open_case

from ptk.sim.data_models import Balance
from ptk.sim.risk import draws as dr
from ptk.sim.risk import formulas as fx
from ptk.sim.risk.claims import DRAWS, U_RANGE, U_STAGE, U_TRIAL
from ptk.sim.streams import RngFactory


def _stage(name: str, span: object) -> StageDef:
    return StageDef(name, int(span.lo), int(span.hi))  # type: ignore[attr-defined]


@pytest.mark.parametrize("seed", range(1, 26))
def test_a_claims_stages_and_trial_draw_as_pt_draws_them(seed: int, balance: Balance) -> None:
    s = balance.risk.claims.stages
    stages = (
        _stage("notice", s.notice),
        _stage("investigation", s.investigation),
        _stage("defence", s.defence),
        _stage("trial", s.trial),
    )
    kind = CaseKind(
        key="claim",
        stages=stages,
        win=OutcomeDef("lost"),  # the claimant's way: PT's "lost"
        lose=OutcomeDef("won"),
        draws=UniformSlots(DRAWS, stage_slot=U_STAGE, outcome_slot=U_TRIAL, range_slot=U_RANGE),
    )
    rng, cid, merit_bp = RngFactory(seed), 3 + seed, 500 + 350 * seed
    turn = 20 + seed
    case = open_case(
        kind, case_id=cid, entity_id=1, subject_id=2, turn=turn, true_odds_bp=merit_bp,
        gen=dr.claim_month(rng, turn, cid),
    )  # fmt: skip
    # PT's notice: stage_until = turn + span(u[U_STAGE], notice) at surfacing
    u = dr.claim_month(rng, turn, cid).random(DRAWS)
    want = turn + fx.span(float(u[U_STAGE]), s.notice)
    assert case.stage_until == want
    index = 0
    while case.open:
        turn += 1
        case = advance(kind, case, turn, dr.claim_month(rng, turn, cid))
        if turn < want:
            continue
        u = dr.claim_month(rng, turn, cid).random(DRAWS)
        if index + 1 < len(stages):
            index += 1
            span = (s.investigation, s.defence, s.trial)[index - 1]
            want = turn + fx.span(float(u[U_STAGE]), span)
            assert (case.stage_index, case.stage_until) == (index, want)
        else:  # PT: lost when u[U_TRIAL] < merit
            lost = float(u[U_TRIAL]) < merit_bp / fx.BP
            assert case.outcome == ("lost" if lost else "won")


@pytest.mark.parametrize("seed", range(1, 26))
def test_a_discipline_cases_stages_draw_as_pt_draws_them(seed: int, balance: Balance) -> None:
    d = balance.risk.discipline.stages
    kind = CaseKind(
        key="discipline",
        stages=(
            _stage("complaint", d.complaint),
            _stage("investigation", d.investigation),
            _stage("hearing", d.hearing),
        ),
        win=OutcomeDef("found"),
        lose=OutcomeDef("dismissed"),
        draws=UniformSlots(3, stage_slot=0, outcome_slot=1, range_slot=2),
    )
    rng, cid = RngFactory(seed), 40 + seed
    case = open_case(
        kind, case_id=cid, entity_id=1, subject_id=2, turn=0, true_odds_bp=6000,
        gen=dr.case_month(rng, 0, cid),
    )  # fmt: skip
    turn = case.stage_until
    for index, span in ((1, d.investigation), (2, d.hearing)):
        case = advance(kind, case, turn, dr.case_month(rng, turn, cid))
        u = dr.case_month(rng, turn, cid).random(3)
        assert (case.stage_index, case.stage_until) == (index, turn + fx.span(float(u[0]), span))
        turn = case.stage_until
    case = advance(kind, case, turn, dr.case_month(rng, turn, cid))
    u = dr.case_month(rng, turn, cid).random(3)
    assert case.outcome == ("dismissed" if float(u[1]) >= 0.6 else "found")


@pytest.mark.parametrize("seed", range(1, 26))
def test_an_inquirys_length_draws_as_pt_draws_it(seed: int, balance: Balance) -> None:
    """PT opens an inquiry from the month's first two-uniform vector of stream `regulator`
    (purpose OPENED, the firm): its one stage ends span(u[0], months) after opening."""
    months = balance.risk.regulator.months
    kind = CaseKind(
        key="inquiry",
        stages=(_stage("open", months),),
        win=OutcomeDef("fined"),
        lose=OutcomeDef("closed"),
        draws=UniformSlots(2, stage_slot=0, outcome_slot=1, range_slot=1),
    )
    rng, turn = RngFactory(seed), 30 + seed
    case = open_case(
        kind, case_id=1, entity_id=1, subject_id=0, turn=turn, true_odds_bp=0,
        gen=dr.regulator_draws(rng, turn, dr.OPENED, 1),
    )  # fmt: skip
    u = dr.regulator_draws(rng, turn, dr.OPENED, 1).random(2)
    assert case.stage_until == turn + fx.span(float(u[0]), months)
