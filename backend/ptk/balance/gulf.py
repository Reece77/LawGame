"""PT-M22's balance module: the Gulf's demand reading (sub-task 3) and the `gulf` strategy
(sub-task 5; registered in `ptk.balance.strategies.VARIANTS` with one line).

**The `gulf` strategy** plays steady and, as the brief says, opens Dubai in the DIFC in January
2008 and Riyadh through an association in January 2017, each by a small team lift from the
city's champion (one partner and two associates into a five-seat lease: Al Tamimi's banking and
finance team in Dubai, Zamakhchary's in Riyadh). An organic start is introduced to no local
clients (`geo.organic_clients` 0, PT-M11 decision 5) and found none in the Gulf for years; a
lateral group of six into a 21-lawyer firm dissolved seed 1 in the 2008 crash (the brief's
Decisions made, item 13). Each office hires locally when its lawyers are busy (a recruiter
search in its city in March and September, as PT-M11's London office). A sensible player
prepares for the Saudi conversion: from the regulation's notice (September 2022) the Riyadh
office takes a second partner from home and hires Saudi lawyers (a local search each month)
while fewer than half its lawyers are Saudi, so the licensed firm it becomes in January 2024
meets the 2022 regulation (decision 7).

**Demand.** `demand_reading(seeds)` reads each Gulf city's demand by practice in the seeded
world of every seed (`ptk.sim.geo.markets.city_demand`: the home market's base and indices,
the city's size and mix, its region's or own series, its seeded noise) and averages it over the
seeds, a year at a time. `episodes(...)` compares the dossier's episodes (docs/research/gulf.md
s5.2-s5.3): the 2009 Dubai World standstill (restructuring up and real estate down from the
2008 peak to 2010) and the 2014-16 oil crash (deal work down and disputes up from 2014 to
2016). Printed by `uv run python -m ptk.balance.gulf demand --seeds 1-40`.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import cache
from typing import Final

from simcore.kernel.calendar import MONTHS_PER_YEAR, ym_to_turn

from ptk.balance import moves as mv
from ptk.balance.game import Game
from ptk.sim.geo.actions import MoveLawyer, OpenOffice
from ptk.sim.geo.jurisdictions import of_office
from ptk.sim.geo.markets import city_demand
from ptk.sim.geo.models import Office
from ptk.sim.geo.presence import is_local, office_lawyers
from ptk.sim.macro_seed import world_data
from ptk.sim.recruitment.actions import OpenSearch
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

SCENARIO: Final = "biglaw_spinout"  # ptk.balance.report.SCENARIO (an import there is circular)
CITIES: Final = ("dubai", "abu_dhabi", "riyadh", "doha")

# The strategy (the brief's sub-task 5)
DUBAI: Final = "dubai"
DUBAI_YM: Final = (2008, 1)
DUBAI_CENTRE: Final = "ae_difc"  # the office's jurisdiction: the DIFC
DUBAI_PRACTICE: Final = "banking_finance"  # Dubai's largest deal practice by mix
DUBAI_RIVAL: Final = "al_tamimi"
RIYADH_RIVAL: Final = "zamakhchary"
LIFT_PARTNERS: Final = 1
LIFT_ASSOCIATES: Final = 2
DUBAI_SEATS: Final = 5
RIYADH: Final = "riyadh"
RIYADH_YM: Final = (2017, 1)
RIYADH_PRESENCE: Final = "association"
RIYADH_SEATS: Final = 5
PREPARE_YM: Final = (2022, 9)  # the conversion's notice month (16 months before January 2024)
SAUDI_SHARE: Final = 0.5  # the 2022 regulation's least share of Saudi lawyers (gulf.md s2.5)
RESIDENT_PARTNERS: Final = 2  # the 2022 regulation's two resident partners (gulf.md s2.5)
BUSY_HOURS: Final = 140  # hours a month a Gulf lawyer works before the office hires (London's)
SEARCH_MONTHS: Final = (3, 9)
PARTNER_LEVELS: Final = frozenset({"equity_partner", "income_partner"})
YEARS: Final = tuple(range(2005, 2035))
SHOWN: Final = (
    "corporate_ma",
    "private_equity",
    "banking_finance",
    "capital_markets",
    "real_estate",
    "restructuring",
    "commercial_litigation",
    "international_arbitration",
    "energy",
)


def gulf_office(g: Game, city: str) -> Office | None:
    return next((o for o in g.state.geo.firm_offices(1) if o.city == city and o.is_open), None)


def _spare_partners(g: Game) -> list[int]:
    """Steady's non-founding active equity partners at home, the smallest book first."""
    home = g.state.player.home_city
    people = sorted(
        (
            p
            for p in g.lawyers()
            if p.level == "equity_partner"
            and not p.is_founder
            and p.city == home
            and (e := g.state.employment_of(p.id)) is not None
            and e.status == "active"
        ),
        key=lambda p: (p.book_cents, p.id),
    )
    return [p.id for p in people]


def _open_dubai(g: Game) -> None:
    if g.ym < DUBAI_YM or gulf_office(g, DUBAI) is not None or g.ym[0] > DUBAI_YM[0]:
        return  # in 2008 until it opens (a month the rules refuse, the next)
    g.act(
        OpenOffice(
            actor_id=g.founder_id,
            city=DUBAI,
            seats=DUBAI_SEATS,
            how="team_lift",
            practice=DUBAI_PRACTICE,
            rival_key=DUBAI_RIVAL,
            partners=LIFT_PARTNERS,
            associates=LIFT_ASSOCIATES,
            jurisdiction=DUBAI_CENTRE,
        )
    )


def _open_riyadh(g: Game) -> None:
    if g.ym < RIYADH_YM or gulf_office(g, RIYADH) is not None or g.ym[0] > RIYADH_YM[0]:
        return
    g.act(
        OpenOffice(
            actor_id=g.founder_id,
            city=RIYADH,
            seats=RIYADH_SEATS,
            how="team_lift",
            practice=DUBAI_PRACTICE,
            rival_key=RIYADH_RIVAL,
            partners=LIFT_PARTNERS,
            associates=LIFT_ASSOCIATES,
            presence=RIYADH_PRESENCE,
        )
    )


def _hire_when_busy(g: Game, office: Office, practice: str) -> None:
    hours: dict[int, int] = {}
    for r in g.state.market.hours:
        hours[r.person_id] = hours.get(r.person_id, 0) + r.tenths
    people = [p for p in g.lawyers() if p.city == office.city]
    if not people or len(people) >= office.seats or g.ym[1] not in SEARCH_MONTHS:
        return
    if sum(hours.get(p.id, 0) for p in people) / len(people) / 10 >= BUSY_HOURS:
        role = g.data.practice_role(practice).key
        g.act(OpenSearch(actor_id=g.founder_id, role=role, channel="recruiter", city=office.city))


def _prepare_riyadh(g: Game, office: Office) -> None:
    """From the notice, meet the 2022 regulation before the conversion: Saudi lawyers to half
    the office (a local search a month) and a second partner in it."""
    if g.ym < PREPARE_YM:
        return
    people = office_lawyers(g.state, office, g.data)
    jur = of_office(g.data, office)
    if sum(1 for p in people if p.level in PARTNER_LEVELS) < RESIDENT_PARTNERS:
        spare = _spare_partners(g)
        if spare:
            g.act(MoveLawyer(actor_id=g.founder_id, person_id=spare[0], office_id=office.id))
            people = office_lawyers(g.state, office, g.data)
    local = sum(1 for p in people if is_local(p, jur, g.data))
    if local < SAUDI_SHARE * len(people) or local == 0:
        role = g.data.practice_role(DUBAI_PRACTICE).key
        g.act(OpenSearch(actor_id=g.founder_id, role=role, channel="recruiter", city=office.city))


def gulf(g: Game) -> None:
    from ptk.balance.strategies import steady  # registered there (no import cycle)

    _open_dubai(g)  # before steady's moves spend the month's energy
    _open_riyadh(g)
    dubai, riyadh = gulf_office(g, DUBAI), gulf_office(g, RIYADH)
    if dubai is not None:
        _hire_when_busy(g, dubai, DUBAI_PRACTICE)
    if riyadh is not None:
        _prepare_riyadh(g, riyadh)
        _hire_when_busy(g, riyadh, DUBAI_PRACTICE)
    mv.keep_office_partners(g)  # PT-M23
    steady(g, prudent=True)  # PT-M23: no hiring on the revolver


GULF_VARIANTS: Final = {"gulf": gulf}


@dataclass(frozen=True, slots=True)
class Episode:
    """A dossier episode: a practice's demand in a city from one year to another moves in
    the stated direction."""

    label: str
    city: str
    practice: str
    before: int
    after: int
    rises: bool


# docs/research/gulf.md s5.2-s5.3: the shapes the acceptance check reads (yearly means)
EPISODES: Final = (
    Episode("2009 standstill: restructuring up", "dubai", "restructuring", 2008, 2010, True),
    Episode("2009 standstill: real estate down", "dubai", "real_estate", 2008, 2010, False),
    Episode("2009 standstill: lending down", "dubai", "banking_finance", 2008, 2010, False),
    Episode("2014-16 oil crash: M&A down", "dubai", "corporate_ma", 2014, 2016, False),
    Episode("2014-16 oil crash: lending down", "abu_dhabi", "banking_finance", 2014, 2016, False),
    Episode("2014-16 oil crash: restructuring up", "dubai", "restructuring", 2014, 2016, True),
    Episode(
        "2014-16 oil crash: arbitration up", "dubai", "international_arbitration", 2014, 2016, True
    ),
    Episode("Riyadh's 2021-25 surge: M&A up", "riyadh", "corporate_ma", 2020, 2025, True),
    Episode("Doha's blockade: M&A down", "doha", "corporate_ma", 2016, 2019, False),
)

type Table = dict[str, dict[str, dict[int, float]]]  # city -> practice -> year -> $m a year


@cache
def _state() -> GameState:
    """A started game's state: `city_demand` reads only its start month (January 2005)."""
    from ptk.balance.game import start_game
    from ptk.balance.state_cache import loaded  # here: state_cache imports the strategies

    data, balance = loaded()
    return start_game(data, balance, 1, SCENARIO).state


def parse_seeds(text: str) -> tuple[int, ...]:
    """ "1-40" or "1,2,5" or "3"."""
    out: list[int] = []
    for part in text.split(","):
        lo, _, hi = part.partition("-")
        out += range(int(lo), int(hi or lo) + 1)
    return tuple(out)


def seed_demand(seed: int, years: Iterable[int] = YEARS) -> Table:
    """One seed's yearly demand by city and practice, in $m (2005 standard values)."""
    from ptk.balance.state_cache import loaded

    data, balance = loaded()
    world = world_data(data, balance, seed)
    state = _state()
    rng = RngFactory(seed)
    keys = [p.key for p in data.practices]
    out: Table = {c: {k: {} for k in keys} for c in CITIES}
    for year in years:
        for city in CITIES:
            sums = [0] * len(keys)
            for month in range(1, MONTHS_PER_YEAR + 1):
                turn = ym_to_turn(year, month, state.save_meta.start_ym)
                for i, v in enumerate(city_demand(rng, turn, state, city, world, balance)):
                    sums[i] += v
            for i, k in enumerate(keys):
                out[city][k][year] = sums[i] / 100 / 1e6
    return out


def demand_reading(seeds: Sequence[int], years: Iterable[int] = YEARS) -> Table:
    """The seeds' mean yearly demand by city and practice, in $m."""
    years = tuple(years)
    tables = [seed_demand(s, years) for s in seeds]
    first = tables[0]
    return {
        city: {
            k: {y: sum(t[city][k][y] for t in tables) / len(tables) for y in years}
            for k in first[city]
        }
        for city in first
    }


def episodes(table: Table) -> list[tuple[Episode, float, float, bool]]:
    """Each episode with its before and after readings and whether it holds."""
    out = []
    for e in EPISODES:
        before, after = table[e.city][e.practice][e.before], table[e.city][e.practice][e.after]
        out.append((e, before, after, (after > before) == e.rises))
    return out


def _print(table: Table, seeds: Sequence[int]) -> None:
    print(f"Gulf demand, $m a year (2005 standard values), mean of {len(seeds)} seeds")
    for city in CITIES:
        print(f"\n{city}: " + " ".join(f"{k[:12]:>12}" for k in SHOWN))
        for year in YEARS:
            row = " ".join(f"{table[city][k][year]:12.1f}" for k in SHOWN)
            print(f"  {year}  {row}")
    print("\nEpisodes (docs/research/gulf.md s5.2-s5.3):")
    for e, before, after, ok in episodes(table):
        mark = "holds" if ok else "MISSES"
        print(f"  {e.label}: {e.city} {e.before} {before:.1f} -> {e.after} {after:.1f}  {mark}")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="ptk.balance.gulf")
    parser.add_argument("what", choices=("demand",))
    parser.add_argument("--seeds", default="1-40")
    args = parser.parse_args(argv)
    seeds = parse_seeds(args.seeds)
    _print(demand_reading(seeds), seeds)


if __name__ == "__main__":
    main()


@dataclass(frozen=True, slots=True)
class GulfRun:
    """One seed of the `gulf` strategy to December 2025 (the brief's sub-task 5)."""

    seed: int
    dubai_opened: tuple[int, int] | None
    riyadh_opened: tuple[int, int] | None
    converted: tuple[int, int] | None  # the month Riyadh's association became a licence
    saudi_share: float | None  # Riyadh's Saudi lawyers' share in January 2024 (None: closed)
    profit: dict[str, dict[int, int]]  # city -> year -> the office's profit, cents
    dissolved: tuple[int, int] | None
    founder_left: tuple[int, int] | None = None  # the first month the founder is off staff
    # (no one acts for the firm then: every action is refused, steady's too)


def gulf_run(seed: int, until: int = 2025) -> GulfRun:
    """Play the `gulf` strategy on a seed and read its offices each month."""
    from dataclasses import fields as dc_fields

    from ptk.balance.game import start_game
    from ptk.balance.offices import OfficeGame
    from ptk.balance.state_cache import fill_seats, loaded
    from ptk.sim.geo.offices import office_pnl

    data, balance = loaded()
    base = start_game(data, balance, seed)
    g = OfficeGame(**{f.name: getattr(base, f.name) for f in dc_fields(Game)})
    opened: dict[str, tuple[int, int]] = {}
    converted: tuple[int, int] | None = None
    share: float | None = None
    profit: dict[str, dict[int, int]] = {DUBAI: {}, RIYADH: {}}
    founder_left: tuple[int, int] | None = None
    while g.ym[0] <= until and not g.state.ended:
        if founder_left is None and not any(
            p.is_founder for p in g.state.people if p.id in set(g.state.staff_ids(1))
        ):
            founder_left = g.ym
        fill_seats(g)
        gulf(g)
        g.entries = [e for e in g.entries if e.turn == g.state.turn]
        ym = g.ym
        g.turn()
        pnl = office_pnl(g.entries, 1, g.data)
        g.entries = []
        for city in (DUBAI, RIYADH):
            office = gulf_office(g, city)
            if office is None:
                continue
            opened.setdefault(city, ym)
            year = profit[city]
            year[ym[0]] = year.get(ym[0], 0) + pnl.get(office.id, 0)
            if city == RIYADH and converted is None and office.presence != RIYADH_PRESENCE:
                converted = ym  # the month played (the order applies in it)
            if city == RIYADH and ym == (2024, 1):
                people = office_lawyers(g.state, office, g.data)
                jur = of_office(g.data, office)
                local = sum(1 for p in people if is_local(p, jur, g.data))
                share = local / len(people) if people else 0.0
    return GulfRun(
        seed=seed,
        dubai_opened=opened.get(DUBAI),
        riyadh_opened=opened.get(RIYADH),
        converted=converted,
        saudi_share=share,
        profit=profit,
        dissolved=g.ym if g.state.ended else None,
        founder_left=founder_left,
    )
