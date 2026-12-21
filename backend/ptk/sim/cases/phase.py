"""The cases step of phase 5 (PT-M30a; ADR PT-0032 6): around the month's matter work.

- `before_work`: every open contested matter of the player's firm without a file gets one (its
  merit drawn, `merit.open_file`), so the month's work and outcomes read the new merit.
- `after_work`, for each file, by matter id:
  1. a matter closed this month another way (summary judgment, a conflict) closes its file;
  2. evidence: each stage the matter finished this month narrows the views (stream
     `case_evidence`, 372, keyed (matter, step));
  2a. PT-M30b (ADR PT-0032 13): a court case whose pleadings ended this month may be dismissed
     on the motion to dismiss, at `dismissal.bp` x 2 (1 - the claimant's true chance): won for
     the defendant's firm, lost for the claimant's (the sixth `case_offer` number);
  3. an offer past its window: the client decides alone (`settlement.floor_bp`);
  4. new offers: as a stage ends, or a month in discovery or motions (stream `case_offer`, 373);
  5. a court case at its trial is listed (stream `trial_week`, 374, keyed (matter, 0)); the lead
     instructs an expert if the firm has none, and the other side may make one more offer;
  6. a trial listed in an earlier month: the lead plays what is left of it (stream `trial_step`,
     375, keyed (matter, step)), and the verdict closes the matter;
  7. an expert's fee: paid out (1300 from cash) in the month after it was instructed, then
     recovered from the client the month after (cash), or absorbed on a contingency case (6600).

With `cases` off, both steps return their input.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from simcore.kernel.money import pct_of
from simcore.people.models import Person

from ptk.sim.cases.config import CASE_STAGES, TRIAL_STEPS, CaseKind, CasesBalance
from ptk.sim.cases.hooks import court_case
from ptk.sim.cases.merit import (
    case_kind,
    cases_cfg,
    evidence_step,
    open_file,
    p_of,
    true_logit,
)
from ptk.sim.cases.models import CaseFile, CasesState, with_file
from ptk.sim.cases.settlement import floor_bp, lapse, make_offer, offer_chance, settle_case
from ptk.sim.cases.trial import STEP_DRAWS, lead_approach, list_trial, play_step, quality
from ptk.sim.data_models import Balance, GameData, KindDef
from ptk.sim.ledger import CASH, LedgerEntry, LedgerLine
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.intake import with_matter
from ptk.sim.matters.models import Judge, MarketState, Matter, Outcome
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

DISBURSEMENTS = "1300_disbursements"  # tunable-exempt: accounts.yaml
ABSORBED = "6600_professional_fees"  # tunable-exempt: accounts.yaml
OFFER_DRAWS = 6  # tunable-exempt: numbers a matter-month of offers draws, used or not (the
# sixth decides a motion to dismiss as pleadings end, PT-M30b)
MONTHLY_STAGES = frozenset({"discovery", "motions"})
BP = 10_000  # tunable-exempt: basis points


def before_work(state: GameState, rng: RngFactory, data: GameData, balance: Balance) -> GameState:
    cfg = cases_cfg(balance)
    if cfg is None:
        return state
    market, cases = state.market, state.cases
    for m in state.market.open_matters(state.player.id):
        if m.pro_bono or cases.file(m.id) is not None:  # pro bono keeps PT-M7a's merit
            continue
        kind = case_kind(m, data)
        if kind is None:
            continue
        m, f = open_file(m, kind, rng, cfg)
        market = with_matter(market, m)
        cases = with_file(cases, f)
    if market is state.market:
        return state
    return replace(state, market=market, cases=cases)


@dataclass(slots=True)
class _Month:
    state: GameState
    rng: RngFactory
    data: GameData
    balance: Balance
    cfg: CasesBalance
    people: Mapping[int, Person]
    market: MarketState
    cases: CasesState
    entries: list[LedgerEntry]
    logs: list[LogItem]

    @property
    def turn(self) -> int:
        return self.state.turn

    def put(self, m: Matter | None, f: CaseFile) -> None:
        if m is not None:
            self.market = with_matter(self.market, m)
        self.cases = with_file(self.cases, f)


def after_work(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance
) -> tuple[GameState, list[LedgerEntry], list[LogItem]]:
    cfg = cases_cfg(balance)
    if cfg is None or not state.cases.files:
        return state, [], []
    mo = _Month(
        state=state,
        rng=rng,
        data=data,
        balance=balance,
        cfg=cfg,
        people={p.id: p for p in state.people},
        market=state.market,
        cases=state.cases,
        entries=[],
        logs=[],
    )
    for f in state.cases.files:
        if f.closed_turn is not None and f.expert_posted in (0, 2):
            continue
        _expert_fee(mo, f)
        f = mo.cases.file(f.matter_id) or f
        if f.closed_turn is None:
            _month(mo, f)
    return replace(state, market=mo.market, cases=mo.cases), mo.entries, mo.logs


def _month(mo: _Month, f: CaseFile) -> None:
    m = mo.market.matter(f.matter_id)
    if m is None:
        return
    if not m.is_open:
        m2, f = lapse(m, f, "lapsed", None)
        closed = m.closed_turn if m.closed_turn is not None else mo.turn
        # a settled matter keeps its agreed terms; anything else drops a pending offer
        mo.put(None if m.outcome == "settled" else m2, replace(f, closed_turn=closed))
        return
    kind_def = mo.data.market.kinds[m.kind]
    kind = case_kind(m, mo.data)
    if kind is None or not court_case(kind_def):
        mo.put(None, replace(f, seen_phase=m.phase_index))
        return
    judge = mo.market.judge(m.judge_id) if m.judge_id is not None else None
    arbitration = m.court is not None and mo.data.courts.court(m.court).kind == "arbitration"
    done = [p.key for p in kind_def.phases[f.seen_phase : m.phase_index]]
    # 2. evidence
    for key in done:
        if key in CASE_STAGES and key != "trial":
            u_ev = float(mo.rng.stream(mo.turn, "case_evidence", m.id, f.steps).random())
            m, f = evidence_step(m, f, key, u_ev, mo.turn, mo.cfg)
    f = replace(f, seen_phase=m.phase_index)
    u = [float(x) for x in mo.rng.stream(mo.turn, "case_offer", m.id).random(OFFER_DRAWS)]
    # 2a. PT-M30b: a motion to dismiss as pleadings end (court cases; no judge and no side)
    if "pleadings" in done and not arbitration and u[5] < dismissal_chance(m, f, mo.balance):
        _dismiss(mo, m, f)
        return
    # 3. an offer past its window: the client decides alone
    stage = _stage(m, f, kind_def)
    if (
        f.open_offer is not None
        and m.settlement is not None
        and mo.turn >= m.settlement.expires_turn
    ):
        offer = m.settlement.fraction_bp
        if offer >= floor_bp(m, f, kind, stage, mo.balance, mo.cfg):
            mo.market, f, item = settle_case(
                mo.market, m, f, offer, mo.turn, "client", mo.data, mo.balance, mo.people
            )
            mo.cases = with_file(mo.cases, f)
            mo.logs.append(item)
            return
        m, f = lapse(m, f, "expired", "client")
    # 4. new offers as stages end, or in the month
    for key in done if f.open_offer is None else ():
        if (
            key in CASE_STAGES
            and key != "trial"
            and u[1 + CASE_STAGES.index(key)]
            < offer_chance(key, False, judge, arbitration, mo.balance)
        ):
            m, f, item = make_offer(m, f, key, mo.turn, mo.balance, mo.cfg)
            mo.logs.append(item)
            break
    if (
        f.open_offer is None
        and f.trial is None
        and stage in MONTHLY_STAGES
        and u[0] < offer_chance(stage, True, judge, arbitration, mo.balance)
    ):
        m, f, item = make_offer(m, f, stage, mo.turn, mo.balance, mo.cfg)
        mo.logs.append(item)
    # 5. listing
    if f.trial is None and _at_trial(m, kind_def, mo):
        m, f = _list(mo, m, f, kind, kind_def, judge, arbitration, u[4])
    # 6. a trial listed earlier: the lead plays the rest
    elif f.trial is not None and f.trial.status == "listed" and f.trial.listed_turn < mo.turn:
        _play_out(mo, m, f)
        return
    mo.put(m, f)


def dismissal_chance(m: Matter, f: CaseFile, b: Balance) -> float:
    """PT-M30b (ADR PT-0032 13): `dismissal.bp` at an even claim, x 2 (1 - the claimant's true
    chance at trial), at most 1: weak claims are dismissed, strong ones almost never."""
    cfg = b.cases
    assert cfg is not None
    ours = p_of(true_logit(m, b))
    claimant = ours if f.side == "claimant" else 1.0 - ours
    return min(1.0, cfg.dismissal.bp / BP * 2.0 * (1.0 - claimant))


def _dismiss(mo: _Month, m: Matter, f: CaseFile) -> None:
    """The case ends on the defendant's motion: the claimant loses, with no trial."""
    from ptk.sim.matters.progress import close_matter

    if f.open_offer is not None:
        m, f = lapse(m, f, "lapsed", None)
    outcome: Outcome = "won" if f.side == "defendant" else "lost"
    q = m.craft_hours / m.craft_weight if m.craft_weight > 0 else mo.balance.outcomes.opposing_mean
    mo.market, item = close_matter(with_matter(mo.market, m), m, outcome, q, mo.turn, mo.balance)
    mo.cases = with_file(mo.cases, replace(f, closed_turn=mo.turn, dismissed=True))
    mo.logs.append(item)


def _stage(m: Matter, f: CaseFile, kind_def: KindDef) -> str:
    if f.trial is not None:
        return "trial"
    return kind_def.phases[min(m.phase_index, len(kind_def.phases) - 1)].key


def _at_trial(m: Matter, kind_def: KindDef, mo: _Month) -> bool:
    due = m.opened_turn + m.planned_months + mo.balance.matters.max_slip_months
    return m.phase_index >= len(kind_def.phases) or mo.turn >= due


def _completed(m: Matter, kind_def: KindDef) -> float:
    from ptk.sim.matters.progress import _completed as done

    return done(m, kind_def)


def _list(
    mo: _Month,
    m: Matter,
    f: CaseFile,
    kind: CaseKind,
    kind_def: KindDef,
    judge: Judge | None,
    arbitration: bool,
    u_offer: float,
) -> tuple[Matter, CaseFile]:
    u_days = float(mo.rng.stream(mo.turn, "trial_week", m.id, 0).random())
    week = list_trial(m, kind, _completed(m, kind_def), u_days, mo.turn)
    f = replace(f, trial=week)
    mo.logs.append(
        inbox_item(
            mo.turn,
            m.firm_id,
            "trial_listed",
            link_kind="trial",
            link_id=m.id,
            matter=m.name,
            days=week.days,
        )
    )
    if f.expert_turn is None:
        f = instruct(f, m, mo.turn, mo.cfg)
    if f.open_offer is None and u_offer < offer_chance(
        "trial", False, judge, arbitration, mo.balance
    ):
        m, f, item = make_offer(m, f, "trial", mo.turn, mo.balance, mo.cfg)
        mo.logs.append(item)
    return m, f


def instruct(f: CaseFile, m: Matter, turn: int, cfg: CasesBalance) -> CaseFile:
    """An outside expert for the case: its fee, a disbursement, paid next month."""
    fee = pct_of(max(0, m.stakes_cents), cfg.expert.fee_bp)
    fee = min(cfg.expert.max_cents, max(cfg.expert.min_cents, fee))
    return replace(f, expert_turn=turn, expert_cents=fee)


def _play_out(mo: _Month, m: Matter, f: CaseFile) -> None:
    from ptk.sim.matters.progress import close_matter

    if f.open_offer is not None:  # the trial has begun: a standing offer falls away
        m, f = lapse(m, f, "lapsed", None)
    outcome: Outcome | None = None
    while outcome is None and f.trial is not None and len(f.trial.steps) < len(TRIAL_STEPS):
        gen = mo.rng.stream(mo.turn, "trial_step", m.id, len(f.trial.steps))
        approach = lead_approach(m, mo.people, mo.cfg)
        f, outcome = play_step(m, f, approach, True, gen.random(STEP_DRAWS), mo.people, mo.balance)
    assert outcome is not None and f.trial is not None
    q = quality(m, f, mo.people, mo.balance)
    f = replace(f, trial=replace(f.trial, verdict_turn=mo.turn), closed_turn=mo.turn)
    market, item = close_matter(with_matter(mo.market, m), m, outcome, q, mo.turn, mo.balance)
    mo.market = market
    mo.cases = with_file(mo.cases, f)
    mo.logs.append(item)


def _expert_fee(mo: _Month, f: CaseFile) -> None:
    if f.expert_turn is None or f.expert_cents <= 0 or f.expert_posted == 2:
        return
    if mo.turn <= f.expert_turn:
        return
    memo = f"expert:{f.matter_id}"
    if f.expert_posted == 0:
        lines = (LedgerLine(DISBURSEMENTS, f.expert_cents), LedgerLine(CASH, -f.expert_cents))
        mo.entries.append(LedgerEntry(mo.turn, f.firm_id, memo, lines))
        mo.cases = with_file(mo.cases, replace(f, expert_posted=1))
        return
    e = mo.state.billing.engagement(f.matter_id)
    debit = ABSORBED if e is not None and e.model == "contingency" else CASH
    lines = (LedgerLine(debit, f.expert_cents), LedgerLine(DISBURSEMENTS, -f.expert_cents))
    mo.entries.append(LedgerEntry(mo.turn, f.firm_id, memo, lines))
    mo.cases = with_file(mo.cases, replace(f, expert_posted=2))
