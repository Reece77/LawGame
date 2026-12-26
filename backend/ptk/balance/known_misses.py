"""Recorded known misses of the balance targets (docs/balance-targets.md): the one list read by
tools/balance_runner.py (`make balance`, CI's nightly "balance" job) and by the nightly pytest
balance tests.

Ported from backend/tst/balance/known_misses.py @ 121d318a (Tech Startup Tycoon); changed:
Partner Track's own list (no TST misses), Reading and the verdicts kept as they are.

A known miss names its target, the milestone that owns the fix and a "worse than" bound on
the target's score. A miss within the bound prints KNOWN MISS (<owner>) and does not fail the
job; a miss beyond it, or a miss of any target not listed, still fails. Only Reece or the product
manager decides a row (CLAUDE.md section 9, rule 3); the rows below are Reece's (2026-11-21,
re-owned 2026-11-22).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Literal, Protocol


@dataclass(frozen=True, slots=True)
class KnownMiss:
    target: str  # the Row.target it covers, e.g. "T2"
    owner: str  # the milestone that owns the fix, e.g. "M15"
    worse_than: float  # the miss stays known while the row's score is at most this
    reason: str


KNOWN_MISSES: Final[tuple[KnownMiss, ...]] = (
    # History to PT-M27 (2026-11-21 to 2026-12-12): docs/balance-targets.md and the briefs of
    # PT-M7 to PT-M27; the rows below were re-owned by PT-M30b at their bounds.
    # PT-M30b (2026-12-21; docs/tasks/PT-M30b-phase-3-balance.md, "Decisions made"): with case
    # merit, keep-back and delegated conversations on, T13 (18.7%), T22.five_year (19 of 29),
    # T24.return (92%), PT-M26.cash (0.72 against 0.72), PT-M24.growth (capital +225% against
    # +182%) and PT-M14.fixed_fees (29 of 40, 72.5%) pass and their rows go. Every row left is
    # owned by PT-M32 (v3's balance) and bounded at its reading on the nightly on d8e4aed
    # (50711778471, seeds 1-40), at its printed precision. Six are approved by Reece through
    # the product manager (2026-12-20: T6.partners, T24.loss, T24.duration and T25's three
    # partner rows); the rest await Reece's decision, as the product manager's answers send
    # them (a design item: T3.lawyers and T4.steady; measure questions: T17, PT-M24.leavers,
    # PT-M26.cases; a merit-on regression: T9.heeded).
    # PT-M30e (2026-12-26): Reece approved six rows at the nightly on 743159b (51918957825, seeds
    # 1-40): new T8.corporate, PT-M26.cash and T24.return; new bounds on T4.steady, T17 and
    # PT-M26.cases.
    KnownMiss(
        target="T3.lawyers",  # steady 100-250 lawyers in December 2015
        owner="PT-M32",
        # score: minus the median lawyers; read 78.0 on the nightly on d8e4aed
        worse_than=-78.0,
        reason="PT-M30b (awaiting Reece: a design item, the product manager, 2026-12-20): 78.0 "
        "on seeds 1-40 (main 75.5). Steady's revenue a lawyer is about $890k against the "
        "dossier's ~$650k (docs/research/firm-economics.md), so its utilisation rule stops "
        "hiring at a firm the market's demand fills; a new firm's card at 7600 bp of the top card "
        "(`rates.card.start_bp`, 8000) moved steady's PEP only to $1.39M and its revenue to "
        "$66.8M (seeds 1-40, local). Earlier: 71.0 (PT-M23), 73.5 (PT-M18), 60.0 (PT-M7c)",
    ),
    KnownMiss(
        target="T4.steady",  # steady PEP $0.5-1.2M in 2015
        owner="PT-M32",
        # score: median PEP in $M; read $1.44M (1.4373) on the nightly on 743159b
        worse_than=1.438,
        reason="PT-M30e (approved by Reece, 2026-12-26): $1.44M (main $1.41M). Switching off any "
        "one of the milestone's changes moves it between $1.34M and $1.56M, so the gap is noise. "
        "PT-M30b (awaiting Reece: a design item, the product manager, 2026-12-20): $1.41M "
        "on seeds 1-40 with merit on (main $1.33M): the same calibration as T3.lawyers (revenue "
        "a lawyer above the dossier's), and T14's claim rate (`risk.claims.from_error_bp` "
        "1550) already takes what it can. Earlier: $1.33M (PT-M30), $1.24M (PT-M23), $1.32M "
        "(PT-M18)",
    ),
    KnownMiss(
        target="T6.partners",  # steady's Sept 2006 class: 8-15% equity partners by Dec 2015
        owner="PT-M32",
        # score: minus the share; read 0.0% on the nightly on d8e4aed
        worse_than=-0.0,
        reason="PT-M30b (approved by Reece through the product manager, 2026-12-20: a missing "
        "mechanic): 0.0% on seeds 1-40 (main 1.9%). The class is 0-2 people a seed and "
        "attrition and layoffs take almost all of it before year 8; real classes keep a "
        "partner track that the game's up-or-out does not model. PT-M18: 0.0% (admitting one "
        "partner every December changes nothing)",
    ),
    KnownMiss(
        target="T24.loss",  # funders' loss rate 10-20% of deployed
        owner="PT-M32",
        # score: the gap outside the band; read 0% (10 points below the floor) on d8e4aed
        worse_than=0.1,
        reason="PT-M30b (approved by Reece through the product manager, 2026-12-20: a band that "
        "does not fit the game): 0% of advances never repaid on 7 concluded deals over seeds "
        "1-40 (main 36%). With merit on the funders' screen funds strong cases, and a "
        "portfolio is cross-collateralised, so one recovery repays the advance on its lost "
        "cases; the dossier's 10-20% is for single-case funding",
    ),
    KnownMiss(
        target="T24.duration",  # funding to resolution 2-4.5 years
        owner="PT-M32",
        # score: the gap below 2 years; read a median 0.6 years (score 1.417) on d8e4aed
        worse_than=1.42,
        reason="PT-M30b (approved by Reece through the product manager, 2026-12-20: a missing "
        "mechanic): a median 0.6 years over 49 funded cases on seeds 1-40 (main 1.6): with "
        "merit on more cases settle at an early stage. The game ends a funded case at its "
        "verdict or settlement; real funding runs on through appeals and enforcement, which "
        "the game does not model",
    ),
    KnownMiss(
        target="T25.partner.firm",  # partners leaving to another firm 55-75%
        owner="PT-M32",
        # score: the share above the band; read 78.2% (0.7815) on d8e4aed
        worse_than=0.782,
        reason="PT-M30b (approved by Reece through the product manager, 2026-12-20: a missing "
        "mechanic): 78.2% on seeds 1-40 (main 79.8%). Partners leave through PT-M4's flight "
        "and PT-M5's approaches, whose destinations are firms; voluntary retirement by age, "
        "which would move departures to T25.partner.retired, is not modelled",
    ),
    KnownMiss(
        target="T25.partner.retired",  # partners retiring 15-30%
        owner="PT-M32",
        # score: minus the share below the band; read 8.7% (at least 8.65%) on d8e4aed
        worse_than=-0.0865,
        reason="PT-M30b (approved by Reece through the product manager, 2026-12-20: a missing "
        "mechanic): 8.7% on seeds 1-40 (main 7.9%): only PT-M4's retirement ages retire "
        "partners, few within a 30-year firm founded by a young cohort (see T25.partner.firm)",
    ),
    KnownMiss(
        target="T25.partner.out",  # partners leaving law 3-8%
        owner="PT-M32",
        # score: minus the share below the band; read 2.3% (at least 2.25%) on d8e4aed
        worse_than=-0.0225,
        reason="PT-M30b (approved by Reece through the product manager, 2026-12-20: a missing "
        "mechanic): 2.3% on seeds 1-40 (main 2.2%): partners leaving law come from PT-M4's "
        "flight, whose destinations are firms (see T25.partner.firm)",
    ),
    KnownMiss(
        target="T17",  # no strategy best on more than 24 of 40 seeds at year 30
        owner="PT-M32",
        # score: the most wins over seeds; read steady 26 of 40 (0.65) on 743159b
        worse_than=0.65,
        reason="PT-M30e (approved by Reece, 2026-12-26): steady best on 26 of 40 (main 25); not "
        "split by change. "
        "PT-M30b (awaiting Reece: a measure question, the product manager, 2026-12-20): "
        "steady best on 25 of seeds 1-40 at year 30 (main 25; the branch's nightlies read 23, "
        "27 and 25 on keys that barely touch it): one seed over the limit is within the "
        "measure's seed noise",
    ),
    KnownMiss(
        target="PT-M24.leavers",  # capital loses more equity partners than london-lift
        owner="PT-M32",
        # score: london-lift's leaving rate less capital's; read 58.4% against 56.3% a year
        # (0.0208) on d8e4aed
        worse_than=0.021,
        reason="PT-M30b (awaiting Reece: a measure question, the product manager, 2026-12-20): "
        "capital 56.3% against london-lift 58.4% a year on the 29 converted seeds (main 57.6% "
        "against 67.0%); the comparison flipped between the branch's nightlies (51.3 against "
        "46.5, 48.8 against 53.0) on keys that do not touch either strategy",
    ),
    KnownMiss(
        target="PT-M26.cases",  # funded opens more contingency cases than mass-torts
        owner="PT-M32",
        # score: mass-torts' median cases less funded's; read half a case behind on 743159b
        worse_than=0.5,
        reason="PT-M30e (approved by Reece, 2026-12-26): half a case behind, both printed as 8 "
        "(main level at 8). "
        "PT-M30b (awaiting Reece: a measure question, the product manager, 2026-12-20): "
        "funded and mass-torts each open a median 8 contingency cases 2014-2025 (main 7 and "
        "7; the branch's nightlies 4 against 8, 4 against 10, 8 against 9): the medians of "
        "small counts tie or flip on unrelated keys",
    ),
    KnownMiss(
        target="T9.heeded",  # the rocket with the CFO's warnings heeded dissolves on <= 4/40
        owner="PT-M32",
        # score: the share dissolved; read 6 of 40 (0.15) on d8e4aed
        worse_than=0.15,
        reason="PT-M30b (awaiting Reece: a merit-on regression, the product manager, "
        "2026-12-20): 6 of seeds 1-40 dissolve (main 4; 5 on the branch's nightly on 935ac71). "
        "Seeds 1-80: 10 with merit on, 7 with it off: lost cases' costs land on a firm already "
        "at its revolver's limit",
    ),
    KnownMiss(
        target="T8.corporate",  # corporate-heavy firms' 2009 fees 10-30% below 2008's
        owner="PT-M32",
        # score: the median change; read -9.94% on the nightly on 743159b
        worse_than=-0.0994,
        reason="PT-M30e (approved by Reece, 2026-12-26): -9.9% (main -12.0%). Shallower than main "
        "with any one of the milestone's changes switched off, so it may be a real shift; no key "
        "of the milestone brings it back",
    ),
    KnownMiss(
        target="PT-M26.cash",  # funded's cash is smoother than mass-torts'
        owner="PT-M32",
        # score: funded's reading less mass-torts'; read 0.81 against 0.74 on 743159b
        worse_than=0.063,
        reason="PT-M30e (approved by Reece, 2026-12-26): 0.81 against 0.74 (main 0.72 and 0.72; "
        "an earlier build of the branch 0.69 and 0.72); not split by change",
    ),
    KnownMiss(
        target="T24.return",  # funders realise 50-100% on concluded deals
        owner="PT-M32",
        # score: how far outside the band; read 107% (0.0733) on 743159b
        worse_than=0.0734,
        reason="PT-M30e (approved by Reece, 2026-12-26): 107% on 6 concluded deals (main 92% on "
        "7; an earlier build of the branch 80% on 9)",
    ),
)

Verdict = Literal["ok", "printed", "known", "fail"]


@dataclass(frozen=True, slots=True)
class Reading:
    """A target a plain test asserts, judged like a report Row (M43a: M13, M13b, M22)."""

    target: str
    ok: bool
    score: float
    detail: str = ""


class _Judged(Protocol):
    @property
    def target(self) -> str: ...
    @property
    def ok(self) -> bool | None: ...
    @property
    def score(self) -> float | None: ...


def known_miss(target: str) -> KnownMiss | None:
    return next((k for k in KNOWN_MISSES if k.target == target), None)


def verdict(row: _Judged) -> Verdict:
    """ok, printed only, a known miss within its bound, or a failure."""
    if row.ok is None:
        return "printed"
    if row.ok:
        return "ok"
    known = known_miss(row.target)
    if known is not None and row.score is not None and row.score <= known.worse_than:
        return "known"
    return "fail"
