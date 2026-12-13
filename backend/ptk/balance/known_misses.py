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
    # PT-M18 sub-task 3 (2026-11-27): T3.revenue, T5.standard and T8.corporate pass on seeds 1-40
    # (nightly run 45952995537: $70.91M, 15.0%, -12.2%) and their rows are removed.
    # Recorded by Reece's decision on PT-M7 (via the product manager, 2026-11-21) and re-owned
    # by Reece's decisions on PT-M7b's targets (2026-11-22, docs/tasks/PT-M10-history-to-2025.md
    # sub-task 0): T2 moves to PT-M18; T3 lawyers and T4 steady to PT-M16 (reputation that
    # gates the card); T8 corporate's -9% is accepted as noise. PT-M10's readings are in its
    # brief's "Decisions made". PT-M7c (2026-11-23) removes T2 (steady 6, pyramid 4 on seeds 1-10)
    # and takes over T3.lawyers, T4.steady and T4.pyramid with its readings. Reece (2026-11-24,
    # after the client tiers): T1 (10/10) and T4.pyramid ($0.98M) pass and their rows go;
    # T3.lawyers, T3.revenue and T4.steady are PT-M18's with PT-M7c's readings. PT-M18
    # (decision 10, 2026-11-27): T2 passes on seeds 1-40 and its row goes; T4.steady's row
    # returns bounded at its 40-seed reading (decision 12). The product manager (2026-11-27):
    # T3.lawyers, T4.steady, T6.partners and T13 carried to v3 (PT-M23), each bounded at its
    # 40-seed reading. T14 (1.4951) keeps its row (decision 15). PT-M23 (the product manager,
    # 2026-12-05): every PT-M23 row re-owned by PT-M27 (phase 2 balance), and T20.2015 added;
    # T14 passes on seeds 1-40 (1.75) and its row goes.
    # PT-M27 (Reece, 2026-12-12): every row below re-owned by PT-M30b, phase 3's balance
    # milestone, at its bound; each read at its bound on 831ec12 (nightly 48919153390; T3.lawyers
    # 71.0, T4.steady $1.24M, T6.partners 0.0%, T13 20.4%, PT-M26.cash 0.77 against 0.74) and
    # PT-M14.fixed_fees 22 of 40 (tools/tech_readings.py --criterion3).
    KnownMiss(
        target="T3.lawyers",  # steady 100-250 lawyers in December 2015
        owner="PT-M30b",
        # score: minus the median lawyers; PT-M23 (the product manager, 2026-12-05): bounded at
        # PT-M23's 40-seed reading, 71.0
        worse_than=-71.0,
        reason="PT-M23 (the product manager, 2026-12-05: a row at 71.0): 71.0 on seeds 1-40 "
        "(main 73.5); steady's median read 66.5-79.5 across variants that barely touch it (the "
        "rivals' economics toggled, the crisis discount 1150-1300, a premium weight). "
        "PT-M18 (the product manager's decision, 2026-11-27: carried to v3): 73.5 on seeds "
        "1-40 (66.5 at PT-M18's baseline; revenue "
        "$70.6M is inside T3's band). Steady grows by its utilisation rule; growth to 100-250 "
        "is v3's (a follow-up in docs/tasks/PT-M18-v2-balance.md). Earlier: 60.0 on PT-M7c's "
        "client tiers (Reece, 2026-11-24)",
    ),
    KnownMiss(
        target="T4.steady",  # steady PEP $0.5-1.2M in 2015
        owner="PT-M30b",
        # score: median PEP in $M; PT-M30 (the product manager, 2026-12-13): bounded at the
        # 40-seed reading $1.33M on 460b2e6's nightly (49084542386), at its printed precision;
        # earlier PT-M23 (CLAUDE.md 12.5): $1.24M (1.24198 on the merge head's nightly, 47520914660)
        worse_than=1.335,
        reason="PT-M30 (the product manager, 2026-12-13): $1.33M with careers on (main $1.24M); "
        "alumni work moves seeds' paths, a mean +2.5% on seeds 1-12 by 2015; PT-M30b rebalances. "
        "PT-M23: $1.24M on seeds 1-40 with the crisis discount at 1300 (main $1.32M; "
        "1.24198 on the merge head). "
        "PT-M18 (the product manager's decision, 2026-11-27: carried to v3"
        "; T14 keeps its claim rate): seeds 1-40 $1.65M at baseline, "
        "$1.19M with steady at the dossier's 2.5 lawyers per equity partner (decision 10), "
        "$1.32M once risk.claims.from_error_bp 1070 brings T14 back to 1.50 (decision 11); "
        "no key holds both (decision 12)",
    ),
    KnownMiss(
        target="PT-M14.fixed_fees",  # ai-fixed earns more PEP 2026-2030 than ai-hourly, 70%
        owner="PT-M30b",
        # score: minus the share of seeds where ai-fixed wins; bounded at the 40-seed reading
        worse_than=-0.55,
        reason="PT-M23 (the product manager, 2026-12-05: bound at this branch's reading): 22 "
        "of seeds 1-40 on PT-M23, 23 on main (52353a9), 15 seeds flipping between them "
        "(tools/tech_readings.py --criterion3); PT-M18 read 24 (4d91fac); earlier 4/10 and "
        "9/30 with price acceptance at 110% (Reece's decision, 2026-11-23)",
    ),
    KnownMiss(
        target="T6.partners",  # steady's Sept 2006 class: 8-15% equity partners by Dec 2015
        owner="PT-M30b",
        # score: minus the share; PT-M18 (CLAUDE.md 12.5): bounded at the 40-seed reading, 0%
        worse_than=-0.0,
        reason="PT-M18 (the product manager's decision, 2026-11-27: carried to v3"
        "): 0.0% on seeds 1-40 (1.9% at the baseline). The class is 0-2 "
        "people a seed and almost all leave before year 8 (22% attrition leaves about 13%); "
        "admitting one partner every December changes nothing (decision 9)",
    ),
    KnownMiss(
        target="T13",  # partners lost within 24 months of a merger: 10-20% (PT-M13)
        owner="PT-M30b",
        # score: the median share lost; PT-M23 (CLAUDE.md 12.5): bounded at the 40-seed
        # reading, 20.4%
        worse_than=0.204,
        reason="PT-M23: 20.4% on seeds 1-40 (22 merged). PT-M20 (the product manager, "
        "2026-12-02): 25.0% on seeds 1-40 (23 merged, all "
        "domestic: the merger script keeps to the home region); main read 19.2% with 22 of its "
        "31 merges with Gulf firms (26 equity partners at closing against 53). Departures: the "
        "other side's clash 208 of 283, ordinary flight 68, subordinated 7, PEP fall 0; all "
        "poached by US firms; no European firm involved (docs/tasks/PT-M20-europe.md decision "
        "11). PT-M18 (the product manager's decision, 2026-11-27: carried to v3"
        "): 23.1% on seeds 1-40 (23 merged); with every integration "
        "effect at 0 it reads 21.7%, so the loss is partners' ordinary flight over 24 months, "
        "not the merger (flight_mult 0.8 -> 0.4: 23.3%). Earlier: 28.0% and 23.9% on PT-M12's "
        "branch (Reece, 2026-11-25)",
    ),
    # PT-M26 (the product manager, 2026-12-10, "C both"): funders lose money on PT-M12's
    # contingency yield (about 10-12% of WIP comes back as fees). PT-M26 caps each case's
    # advance loosely (finance.portfolio.budget_bp 3000); PT-M27 raises the yield and tightens
    # the cap. Each row is bounded at nightly run 48468700683 (fee6676, seeds 1-40), at the
    # printed precision of its reading (CLAUDE.md 12.5). PT-M27 (Reece, 2026-12-12): re-owned by
    # PT-M30b with the same bounds, read again on 831ec12 (nightly 48919153390).
    KnownMiss(
        target="T24.return",  # funders' realised return 50-100% on concluded deals
        owner="PT-M30b",
        # score: the gap below 50%; read -28% (so at most 0.785 at the printed precision)
        worse_than=0.785,
        reason="PT-M27 (Reece, 2026-12-12: known misses owned by PT-M30b; bounds unchanged, the "
        "nightly on 831ec12 read the same): no balance lever reaches the band, because the "
        "player's funded cases lose about 60% of the time while real funded claims succeed "
        "89-94% (dossier A s2.4); it needs a case-win mechanic (funders' selection or the "
        "firm's case strength), not a tuning. Seeds 1-40: settling every offer -15% / 46% / "
        "1.2 y, 10-30x mass-tort stakes -5% / 42% / 1.2 y, a merits screen -67% / 72% / 1.5 y"
        " (return / loss / duration). "
        "PT-M26 (the product manager, 2026-12-10): -28% on 28 concluded deals over "
        "seeds 1-40 (-77% on 8 seeds before the per-case cap); the cases' fees are PT-M12's "
        "contingency yield, PT-M27's to raise (docs/tasks/PT-M26-litigation-finance.md)",
    ),
    KnownMiss(
        target="T24.loss",  # funders' loss rate 10-20% of deployed
        owner="PT-M30b",
        # score: the gap above 20%; read 47% (at most 0.275)
        worse_than=0.275,
        reason="PT-M27 (Reece, 2026-12-12: known misses owned by PT-M30b; bounds unchanged, the "
        "nightly on 831ec12 read the same): no balance lever reaches the band, because the "
        "player's funded cases lose about 60% of the time while real funded claims succeed "
        "89-94% (dossier A s2.4); it needs a case-win mechanic (funders' selection or the "
        "firm's case strength), not a tuning. Seeds 1-40: settling every offer -15% / 46% / "
        "1.2 y, 10-30x mass-tort stakes -5% / 42% / 1.2 y, a merits screen -67% / 72% / 1.5 y"
        " (return / loss / duration). "
        "PT-M26 (the product manager, 2026-12-10): 47% of advances on concluded deals "
        "never repaid over seeds 1-40 (82% on 8 seeds before the per-case cap); lost cases and "
        "releases at PT-M12's win rates",
    ),
    KnownMiss(
        target="T24.duration",  # funding to resolution 2-4.5 years
        owner="PT-M30b",
        # score: the gap below 2 years; read a median 1.6 years (at most 0.45)
        worse_than=0.45,
        reason="PT-M27 (Reece, 2026-12-12: known misses owned by PT-M30b; bounds unchanged, the "
        "nightly on 831ec12 read the same): no balance lever reaches the band, because the "
        "player's funded cases lose about 60% of the time while real funded claims succeed "
        "89-94% (dossier A s2.4); it needs a case-win mechanic (funders' selection or the "
        "firm's case strength), not a tuning. Seeds 1-40: settling every offer -15% / 46% / "
        "1.2 y, 10-30x mass-tort stakes -5% / 42% / 1.2 y, a merits screen -67% / 72% / 1.5 y"
        " (return / loss / duration). "
        "PT-M26 (the product manager, 2026-12-10): a median 1.6 years over 301 portfolio "
        "cases on seeds 1-40; case length is PT-M3a's and PT-M12's, PT-M27's to tune",
    ),
    KnownMiss(
        target="PT-M26.cash",  # funded's cash smoother than mass-torts'
        owner="PT-M30b",
        # score: funded's volatility less mass-torts' (higher is worse); read 0.77 against 0.74
        # (at most 0.04 at the printed precision)
        worse_than=0.04,
        reason="PT-M26 (the product manager, 2026-12-10): funded 0.77 against mass-torts 0.74 "
        "over seeds 1-40; advances smooth WIP but the capped advance leaves most of it carried, "
        "so cash moves with the wins as before",
    ),
    KnownMiss(
        target="T25.partner.firm",  # partners leaving to another firm 55-75%
        owner="PT-M30b",
        # score: the share above the band; read 79.8% over seeds 1-40 (steady, 30 years; the
        # nightly on 460b2e6, at its printed precision)
        worse_than=0.7985,
        reason="PT-M30 (the product manager, 2026-12-13: the partner rows print as other "
        "systems' outcomes): partners leave for rivals through PT-M4's flight and PT-M5's "
        "approaches, which PT-M30 does not tune (CLAUDE.md s12 rule 6)",
    ),
    KnownMiss(
        target="T25.partner.retired",  # partners retiring 15-30%
        owner="PT-M30b",
        # score: minus the share below the band; read 7.9% over seeds 1-40 (at least 7.85%, at
        # the printed precision; the nightly on 460b2e6)
        worse_than=-0.0785,
        reason="PT-M30 (the product manager, 2026-12-13): the partnership's retirement ages "
        "(PT-M4) retire few partners within a 30-year firm founded by a young cohort",
    ),
    KnownMiss(
        target="T25.partner.out",  # partners leaving law 3-8%
        owner="PT-M30b",
        # score: minus the share below the band; read 2.2% over seeds 1-40 (at least 2.15%, at
        # the printed precision; the nightly on 460b2e6)
        worse_than=-0.0215,
        reason="PT-M30 (the product manager, 2026-12-13): partners leaving law come from "
        "PT-M4's flight, whose destinations are firms; the column follows T25.partner.firm",
    ),
    KnownMiss(
        target="T17",  # no strategy best on more than 24 of 40 seeds at year 30
        owner="PT-M30b",
        # score: the most wins over seeds; read steady 25 of 40 (0.625) on 460b2e6's nightly
        worse_than=0.625,
        reason="PT-M30 (the product manager, 2026-12-13): with careers on, steady best on 25 of "
        "seeds 1-40 at year 30 (main 23): alumni work compounds over three decades (steady's "
        "30-year firm 215 lawyers and $347M against main's 154 and $221M); PT-M30b rebalances "
        "growth with alumni work in place",
    ),
    KnownMiss(
        target="PT-M24.growth",  # capital grows faster than london-lift, 2013-2025
        owner="PT-M30b",
        # score: london-lift's median growth less capital's; read +504% against +422% on
        # 460b2e6's nightly (at most 0.83 at the printed precision)
        worse_than=0.83,
        reason="PT-M30 (the product manager, 2026-12-13): with careers on, london-lift grows "
        "+504% against main's +199% (capital +422%, main +332%), on the 27 seeds where capital "
        "converted; alumni work compounds for the office strategy most",
    ),
    KnownMiss(
        target="PT-M24.leavers",  # capital loses more equity partners than london-lift
        owner="PT-M30b",
        # score: london-lift's leaving rate less capital's; read 67.0% against 57.6% a year on
        # 460b2e6's nightly (at most 0.095 at the printed precision)
        worse_than=0.095,
        reason="PT-M30 (the product manager, 2026-12-13): with careers on, london-lift's partners "
        "leave at 67.0% a year against capital's 57.6% (main 60.5% and 63.1%); its larger firm "
        "loses more partners to rivals and posts",
    ),
    KnownMiss(
        target="PT-M26.cases",  # funded opens more contingency cases than mass-torts
        owner="PT-M30b",
        # score: mass-torts' median cases less funded's; read 7 against 7 on 460b2e6's nightly
        worse_than=0.0,
        reason="PT-M30 (the product manager, 2026-12-13): with careers on, funded and mass-torts "
        "each open a median 7 contingency cases 2014-2025 (main 6 and 4): alumni send both "
        "firms work",
    ),
    KnownMiss(
        target="T22.five_year",  # 30-70% below offer or gone five years after listing
        owner="PT-M30b",
        # score: how far the share lies outside its band; read 17 of 24 (70.8%) on 460b2e6's
        # nightly
        worse_than=0.0084,
        reason="PT-M30 (the product manager, 2026-12-13): with careers on, 17 of 24 listings are "
        "below their offer or gone five years on (main 16 of 25): the game's listings move with "
        "the firms' paths",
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
