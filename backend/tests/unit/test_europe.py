"""PT-M20 sub-tasks 2-3: Europe's jurisdictions, bars and cities, and Brexit
(docs/research/europe.md; ADR PT-0022 12-16, the hooks PT-M19d added).

- every Europe row loads with each value cited or marked (S, D or A);
- a US firm opens an office in Paris, Frankfurt and Brussels under each one's dated rules: full
  practice in euros, at the local court and seat; a partner who moves takes the local route
  (France's Art. 100 aptitude test, s206 registration in Frankfurt, the B-list in Brussels, the
  EU-law registration in an EU office);
- Brussels holds two jurisdictions, Belgium and the EU institutions, and EU work under EU law
  needs an office under the EU institutions (the `europe` provider's may_take);
- only a region-qualified lawyer leads local or EU law (may_staff): a US registrant does not;
- Brexit: a UK-only solicitor's EU registration and the EU courts end with December 2020; an
  admission on the Irish roll keeps both; a solicitor joins the roll on motion.
"""

from __future__ import annotations

import re
from dataclasses import replace
from types import SimpleNamespace

import pytest
from simcore.people.models import Person

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo import jurisdictions as gj
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.geo.admissions import admitted_for, court_ok, start_admission
from ptk.sim.geo.models import Office
from ptk.sim.geo.rules.europe import EuropeRules, region_qualified
from ptk.sim.player_actions import apply_action
from ptk.sim.state import GameState, with_person
from ptk.sim.streams import RngFactory
from tests.geo_support import open_london
from tests.matters_support import game

EUROPE = ("paris", "frankfurt", "brussels")
JURISDICTIONS = {"paris": "fr", "frankfurt": "de", "brussels": "be"}
REGIONS = {"paris": "france", "frankfurt": "germany", "brussels": "benelux"}
TAG = re.compile(r"\[(S|D|A|D/A|S/A|S·snip)\]")
RULES = EuropeRules()


def _organic(
    data: GameData, balance: Balance, city: str, jurisdiction: str | None = None
) -> GameState:
    state = game(data, balance, 1)
    if jurisdiction is None:
        return open_london(state, data, balance, how="organic", city=city, seats=5).state
    founder = state.founder_of(state.player.id)
    assert founder is not None
    partner = next(
        p.id
        for p in state.people
        if p.id in state.staff_ids(state.player.id)
        and p.level == "equity_partner"
        and p.id != founder
    )
    action = OpenOffice(
        actor_id=founder,
        city=city,
        seats=5,
        how="organic",
        partner_id=partner,
        jurisdiction=jurisdiction,
    )
    return apply_action(
        state, action, seq=1, rng=RngFactory(1), balance=balance, data=data, ledger_balances={}
    ).state


def _office(state: GameState, city: str) -> Office:
    return next(o for o in state.geo.offices if o.city == city and o.is_open)


def test_rows_cite_their_source(data: GameData) -> None:
    for key in (*JURISDICTIONS.values(), "eu"):
        j = data.world.get(key)
        assert TAG.search(j.src), key
        assert all(TAG.search(p.src) for p in j.presence), key
        assert j.currency == "EUR" and j.provider == "europe"
        rules = data.geo.rules(key)
        assert rules is not None and TAG.search(rules.src), key
        assert all(TAG.search(o.src) for o in rules.ownership), key
        for bar in j.bar[1:]:  # registration bars
            reg = data.geo.rules(bar)
            assert reg is not None and TAG.search(reg.src), bar
            assert reg.registration_until == {"ew": (2020, 12)}, bar  # Brexit
    for city in EUROPE:
        c = data.geo.city(city)
        assert c.region == REGIONS[city] and TAG.search(c.src), city
        assert c.mix.keys() == {p.key for p in data.practices}, city
        rows = data.geo.scales[gj.of_city(data, city).scale]
        assert rows and all(TAG.search(r.src) for r in rows), city
    ie = data.geo.rules("ie")
    assert ie is not None and TAG.search(ie.src)


def test_euro_scales_follow_the_dossier(data: GameData) -> None:
    """Frankfurt's US-firm associates near New York's scale, Paris near half, Brussels's at
    about 0.7 from 2016 (europe.md E3 B4)."""
    assert data.geo.scale_row("frankfurt", (2016, 7)).associate_bp == 8600  # type: ignore[union-attr]
    assert data.geo.scale_row("paris", (2024, 1)).associate_bp == 4800  # type: ignore[union-attr]
    assert data.geo.scale_row("brussels", (2017, 1)).associate_bp == 7000  # type: ignore[union-attr]


def test_dated_ownership(data: GameData) -> None:
    """France's SEL from August 2015, Belgium's francophone bars from November 2017 (E1)."""
    fr, be = data.geo.rules("fr"), data.geo.rules("be")
    assert fr is not None and be is not None
    assert [(o.from_ym, o.rule) for o in fr.ownership][1] == ((2015, 8), "limited_non_lawyer")
    assert [(o.from_ym, o.rule) for o in be.ownership][-1] == ((2017, 11), "limited_non_lawyer")


@pytest.mark.parametrize("city", EUROPE)
def test_a_us_firm_opens_each_city(city: str, data: GameData, balance: Balance) -> None:
    state = _organic(data, balance, city)
    office = _office(state, city)
    assert office.presence == "full_practice"
    assert gj.office_currency(data, office) == "EUR"
    jur = gj.of_city(data, city)
    assert jur.presence_open((2005, 1)) == ("full_practice",)
    assert data.geo.city(city).jurisdiction == JURISDICTIONS[city]
    local = [c for c in state.market.clients if c.city == city]
    assert len(local) >= data.geo.city(city).clients
    assert all(c.country == REGIONS[city] for c in local if not c.real)


def test_brussels_offers_the_eu_institutions(data: GameData, balance: Balance) -> None:
    assert [j.key for j in gj.city_jurisdictions(data, "brussels")] == ["be", "eu"]
    state = _organic(data, balance, "brussels", "eu")
    office = _office(state, "brussels")
    assert gj.of_office(data, office).key == "eu"
    assert gj.office_bar(data, office) == "eu"
    assert gj.office_forums(data, office)[0] == "eu_general_court"


@pytest.mark.parametrize(
    ("city", "jurisdiction", "route"),
    [
        ("paris", None, "aptitude:fr"),
        ("frankfurt", None, "de_reg"),
        ("brussels", None, "be_list"),
        ("brussels", "eu", "eu_reg"),
    ],
)
def test_a_moving_partner_takes_the_local_route(
    city: str, jurisdiction: str | None, route: str, data: GameData, balance: Balance
) -> None:
    """Paris: the Art. 100 aptitude test (an EU registration does not take a US lawyer);
    Frankfurt: s206 registration; Brussels: the B-list, or the EU-law registration."""
    state = _organic(data, balance, city, jurisdiction)
    moved = next(p for p in state.people if p.city == city)
    held = set(moved.admissions) | {
        f"{e.kind}:{e.jurisdiction}" for e in state.geo.exams if e.person_id == moved.id
    }
    assert route in held


def _lawyer(state: GameState, *bars: str) -> Person:
    person = next(p for p in state.people if p.admissions)
    return replace(person, admissions=bars)


@pytest.mark.parametrize(("city", "bar"), [("frankfurt", "de_reg"), ("brussels", "be_list")])
def test_a_us_registrant_leads_only_other_law(
    city: str, bar: str, data: GameData, balance: Balance
) -> None:
    """s206 and the B-list: advice on home and international law, not German, Belgian or EU
    law (part A s2-s3)."""
    state = _organic(data, balance, city)
    office = _office(state, city)
    jur = gj.of_office(data, office)
    us = _lawyer(state, "us_ny", bar)
    for law, ok in (("", False), ("eu", False), ("us", True)):
        matter = SimpleNamespace(kind="transaction", law=law, practice="corporate_ma")
        assert admitted_for(us, matter, jur.key, data, (2010, 1))  # type: ignore[arg-type]
        assert RULES.may_staff(state, office, us, matter, jur, data, (2010, 1)) is ok, law  # type: ignore[arg-type]
    case = SimpleNamespace(kind="case", law="us", practice="commercial_litigation")
    assert not admitted_for(us, case, jur.key, data, (2010, 1))  # type: ignore[arg-type]


@pytest.mark.parametrize(("city", "bar"), [("paris", "fr_eu"), ("frankfurt", "de_reg")])
def test_brexit_ends_a_uk_only_solicitors_eu_rights(
    city: str, bar: str, data: GameData, balance: Balance
) -> None:
    """A UK solicitor registered under the home title leads local and EU law to December 2020
    and nothing from January 2021; one also on the Irish roll keeps the right (part A s5)."""
    state = _organic(data, balance, city)
    office = _office(state, city)
    jur = gj.of_office(data, office)
    matter = SimpleNamespace(kind="transaction", law="", practice="corporate_ma")
    uk = _lawyer(state, "ew", bar)
    irish = _lawyer(state, "ew", "ie", bar)
    for ym, uk_ok in (((2020, 12), True), ((2021, 1), False), ((2030, 6), False)):
        assert admitted_for(uk, matter, jur.key, data, ym) is uk_ok, ym  # type: ignore[arg-type]
        assert region_qualified(uk, office, jur, data, ym) is uk_ok, ym
        assert admitted_for(irish, matter, jur.key, data, ym), ym  # type: ignore[arg-type]
        assert RULES.may_staff(state, office, irish, matter, jur, data, ym), ym  # type: ignore[arg-type]


def test_the_eu_courts_after_brexit(data: GameData, balance: Balance) -> None:
    state = game(data, balance, 1)
    case = SimpleNamespace(kind="case", law="", court="eu_general_court")
    uk, irish, us = _lawyer(state, "ew"), _lawyer(state, "ew", "ie"), _lawyer(state, "us_ny")
    # a Paris office's appeal to the General Court (the court is outside its jurisdiction)
    assert court_ok(uk, case, data, "fr", (2020, 12))  # type: ignore[arg-type]
    assert not court_ok(uk, case, data, "fr", (2021, 1))  # type: ignore[arg-type]
    assert court_ok(irish, case, data, "fr", (2021, 1))  # type: ignore[arg-type]
    assert not court_ok(us, case, data, "fr", (2010, 1))  # type: ignore[arg-type]


def test_eu_work_needs_a_brussels_eu_office(data: GameData, balance: Balance) -> None:
    """EU competition work in Paris is refused until the firm has an office under the EU
    institutions in Brussels (part A s4, part C s3)."""
    state = _organic(data, balance, "paris")
    paris = _office(state, "paris")
    jur = gj.of_office(data, paris)
    eu_work = SimpleNamespace(kind="transaction", law="eu", practice="antitrust")
    local = SimpleNamespace(kind="transaction", law="", practice="antitrust")
    reason = RULES.may_take(state, paris, eu_work, jur, data, (2010, 1))  # type: ignore[arg-type]
    assert reason is not None and "EU institutions" in reason
    assert RULES.may_take(state, paris, local, jur, data, (2010, 1)) is None  # type: ignore[arg-type]
    eu_office = replace(paris, id=paris.id + 100, city="brussels", jurisdiction="eu")
    geo = replace(state.geo, offices=(*state.geo.offices, eu_office))
    with_eu = replace(state, geo=geo)
    assert RULES.may_take(with_eu, paris, eu_work, jur, data, (2010, 1)) is None  # type: ignore[arg-type]


def test_a_solicitor_joins_the_irish_roll(data: GameData, balance: Balance) -> None:
    """The Irish roll admits a solicitor of England and Wales on a certificate (no transfer
    test): about eight weeks and EUR 560 (E1 gap 8)."""
    state = game(data, balance, 1)
    person = next(p for p in state.people if p.admissions)
    state = with_person(state, replace(person, admissions=("ew",)))
    after, entries, _ = start_admission(state, person.id, "ie", "motion", data, balance)
    exam = next(e for e in after.geo.exams if e.person_id == person.id)
    assert (exam.kind, exam.jurisdiction) == ("motion", "ie")
    assert exam.result_turn - exam.started_turn == 2
    assert sum(line.amount for e in entries for line in e.lines if line.amount > 0) == 69700
    us = with_person(state, replace(person, admissions=("us_ny",)))
    with pytest.raises(ValueError, match="only from"):
        start_admission(us, person.id, "ie", "motion", data, balance)


def test_local_forums(data: GameData) -> None:
    assert (data.world.get("fr").court, data.world.get("fr").arbitration) == (
        "fr_commercial",
        "icc",
    )
    assert data.geo.court_jurisdiction("de_commercial") == "de"
    assert data.geo.court_jurisdiction("cepani") is None
    assert data.geo.court_jurisdiction("eu_general_court") == "eu"


def test_brussels_is_eu_competition_work(data: GameData) -> None:
    brussels = data.geo.city("brussels")
    assert max(brussels.mix, key=brussels.mix.__getitem__) == "antitrust"
    assert brussels.mix["financial_regulation"] > 3
    assert data.world.get("be").laws["antitrust"]["eu"] > 5000


def _brussels_factor(world: GameData, practice: str, ym: tuple[int, int]) -> float:
    from ptk.sim.geo.markets import local_factor

    pdef = next(p for p in world.practices if p.key == practice)
    return local_factor(pdef, world.geo.city("brussels"), ym, world)


def test_the_euro_crisis_and_merger_control_show_in_demand(
    data: GameData, balance: Balance
) -> None:
    """Sub-task 4 (europe.md part C s8): restructuring and sovereign work above their 2007
    levels in 2011-2012; EU competition work following merger control (2007 and 2018 peaks
    over 2010 and 2013 troughs); the series carried into a save and seeded after 2025."""
    from ptk.sim.macro_seed import world_data

    world = world_data(data, balance, 3)
    for practice in ("restructuring", "financial_regulation"):
        calm = _brussels_factor(world, practice, (2007, 7))
        for ym in ((2011, 10), (2012, 3)):
            assert _brussels_factor(world, practice, ym) > calm, (practice, ym)
    comp = {y: _brussels_factor(world, "antitrust", (y, 7)) for y in (2007, 2010, 2013, 2018)}
    assert comp[2007] > comp[2010] and comp[2018] > comp[2013]
    after = [_brussels_factor(world, "antitrust", (y, 7)) for y in (2027, 2030, 2034)]
    assert len(set(after)) > 1  # seeded, not held


@pytest.mark.parametrize(
    ("city", "home", "away"),
    [
        ("paris", {"Total", "AXA", "Carrefour"}, {"Siemens", "ING Group"}),
        ("frankfurt", {"Siemens", "Allianz", "SAP"}, {"Total", "ING Group"}),
        ("brussels", {"ING Group", "Solvay", "InBev"}, {"Total", "Siemens"}),
    ],
)
def test_european_real_clients_sit_in_their_own_country(
    city: str, home: set[str], away: set[str], data: GameData, balance: Balance
) -> None:
    """One region a country market: an office's city gets its own country's champions, not
    the others' (a region's real clients are made in every city of the region)."""
    state = _organic(data, balance, city)
    names = {c.name for c in state.market.clients if c.real and c.city == city}
    assert home <= names and not names & away


def test_the_europe_strategy_opens_brussels_for_eu_work(data: GameData, balance: Balance) -> None:
    """PT-M20 sub-task 6: `europe` opens Brussels in the EU institutions' jurisdiction, by a
    lateral group in competition whose lawyers are admitted there (seed 3: February 2008)."""
    from ptk.balance.europe import europe
    from ptk.balance.game import start_game

    g = start_game(data, balance, 3)
    while not g.state.ended and g.ym < (2008, 6):
        europe(g)
        g.turn()
    (office,) = [o for o in g.state.geo.firm_offices(1) if o.city == "brussels"]
    assert office.jurisdiction == "eu" and office.how == "lateral_group"
    there = [p for p in g.lawyers() if p.city == "brussels"]
    assert there and all("eu" in p.admissions for p in there)


@pytest.mark.parametrize(
    ("bars", "ym", "warned"),
    [
        (("ew", "fr_eu"), (2020, 1), True),  # a UK-only solicitor: the right ends with 2020
        (("ew",), (2020, 6), True),  # on the home title without the Paris registration
        (("ew", "fr_eu"), (2019, 6), False),  # more than a year ahead
        (("ew", "ie", "fr_eu"), (2020, 1), False),  # the Irish roll keeps the right
        (("fr",), (2020, 1), False),  # a French avocat
        (("ew", "fr_eu"), (2021, 2), False),  # the right has ended: nothing left to save
    ],
)
def test_needs_you_warns_of_the_brexit_deadline(
    bars: tuple[str, ...], ym: tuple[int, int], warned: bool, data: GameData, balance: Balance
) -> None:
    """Sub-task 7: Needs you names the lawyers in an EU office whose right ends within the
    year, until the deadline (the Brexit choice: the Irish roll, on Offices)."""
    from simcore.kernel.calendar import ym_to_turn

    from ptk.sim.whatnext import rights_ending, what_next

    state = _organic(data, balance, "paris")
    office = _office(state, "paris")
    person = next(p for p in state.people if p.city == "paris")
    state = with_person(state, replace(person, admissions=bars))
    state = replace(state, turn=ym_to_turn(*ym, state.save_meta.start_ym))
    ending = rights_ending(state, data)
    assert (ending == [(person.id, office.id, (2020, 12))]) is warned
    items = [i for i in what_next(state, (), None, data, balance) if i.key == "rights"]
    assert bool(items) is warned
    if warned:
        assert "Dec 2020" in items[0].text and items[0].link_kind == "offices"
