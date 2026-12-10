"""The real listed law firms as capital-market history (PT-M24 sub-task 5; ADR PT-0026 22).

The product manager's decision (2026-12-08): the listed firms are history, with price paths,
outcomes and comparables for the share price and T22, and never rivals. So nothing here enters
`GameState`: a firm's path is read from `data/capital.yaml` up to the history's end (December
2025) and, for a firm still listed then, carried on by a seeded draw for each later year
(stream `capital_history`, keyed by the firm's index and the year at turn 0, so it never
depends on the scenario's start). The same seed gives the same paths on every read, and an
unconverted game's results are untouched.

Firm-level facts only: the data carries no person.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ptk.sim.capital.config import HistoryBalance, ListedFirm, Outcome
from ptk.sim.data_models import GameData
from ptk.sim.streams import RngFactory

BP = 10_000  # tunable-exempt: basis points in one
YearMonth = tuple[int, int]


@dataclass(frozen=True, slots=True)
class HistoryNews:
    ym: YearMonth
    key: str  # the firm's key, or "" for market news
    text: str


@dataclass(frozen=True, slots=True)
class ListedView:
    """A real listed firm as of a month: its price as bp of the offer, and its standing."""

    key: str
    name: str
    exchange: str
    currency: str
    listed_ym: YearMonth
    offer_minor: int
    price_bp: int
    peak_bp: int
    status: Outcome  # "listed" until its outcome month
    outcome_ym: YearMonth | None
    revenue_multiple: float | None  # market value at the offer over trailing revenue (T22)
    earnings_multiple: float | None  # ... over trailing profit (T22)
    five_year: str  # "above", "below" or "insolvent", once five years have passed; else ""

    @property
    def price_minor(self) -> int:
        return self.offer_minor * self.price_bp // BP


@dataclass(frozen=True, slots=True)
class _Path:
    points: tuple[tuple[YearMonth, int], ...]
    outcome: Outcome
    outcome_ym: YearMonth | None
    news: tuple[HistoryNews, ...]


def _later_years(
    firm: ListedFirm, index: int, rng: RngFactory, cfg: HistoryBalance, end: YearMonth, upto: int
) -> _Path:
    """A still-listed firm's years after the history's end, to `upto` (a year)."""
    points: list[tuple[YearMonth, int]] = [((y, m), bp) for y, m, bp in firm.path]
    price = points[-1][1] if points else BP
    for year in range(end[0] + 1, upto + 1):
        g = rng.stream(0, "capital_history", index, year)
        step = g.normal(cfg.drift, cfg.volatility)
        took = g.random() < cfg.take_private_bp / BP
        premium = g.uniform(cfg.premium.lo, cfg.premium.hi)
        price = max(1, round(price * math.exp(step)))
        ym = (year, 12)
        if price < cfg.delist_below_bp:
            points.append((ym, price))
            text = f"{firm.name}'s shares are delisted after a long fall."
            return _Path(tuple(points), "insolvent", ym, (HistoryNews(ym, firm.key, text),))
        if took:
            price = round(price * (1 + premium))
            points.append((ym, price))
            pct = round(premium * 100)
            text = f"{firm.name} is taken private at {pct}% above its share price."
            return _Path(tuple(points), "taken_private", ym, (HistoryNews(ym, firm.key, text),))
        points.append((ym, price))
    return _Path(tuple(points), "listed", None, ())


def _path(
    firm: ListedFirm, index: int, rng: RngFactory, cfg: HistoryBalance, end: YearMonth, upto: int
) -> _Path:
    if firm.outcome != "listed":
        points = tuple(((y, m), bp) for y, m, bp in firm.path)
        if firm.outcome == "taken_private" and firm.outcome_ym and firm.outcome_bp is not None:
            points = (*points, (firm.outcome_ym, firm.outcome_bp))
        return _Path(points, firm.outcome, firm.outcome_ym, ())
    return _later_years(firm, index, rng, cfg, end, upto)


def _price_at(points: tuple[tuple[YearMonth, int], ...], ym: YearMonth) -> tuple[int, int]:
    price, peak = BP, BP
    for at, bp in points:
        if at > ym:
            break
        price, peak = bp, max(peak, bp)
    return price, peak


def _ratio(cap: float | None, base: float | None) -> float | None:
    return round(cap / base, 2) if cap is not None and base else None


def _plus(ym: YearMonth, years: int) -> YearMonth:
    return (ym[0] + years, ym[1])


def history(
    data: GameData, cfg: HistoryBalance, master_seed: int, ym: YearMonth
) -> tuple[tuple[ListedView, ...], tuple[HistoryNews, ...]]:
    """The real listed firms that had listed by `ym`, and the market's news to `ym`, newest last.

    A firm's `five_year` reads the dossier's figure inside the history; for a firm listed less
    than five years before the history's end, it is the seeded path's reading once five years
    have passed.
    """
    cd = data.capital
    end = cd.history_end_ym
    rng = RngFactory(master_seed)
    views: list[ListedView] = []
    news: list[HistoryNews] = [HistoryNews(n.ym, "", n.text) for n in cd.deals if n.ym <= ym]
    for index, firm in enumerate(cd.history):
        if firm.listed_ym > ym:
            continue
        p = _path(firm, index, rng, cfg, end, ym[0])
        status: Outcome = p.outcome if p.outcome_ym and p.outcome_ym <= ym else "listed"
        price, peak = _price_at(p.points, ym)
        five_at = _plus(firm.listed_ym, 5)
        five = ""
        if five_at <= ym:
            if five_at <= end:
                five = firm.five_year
            elif p.outcome == "insolvent" and p.outcome_ym and p.outcome_ym <= five_at:
                five = "insolvent"
            else:
                five = "below" if _price_at(p.points, five_at)[0] < BP else "above"
        views.append(
            ListedView(
                key=firm.key,
                name=firm.name,
                exchange=firm.exchange,
                currency=firm.currency,
                listed_ym=firm.listed_ym,
                offer_minor=firm.offer_minor,
                price_bp=price,
                peak_bp=peak,
                status=status,
                outcome_ym=p.outcome_ym if status != "listed" else None,
                revenue_multiple=_ratio(firm.market_cap_m, firm.revenue_m),
                earnings_multiple=_ratio(firm.market_cap_m, firm.earnings_m),
                five_year=five,
            )
        )
        news.extend(HistoryNews(n.ym, firm.key, n.text) for n in firm.events if n.ym <= ym)
        news.extend(n for n in p.news if n.ym <= ym)
    news.sort(key=lambda n: (n.ym, n.key))
    return tuple(views), tuple(news)


def five_year_share(views: tuple[ListedView, ...]) -> tuple[int, int]:
    """T22's second reading over history: (below the offer or insolvent, judged) five years on."""
    judged = [v for v in views if v.five_year]
    return sum(1 for v in judged if v.five_year != "above"), len(judged)
