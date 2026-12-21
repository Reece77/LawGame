"""PT-M30a's readings (sub-tasks 3-5): T26 (docs/research/case-merit.md, summary; bands approved
by the product manager, 2026-12-13).

Plays a script with merit on, on each seed, and reads every case file of the run at its end
(files stay in the state when their matters close):

- **court cases**: files of a court kind (pleadings to trial) heard in a court, closed;
  **arbitrations**: the same in an arbitral forum;
- **T26.trial / T26.award**: the share ending in a trial's verdict (an award);
- **T26.settled**: the share settled; **T26.dispositive**: closed won or lost with no trial (summary
  judgment, and from PT-M30b dismissals as pleadings end); **T26.sj**: the same less dismissals;
- **T26.win**: the claimant's win rate at trial (the firm's client's when it claims, else one
  minus it);
- **T26.time**: months from opening to the trial's listing (US courts), the median;
- **T26.length**: a trial's court days, the median, and the share within ten (two weeks);
- **T26.offer_error**: claimants' trials after a rejected offer that recovered no more than it
  (a win recovers `billing.recovery_bp` of the stakes);
- **T26.funded**: funded cases (a single funder or a portfolio) closed with a recovery (won, or
  settled for something), by count; **T26.accept**: a funder's acceptance of the firm's
  contingency cases screened (printed: the band is for cases pitched by every firm).

The bands are the dossier's proposal, not yet approved (`BANDS`): nothing is gated here.
Printed by `uv run python -m ptk.balance.cases --seeds 1-40 --jobs 4`.
"""

from __future__ import annotations

import argparse
import statistics
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Final

from ptk.balance.gulf import parse_seeds
from ptk.sim.data_models import Balance, GameData
from ptk.sim.state import GameState

if TYPE_CHECKING:
    from ptk.balance.report import Row

UNTIL: Final = 2015
BP: Final = 10_000  # tunable-exempt: basis points
# T26's bands (docs/research/case-merit.md, summary), approved by the product manager
# (2026-12-13); printed here, judged from PT-M30b. tunable-exempt: targets
BANDS: Final[dict[str, tuple[float, float]]] = {
    "T26.trial": (0.02, 0.06),
    "T26.award": (0.40, 0.60),
    "T26.settled": (0.60, 0.80),
    "T26.dispositive": (0.05, 0.20),
    "T26.sj": (0.03, 0.08),
    "T26.win": (0.50, 0.70),
    "T26.time": (20.0, 36.0),
    "T26.length": (3.0, 10.0),
    "T26.offer_error": (0.50, 0.70),
    "T26.funded": (0.75, 0.94),
    "T26.accept": (0.02, 0.10),
}


@dataclass(slots=True)
class CaseRow:
    forum: str  # "court" or "arbitration"
    side: str
    outcome: str  # won, lost, settled, disqualified, open
    trial: bool  # ended in a verdict
    months_to_trial: int | None
    days: int | None
    rejected_bp: int | None
    funded: bool
    contingency: bool
    settled_bp: int | None
    screened_ok: bool | None  # a funder's screen of a contingency case (None: not one)
    dismissed: bool = False  # PT-M30b: ended on a motion to dismiss as pleadings ended


@dataclass(frozen=True, slots=True)
class RulingRow:
    """A contested ruling at trial, for the side-bias check (ADR PT-0013): the matter's judge,
    whether real, the movant's side, the outcome and the chance it was granted with."""

    judge_id: int | None
    real: bool
    movant: str
    granted: bool
    chance: float


@dataclass(slots=True)
class CasesRun:
    script: str
    seed: int
    rows: list[CaseRow] = field(default_factory=list)
    rulings: list[RulingRow] = field(default_factory=list)


def _enable(balance: Balance) -> Balance:
    cfg = balance.cases
    if cfg is None:
        raise SystemExit("balance.yaml has no cases section")
    return balance.model_copy(update={"cases": cfg.model_copy(update={"enabled": True})})


def read_cases(
    state: GameState, data: GameData, balance: Balance, script: str, seed: int
) -> CasesRun:
    """Every court-kind case file of the run (files stay when their matters close)."""
    from ptk.sim.cases import funders

    run = CasesRun(script, seed)
    for f in state.cases.files:
        m = state.market.matter(f.matter_id)
        if m is None:
            continue
        kind = data.market.kinds[m.kind]
        if not any(p.key == "trial" for p in kind.phases):
            continue
        arb = m.court is not None and data.courts.court(m.court).kind == "arbitration"
        e = state.billing.engagement(m.id)
        contingency = e is not None and e.model == "contingency"
        funded = e is not None and (e.funded_turn is not None or e.portfolio_id is not None)
        t = f.trial
        tried = t is not None and t.status == "verdict"
        run.rows.append(
            CaseRow(
                forum="arbitration" if arb else "court",
                side=f.side,
                outcome=m.outcome or m.status,
                trial=tried,
                months_to_trial=None if t is None else t.listed_turn - m.opened_turn,
                days=None if t is None else t.days,
                rejected_bp=f.rejected_bp,
                funded=funded,
                contingency=contingency,
                settled_bp=m.settlement.fraction_bp
                if m.outcome == "settled" and m.settlement is not None
                else None,
                screened_ok=funders.accepts(state, m.id, balance) if contingency else None,
                dismissed=f.dismissed,
            )
        )
        judge = state.market.judge(m.judge_id) if m.judge_id is not None else None
        for step in t.steps if t is not None else ():
            for r in step.rulings:
                if r.subject == "jmol":  # the defence's motion only: not a contest of sides
                    continue
                run.rulings.append(
                    RulingRow(
                        judge_id=m.judge_id,
                        real=judge is not None and judge.real,
                        movant=r.movant,
                        granted=r.granted,
                        chance=r.chance,
                    )
                )
    return run


def cases_run(script: str, seed: int, until: int = UNTIL) -> CasesRun:
    from ptk.balance.funded import SCRIPTS as FUNDED
    from ptk.balance.game import start_game
    from ptk.balance.state_cache import fill_seats, loaded
    from ptk.balance.strategies import PLAYABLE

    data, balance = loaded()
    balance = _enable(balance)
    scripts = dict(PLAYABLE)
    scripts.update(FUNDED)
    g = start_game(data, balance, seed)
    play = scripts[script]
    while g.ym[0] <= until and not g.state.ended:
        fill_seats(g)
        play(g)
        g.turn()
    return read_cases(g.state, data, balance, script, seed)


def side_bias(rulings: Sequence[RulingRow]) -> list[tuple[str, int, float, float]]:
    """For real judges' rulings, by the movant's side: (side, rulings, granted minus expected
    over them, the z-score of that excess). A judge who favoured a side would show a positive
    excess for it and a negative one for the other; craft alone gives none."""
    out = []
    for side in ("claimant", "defendant"):
        rs = [r for r in rulings if r.real and r.movant == side]
        excess = sum(r.granted - r.chance for r in rs)
        var = sum(r.chance * (1.0 - r.chance) for r in rs)
        out.append(
            (side, len(rs), excess / len(rs) if rs else 0.0, excess / var**0.5 if var else 0.0)
        )
    return out


MAX_Z: Final = 3.0  # tunable-exempt: the side-bias check's limit, in standard errors


def report_rows(runs: Sequence[CasesRun]) -> list[Row]:
    """The balance summary's rows: T26 printed against its bands (approved by the product
    manager, 2026-12-13; judged from PT-M30b, which tunes them) and the side-bias check (gated:
    ADR PT-0013)."""
    from ptk.balance.report import Row

    if not runs:
        return []
    out = []
    for r in readings(runs):
        lo, hi = BANDS[r.label]
        fmt = "{:.1f}" if r.label in ("T26.time", "T26.length") else "{:.1%}"
        out.append(
            Row(
                r.label,
                f"PT-M30a (printed; PT-M30b judges): {r.text}",
                fmt.format(r.value),
                f"{fmt.format(lo)}-{fmt.format(hi)}",
                None,
            )
        )
    bias = side_bias([x for run in runs for x in run.rulings])
    ok = all(abs(z) <= MAX_Z for _, n, _, z in bias if n)
    text = "; ".join(f"{side} {n} rulings, excess {e:+.3f} (z {z:+.2f})" for side, n, e, z in bias)
    out.append(
        Row(
            "PT-M30a.judges",
            "real judges' rulings: granted minus expected by the movant's side",
            text,
            f"|z| <= {MAX_Z:.0f}",
            ok,
            gate=True,
        )
    )
    return out


@dataclass(frozen=True, slots=True)
class Reading:
    label: str
    value: float
    text: str


def _share(n: int, d: int) -> float:
    return n / d if d else float("nan")


def readings(runs: Sequence[CasesRun], recovery_bp: int = 6000) -> list[Reading]:
    rows = [r for run in runs for r in run.rows]
    closed = [r for r in rows if r.outcome != "open"]
    court = [r for r in closed if r.forum == "court" and r.outcome != "disqualified"]
    arb = [r for r in closed if r.forum == "arbitration" and r.outcome != "disqualified"]
    ruled = [r for r in court if r.outcome in ("won", "lost") and not r.trial]
    sj = [r for r in ruled if not r.dismissed]
    tried = [r for r in closed if r.trial]
    claimant_wins = [
        (r.outcome == "won") == (r.side == "claimant")
        for r in tried
        if r.outcome in ("won", "lost")
    ]
    months = [
        r.months_to_trial for r in rows if r.months_to_trial is not None and r.forum == "court"
    ]
    days = [r.days for r in rows if r.days is not None]
    err = [
        (recovery_bp if r.outcome == "won" else 0) <= (r.rejected_bp or 0)
        for r in tried
        if r.side == "claimant" and r.rejected_bp is not None
    ]
    funded = [r for r in closed if r.funded and r.outcome != "disqualified"]
    recovered = [
        r
        for r in funded
        if r.outcome == "won" or (r.outcome == "settled" and (r.settled_bp or 0) > 0)
    ]
    screened = [r.screened_ok for r in rows if r.screened_ok is not None]
    n = len(court)
    out = [
        Reading("T26.trial", _share(sum(r.trial for r in court), n), f"{n} court cases closed"),
        Reading(
            "T26.award", _share(sum(r.trial for r in arb), len(arb)), f"{len(arb)} arbitrations"
        ),
        Reading("T26.settled", _share(sum(r.outcome == "settled" for r in court), n), ""),
        Reading(
            "T26.dispositive",
            _share(len(ruled), n),
            f"summary judgment {len(sj)}, dismissed {len(ruled) - len(sj)}",
        ),
        Reading("T26.sj", _share(len(sj), n), ""),
        Reading(
            "T26.win",
            _share(sum(claimant_wins), len(claimant_wins)),
            f"{len(claimant_wins)} trials",
        ),
        Reading(
            "T26.time", statistics.median(months) if months else float("nan"), "months, median"
        ),
        Reading(
            "T26.length",
            statistics.median(days) if days else float("nan"),
            f"days, median; {_share(sum(d <= 10 for d in days), len(days)):.0%} within ten",
        ),
        Reading("T26.offer_error", _share(sum(err), len(err)), f"{len(err)} claimants' trials"),
        Reading("T26.funded", _share(len(recovered), len(funded)), f"{len(funded)} funded cases"),
        Reading("T26.accept", _share(sum(screened), len(screened)), f"{len(screened)} screened"),
    ]
    return out


def run_all(seeds: Sequence[int], scripts: Sequence[str], jobs: int, until: int) -> list[CasesRun]:
    plan = [(s, seed) for s in scripts for seed in seeds]
    if jobs <= 1:
        return [cases_run(s, seed, until) for s, seed in plan]
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(cases_run, *zip(*plan, strict=True), [until] * len(plan)))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ptk.balance.cases")
    parser.add_argument("--seeds", default="1-40")
    parser.add_argument("--scripts", default="steady")
    parser.add_argument("--until", type=int, default=UNTIL)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    runs = run_all(parse_seeds(args.seeds), args.scripts.split(","), args.jobs, args.until)
    for r in readings(runs):
        lo, hi = BANDS[r.label]
        fmt = "{:.1f}" if r.label in ("T26.time", "T26.length") else "{:.1%}"
        band = f"{fmt.format(lo)}-{fmt.format(hi)}"
        print(f"{r.label:16} {fmt.format(r.value):>8}  [{band}]  {r.text}")


if __name__ == "__main__":
    main()
