"""PT-M26's balance module (sub-task 6): the `funded` strategy, its base and their readings.

**`mass-torts`** (the base) plays steady with plaintiff mass torts entered by a lateral partner
in 2005 and first among the practices it adds: a contingency practice carried on the firm's own
cash. **`funded`** plays the same, and from January 2014 (the brief) asks US funders for a
portfolio deal over its open contingency cases, signs the first offer, and asks again when a
deal's window closes; while a deal's window is open it hires mass-torts associates each quarter
(the funder carries their WIP, so the firm takes more cases). It also opens a monetisation
facility in 2014 and draws against its receivables when cash falls under a month's costs,
repaying when it is over three.

Readings (`funded_run` per seed to December 2025; `readings(...)` over seeds; the gate in
`tests/balance/test_pt_m26.py`, nightly):

- **The trade** (the brief's criterion, `funded` against `mass-torts` on the same seeds):
  cash is smoother (the median over seeds of the monthly change in cash's standard deviation
  over mean monthly fees, 2014-2025, lower); it takes more cases (contingency cases opened
  2014-2025, the median, higher); it gives up a share of recoveries (paid to funders beyond
  their advances, over its funded cases' gross recoveries, pooled, above 0); and it is the
  better of the two by the founding partner's earnings 2005-2025 on no more than 60% of seeds.
- **T24** (`docs/balance-targets.md`, 2026-12-09): prices, funders' realised return and loss
  rate, case duration, the advance rate and the lending rate, gated; the funded share of
  commercial litigation printed (unsourced; a PT-M27 follow-up).

Printed by `uv run python -m ptk.balance.funded --seeds 1-40 --jobs 8`.
"""

from __future__ import annotations

import argparse
import statistics
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Final

from ptk.balance import moves as mv
from ptk.balance.game import Game
from ptk.balance.gulf import parse_seeds
from ptk.sim.finance.actions import (
    AnswerPortfolio,
    DrawAdvance,
    OpenFacility,
    RepayAdvance,
    SeekPortfolio,
)

PRACTICE: Final = "mass_torts"
JURISDICTION: Final = "us"
ENTER_YEAR: Final = 2005  # the mass-torts lateral partner, from January
DEAL_YM: Final = (2014, 1)  # the brief: a portfolio deal in 2014
UNTIL: Final = 2025
TRADE_YEARS: Final = (2014, 2025)
HIRE_MONTHS: Final = (1, 4, 7, 10)  # mass-torts associates each quarter while a window is open
HIRE_N: Final = 2
LOW_CASH_MONTHS: Final = 2.0  # draw on the facility below two months' costs ...
HIGH_CASH_MONTHS: Final = 4.0  # ... repay above four
BEST_SHARE: Final = 0.6  # tunable-exempt: the brief's "best on no more than 60% of seeds" (T2)
MONTHS: Final = 12  # tunable-exempt: months in a year
BP: Final = 10_000  # tunable-exempt: basis points
# T24's bands (docs/balance-targets.md, approved 2026-12-09); tunable-exempt: targets
SINGLE_BAND: Final = (2.0, 4.0)  # single-case price, x deployed
PORTFOLIO_BAND: Final = (1.5, 3.0)  # portfolio price, x deployed
SHARE_BAND: Final = (0.15, 0.30)  # ... or share of recoveries
ROIC_BAND: Final = (0.50, 1.00)  # funders' realised return on concluded deals
LOSS_BAND: Final = (0.10, 0.20)  # funders' loss rate, of deployed capital
DURATION_BAND: Final = (2.0, 4.5)  # years, funding to resolution
ADVANCE_BAND: Final = (0.70, 0.85)  # advance rate against billed receivables
SPREAD_BAND: Final = (1.00, 7.25)  # lending rate over prime, points
FUNDED_SHARE_YEARS: Final = (2010, 2025)  # printed: funded share of commercial litigation
LITIGATION: Final = ("commercial_litigation", "mass_torts")


def _enter(g: Game) -> None:
    if g.ym[0] < ENTER_YEAR or PRACTICE in mv.practices_held(g):
        return
    if mv.bank_quiet(g):
        mv.lateral_partner(g, PRACTICE, mv.LateralRule(min_book_cents=50_000_000))


def mass_torts(g: Game) -> None:
    from ptk.balance.strategies import STEADY_ADDS, steady

    _enter(g)
    steady(g, (PRACTICE, *STEADY_ADDS))


def _window_open(g: Game) -> bool:
    firm = g.state.player.id
    return any(
        p.firm_id == firm and p.is_open and g.state.turn <= p.window_end_turn
        for p in g.state.finance.portfolios
    )


def _deal(g: Game) -> None:
    firm = g.state.player.id
    for o in g.state.finance.offers:
        if o.firm_id == firm and o.jurisdiction == JURISDICTION:
            g.act(AnswerPortfolio(actor_id=g.founder_id, offer_id=o.id, accept=True))
            return
    if not _window_open(g):
        g.act(SeekPortfolio(actor_id=g.founder_id, jurisdiction=JURISDICTION))


def _facility(g: Game) -> None:
    from ptk.sim.finance import facility as fc

    firm = g.state.player.id
    f = g.state.finance.facility_of(firm)
    if f is None:
        g.act(OpenFacility(actor_id=g.founder_id))
        return
    if f.status != "open":
        return
    costs = mv.monthly_costs(g)
    cash = g.months[-1].cash_cents if g.months else 0
    if cash < LOW_CASH_MONTHS * costs:
        c = fc.collateral(g.state.billing, firm, g.state.turn, g.balance.finance.facility)
        room = fc.available_cents(f, c) - f.drawn_cents
        want = min(room, int(LOW_CASH_MONTHS * costs) - cash)
        if want > 0:
            g.act(DrawAdvance(actor_id=g.founder_id, amount_cents=want))
    elif cash > HIGH_CASH_MONTHS * costs and f.drawn_cents > 0:
        spare = cash - int(HIGH_CASH_MONTHS * costs)
        g.act(RepayAdvance(actor_id=g.founder_id, amount_cents=min(spare, f.drawn_cents)))


def funded(g: Game) -> None:
    if g.ym >= DEAL_YM:
        _deal(g)
        _facility(g)
        if _window_open(g) and g.ym[1] in HIRE_MONTHS and mv.bank_quiet(g):
            mv.lateral_associates(g, PRACTICE, HIRE_N)
    mass_torts(g)


FUNDED_VARIANTS: Final[dict[str, Callable[[Game], None]]] = {
    "mass-torts": mass_torts,
    "funded": funded,
}
SCRIPTS: Final = FUNDED_VARIANTS


@dataclass(slots=True)
class Case:
    """A funded case as the funder saw it (T24)."""

    matter_id: int
    portfolio: bool
    funded_turn: int
    return_bp: int
    advances_cents: int = 0
    closed_turn: int | None = None
    # PT-M30a: whether the case recovered anything (won, or settled for more than nothing)
    recovered: bool | None = None


@dataclass(slots=True)
class FundedRun:
    script: str
    seed: int
    cash: list[int] = field(default_factory=list)  # month-end cash, TRADE_YEARS
    fees: list[int] = field(default_factory=list)  # monthly fees, TRADE_YEARS
    cases_opened: int = 0  # contingency cases opened, TRADE_YEARS
    founder_comp: int = 0
    cases: dict[int, Case] = field(default_factory=dict)
    # portfolio deals at the end: (multiple bp, share bp, advanced, repaid, paid, recoveries,
    # released, closed)
    portfolios: list[tuple[int, int, int, int, int, int, int, bool]] = field(default_factory=list)
    single_paid: int = 0  # single cases: paid to funders (from billing's funder_paid memo)
    advance_bp: int | None = None  # the facility's advance rate
    spreads: list[float] = field(default_factory=list)  # rate over prime, points, months drawn
    litigation_opened: dict[int, int] = field(default_factory=dict)  # year -> litigation cases
    funded_opened: dict[int, int] = field(default_factory=dict)  # year -> of them funded
    dissolved: tuple[int, int] | None = None

    def cash_volatility(self) -> float | None:
        """The monthly change in cash's standard deviation over mean monthly fees."""
        if len(self.cash) < 3 or not self.fees or statistics.mean(self.fees) <= 0:
            return None
        deltas = [b - a for a, b in zip(self.cash, self.cash[1:], strict=False)]
        return statistics.pstdev(deltas) / statistics.mean(self.fees)

    def given_up(self) -> tuple[int, int]:
        """(paid to funders beyond their advances, gross recoveries) over portfolio deals."""
        cost = sum(paid - repaid for _, _, _, repaid, paid, _, _, _ in self.portfolios)
        rec = sum(r for *_, r, _, _ in self.portfolios)
        return cost, rec


def _contingency(g: Game) -> list[Any]:
    firm = g.state.player.id
    return [e for e in g.state.billing.engagements if e.firm_id == firm]


def funded_run(script: str, seed: int, until: int = UNTIL) -> FundedRun:
    """Play a script on a seed to December of `until` and read the trade and T24."""
    from ptk.balance.game import start_game
    from ptk.balance.state_cache import fill_seats, loaded
    from ptk.sim.finance.facility import rate_bp

    data, balance = loaded()
    g = start_game(data, balance, seed)
    run = FundedRun(script, seed)
    play = SCRIPTS[script]
    seen: set[int] = set()
    while g.ym[0] <= until and not g.state.ended:
        fill_seats(g)
        play(g)
        ym = g.ym
        g.turn()
        m = g.months[-1]
        run.founder_comp += m.founder_comp_cents
        in_trade = TRADE_YEARS[0] <= ym[0] <= TRADE_YEARS[1]
        if in_trade:
            run.cash.append(m.cash_cents)
            run.fees.append(m.revenue_cents)
        for e in _contingency(g):
            if e.matter_id not in seen:
                seen.add(e.matter_id)
                if e.practice in LITIGATION or e.model == "contingency":
                    run.litigation_opened[ym[0]] = run.litigation_opened.get(ym[0], 0) + 1
                if e.model == "contingency" and in_trade:
                    run.cases_opened += 1
            if e.funded_turn is None:
                continue
            c = run.cases.get(e.matter_id)
            if c is None:
                c = Case(
                    e.matter_id,
                    e.portfolio_id is not None,
                    e.funded_turn,
                    e.funder_return_bp,
                )
                run.cases[e.matter_id] = c
                year = turn_year(g, e.opened_turn)
                run.funded_opened[year] = run.funded_opened.get(year, 0) + 1
            c.advances_cents = max(c.advances_cents, e.advances_cents)
            if e.closed and c.closed_turn is None:
                c.closed_turn = e.closed_turn if e.closed_turn is not None else g.state.turn - 1
                mt = g.state.market.matter(e.matter_id)
                if mt is not None:
                    c.recovered = mt.outcome == "won" or (
                        mt.outcome == "settled"
                        and mt.settlement is not None
                        and mt.settlement.fraction_bp > 0
                    )
        f = g.state.finance.facility_of(g.state.player.id)
        if f is not None:
            run.advance_bp = f.receivables_bp
            if f.drawn_cents > 0:
                prime = data.finance.prime_bp(ym[0])
                run.spreads.append(
                    (rate_bp(f, ym[0], balance.finance.facility, data) - prime) / 100
                )
    for p in g.state.finance.portfolios:
        if p.firm_id != g.state.player.id:
            continue
        run.portfolios.append(
            (
                p.return_bp,
                p.share_bp,
                p.advanced_cents,
                p.repaid_cents,
                p.paid_cents,
                p.recoveries_cents,
                p.released_cents,
                p.closed_turn is not None,
            )
        )
    run.dissolved = g.ym if g.state.ended else None
    return run


def turn_year(g: Game, turn: int) -> int:
    from ptk.sim.dates import turn_to_ym

    return turn_to_ym(turn, g.state.save_meta.start_ym)[0]


@dataclass(frozen=True, slots=True)
class Reading:
    label: str
    value: str
    band: str
    ok: bool | None  # None: printed only
    # a known miss's bound reads this (higher is worse; known_misses.py): how far outside its
    # band the reading is, or for the trade's rows the measure itself
    score: float | None = None


def _gap(x: float, band: tuple[float, float]) -> float:
    """How far `x` lies outside `band` (0 inside; nan stays nan)."""
    return max(band[0] - x, x - band[1], 0.0)


def _share(n: int, d: int) -> float:
    return n / d if d else float("nan")


def _med(xs: Sequence[float]) -> float:
    return statistics.median(xs) if xs else float("nan")


def _inside(x: float, band: tuple[float, float]) -> bool:
    return band[0] <= x <= band[1]


def _trade(base: dict[int, FundedRun], fun: dict[int, FundedRun]) -> list[Reading]:
    seeds = sorted(set(base) & set(fun))
    if not seeds:
        return []
    bv = [v for s in seeds if (v := base[s].cash_volatility()) is not None]
    fv = [v for s in seeds if (v := fun[s].cash_volatility()) is not None]
    bc = [base[s].cases_opened for s in seeds]
    fc = [fun[s].cases_opened for s in seeds]
    cost = sum(fun[s].given_up()[0] for s in seeds)
    rec = sum(fun[s].given_up()[1] for s in seeds)
    wins = sum(1 for s in seeds if fun[s].founder_comp > base[s].founder_comp)
    limit = int(BEST_SHARE * len(seeds))
    share = cost / rec if rec else float("nan")
    return [
        Reading(
            "PT-M26.cash",
            f"funded {_med(fv):.2f} vs mass-torts {_med(bv):.2f} (median sd of the monthly cash "
            f"change over mean monthly fees, {TRADE_YEARS[0]}-{TRADE_YEARS[1]}, "
            f"{len(seeds)} seeds)",
            "funded smoother",
            bool(fv) and bool(bv) and _med(fv) < _med(bv),
            _med(fv) - _med(bv) if fv and bv else None,
        ),
        Reading(
            "PT-M26.cases",
            f"funded {_med(fc):.0f} vs mass-torts {_med(bc):.0f} (median contingency cases opened "
            f"{TRADE_YEARS[0]}-{TRADE_YEARS[1]})",
            "funded more",
            _med(fc) > _med(bc),
            _med(bc) - _med(fc),  # PT-M30: a known miss's score (higher is worse)
        ),
        Reading(
            "PT-M26.share",
            f"funded gave up {share:.1%} of its portfolio cases' gross recoveries (paid to funders "
            "beyond their advances, pooled)",
            "> 0",
            rec > 0 and cost > 0,
            -share if rec else None,
        ),
        Reading(
            "PT-M26.best",
            f"funded best on {wins}/{len(seeds)} (founding partner's earnings 2005-{UNTIL})",
            f"<= {limit}/{len(seeds)}",
            wins <= limit,
            wins / len(seeds),
        ),
    ]


def _t24(runs: Sequence[FundedRun], single_band: tuple[int, int]) -> list[Reading]:
    cases = [c for r in runs for c in r.cases.values()]
    single = [c.return_bp / BP for c in cases if not c.portfolio and c.return_bp]
    deals = [p for r in runs for p in r.portfolios]
    out: list[Reading] = []
    lo, hi = single_band[0] / BP, single_band[1] / BP
    if single:
        lo, hi = min(single), max(single)
    out.append(
        Reading(
            "T24.single",
            f"{lo:.2f}-{hi:.2f}x ({len(single)} single-case deals in the runs; "
            f"PT-M12's terms {single_band[0] / BP:.1f}-{single_band[1] / BP:.1f}x otherwise)",
            f"{SINGLE_BAND[0]:.0f}-{SINGLE_BAND[1]:.0f}x each",
            _inside(lo, SINGLE_BAND) and _inside(hi, SINGLE_BAND),
        )
    )
    if not deals:
        return [*out, Reading("T24.portfolio", "no portfolio deal in the runs", "-", False)]
    mult = [d[0] / BP for d in deals]
    shares = [d[1] / BP for d in deals if d[1]]
    out.append(
        Reading(
            "T24.portfolio",
            f"{len(deals)} deals: {min(mult):.2f}-{max(mult):.2f}x"
            + (f", shares {min(shares):.0%}-{max(shares):.0%}" if shares else ""),
            f"{PORTFOLIO_BAND[0]}-{PORTFOLIO_BAND[1]:.0f}x (shares "
            f"{SHARE_BAND[0]:.0%}-{SHARE_BAND[1]:.0%})",
            all(_inside(m, PORTFOLIO_BAND) for m in mult)
            and all(_inside(s, SHARE_BAND) for s in shares),
        )
    )
    closed = [d for d in deals if d[7]]
    adv = sum(d[2] for d in closed)
    paid = sum(d[4] for d in closed)
    repaid = sum(d[3] for d in closed)
    roic = (paid - adv) / adv if adv else float("nan")
    loss = (adv - repaid) / adv if adv else float("nan")
    out += [
        Reading(
            "T24.return",
            f"{roic:.0%} realised on {len(closed)} concluded deals (paid less advanced, over "
            "advanced, pooled)",
            f"{ROIC_BAND[0]:.0%}-{ROIC_BAND[1]:.0%}",
            bool(adv) and _inside(roic, ROIC_BAND),
            _gap(roic, ROIC_BAND) if adv else None,
        ),
        Reading(
            "T24.loss",
            f"{loss:.0%} of advances on concluded deals never repaid (lost cases and releases)",
            f"{LOSS_BAND[0]:.0%}-{LOSS_BAND[1]:.0%}",
            bool(adv) and _inside(loss, LOSS_BAND),
            _gap(loss, LOSS_BAND) if adv else None,
        ),
    ]
    years = [
        (c.closed_turn - c.funded_turn) / MONTHS
        for c in cases
        if c.portfolio and c.closed_turn is not None
    ]
    out.append(
        Reading(
            "T24.duration",
            f"median {_med(years):.1f} years funding to resolution ({len(years)} cases)",
            f"{DURATION_BAND[0]}-{DURATION_BAND[1]} years",
            bool(years) and _inside(_med(years), DURATION_BAND),
            _gap(_med(years), DURATION_BAND) if years else None,
        )
    )
    known = [c.recovered for c in cases if c.closed_turn is not None and c.recovered is not None]
    out.append(
        Reading(
            "T24.recovered",
            f"{_share(sum(known), len(known)):.0%} of {len(known)} concluded funded cases won or "
            "settled for something (PT-M30a; PT-M30b tunes)",
            "printed (89-94%, dossier A s2.4)",
            None,
        )
    )
    rates = [r.advance_bp / BP for r in runs if r.advance_bp is not None]
    out.append(
        Reading(
            "T24.advance",
            f"{min(rates, default=0):.0%} of billed receivables under 90 days",
            f"{ADVANCE_BAND[0]:.0%}-{ADVANCE_BAND[1]:.0%}",
            bool(rates) and all(_inside(x, ADVANCE_BAND) for x in rates),
        )
    )
    spreads = [s for r in runs for s in r.spreads]
    out.append(
        Reading(
            "T24.rate",
            f"prime +{min(spreads, default=0):.2f} to +{max(spreads, default=0):.2f} points "
            f"({len(spreads)} months drawn)",
            f"+{SPREAD_BAND[0]:.2f} to +{SPREAD_BAND[1]:.2f}",
            bool(spreads) and all(_inside(x, SPREAD_BAND) for x in spreads),
        )
    )
    parts = []
    for y in FUNDED_SHARE_YEARS:
        lit = sum(r.litigation_opened.get(y, 0) for r in runs)
        fun = sum(r.funded_opened.get(y, 0) for r in runs)
        parts.append(f"{y} {fun}/{lit}" + (f" = {fun / lit:.1%}" if lit else ""))
    out.append(
        Reading(
            "T24.funded_share",
            "funded of litigation cases opened: " + ", ".join(parts) + " (unsourced [A]; PT-M27)",
            "printed (1% to 5%)",
            None,
        )
    )
    return out


def readings(runs: Sequence[FundedRun]) -> list[Reading]:
    from ptk.balance.state_cache import loaded

    by: dict[str, dict[int, FundedRun]] = {}
    for r in runs:
        by.setdefault(r.script, {})[r.seed] = r
    _, balance = loaded()
    single = balance.billing.funding.return_bp
    fun = list(by.get("funded", {}).values())
    return [
        *_trade(by.get("mass-torts", {}), by.get("funded", {})),
        *(_t24(fun, single) if fun else []),
    ]


def run_all(
    seeds: Sequence[int], scripts: Sequence[str] = tuple(SCRIPTS), jobs: int = 1
) -> list[FundedRun]:
    plan = [(s, seed) for s in scripts for seed in seeds]
    if jobs <= 1:
        return [funded_run(s, seed) for s, seed in plan]
    with ProcessPoolExecutor(jobs) as pool:
        return list(pool.map(funded_run, *zip(*plan, strict=True)))


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ptk.balance.funded")
    parser.add_argument("--seeds", default="1-40")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    runs = run_all(parse_seeds(args.seeds), jobs=args.jobs)
    for r in readings(runs):
        mark = "-" if r.ok is None else ("PASS" if r.ok else "MISS")
        print(f"{mark:5} {r.label:18} {r.value}  [{r.band}]")


MEASURES: Final = {
    "PT-M26.cash": "funded's cash is smoother than mass-torts' (2014-2025)",
    "PT-M26.cases": "funded opens more contingency cases (2014-2025)",
    "PT-M26.share": "funded gives up a share of recoveries to funders",
    "PT-M26.best": "funded best of the two on <= 60% of seeds (founder's earnings)",
    "T24.single": "single-case price 2-4x deployed",
    "T24.portfolio": "portfolio price 1.5-3x deployed, or 15-30% of recoveries",
    "T24.return": "funders' realised return 50-100% on concluded deals",
    "T24.loss": "funders' loss rate 10-20% of deployed",
    "T24.duration": "funding to resolution 2-4.5 years",
    "T24.advance": "advance rate 70-85% of billed receivables",
    "T24.rate": "lending rate prime +1.00 to +7.25",
    "T24.funded_share": "funded share of commercial litigation (printed)",
    "T24.recovered": "funded cases that recover (printed; PT-M30a)",
}


def funded_rows(runs: Sequence[FundedRun]) -> list[Any]:
    """The balance report's rows (`ptk.balance.report.evaluate`, from the pseudo-runs): the
    trade and T24 gated; the funded share printed."""
    from ptk.balance import report as rp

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


if __name__ == "__main__":
    main()
