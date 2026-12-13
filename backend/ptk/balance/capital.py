"""PT-M24's balance module (sub-task 6): the `capital` strategies and their readings.

**`capital`** plays PT-M11's `london-lift` (steady with a London office lifted in 2007) and, in
January 2014, proposes to convert the London office into an England and Wales ABS (the SRA
licensed ABSs from October 2011); once the entity is active, from January 2017, it proposes to
list a quarter of it (the free float's middle, dossier B) and declines every private-equity
offer. **`capital-pe`** converts the same way but never lists: from January 2026 it accepts
the first private-equity stake offered (the brief's "or taking private equity in 2026").
When a conversion or deal vote opens, the founder canvasses every other equity partner
(PT-M4's lobbying); for five years after outside money comes in, both spend it on a lateral
partner with a book each spring and autumn. Both are played to December 2034 against
`steady-30y`'s script (`london-lift`), seeds 1-40.

Readings (`capital_run` per seed; `report(...)` over seeds; the gate in
`tests/balance/test_pt_m24.py`, nightly):

- **The trade:** the brief's criterion, on the seeds where `capital` converted (paired with
  `london-lift` on the same seeds; ADR PT-0026 23): `capital` grows faster than its base (the
  founder firm's revenue growth 2013-2025, the median) but loses more equity partners (leavers
  2014-2025 over partner-years, pooled); and over all seeds it is the better of the two by the
  founding partner's earnings 2005-2034 (T17's score) on no more than 60% of them (T2's share).
- **T22** (`docs/balance-targets.md`, 2026-12-08): every game listing's market value at the
  offer between 1.3x and 3.0x trailing revenue and 7x and 18x trailing profit; and, history
  plus game, 30-70% of listed firms below their offer price, delisted or insolvent five years
  after listing.

Printed by `uv run python -m ptk.balance.capital --seeds 1-40 --jobs 8`.
"""

from __future__ import annotations

import argparse
import statistics
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from dataclasses import fields as dc_fields
from typing import Any, Final

from ptk.balance import moves as mv
from ptk.balance.game import Game
from ptk.balance.gulf import parse_seeds
from ptk.balance.offices import CITY, OfficeGame, london_lift
from ptk.sim.capital.conversion import ProposeConversion
from ptk.sim.capital.deals import AnswerOffer, ListShares
from ptk.sim.capital.models import Entity
from ptk.sim.partnership.actions import Lobby

CONVERT_YM: Final = (2014, 1)  # the brief: the London entity becomes an ABS in 2014
LIST_YM: Final = (2017, 1)  # ... and lists in 2017
PE_YM: Final = (2026, 1)  # ... or takes private equity in 2026
FLOAT_BP: Final = 2_500  # a quarter of the enlarged register (dossier B: 26-52% floats)
BAR: Final = "ew"
UNTIL: Final = 2034
GROWTH_YEARS: Final = (2013, 2025)
LEAVER_YEARS: Final = (2014, 2025)
BEST_SHARE: Final = 0.6  # tunable-exempt: the brief's "best on no more than 60% of seeds" (T2)
REVENUE_BAND: Final = (1.3, 3.0)  # tunable-exempt: T22 (docs/balance-targets.md)
EARNINGS_BAND: Final = (7.0, 18.0)  # tunable-exempt: T22
FIVE_YEAR_BAND: Final = (0.30, 0.70)  # tunable-exempt: T22
MONTHS: Final = 12  # tunable-exempt: months in a year
DEPLOY_MONTHS: Final = 60  # the raise is spent on lateral books for five years after it ...
DEPLOY_IN: Final = (4, 5, 6, 10, 11, 12)  # ... a search each spring and autumn (a step a month)


def _entity(g: Game) -> Entity | None:
    return next(iter(g.state.capital.of_firm(g.state.player.id)), None)


def _convert(g: Game) -> None:
    if g.ym < CONVERT_YM or _entity(g) is not None:
        return
    if not any(o.city == CITY for o in g.state.geo.firm_offices(g.state.player.id)):
        return
    fp = g.state.partnership.of(g.state.player.id)
    if fp is not None and any(v.kind == "conversion" and v.status == "open" for v in fp.votes):
        return
    # a January proposal (a failed vote is tried again the next January)
    if g.ym[1] == 1 and g.act(ProposeConversion(actor_id=g.founder_id, route="abs", bar=BAR)):
        _canvass(g)


def _canvass(g: Game) -> None:
    """The founder speaks to every other equity partner before the vote (PT-M4's lobbying),
    as a player would before a vote that changes the firm (and as m13's and m24's e2e do)."""
    fp = g.state.partnership.of(g.state.player.id)
    if fp is None:
        return
    for p in fp.equity_partners:
        if p.person_id != g.founder_id:
            g.act(Lobby(actor_id=g.founder_id, person_id=p.person_id))


def _list(g: Game, e: Entity) -> None:
    if g.ym < LIST_YM or e.listed_turn is not None or not e.active or g.ym[1] != 1:
        return
    fp = g.state.partnership.of(g.state.player.id)
    if fp is not None and any(v.kind == "investment" and v.status == "open" for v in fp.votes):
        return
    if g.act(ListShares(actor_id=g.founder_id, entity_id=e.id, float_bp=FLOAT_BP)):
        _canvass(g)


def _raised_turn(g: Game, e: Entity) -> int | None:
    turns = [inv.invested_turn for inv in g.state.capital.investors_in(e.id)]
    if e.listed_turn is not None:
        turns.append(e.listed_turn)
    return min(turns) if turns else None


def _deploy(g: Game, e: Entity) -> None:
    """Outside money buys growth: for five years after it comes in, a lateral partner with a
    book each spring and autumn while the bank is quiet (the brief: "takes investors' money to
    grow, hire and buy"). `london-lift` hires only on 80% utilisation and its own cash."""
    from ptk.balance.strategies import _busiest

    since = _raised_turn(g, e)
    if since is None or g.state.turn - since > DEPLOY_MONTHS or g.ym[1] not in DEPLOY_IN:
        return
    held = mv.practices_held(g)
    if held and mv.bank_quiet(g):
        mv.lateral_partner(g, _busiest(g, held)[-1], mv.LateralRule(min_book_cents=100_000_000))


def _answer(g: Game, accept: bool) -> None:
    for o in g.state.capital.offers:
        if o.kind == "stake":
            if g.act(AnswerOffer(actor_id=g.founder_id, offer_id=o.id, accept=accept)) and accept:
                _canvass(g)
            return


def capital(g: Game) -> None:
    _convert(g)
    e = _entity(g)
    if e is not None:
        _list(g, e)
        _answer(g, accept=False)
        _deploy(g, e)
    london_lift(g)


def capital_pe(g: Game) -> None:
    _convert(g)
    e = _entity(g)
    if e is not None and e.active:
        _answer(g, accept=g.ym >= PE_YM and not g.state.capital.investors_in(e.id))
        _deploy(g, e)
    london_lift(g)


CAPITAL_VARIANTS: Final[dict[str, Callable[[Game], None]]] = {
    "capital": capital,
    "capital-pe": capital_pe,
}
SCRIPTS: Final[dict[str, Callable[[Game], None]]] = {
    "london-lift": london_lift,
    **CAPITAL_VARIANTS,
}


@dataclass(frozen=True, slots=True)
class Listing:
    """A game listing as T22 reads it (market value at the offer over trailing results)."""

    listed_ym: tuple[int, int]
    revenue_multiple: float | None
    earnings_multiple: float | None
    offer_cents: int
    prices: tuple[tuple[tuple[int, int], int], ...] = ()  # (ym, December price), yearly
    delisted_ym: tuple[int, int] | None = None

    def five_year(self) -> str:
        """ "above", "below" or "insolvent" five years on, or "" if not yet five years."""
        five = (self.listed_ym[0] + 5, self.listed_ym[1])
        if self.delisted_ym is not None and self.delisted_ym <= five:
            return "below"  # taken private or delisted inside five years: below the offer (C4)
        price = next((p for ym, p in reversed(self.prices) if ym <= five), None)
        if price is None or (self.prices and self.prices[-1][0] < (five[0], 12)):
            return ""
        return "below" if price < self.offer_cents else "above"


@dataclass(slots=True)
class CapitalRun:
    script: str
    seed: int
    revenue: dict[int, int] = field(default_factory=dict)  # year -> fees
    leavers: dict[int, int] = field(default_factory=dict)  # year -> equity partners gone
    partner_months: dict[int, int] = field(default_factory=dict)  # year -> equity partners x months
    founder_comp: int = 0  # T17's score: the founding partner's allocations 2005-2034
    converted_ym: tuple[int, int] | None = None
    invested_ym: tuple[int, int] | None = None
    listing: Listing | None = None
    dissolved: tuple[int, int] | None = None

    def growth(self) -> float | None:
        a, b = (self.revenue.get(y, 0) for y in GROWTH_YEARS)
        alive = self.dissolved is None or self.dissolved > (GROWTH_YEARS[1], MONTHS)
        return b / a - 1 if a > 0 and alive else None

    def leavers_in(self, years: tuple[int, int] = LEAVER_YEARS) -> int:
        return sum(n for y, n in self.leavers.items() if years[0] <= y <= years[1])

    def leaver_rate(self, years: tuple[int, int] = LEAVER_YEARS) -> float | None:
        """Equity partners gone a partner-year: leavers over the years' partner-months x 12."""
        months = sum(n for y, n in self.partner_months.items() if years[0] <= y <= years[1])
        return self.leavers_in(years) * MONTHS / months if months else None


def _equity(g: Game) -> set[int]:
    fp = g.state.partnership.of(g.state.player.id)
    return {p.person_id for p in fp.equity_partners} if fp is not None else set()


def capital_run(script: str, seed: int, until: int = UNTIL) -> CapitalRun:
    """Play a script on a seed to December of `until` and read what the gate and T22 need."""
    from ptk.balance.game import start_game
    from ptk.balance.state_cache import fill_seats, loaded

    data, balance = loaded()
    base = start_game(data, balance, seed)
    g = OfficeGame(**{f.name: getattr(base, f.name) for f in dc_fields(Game)})
    run = CapitalRun(script, seed)
    play = SCRIPTS[script]
    listing: Listing | None = None
    seen: set[int] = set()  # equity partners at some month end, still on the books
    while g.ym[0] <= until and not g.state.ended:
        fill_seats(g)
        play(g)
        equity = _equity(g)
        seen |= equity
        ym = g.ym
        run.partner_months[ym[0]] = run.partner_months.get(ym[0], 0) + len(equity)
        g.turn()
        g.entries = []
        m = g.months[-1]
        run.revenue[ym[0]] = run.revenue.get(ym[0], 0) + m.revenue_cents
        run.founder_comp += m.founder_comp_cents
        staff = set(g.state.staff_ids(g.state.player.id))
        left = {pid for pid in seen if pid not in staff}  # off the books (notice served)
        seen -= left
        gone = len(left)
        if gone:
            run.leavers[ym[0]] = run.leavers.get(ym[0], 0) + gone
        e = _entity(g)
        if e is None:
            continue
        if run.converted_ym is None and e.active:
            run.converted_ym = ym
        if run.invested_ym is None and g.state.capital.investors_in(e.id):
            run.invested_ym = ym
        if listing is None and e.quote is not None:
            listing = _listing(e, ym)
        if listing is not None:
            listing = _priced(listing, e, ym)
    run.listing = listing
    run.dissolved = g.ym if g.state.ended else None
    return run


def _listing(e: Entity, ym: tuple[int, int]) -> Listing:
    assert e.quote is not None
    cap = e.quote.listing_price_cents * e.quote.shares
    # the twelve months before the offer: the listing month carries its own fees
    revenue = sum(e.revenue[-MONTHS - 1 : -1])
    profit = sum(e.profit[-MONTHS - 1 : -1])
    return Listing(
        listed_ym=ym,
        revenue_multiple=round(cap / revenue, 2) if revenue > 0 else None,
        earnings_multiple=round(cap / profit, 2) if profit > 0 else None,
        offer_cents=e.quote.listing_price_cents,
    )


def _priced(listing: Listing, e: Entity, ym: tuple[int, int]) -> Listing:
    from dataclasses import replace

    if listing.delisted_ym is not None:
        return listing
    if e.quote is None or e.delisted_turn is not None:
        return replace(listing, delisted_ym=ym)
    if ym[1] == MONTHS:
        return replace(listing, prices=(*listing.prices, (ym, e.quote.price_cents)))
    return listing


@dataclass(frozen=True, slots=True)
class Reading:
    label: str
    value: str
    band: str
    ok: bool | None  # None: printed only
    # a known miss's bound reads this (higher is worse; known_misses.py; PT-M30): how far the
    # reading falls short of its gate
    score: float | None = None


def _med(xs: Sequence[float]) -> float:
    return statistics.median(xs) if xs else float("nan")


def readings(runs: Sequence[CapitalRun]) -> list[Reading]:
    """The trade and T22 over the seeds played (needs `london-lift` and `capital` runs)."""
    from ptk.balance.state_cache import loaded
    from ptk.sim.capital.history import five_year_share, history

    by: dict[str, dict[int, CapitalRun]] = {}
    for r in runs:
        by.setdefault(r.script, {})[r.seed] = r
    base, cap = by.get("london-lift", {}), by.get("capital", {})
    seeds = sorted(set(base) & set(cap))
    out: list[Reading] = []
    if seeds:
        # the trade is read where outside capital came in: seeds on which `capital` converted,
        # against `london-lift` on the same seeds (ADR PT-0026 23); all seeds are printed too
        conv = [s for s in seeds if cap[s].converted_ym is not None]
        bg = [g for s in conv if (g := base[s].growth()) is not None]
        cg = [g for s in conv if (g := cap[s].growth()) is not None]
        bg_all = [g for s in seeds if (g := base[s].growth()) is not None]
        cg_all = [g for s in seeds if (g := cap[s].growth()) is not None]
        bl, cl = _pooled_rate([base[s] for s in conv]), _pooled_rate([cap[s] for s in conv])
        wins = sum(1 for s in seeds if cap[s].founder_comp > base[s].founder_comp)
        limit = int(BEST_SHARE * len(seeds))
        out += [
            Reading(
                "PT-M24.growth",
                f"capital {_med(cg):+.0%} vs london-lift {_med(bg):+.0%} (median revenue growth "
                f"{GROWTH_YEARS[0]}-{GROWTH_YEARS[1]}, the {len(conv)} seeds where capital "
                f"converted; all {len(seeds)}: {_med(cg_all):+.0%} vs {_med(bg_all):+.0%})",
                "capital faster",
                bool(cg) and bool(bg) and _med(cg) > _med(bg),
                _med(bg) - _med(cg) if cg and bg else None,
            ),
            Reading(
                "PT-M24.leavers",
                f"capital {_fmt_rate(cl)} vs london-lift {_fmt_rate(bl)} a year (equity partners "
                f"gone {LEAVER_YEARS[0]}-{LEAVER_YEARS[1]} over partner-years, pooled over the "
                f"{len(conv)} seeds where capital converted)",
                "capital more",
                cl is not None and bl is not None and cl > bl,
                bl - cl if cl is not None and bl is not None else None,
            ),
            Reading(
                "PT-M24.best",
                f"capital best on {wins}/{len(seeds)} (founding partner's earnings 2005-{UNTIL})",
                f"<= {limit}/{len(seeds)}",
                wins <= limit,
            ),
        ]
    listings = [r.listing for r in runs if r.listing is not None]
    rev = [x.revenue_multiple for x in listings if x.revenue_multiple is not None]
    earn = [x.earnings_multiple for x in listings if x.earnings_multiple is not None]
    data, balance = loaded()
    views, _ = history(data, balance.capital.history, 1, (UNTIL, 12))
    hist_below, hist_judged = five_year_share(views)
    fives = [f for x in listings if (f := x.five_year())]
    below = hist_below + sum(1 for f in fives if f != "above")
    judged = hist_judged + len(fives)
    if listings:
        out += [
            Reading(
                "T22.revenue",
                f"{len(rev)} listings: {min(rev, default=0):.2f}-{max(rev, default=0):.2f}x "
                f"(median {_med(rev):.2f}x)",
                f"{REVENUE_BAND[0]}-{REVENUE_BAND[1]}x each",
                bool(rev) and all(REVENUE_BAND[0] <= m <= REVENUE_BAND[1] for m in rev),
            ),
            Reading(
                "T22.earnings",
                f"{len(earn)} listings: {min(earn, default=0):.1f}-{max(earn, default=0):.1f}x "
                f"(median {_med(earn):.1f}x)",
                f"{EARNINGS_BAND[0]:.0f}-{EARNINGS_BAND[1]:.0f}x each",
                bool(earn) and all(EARNINGS_BAND[0] <= m <= EARNINGS_BAND[1] for m in earn),
            ),
        ]
    share = below / judged if judged else float("nan")
    out.append(
        Reading(
            "T22.five_year",
            f"{below}/{judged} = {share:.0%} below offer or gone five years on (history "
            f"{hist_below}/{hist_judged}, game {below - hist_below}/{len(fives)})",
            f"{FIVE_YEAR_BAND[0]:.0%}-{FIVE_YEAR_BAND[1]:.0%}",
            bool(judged) and FIVE_YEAR_BAND[0] <= share <= FIVE_YEAR_BAND[1],
            max(FIVE_YEAR_BAND[0] - share, share - FIVE_YEAR_BAND[1], 0.0) if judged else None,
        )
    )
    pe = by.get("capital-pe", {})
    if pe:
        took = sum(1 for r in pe.values() if r.invested_ym is not None)
        out.append(
            Reading(
                "PT-M24.pe",
                f"capital-pe took a stake on {took}/{len(pe)} seeds; growth "
                f"{_med([g for r in pe.values() if (g := r.growth()) is not None]):+.0%}",
                "printed",
                None,
            )
        )
    return out


def _pooled_rate(runs: Sequence[CapitalRun], years: tuple[int, int] = LEAVER_YEARS) -> float | None:
    """Leavers over partner-years, summed over the runs (big firms weigh as they are)."""
    gone = sum(r.leavers_in(years) for r in runs)
    months = sum(n for r in runs for y, n in r.partner_months.items() if years[0] <= y <= years[1])
    return gone * MONTHS / months if months else None


def _fmt_rate(x: float | None) -> str:
    return "-" if x is None else f"{x:.1%}"


def run_all(
    seeds: Sequence[int], scripts: Sequence[str] = tuple(SCRIPTS), jobs: int = 1
) -> list[CapitalRun]:
    plan = [(s, seed) for s in scripts for seed in seeds]
    if jobs <= 1:
        return [capital_run(s, seed) for s, seed in plan]
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(capital_run, *zip(*plan, strict=True)))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ptk.balance.capital")
    parser.add_argument("--seeds", default="1-40")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    runs = run_all(parse_seeds(args.seeds), jobs=args.jobs)
    for r in readings(runs):
        mark = "-" if r.ok is None else ("PASS" if r.ok else "MISS")
        print(f"{mark:5} {r.label:18} {r.value}  [{r.band}]")


if __name__ == "__main__":
    main()


MEASURES: Final = {
    "PT-M24.growth": "capital grows faster than london-lift (revenue 2013-2025, converted seeds)",
    "PT-M24.leavers": (
        "capital loses more equity partners a year (2014-2025, pooled; converted seeds)"
    ),
    "PT-M24.best": "capital best of the two on <= 60% of seeds (founder's earnings)",
    "PT-M24.pe": "capital-pe: stakes taken and growth",
    "T22.revenue": "listing at 1.3-3.0x trailing revenue",
    "T22.earnings": "listing at 7-18x trailing profit",
    "T22.five_year": "below offer or gone five years on (history plus game)",
}


def capital_rows(runs: Sequence[CapitalRun]) -> list[Any]:
    """The balance report's rows (`ptk.balance.report.evaluate`, from the long runs' pseudo-runs):
    the brief's trade and T22, each a gate; `capital-pe` printed."""
    from ptk.balance import report as rp  # the report imports this module (no import cycle)

    if not runs:
        return []
    return [
        rp.Row(
            r.label,
            MEASURES.get(r.label, r.label),
            r.value,
            r.band,
            r.ok,
            gate=r.ok is not None,
            score=r.score,
        )
        for r in readings(runs)
    ]
