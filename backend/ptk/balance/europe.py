"""PT-M20's Europe strategy (registered in `ptk.balance.strategies.VARIANTS` with one line).

`europe` plays steady and opens two European offices (the brief, sub-task 6):

- **Brussels, January 2008**, for competition work: a lateral group of EU competition lawyers
  (one partner with a book and two associates) in the EU institutions' jurisdiction (`eu`), so
  the office is staffed by EU-admitted lawyers from its first month and can lead EU-law matters;
- **Paris, January 2012**: a lateral group in M&A, steady's core practice, so the office
  cross-sells to the firm's corporate clients.

An office opens only in a month the bank is quiet (`moves.bank_quiet`: no warning from the bank
or the CFO for six months and cash above two months' costs, the gate PT-M12's specialist puts
on a lateral partner), from its year on: a sensible player does not open an office it cannot
fund. A month the rules refuse is retried the next. Each office then hires locally once its
lawyers are busy (a search in March and September), as PT-M11's London strategies do.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from ptk.balance import moves as mv
from ptk.balance.game import Game
from ptk.balance.seeds import at_most
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.recruitment.actions import OpenSearch

if TYPE_CHECKING:
    from ptk.balance.report import Row, RunResult


@dataclass(frozen=True, slots=True)
class Opening:
    city: str
    jurisdiction: str | None  # None: the city's default jurisdiction
    ym: tuple[int, int]  # the first month it may open
    practice: str  # the lateral group's practice
    partners: int
    associates: int
    seats: int


OPENINGS: Final[tuple[Opening, ...]] = (
    Opening("brussels", "eu", (2008, 1), "antitrust", 1, 2, 10),  # the brief: Brussels in 2008
    Opening("paris", None, (2012, 1), "corporate_ma", 1, 2, 10),  # the brief: Paris in 2012
)
BUSY_HOURS: Final = 140  # hours a month a lawyer of the office works before it hires (offices.py)
SEARCH_MONTHS: Final = (3, 9)  # the months an office's search may open


def _office_id(g: Game, city: str) -> int | None:
    o = next((o for o in g.state.geo.firm_offices(1) if o.city == city), None)
    return o.id if o is not None else None


def _open(g: Game, o: Opening) -> None:
    if g.ym < o.ym or _office_id(g, o.city) is not None or not mv.bank_quiet(g):
        return
    g.act(
        OpenOffice(
            actor_id=g.founder_id,
            city=o.city,
            seats=o.seats,
            how="lateral_group",
            practice=o.practice,
            partners=o.partners,
            associates=o.associates,
            jurisdiction=o.jurisdiction,
        )
    )


def _grow(g: Game, o: Opening) -> None:
    oid = _office_id(g, o.city)
    if oid is None or g.ym[1] not in SEARCH_MONTHS:
        return
    office = g.state.geo.office(oid)
    assert office is not None
    there = [p for p in g.lawyers() if p.city == o.city]
    if not there or len(there) >= office.seats:
        return
    hours: dict[int, int] = {}
    for r in g.state.market.hours:
        hours[r.person_id] = hours.get(r.person_id, 0) + r.tenths
    busy = sum(hours.get(p.id, 0) for p in there) / len(there) / 10
    if busy >= BUSY_HOURS:
        role = g.data.practice_role(o.practice).key
        g.act(OpenSearch(actor_id=g.founder_id, role=role, channel="recruiter", city=o.city))


def europe(g: Game) -> None:
    from ptk.balance.strategies import steady  # registered there (no import cycle)

    for o in OPENINGS:
        _open(g, o)  # before steady's moves spend the month's energy
        _grow(g, o)
    mv.keep_office_partners(g)  # PT-M23
    steady(g, prudent=True)  # PT-M23: no hiring on the revolver


EUROPE_VARIANTS: Final = {"europe": europe}


def europe_rows(results: Sequence[RunResult]) -> list[Row]:
    """PT-M20's readings (the balance report, `ptk.balance.report.evaluate`): T2 with `europe`
    in the field (no strategy best on more than T2's share of seeds, a gate as T2 is), and
    `europe` against steady (survival to December 2015 and 2015 revenue, printed)."""
    from ptk.balance import report as rp  # the report imports the strategies (no import cycle)
    from ptk.balance.strategies import STRATEGIES

    runs = rp._runs(results, "europe")
    if not runs:
        return []
    steady = rp._runs(results, "steady")
    field = [
        r
        for r in results
        if r.difficulty == "standard" and (r.strategy in STRATEGIES or r.strategy == "europe")
    ]
    wins: Counter[str] = Counter()
    for seed in sorted({r.seed for r in field}):
        ranked = sorted((r for r in field if r.seed == seed), key=lambda r: -r.score)
        if len(ranked) > 1 and ranked[0].score > ranked[1].score:
            wins[ranked[0].strategy] += 1
    seeds = len({r.seed for r in field})
    limit = at_most(rp.T2_SHARE, seeds)
    year = rp.FINAL_YEAR
    return [
        rp.Row(
            "T2.europe",
            "T2 with europe in the field (wins)",
            ", ".join(f"{s} {k}" for s, k in wins.most_common()) or "-",
            f"<= {limit}/{seeds} each",
            max(wins.values(), default=0) <= limit,
            gate=True,
        ),
        rp.Row(
            "PT-M20.europe",
            f"europe vs steady: alive Dec {year}, {year} revenue (medians)",
            (
                f"{sum(not r.dissolved for r in runs)}/{len(runs)}"
                f" / {rp._m(rp._med(r.year_revenue(year) for r in runs))} vs "
                f"{sum(not r.dissolved for r in steady)}/{len(steady)}"
                f" / {rp._m(rp._med(r.year_revenue(year) for r in steady))}"
            ),
            "printed (two European offices against none)",
            None,
        ),
    ]
