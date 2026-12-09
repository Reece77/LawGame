"""PT-M25: the factor on a firm's intake fees from a client's practice wallet (sub-tasks 3, 4;
ADR PT-0027 2). 1.0 exactly while PT-M25 is off.

The calibrated market (practices.yaml demand, grown by the macro history) already holds
history's in-house and ALSP growth, so both terms redistribute work around it rather than
shrink it: each is a ratio of the firm's own position to the market's average one.

**In-house keep-back (sub-task 4).** A sector's keep-back since `in_house.base_year` is
K_s = (h_s(now) - h_s(base)) / (1 - h_s(base)), h its in-house share of legal spend
(data/competitors.yaml `in_house`; 0 for a sector not listed). A client keeps back
K_s x (1 - `panel_relief`) of the work from a firm that won its latest panel review, K_s from
one that did not. The market's average is K̄ x (1 - `panel_relief` x `panel_share`), K̄ the
sectors' mean, so the factor is (1 - kept back) / (1 - the average).

**ALSPs (sub-task 3).** ALSPs take L_p = L(now) x e_p / ē of a practice's work (L: their share
of outside spend, data/competitors.yaml `alsp_share`, T23; e_p the practice's exposure, ē the
demand-weighted mean). A firm whose exposed work is partly done cheaply (by a provider or its
own centre, its `coverage` of last month's open matters) has a lower cost index on that work,
r = 1 - `fight_weight` x coverage, and ALSPs take L_p x r^`elasticity` from its clients: the
factor is (1 - L_p r^η) / (1 - L_p). A firm with no coverage gets exactly 1.
"""

from __future__ import annotations

from simcore.kernel import dmath
from simcore.kernel.calendar import turn_to_ym

from ptk.sim.competitors.config import CompetitorsData
from ptk.sim.competitors.outsourcing import practice_exposure
from ptk.sim.data_models import Balance, GameData
from ptk.sim.matters.models import Client
from ptk.sim.state import GameState

MONTHS = 12  # tunable-exempt


def year_frac(state: GameState) -> float:
    y, m = turn_to_ym(state.turn, state.save_meta.start_ym)
    return y + (m - 1) / MONTHS


def keep_back(data: CompetitorsData, sector: str, year: float, base_year: int) -> float:
    row = next((r for r in data.in_house if r.sector == sector), None)
    if row is None:
        return 0.0
    base = row.share(base_year)
    return max(0.0, (row.share(year) - base) / (1.0 - base))


def mean_keep_back(data: CompetitorsData, year: float, base_year: int) -> float:
    if not data.in_house:
        return 0.0
    return sum(keep_back(data, r.sector, year, base_year) for r in data.in_house) / len(
        data.in_house
    )


_EXPOSURES: dict[int, tuple[GameData, Balance, dict[str, float], float]] = {}


def _exposures(data: GameData, balance: Balance) -> tuple[dict[str, float], float]:
    """Each practice's exposure and their demand-weighted mean (memoised on the data's and
    balance's identity: they never change in a game)."""
    hit = _EXPOSURES.get(id(data))
    if hit is not None and hit[0] is data and hit[1] is balance:
        return hit[2], hit[3]
    e = {p.key: practice_exposure(p.key, data, balance) for p in data.practices}
    total = sum(p.demand_cents for p in data.practices)
    mean = sum(e[p.key] * p.demand_cents for p in data.practices) / total
    if len(_EXPOSURES) > 4:  # tunable-exempt: a handful of data sets at once
        _EXPOSURES.clear()
    _EXPOSURES[id(data)] = (data, balance, e, mean)
    return e, mean


def alsp_take(practice: str, year: float, data: GameData, balance: Balance) -> float:
    """L_p: ALSPs' share of a practice's work in the market this month."""
    e, mean = _exposures(data, balance)
    return data.competitors.alsp_level(year) * e[practice] / mean if mean > 0 else 0.0


def coverage(state: GameState, firm_id: int) -> float:
    """The share of the firm's open named matters whose exposed tasks a provider or its own
    centre did last month."""
    cs = state.competitors
    if not cs.outsourced:
        return 0.0
    hit = _COVERAGE.get(firm_id)
    if hit is not None and hit[0] is cs.outsourced and hit[1] is state.market.matters:
        return hit[2]
    value = _coverage(state, firm_id)
    _COVERAGE[firm_id] = (cs.outsourced, state.market.matters, value)
    return value


_COVERAGE: dict[int, tuple[object, object, float]] = {}


def _coverage(state: GameState, firm_id: int) -> float:
    cs = state.competitors
    open_ids = [m.id for m in state.market.open_matters(firm_id) if not m.pro_bono]
    if not open_ids:
        return 0.0
    done = {o.matter_id for o in cs.outsourced if o.tenths > 0}
    return sum(1 for mid in open_ids if mid in done) / len(open_ids)


def fee_factor(
    state: GameState, firm_id: int, client: Client, practice: str, data: GameData, balance: Balance
) -> float:
    cb = balance.competitors
    cd = data.competitors
    if cb is None or not cd.on:
        return 1.0
    year = year_frac(state)
    factor = 1.0
    ih = cb.in_house
    k = keep_back(cd, client.sector, year, ih.base_year)
    k_mean = mean_keep_back(cd, year, ih.base_year)
    if k > 0 or k_mean > 0:
        panel = client.id in state.competitors.panel_status
        kept = k * (1.0 - ih.panel_relief) if panel else k
        factor *= (1.0 - kept) / (1.0 - k_mean * (1.0 - ih.panel_relief * ih.panel_share))
    cov = coverage(state, firm_id)
    if cov > 0:
        take = alsp_take(practice, year, data, balance)
        r = max(0.0, 1.0 - cb.outsourcing.fight_weight * cov)
        factor *= (1.0 - take * dmath.pow(r, cb.outsourcing.elasticity)) / (1.0 - take)
    return factor
