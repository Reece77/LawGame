"""PT-M30a (ADR PT-0032): case merit, evidence, settlement, the funders' screen and trial weeks.

- the merit is drawn at intake from the kind's row, seeded (stream `case_merit`), and the firm's
  revealed range always holds it (a Hypothesis property over any sequence of evidence);
- offers are priced from the other side's view; a counter at or under its ceiling settles;
- a funder declines below `min_p_bp` and its terms improve with its estimate;
- a trial's rulings read the parties' craft only: never the judge (every real judge gives the same
  result on the same motion) and never the side;
- the expert's fee posts balanced entries.
"""

from __future__ import annotations

import itertools
from dataclasses import replace

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from ptk.loader import case_merit_env, with_case_merit
from ptk.sim.cases.config import CASE_STAGES, TRIAL_STEPS, CasesBalance
from ptk.sim.cases.funders import accepts, screen, strength
from ptk.sim.cases.merit import (
    case_kind,
    cases_cfg,
    evidence_step,
    first_range,
    narrowed,
    open_file,
)
from ptk.sim.cases.models import CaseFile, with_file
from ptk.sim.cases.settlement import ceiling_bp, counter_accepted, make_offer, offer_bp
from ptk.sim.cases.trial import STEP_DRAWS, grant_chance, list_trial, play_step
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidDataError
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory


@pytest.fixture(scope="module")
def balance(balance: Balance) -> Balance:
    """Merit on (PT-M30a ships it off: the product manager, 2026-12-13)."""
    return with_case_merit(balance, True)


@pytest.fixture(scope="module")
def cfg(balance: Balance) -> CasesBalance:
    c = cases_cfg(balance)
    assert c is not None, "merit is on for these tests"
    return c


@pytest.fixture(scope="module")
def game(data: GameData, balance: Balance) -> GameState:
    """The steady script's firm on seed 2 after two years: litigation with case files."""
    from ptk.balance import state_cache as m30
    from ptk.balance.game import start_game
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats

    g = start_game(data, balance, 2, SCENARIO)
    script = m30.strategy("steady")
    while g.state.turn < 24:
        fill_seats(g)
        script(g)
        g.turn()
    return g.state


def _case(state: GameState, data: GameData) -> tuple[Matter, CaseFile]:
    for f in state.cases.files:
        m = state.market.matter(f.matter_id)
        if m is not None and m.is_open and case_kind(m, data) is not None:
            return m, f
    raise AssertionError("no case file in two years")


def test_contested_matters_get_files_and_others_do_not(game: GameState, data: GameData) -> None:
    assert game.cases.files
    for f in game.cases.files:
        m = game.market.matter(f.matter_id)
        assert m is not None and m.firm_id == game.player.id and not m.pro_bono
        assert data.market.kinds[m.kind].outcome == "case"
    ids = [f.matter_id for f in game.cases.files]
    assert ids == sorted(ids)


def test_the_merit_is_seeded_and_follows_the_kind(
    game: GameState, data: GameData, cfg: CasesBalance
) -> None:
    m, _ = _case(game, data)
    kind = case_kind(m, data)
    assert kind is not None
    a1, f1 = open_file(m, kind, RngFactory(11), cfg)
    a2, f2 = open_file(m, kind, RngFactory(11), cfg)
    b1, g1 = open_file(m, kind, RngFactory(12), cfg)
    assert (a1.merits, f1) == (a2.merits, f2)
    assert (a1.merits, f1.other_error) != (b1.merits, g1.other_error)
    if kind.side != "either":
        assert f1.side == kind.side
    # across many matters the merit's mean is the kind's for the side (claimant_mean, sd)
    gen = RngFactory(5)
    draws = [open_file(replace(m, id=10_000 + i), kind, gen, cfg) for i in range(2000)]
    claimant = [x.merits for x, f in draws if f.side == "claimant"]
    defendant = [x.merits for x, f in draws if f.side == "defendant"]
    for side, values in (("claimant", claimant), ("defendant", defendant)):
        if len(values) < 200:
            continue
        mean = kind.claimant_mean if side == "claimant" else -kind.claimant_mean
        assert abs(float(np.mean(values)) - mean) < 4 * kind.sd / len(values) ** 0.5


def test_an_assessment_made_before_the_file_moves_with_the_merit(
    game: GameState, data: GameData, cfg: CasesBalance
) -> None:
    from ptk.sim.matters.models import MeritsAssessment

    m, _ = _case(game, data)
    kind = case_kind(m, data)
    assert kind is not None
    early = replace(m, assessment=MeritsAssessment(turn=0, lo=m.merits - 0.3, hi=m.merits + 0.5))
    opened, _ = open_file(early, kind, RngFactory(4), cfg)
    a = opened.assessment
    assert a is not None and a.lo <= opened.merits <= a.hi
    assert a.hi - a.lo == pytest.approx(0.8)


@settings(max_examples=300, deadline=None)
@given(
    merit=st.floats(-4.0, 4.0),
    steps=st.lists(
        st.tuples(st.sampled_from([*CASE_STAGES[:3], "expert"]), st.floats(0.0, 0.999999)),
        max_size=8,
    ),
)
def test_the_revealed_range_always_holds_the_merit(
    game: GameState, data: GameData, cfg: CasesBalance, merit: float, steps: list
) -> None:
    m, f = _case(game, data)
    m = replace(m, merits=merit, assessment=None)
    for step, u in steps:
        m, f = evidence_step(m, f, step, u, 0, cfg)
        a = m.assessment
        if a is not None:
            assert a.lo <= merit <= a.hi
            assert a.hi - a.lo <= 2 * cfg.evidence.first_half + 1e-9
    assert 0.0 < f.narrow <= 1.0


@settings(max_examples=300, deadline=None)
@given(
    merit=st.floats(-4.0, 4.0),
    half=st.floats(0.05, 2.0),
    u=st.floats(0.0, 0.999999),
    factor=st.floats(0.05, 1.0),
    v=st.floats(0.0, 0.999999),
)
def test_narrowing_never_loses_the_merit(
    merit: float, half: float, u: float, factor: float, v: float
) -> None:
    lo, hi = first_range(merit, half, u, 0.6)
    assert lo <= merit <= hi
    lo2, hi2 = narrowed(lo, hi, merit, factor, v, 0.6)
    assert lo <= lo2 <= merit <= hi2 <= hi


def test_offers_and_counters(
    game: GameState, data: GameData, balance: Balance, cfg: CasesBalance
) -> None:
    m, f = _case(game, data)
    m2, f2, item = make_offer(m, f, "discovery", game.turn, balance, cfg)
    assert m2.settlement is not None and f2.open_offer is not None
    assert m2.settlement.fraction_bp == offer_bp(m, f, balance, cfg) == f2.open_offer.fraction_bp
    assert m2.settlement.expires_turn == game.turn + cfg.offers.window_turns
    assert item.template == "settlement_offer"
    ceiling = ceiling_bp(m, f, "discovery", balance, cfg)
    assert ceiling >= offer_bp(m, f, balance, cfg)
    assert counter_accepted(m, f, ceiling, "discovery", balance, cfg)
    if ceiling < 10_000:
        assert not counter_accepted(m, f, ceiling + 1, "discovery", balance, cfg)


def test_a_funder_screens_on_its_own_estimate(
    game: GameState, data: GameData, balance: Balance, cfg: CasesBalance
) -> None:
    m, f = _case(game, data)
    lo, hi = cfg.funders.min_p_bp / 10_000, cfg.funders.full_p_bp / 10_000
    assert strength(lo - 0.01, balance) is None
    assert strength(lo, balance) == 0.0 and strength(hi, balance) == 1.0
    assert strength((lo + hi) / 2, balance) == pytest.approx(0.5)

    def with_view(error: float) -> GameState:
        return replace(game, cases=with_file(game.cases, replace(f, funder_error=error)))

    weak, strong = with_view(-8.0), with_view(8.0)
    assert not accepts(weak, m.id, balance)
    declined = screen(weak, m.id, balance)
    assert declined is not None and declined.declined
    taken = screen(strong, m.id, balance)
    assert taken is not None and not taken.declined
    assert taken.strength == 1.0 and taken.budget == 1.0
    off = balance.model_copy(update={"cases": None})
    assert screen(weak, m.id, off) is None and accepts(weak, m.id, off)


def test_a_motion_reads_craft_only(cfg: CasesBalance) -> None:
    assert grant_chance(12.0, 12.0, cfg) == pytest.approx(0.5)
    for a, b in ((14.0, 9.0), (8.0, 15.5), (10.0, 10.0)):
        assert grant_chance(a, b, cfg) + grant_chance(b, a, cfg) == pytest.approx(1.0)
    assert grant_chance(15.0, 10.0, cfg) > grant_chance(10.0, 15.0, cfg)


def _trial(game: GameState, data: GameData, m: Matter, f: CaseFile) -> CaseFile:
    kind = case_kind(m, data)
    assert kind is not None
    return replace(f, trial=list_trial(m, kind, 0.9, 0.5, game.turn))


def test_every_judge_rules_the_same_on_the_same_trial(
    game: GameState, data: GameData, balance: Balance
) -> None:
    """ADR PT-0013: a judge's traits never favour a side. A trial played before each real
    judge (and with none) gives the same steps, rulings and verdict, for either side."""
    m, f = _case(game, data)
    people = {p.id: p for p in game.people}
    real = [j for j in game.market.judges if j.real]
    assert real, "real judges sit from PT-M5"
    gen = RngFactory(21).stream(0, "misc")
    draws = [gen.random(STEP_DRAWS) for _ in TRIAL_STEPS]
    for side in ("claimant", "defendant"):
        base = _trial(game, data, m, replace(f, side=side))

        def play(judge_id: int | None, start: CaseFile = base) -> tuple[CaseFile, str | None]:
            matter = replace(m, judge_id=judge_id)
            cur, outcome = start, None
            for d in draws:
                cur, outcome = play_step(matter, cur, "steady", False, d, people, balance)
                if outcome is not None:
                    break
            return cur, outcome

        want = play(None)
        assert want[1] in ("won", "lost")
        for judge in real:
            assert play(judge.id) == want, judge.id


def test_rulings_land_on_both_sides(game: GameState, data: GameData, balance: Balance) -> None:
    m, f = _case(game, data)
    people = {p.id: p for p in game.people}
    gen = RngFactory(8).stream(0, "misc")
    movants: set[str] = set()
    for _ in range(200):
        cur = _trial(game, data, m, f)
        for _ in TRIAL_STEPS:
            cur, outcome = play_step(
                m, cur, "press", False, gen.random(STEP_DRAWS), people, balance
            )
            if outcome is not None:
                break
        assert cur.trial is not None and cur.trial.status == "verdict"
        movants |= {r.movant for s in cur.trial.steps for r in s.rulings if r.subject != "jmol"}
        for s in cur.trial.steps:
            for r in s.rulings:
                assert r.subject == "jmol" or 0.0 < r.chance < 1.0
    assert movants == {"claimant", "defendant"}


def test_an_experts_fee_is_paid_out_then_recovered(
    game: GameState, data: GameData, balance: Balance
) -> None:
    from ptk.sim.cases.phase import after_work
    from ptk.sim.ledger import CASH

    m, f = _case(game, data)
    fee = 5_000_000
    f = replace(f, expert_turn=game.turn - 1, expert_cents=fee, expert_posted=0)
    state = replace(game, cases=with_file(game.cases, f))
    state, entries, _ = after_work(state, RngFactory(3), data, balance)
    paid = [e for e in entries if e.memo == f"expert:{m.id}"]
    assert len(paid) == 1
    assert dict((x.account, x.amount) for x in paid[0].lines) == {
        "1300_disbursements": fee,
        CASH: -fee,
    }
    after = state.cases.file(m.id)
    assert after is not None and after.expert_posted == 1
    state = replace(state, turn=state.turn + 1)
    _, entries, _ = after_work(state, RngFactory(3), data, balance)
    back = [e for e in entries if e.memo == f"expert:{m.id}"]
    assert len(back) == 1 and sum(x.amount for x in back[0].lines) == 0
    assert dict((x.account, x.amount) for x in back[0].lines)["1300_disbursements"] == -fee


def test_prompts_never_carry_a_case_files_hidden_values(
    game: GameState, data: GameData, balance: Balance
) -> None:
    """CLAUDE.md section 10: planted markers in every case file (each side's error) and every
    ruling's chance never reach an LLM prompt (the merit itself: tests/unit/test_events_context)."""
    import json

    from ptk.events.context import build_prompt
    from ptk.events.service import kpis_of
    from tests.events_support import targets_of
    from tests.unit.test_events_context import _events_for_every_template, _keys

    other, client, funder = 1.3579246, -0.8642097, 0.4681357
    files = tuple(
        replace(f, other_error=other, client_error=client, funder_error=funder)
        for f in game.cases.files
    )
    state = replace(game, cases=replace(game.cases, files=files))
    kpis = kpis_of(state, 123_400_00, data)
    for event in _events_for_every_template(state, data):
        template = data.event_template(event.template_id)
        system, user = build_prompt(
            state, event, template, targets_of(state, event), kpis, balance, data
        )
        text = system + user
        for marker in (other, client, funder):
            assert str(marker) not in text, (event.template_id, marker)
        assert not _keys(json.loads(user)) & {
            "other_error",
            "client_error",
            "funder_error",
            "merits",
            "chance",
            "swing",
        }


@pytest.mark.parametrize(
    ("raw", "expected"),
    [(None, None), ("", None), ("1", True), ("true", True), ("0", False), ("off", False)],
)
def test_ptk_case_merit_switches_merit_over_the_file(
    monkeypatch: pytest.MonkeyPatch, balance: Balance, raw: str | None, expected: bool | None
) -> None:
    """PT-M30a ships merit off; PTK_CASE_MERIT turns it on or off over the file, unset keeps it."""
    if raw is None:
        monkeypatch.delenv("PTK_CASE_MERIT", raising=False)
    else:
        monkeypatch.setenv("PTK_CASE_MERIT", raw)
    assert case_merit_env() is expected
    assert balance.cases is not None
    switched = with_case_merit(balance, case_merit_env())
    assert switched.cases is not None
    assert switched.cases.enabled is (balance.cases.enabled if expected is None else expected)


def test_ptk_case_merit_refuses_anything_else(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PTK_CASE_MERIT", "maybe")
    with pytest.raises(InvalidDataError):
        case_merit_env()


def test_a_dismissal_falls_on_weak_claims_and_reads_no_judge(
    game: GameState, data: GameData, balance: Balance, cfg: CasesBalance
) -> None:
    """PT-M30b (ADR PT-0032 13): `dismissal.bp` at an even claim, x 2 (1 - the claimant's true
    chance), at most 1; the same for either side's client and every judge."""
    from ptk.sim.cases.merit import p_of, true_logit
    from ptk.sim.cases.phase import dismissal_chance

    assert cfg.dismissal.bp > 0, "PT-M30b turns dismissals on"
    m, f = _case(game, data)
    chances = []
    for merit in (-3.0, -1.0, 0.0, 1.0, 3.0):
        for side in ("claimant", "defendant"):
            mm, ff = replace(m, merits=merit), replace(f, side=side)
            ours = p_of(true_logit(mm, balance))
            claimant = ours if side == "claimant" else 1.0 - ours
            want = min(1.0, cfg.dismissal.bp / 10_000 * 2.0 * (1.0 - claimant))
            assert dismissal_chance(mm, ff, balance) == pytest.approx(want)
            # no judge: the chance is the same whoever sits
            for j in game.market.judges[:5]:
                assert dismissal_chance(replace(mm, judge_id=j.id), ff, balance) == pytest.approx(
                    want
                )
            chances.append((claimant, dismissal_chance(mm, ff, balance)))
    chances.sort()
    assert all(a[1] >= b[1] for a, b in itertools.pairwise(chances))
    off = balance.model_copy(
        update={
            "cases": cfg.model_copy(
                update={"dismissal": cfg.dismissal.model_copy(update={"bp": 0})}
            )
        }
    )
    assert dismissal_chance(m, f, off) == 0.0


def test_dismissed_cases_close_without_a_trial(data: GameData, balance: Balance) -> None:
    """Over a steady firm's four years some court cases end on a motion to dismiss: closed won or
    lost as pleadings end, no trial, no settlement, and only in a court (never an arbitration)."""
    from ptk.balance import state_cache as m30
    from ptk.balance.game import start_game
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats

    seen = 0
    for seed in (2, 3):
        g = start_game(data, balance, seed, SCENARIO)
        script = m30.strategy("steady")
        while g.state.turn < 48:
            fill_seats(g)
            script(g)
            g.turn()
        for f in g.state.cases.files:
            if not f.dismissed:
                continue
            seen += 1
            m = g.state.market.matter(f.matter_id)
            assert m is not None and m.outcome in ("won", "lost") and f.trial is None
            assert (m.outcome == "lost") == (f.side == "claimant")
            assert m.court is not None and data.courts.court(m.court).kind != "arbitration"
            assert not any(o.result == "accepted" for o in f.offers)
    assert seen > 0
