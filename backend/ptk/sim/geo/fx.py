"""Currencies and exchange rates (PT-M19; ADR PT-0021; docs/research/world-framework.md).

`currencies.yaml` lists the currencies with their minor units and how each moves after history
(a float or a dollar peg); `fx_history.yaml` holds the Federal Reserve's monthly averages for
January 2005 to December 2025. `FxData` is both, with each currency's monthly path in US
dollars per unit as exact rationals: history from the file (a peg with no series holds its
rate), then, per save, the seeded months to the campaign's end (`seeded_paths`, called by
`ptk.sim.macro_seed.world_data`):

- a **float**'s log value follows an AR(1) around December 2025's level, monthly shock
  `vol / sqrt(12)`, persistence `0.5 ** (1 / half_life_months)`; a seeded recession (PT-0015's
  regime, `macro_seed.recessions`) adds the currency's `recession` move, times the episode's
  `fx.episode_scale`, spread over the episode's fall months;
- a **peg** holds its rate exactly when its band is a point, and otherwise moves the same way
  around the peg's centre, reflected at the band's edges, so it never leaves the band.

Stream `fx_seed` (id 160), keyed by the currency's position in `currencies.yaml`, drawn once at
turn 0. A month's average rate is its path value; its closing rate is the next month's (the
last month's closing is its own). Rates are exact `Fraction`s; seeded values are rounded to
`SEED_DECIMALS` places so a path is the same on every platform's printing of a float.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from fractions import Fraction
from functools import cached_property
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from simcore.kernel.currency import Currency, CurrencyTable

from ptk.sim.streams import RngFactory

MONTHS: Final = 12  # tunable-exempt: months in a year
SEED_DECIMALS: Final = 6  # tunable-exempt: places a seeded rate is kept to (a representation)
STREAM_TURN: Final = 0  # tunable-exempt: the seeded paths are drawn once per save, at turn 0
BASE_YEAR: Final = 2005  # local prices are 2005's: cities.yaml amounts are 2005 dollars

type YM = tuple[int, int]
type Quote = Literal["usd_per_unit", "units_per_usd"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class FloatDef(_Strict):
    vol: float = Field(ge=0)  # annualised volatility of log US dollars per unit
    half_life_months: int = Field(gt=0)  # mean reversion to December 2025's level
    recession: float = 0.0  # log move over a seeded recession's fall months (2008's)


class PegDef(_Strict):
    rate: float = Field(gt=0)  # units per US dollar
    band: tuple[float, float]  # units per US dollar, lo <= rate <= hi
    vol: float = Field(default=0.0, ge=0)  # inside a band wider than a point

    @model_validator(mode="after")
    def _check(self) -> PegDef:
        lo, hi = self.band
        if not 0 < lo <= self.rate <= hi:
            raise ValueError("a peg's band must hold its rate")
        return self


class CurrencyDef(_Strict):
    code: str = Field(pattern=r"^[A-Z]{3}$")
    label: str = Field(min_length=1)
    minor_units: int = Field(default=2, ge=0, le=4)
    float_: FloatDef | None = Field(default=None, alias="float")
    peg: PegDef | None = None
    src: str = ""


class FxSeries(_Strict):
    quote: Quote
    src: str = ""
    years: dict[int, tuple[float, ...]]

    @model_validator(mode="after")
    def _check(self) -> FxSeries:
        years = sorted(self.years)
        if years != list(range(years[0], years[-1] + 1)):
            raise ValueError("fx_history years must be consecutive")
        if any(len(v) != MONTHS or min(v) <= 0 for v in self.years.values()):
            raise ValueError("each fx_history year has twelve positive rates")
        return self


class FxHistory(_Strict):
    start: tuple[int, int]
    series: dict[str, FxSeries]


class FxBalance(_Strict):
    """balance.yaml `fx:` (PT-M19)."""

    episode_scale: tuple[float, ...]  # a seeded recession episode's FX move, as 2008's share


def _m(ym: YM) -> int:
    return ym[0] * MONTHS + ym[1] - 1


def _ym(m: int) -> YM:
    return (m // MONTHS, m % MONTHS + 1)


def _exact(value: float) -> Fraction:
    """A data rate (four decimals, or a seeded value) as the exact decimal it was written as."""
    return Fraction(repr(value))


class FxData(BaseModel):
    """Currencies and every currency's monthly path, US dollars per unit (exact)."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    reporting: str = "USD"
    currencies: tuple[CurrencyDef, ...] = ()
    start: tuple[int, int] = (BASE_YEAR, 1)  # the first month of every path
    # code -> monthly path from `start` (history, then the save's seeded months)
    paths: Mapping[str, tuple[Fraction, ...]] = Field(default_factory=dict)
    seed: int | None = None  # the save whose seeded months are in `paths`

    @model_validator(mode="after")
    def _check(self) -> FxData:
        codes = [c.code for c in self.currencies]
        if len(codes) != len(set(codes)):
            raise ValueError("duplicate currency codes")
        if self.currencies and self.reporting not in codes:
            raise ValueError("the reporting currency must be listed")
        for c in self.currencies:
            if c.code != self.reporting and (c.float_ is None) == (c.peg is None):
                raise ValueError(f"{c.code}: exactly one of float and peg")
        return self

    @cached_property
    def table(self) -> CurrencyTable:
        return CurrencyTable(
            self.reporting,
            tuple(sorted((Currency(c.code, c.minor_units) for c in self.currencies), key=_code)),
        )

    def currency(self, code: str) -> CurrencyDef:
        for c in self.currencies:
            if c.code == code:
                return c
        raise KeyError(f"unknown currency {code!r}")

    def key(self, code: str) -> int:
        """The currency's fx_seed stream key: its position in currencies.yaml."""
        return [c.code for c in self.currencies].index(code)

    def average(self, code: str, ym: YM) -> Fraction:
        """The month's average rate, US dollars per unit (1 for the reporting currency). Before
        the paths start, their first month's; after they end, their last month's."""
        if code == self.reporting:
            return Fraction(1)
        path = self.paths[code]
        i = min(max(_m(ym) - _m(self.start), 0), len(path) - 1)
        return path[i]

    def closing(self, code: str, ym: YM) -> Fraction:
        """The month's closing rate: the next month's average (dossier s2.3)."""
        return self.average(code, _ym(_m(ym) + 1))

    def averages(self, ym: YM) -> dict[str, Fraction]:
        return {c: self.average(c, ym) for c in sorted(self.paths)}

    def closings(self, ym: YM) -> dict[str, Fraction]:
        return {c: self.closing(c, ym) for c in sorted(self.paths)}

    def base(self, code: str) -> Fraction:
        """2005's average rate: the rate at which cities' 2005-dollar prices are local prices."""
        if code == self.reporting:
            return Fraction(1)
        months = [self.average(code, (BASE_YEAR, k)) for k in range(1, MONTHS + 1)]
        return sum(months, Fraction(0)) / MONTHS

    def index(self, code: str, ym: YM) -> Fraction:
        """A local price's dollar value this month over 2005's (1 for the reporting currency)."""
        if code == self.reporting:
            return Fraction(1)
        return self.average(code, ym) / self.base(code)


def load_fx(currencies: Mapping[str, object], history: Mapping[str, object]) -> FxData:
    """FxData from currencies.yaml and fx_history.yaml: every currency's history path (to
    December of history's last year; later months hold it until a save's seeded paths)."""
    defs = tuple(CurrencyDef.model_validate(c) for c in currencies["currencies"])  # type: ignore[attr-defined]
    hist = FxHistory.model_validate(history)
    last = max(max(s.years) for s in hist.series.values())
    return FxData(
        reporting=str(currencies["reporting"]),
        currencies=defs,
        start=hist.start,
        paths=history_paths(defs, hist, (last, MONTHS)),
    )


def _code(c: Currency) -> str:
    return c.code


def history_paths(
    currencies: Sequence[CurrencyDef], history: FxHistory, until: YM
) -> dict[str, tuple[Fraction, ...]]:
    """Every non-reporting currency's path from history's start to `until`: the file's months
    (inverted where H.10 quotes units per dollar), a peg's rate where it has no series, and
    the last month held after history (seeded months replace that in `seeded_paths`)."""
    first = _m(history.start)
    count = _m(until) - first + 1
    out: dict[str, tuple[Fraction, ...]] = {}
    for c in currencies:
        series = history.series.get(c.code)
        if series is None:
            if c.peg is None:
                continue  # the reporting currency
            out[c.code] = (1 / _exact(c.peg.rate),) * count
            continue
        rows: list[Fraction] = []
        for year in sorted(series.years):
            for v in series.years[year]:
                q = _exact(v)
                rows.append(q if series.quote == "usd_per_unit" else 1 / q)
        if _m((min(series.years), 1)) != first:
            raise ValueError(f"{c.code}: fx_history must start at {history.start}")
        rows = rows[:count] + [rows[-1]] * max(0, count - len(rows))
        out[c.code] = tuple(rows)
    return out


def _seeded_value(x: float) -> Fraction:
    return Fraction(round(math.exp(x) * 10**SEED_DECIMALS), 10**SEED_DECIMALS)


def seeded_paths(
    fx: FxData,
    rng: RngFactory,
    start: YM,
    until: YM,
    falling: Mapping[int, tuple[int, int]],
    cfg: FxBalance,
) -> FxData:
    """`fx` with each currency's months from `start` to `until` (and the month after, for the
    last closing rate) drawn for this save. `falling` maps an absolute month in a seeded
    recession's fall to (episode, fall months) (`macro_seed._impulses`)."""
    first = _m(fx.start)
    s, e = _m(start), _m(until) + 1
    paths = dict(fx.paths)
    for c in fx.currencies:
        if c.code == fx.reporting:
            continue
        held = list(paths[c.code][: s - first])
        if c.peg is not None and c.peg.band[0] == c.peg.band[1]:
            held += [1 / _exact(c.peg.rate)] * (e - s + 1)
            paths[c.code] = tuple(held)
            continue
        gen = rng.stream(STREAM_TURN, "fx_seed", fx.key(c.code))
        shocks = gen.standard_normal(e - s + 1)
        if c.peg is not None:
            centre = -math.log(c.peg.rate)
            lo, hi = -math.log(c.peg.band[1]), -math.log(c.peg.band[0])
            vol, phi, move = c.peg.vol, 1.0, 0.0
            level = math.log(float(held[-1]))
        else:
            assert c.float_ is not None
            level = math.log(float(held[-1]))
            centre, lo, hi = level, -math.inf, math.inf
            vol = c.float_.vol
            phi = 0.5 ** (1 / c.float_.half_life_months)
            move = c.float_.recession
        sigma = vol / math.sqrt(MONTHS)
        dev = level - centre
        for k, m in enumerate(range(s, e + 1)):
            dev = phi * dev + sigma * float(shocks[k])
            if m in falling and move:
                episode, months = falling[m]
                scale = cfg.episode_scale[episode] if episode < len(cfg.episode_scale) else 0.0
                dev += move * scale / months
            x = centre + dev
            while not lo <= x <= hi:  # reflect inside the band
                x = 2 * lo - x if x < lo else 2 * hi - x
            dev = x - centre
            value = _seeded_value(x)
            if c.peg is not None:  # the rounding never leaves the band
                value = min(max(value, 1 / _exact(c.peg.band[1])), 1 / _exact(c.peg.band[0]))
            held.append(value)
        paths[c.code] = tuple(held)
    return fx.model_copy(update={"paths": paths})
