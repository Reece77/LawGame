"""The revolving door (ADR PT-0031 3; spec s19; dossier B s3).

**Leaving for a post.** Each month every generated partner of the player's firm (equity or
income; not the founder; `min_age`-`max_age`; not already leaving) in a US or UK office may
take a government post (stream `revolving`). In the US the chance is concentrated in the
window around an inauguration (`window_before` months before to `window_after` months after):
`change_mean` partners per `reference_partners` per change of governing party, spread over the
window (x `second_term` for a second term); outside windows, and always in the UK (posts do not
turn over with UK governments, B s3.7), the steady rate `steady_bp_year`. A partner in a
`regulatory` practice is `regulatory_weight` times as likely, any other `other_weight` times.
US inaugurations from `elections_from` are drawn (stream `election`, keyed by the year at turn
0): a change of party with chance `change_bp`, else a second term.

They leave through PT-M4's departure (reason `government`, no suitor: clients pass to a
colleague, capital is repaid), serve `years` (uniform) at an agency of their country that draws
on their practice, and then return to private practice with chance `return_bp`
(engine-only; never shown): `to_firm_bp` of returners come back to the firm as equity partners
at their market value (PT-M4's lateral arrival), with familiarity `+familiarity_gain` in their
practice, book x (1 + `book_gain`) and `contacts` clients they bring as new relationships in
their practice (stream `post_return`). The rest join a rival (an alum there) or stay out.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

import numpy as np
from simcore.hiring.records import with_people
from simcore.kernel.calendar import MONTHS_PER_YEAR, turn_to_ym, ym_to_turn
from simcore.kernel.scale import clamp_attr

from ptk.sim.careers.alumni import Step, country_of, eligible
from ptk.sim.careers.config import CareersBalance, CareersData
from ptk.sim.careers.models import GovPost, with_alum, with_post
from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData
from ptk.sim.ledger import LedgerEntry
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.partnership.common import home_practice
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

BP = 10_000  # tunable-exempt: basis points
ELECTION_CYCLE = 4  # tunable-exempt: US presidential terms, years
FIRST_DRAWN_TERM = 2001  # tunable-exempt: the cycle's anchor year (B s3.6's first term)


def _fixed(gen: np.random.Generator) -> Callable[[], np.random.Generator]:
    """A hook's `draws` that hands back this generator."""
    return lambda: gen


def inauguration_years(data: CareersData, c: CareersBalance) -> dict[int, bool]:
    """US inauguration years -> whether the governing party changed (data, then drawn)."""
    out = {g.start[0]: g.change for g in data.governments if g.country == "us"}
    return out


def _drawn_change(rng: RngFactory, year: int, c: CareersBalance) -> bool:
    gen = rng.stream(0, "election", year)
    return float(gen.random()) < c.revolving.change_bp / BP


def us_window(
    turn: int, start_ym: tuple[int, int], rng: RngFactory, data: CareersData, c: CareersBalance
) -> float:
    """The US window's multiplier this month: 1 (a change), `second_term`, or 0 (no window)."""
    rv = c.revolving
    known = inauguration_years(data, c)
    year = turn_to_ym(turn, start_ym)[0]
    for y in (year, year + 1):
        if (y - FIRST_DRAWN_TERM) % ELECTION_CYCLE:
            continue
        start = ym_to_turn(y, 1, start_ym)
        if not start - rv.window_before <= turn < start + rv.window_after:
            continue
        if y in known:
            change = known[y]
        elif y >= rv.elections_from:
            change = _drawn_change(rng, y, c)
        else:
            continue
        return 1.0 if change else rv.second_term
    return 0.0


def _agency(gen: np.random.Generator, data: GameData, country: str, practice: str) -> str:
    agencies = [a for a in data.careers.agencies if a.country == country]
    fits = [a for a in agencies if practice in a.practices] or agencies
    return fits[min(int(float(gen.random()) * len(fits)), len(fits) - 1)].key


def _candidates(state: GameState, c: CareersBalance) -> list[int]:
    pid = state.player.id
    serving = {p.person_id for p in state.careers.posts if p.status in ("notice", "serving")}
    out = []
    for i in state.staff_ids(pid):
        e = state.employment_of(i)
        p = state.person(i)
        if e is None or e.status != "active" or p.level not in PARTNER_LEVELS:
            continue
        if not eligible(p) or i in serving:
            continue
        if not c.revolving.min_age <= p.age(state.turn) <= c.revolving.max_age:
            continue
        out.append(i)
    return out


def departures(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, c: CareersBalance
) -> Step:
    from ptk.sim.interfaces import partner_flight

    rv = c.revolving
    pid = state.player.id
    if state.partnership.of(pid) is None:
        return Step(state)
    start_ym = state.save_meta.start_ym
    window = us_window(state.turn, start_ym, rng, data.careers, c)
    months = max(1, rv.window_before + rv.window_after)
    in_window = rv.change_mean * window / (rv.reference_partners * months)
    steady = rv.steady_bp_year / BP / MONTHS_PER_YEAR
    regulatory = set(data.careers.regulatory)
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    for person_id in _candidates(state, c):
        person = state.person(person_id)
        country = country_of(person, data)
        if country is None:
            continue
        practice = home_practice(person, data)
        weight = rv.regulatory_weight if practice in regulatory else rv.other_weight
        p = (steady + (in_window if country == "us" else 0.0)) * weight
        gen = rng.stream(state.turn, "revolving", person_id)
        if float(gen.random()) >= p:
            continue
        agency = _agency(gen, data, country, practice)
        years = float(gen.uniform(*rv.years))
        returns = float(gen.random()) < rv.return_bp / BP
        res = partner_flight().depart(
            state,
            person_id,
            None,
            "government",
            draws=_fixed(gen),
            balance=balance,
            data=data,
            balances={},
        )
        state = res.state
        entries += res.entries
        e = next(
            x
            for x in reversed(state.employments)
            if x.person_id == person_id and x.entity_id == pid
        )
        leave = e.end_turn if e.end_turn is not None else state.turn + 1
        post = GovPost(
            person_id=person_id,
            firm_id=pid,
            agency=agency,
            country=country,
            noticed_turn=state.turn,
            end_turn=leave + max(1, round(years * MONTHS_PER_YEAR)),
            returns=returns,
        )
        state = replace(state, careers=with_post(state.careers, post))
        logs.append(
            inbox_item(
                state.turn,
                pid,
                "government_post",
                link_kind="alumni",
                link_id=person_id,
                name=f"{person.first_name} {person.last_name}",
                agency=data.careers.agency(agency).label,
            )
        )
    return Step(state, tuple(entries), tuple(logs))


def _contacts(
    state: GameState,
    gen: np.random.Generator,
    practice: str,
    data: GameData,
    balance: Balance,
    c: CareersBalance,
) -> tuple[GameState, int]:
    """The returning partner's contacts: new relationships in their practice."""
    from ptk.sim.matters.intake import with_relationship
    from ptk.sim.matters.market import client_weight
    from ptk.sim.matters.models import Relationship

    rv = c.revolving
    pid = state.player.id
    ours = {r.client_id for r in state.market.relationships if r.firm_id == pid}
    pool = [x for x in state.market.clients if x.id not in ours and x.revenue_bn > 0]
    n = int(gen.integers(rv.contacts[0], rv.contacts[1] + 1))
    opened = 0
    for _ in range(n):
        weights = [x.revenue_bn * max(0.0, client_weight(x, practice, data, balance)) for x in pool]
        total = sum(weights)
        u = float(gen.random()) * total
        score = float(gen.uniform(*rv.contact_score))
        if total <= 0:
            break
        acc = 0.0
        pick = pool[-1]
        for x, w in zip(pool, weights, strict=True):
            acc += w
            if u < acc:
                pick = x
                break
        pool = [x for x in pool if x.id != pick.id]
        rel = Relationship(
            client_id=pick.id,
            firm_id=pid,
            score=score,
            partner_id=None,
            practices=(practice,),
            since_turn=state.turn,
        )
        state = replace(state, market=with_relationship(state.market, rel))
        opened += 1
    return state, opened


def posts_month(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, c: CareersBalance
) -> Step:
    """Posts start once notice ends; those at their end return, join a rival or stay out."""
    from ptk.sim.interfaces import LateralArrival, partner_flight

    rv = c.revolving
    pid = state.player.id
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    for post in state.careers.posts:
        if post.status == "notice" and state.employment_of(post.person_id) is None:
            post = replace(post, status="serving", start_turn=state.turn)
            state = replace(state, careers=with_post(state.careers, post))
        if post.status != "serving" or post.end_turn > state.turn:
            continue
        person = state.person(post.person_id)
        name = f"{person.first_name} {person.last_name}"
        gen = rng.stream(state.turn, "post_return", post.person_id)
        to_firm = float(gen.random()) < rv.to_firm_bp / BP
        firm_open = state.partnership.of(pid) is not None and not state.ended
        if not post.returns:
            state = replace(state, careers=with_post(state.careers, replace(post, status="out")))
            continue
        if not to_firm or not firm_open or state.employment_of(person.id) is not None:
            rivals = [f for f in state.rivals.active]
            alum = state.careers.alum(person.id)
            if rivals and alum is not None:
                f = rivals[min(int(float(gen.random()) * len(rivals)), len(rivals) - 1)]
                moved = replace(alum, destination="rival", rival_id=f.id, where=f.name)
                state = replace(state, careers=with_alum(state.careers, moved))
            state = replace(state, careers=with_post(state.careers, replace(post, status="out")))
            continue
        comp = partner_flight().market_value_cents(state, person.id, balance, data)
        res = partner_flight().arrive(
            state,
            LateralArrival(person.id, pid, None, max(1, comp)),
            draws=_fixed(gen),
            balance=balance,
            data=data,
            balances={},
        )
        state = res.state
        entries += res.entries
        practice = home_practice(person, data)
        back = state.person(person.id)
        fam = back.familiarity
        if practice in fam:
            gain = clamp_attr(fam[practice] + rv.familiarity_gain)
            back = replace(
                back,
                familiarity=fam.updated({practice: gain}),
                familiarity_peak=back.familiarity_peak.updated(
                    {practice: max(gain, back.familiarity_peak[practice])}
                )
                if practice in back.familiarity_peak
                else back.familiarity_peak,
            )
        back = replace(back, book_cents=round(back.book_cents * (1.0 + rv.book_gain)))
        state = with_people(state, [back])
        state, opened = _contacts(state, gen, practice, data, balance, c)
        returned = replace(post, status="returned", returned_turn=state.turn)
        state = replace(state, careers=with_post(state.careers, returned))
        logs.append(
            inbox_item(
                state.turn,
                pid,
                "government_return",
                link_kind="person",
                link_id=person.id,
                name=name,
                agency=data.careers.agency(post.agency).label,
                clients=opened,
            )
        )
    return Step(state, tuple(entries), tuple(logs))


def month(state: GameState, rng: RngFactory, data: GameData, balance: Balance) -> Step:
    c = balance.careers
    if c is None or not data.careers.agencies:
        return Step(state)
    back = posts_month(state, rng, data, balance, c) if state.careers.posts else Step(state)
    out = departures(back.state, rng, data, balance, c)
    return Step(out.state, back.entries + out.entries, back.log + out.log)
