"""PT-M21's Asia-Pacific strategy (registered in `ptk.balance.strategies.VARIANTS` with one line).

`asia` plays steady and opens steadily in Asia, as the brief says: Hong Kong in January 2007
and Singapore in January 2010, each by a team lift from a local rival (two partners and four
associates into a 10-seat lease). A lifted team is admitted locally, so Hong Kong's full
practice keeps its 1:1 ratio and Singapore's licence (the QFLP, from December 2008) has the
Singapore lawyers its permitted areas need. Each office hires locally once its lawyers are
busy (a lateral search in March and September), as PT-M11's London strategies do.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from ptk.balance import moves as mv
from ptk.balance.game import Game
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.recruitment.actions import OpenSearch


@dataclass(frozen=True, slots=True)
class Opening:
    city: str
    ym: tuple[int, int]  # the first month it tries (a refused month tries the next)
    rival: str  # the local rival a team is lifted from
    practice: str  # the team's practice (the city's largest by mix)


OPENINGS: Final = (
    Opening("hong_kong", (2007, 1), "deacons", "capital_markets"),
    Opening("singapore", (2010, 1), "allen_gledhill", "corporate_ma"),
)
PARTNERS: Final = 2
ASSOCIATES: Final = 4
SEATS: Final = 10
BUSY_HOURS: Final = 140  # hours a month a lawyer there works before the office hires
HIRE_MONTHS: Final = (3, 9)


def _office(g: Game, city: str) -> int | None:
    o = next((o for o in g.state.geo.firm_offices(1) if o.city == city and o.is_open), None)
    return o.id if o is not None else None


def _open(g: Game, o: Opening) -> None:
    if g.ym < o.ym or g.ym[0] > o.ym[0] or _office(g, o.city) is not None:
        return  # from its month until it opens, within that year
    if not mv.unborrowed(g):
        return  # PT-M23 (rule 2): not on borrowed money (seed 23 opened Singapore insolvent)
    g.act(
        OpenOffice(
            actor_id=g.founder_id,
            city=o.city,
            seats=SEATS,
            how="team_lift",
            practice=o.practice,
            rival_key=o.rival,
            partners=PARTNERS,
            associates=ASSOCIATES,
        )
    )


def _grow(g: Game, o: Opening) -> None:
    oid = _office(g, o.city)
    if oid is None or g.ym[1] not in HIRE_MONTHS:
        return
    office = g.state.geo.office(oid)
    assert office is not None
    local = [p for p in g.lawyers() if p.city == o.city]
    if not local or len(local) >= office.seats:
        return
    hours: dict[int, int] = {}
    for r in g.state.market.hours:
        hours[r.person_id] = hours.get(r.person_id, 0) + r.tenths
    if sum(hours.get(p.id, 0) for p in local) / len(local) / 10 >= BUSY_HOURS:
        role = g.data.practice_role(o.practice).key
        g.act(OpenSearch(actor_id=g.founder_id, role=role, channel="recruiter", city=o.city))


def asia(g: Game) -> None:
    from ptk.balance.strategies import steady  # registered there (no import cycle)

    for o in OPENINGS:  # before steady's moves spend the month's energy
        _open(g, o)
        _grow(g, o)
    mv.keep_office_partners(g)  # PT-M23
    steady(g, prudent=True)  # PT-M23: no hiring on the revolver


ASIA_VARIANTS: Final = {"asia": asia}
