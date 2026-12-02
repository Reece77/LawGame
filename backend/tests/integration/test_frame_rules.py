"""PT-M19d: the frame's hooks, shown on a fixture region added as data and a stub provider.

Hookland is copied into the game's data like PT-M19c's Fixtureland (`test_fixture_region.py`),
with no change to the frame: one city, Hookville, holds two jurisdictions (onshore Hookland and
the Hookland free zone). Onshore runs an association to December 2005 (a cap of one foreign
lawyer, no local-law work, three months' notice), then a licensed firm; its courts take every
case through a local advocate. The free zone's registration of New York lawyers is a dated
right (to December 2006) and a court there is open to a dated group of bars. The region has a
seeded series of its own after 2025, Hookville a city series, and EU-competition-like work a
region-only driver. A stub provider (registered by name) lets only lawyers admitted in the free
zone itself lead its local-law work.

Each test shows one hook: an office ordered to convert by a dated rule; a foreign-cap transfer
and hire refused; local-law work refused at intake; a two-jurisdiction city whose office picks
one; a case led through a mandatory local advocate; a dated right that ends; a regional series
seeded after 2025.
"""

from __future__ import annotations

import shutil
from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path

import pytest

from ptk.balance.game import PLAYER, Game, start_game
from ptk.balance.report import SCENARIO
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.actions import MoveLawyer, OpenOffice
from ptk.sim.geo.admissions import admitted_for, court_ok, holds, lead_check
from ptk.sim.geo.jurisdictions import (
    DataRules,
    JurisdictionDef,
    city_jurisdictions,
    of_office,
    office_bar,
    office_forums,
    register_provider,
)
from ptk.sim.geo.markets import local_factor, region_multiplier
from ptk.sim.geo.models import Office
from ptk.sim.geo.presence import breach_if
from ptk.sim.ledger import LedgerEntry
from ptk.sim.macro_seed import world_data
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState, with_person
from tests.integration.test_fixture_region import _write, _yaml
from tests.matters_support import solvent

DATA = Path(__file__).resolve().parents[2] / "data"
CITY = "hookville"
REGION = "hx"
ONSHORE, FREE_ZONE = "hkon", "hkfz"
ON_BAR, FZ_BAR, FZ_RFL = "hk_on", "hk_fz", "hk_fz_rfl"
ON_COURT, FZ_COURT, GROUP_COURT = "hk_court", "hk_fz_court", "hk_group_court"
STUB = "hookland_stub"
SEED = 2


class HooklandRules(DataRules):
    """The stub provider: the free zone's local-law work only by a lawyer admitted there
    (not registered), as Japan's rule needs a bengoshi in the office."""

    def may_staff(
        self,
        state: GameState,
        office: Office,
        person: object,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> bool:
        local = matter.law in ("", jurisdiction.key)
        return not local or FZ_BAR in getattr(person, "admissions", ())


def add_hookland(folder: Path) -> None:
    """Hookland, as data only (every file edited is a game data file)."""
    sc = _yaml(folder / "scenarios.yaml")
    sc["jurisdictions"] += [
        {"key": ON_BAR, "label": "Hookland bar"},
        {"key": FZ_BAR, "label": "Free zone bar"},
        {"key": FZ_RFL, "label": "Free zone registered foreign lawyers"},
    ]
    _write(folder / "scenarios.yaml", sc)

    courts = _yaml(folder / "courts.yaml")
    courts["courts"] += [
        {"key": ON_COURT, "label": "Hookland courts", "kind": "state", "pace": 1.0,
         "trial_bp": 2000, "judges": 3},
        {"key": FZ_COURT, "label": "Free zone courts", "kind": "state", "pace": 1.0,
         "trial_bp": 2000, "judges": 3},
        {"key": GROUP_COURT, "label": "Hookland group court", "kind": "state", "pace": 1.0,
         "trial_bp": 2000, "judges": 3},
    ]  # fmt: skip
    _write(folder / "courts.yaml", courts)

    bar = _yaml(folder / "bar_rules.yaml")
    ny = next(j for j in bar["jurisdictions"] if j["key"] == "us_ny")
    base = {**ny, "country": "zy", "regulator": "Its bar", "pro_hac_vice_cents": None}
    bar["jurisdictions"] += [
        {**base, "key": ON_BAR, "label": "Hookland",
         "local_advocate": {"fee_bp": 1500, "required": True}},
        {**base, "key": FZ_BAR, "label": "Free zone", "foreign_lead": True},
        {**base, "key": FZ_RFL, "label": "Free zone RFL", "registration_of": FZ_BAR,
         "registration_from": ["us_ny", "us_dc"], "registration_until": {"us_ny": [2006, 12]},
         "registration_cost_cents": 50000},
    ]  # fmt: skip
    bar["courts"].update({ON_COURT: ON_BAR, FZ_COURT: FZ_BAR, GROUP_COURT: FZ_BAR})
    bar["court_access"] = {GROUP_COURT: [{"bars": ["us_ny"], "to_ym": [2006, 12]}]}
    _write(folder / "bar_rules.yaml", bar)

    world = _yaml(folder / "jurisdictions.yaml")
    common = {"currency": "USD", "scale": "new_york", "career_path": "us_associate"}
    world["jurisdictions"] += [
        {
            **common,
            "key": ONSHORE,
            "label": "Hookland",
            "bar": [ON_BAR],
            "presence": [
                {
                    "type": "association",
                    "from_ym": [2005, 1],
                    "to_ym": [2005, 12],
                    "foreign_cap": 1,
                    "local_law": False,
                    "notice_months": 3,
                },
                {
                    "type": "licensed_firm",
                    "from_ym": [2006, 1],
                    "foreign_cap": 1,
                    "licence": {"months": 0, "cost_cents": 2500000},
                },
            ],
            "court": ON_COURT,
            "laws": {"*": {"us": 3000}},
        },
        {
            **common,
            "key": FREE_ZONE,
            "label": "Hookland free zone",
            "bar": [FZ_BAR, FZ_RFL],
            "presence": [{"type": "full_practice", "from_ym": [2005, 1]}],
            "court": FZ_COURT,
            "provider": STUB,
        },
    ]
    _write(folder / "jurisdictions.yaml", world)

    cities = _yaml(folder / "cities.yaml")
    london = next(c for c in cities["cities"] if c["key"] == "london")
    cities["cities"].append(
        {**london, "key": CITY, "label": "Hookville", "region": REGION, "jurisdiction": ON_BAR,
         "jurisdictions": [FZ_BAR], "macro": "hx_city", "demand": 0.5, "clients": 12,
         "aliases": []}
    )  # fmt: skip
    _write(folder / "cities.yaml", cities)

    regions = _yaml(folder / "regions.yaml")
    regions["regions"].append(
        {"key": REGION, "label": "Hookland", "countries": ["zy"], "hub": CITY, "macro": REGION,
         "names": "us", "schools": "us", "drivers": {"antitrust": "hx_competition"}}
    )  # fmt: skip
    _write(folder / "regions.yaml", regions)

    clients = _yaml(folder / "clients.yaml")
    clients["regional_clients"][REGION] = [
        {"name": "Hook Bank", "sector": "banking", "revenue_bn": 30},
        {"name": "Hook Energy", "sector": "energy", "revenue_bn": 20},
    ]
    _write(folder / "clients.yaml", clients)

    macro = _yaml(folder / "macro_history.yaml")
    macro["regions"][REGION] = [
        {"ym": [2005, 1], "values": {"ma": 1.0, "hx_competition": 1.0}},
        {"ym": [2012, 7], "values": {"ma": 0.8, "hx_competition": 1.3}},
        {"ym": [2018, 7], "values": {"ma": 1.1, "hx_competition": 1.1}},
        {"ym": [2025, 7], "values": {"ma": 0.95, "hx_competition": 1.4}},
    ]
    macro["regions"]["hx_city"] = [
        {"ym": [2005, 1], "values": {"ma": 1.2}},
        {"ym": [2015, 7], "values": {"ma": 0.9}},
        {"ym": [2025, 7], "values": {"ma": 1.05}},
    ]
    _write(folder / "macro_history.yaml", macro)

    balance = _yaml(folder / "balance.yaml")
    balance["macro"]["seeded"]["regional"] = {"series": [REGION, "hx_city"]}
    _write(folder / "balance.yaml", balance)


@pytest.fixture(scope="module")
def hookland(tmp_path_factory: pytest.TempPathFactory) -> tuple[GameData, Balance]:
    register_provider(STUB, HooklandRules)  # the stub, by name, before the data loads
    folder = tmp_path_factory.mktemp("hookland") / "data"
    shutil.copytree(DATA, folder)
    add_hookland(folder)
    return load_game_data(folder), solvent(load_balance(folder))


def _matter(client_id: int) -> Matter:
    """A non-contentious matter for a client (no court)."""
    return Matter(
        id=10**6,
        firm_id=PLAYER,
        client_id=client_id,
        practice="corporate_ma",
        kind_key="ma_deal",
        kind="deal",
        name="a deal",
        opened_turn=0,
        planned_months=6,
        expected_fees_cents=10**8,
        hours_needed_tenths=10**4,
    )


def _office(g: Game) -> Office:
    return next(o for o in g.state.geo.offices if o.city == CITY)


def _open(g: Game, jurisdiction: str | None, practice: str = "commercial_litigation") -> None:
    assert g.act(
        OpenOffice(
            actor_id=g.founder_id,
            city=CITY,
            seats=15,
            how="lateral_group",
            practice=practice,
            partners=2,
            associates=3,
            jurisdiction=jurisdiction,
        )
    )


@pytest.fixture(scope="module")
def onshore(hookland: tuple[GameData, Balance]) -> tuple[Game, list[str], list[tuple[str, str]]]:
    """A firm opens onshore (the city's default) as an association in January 2005 and plays
    to December 2006: (game, inbox kinds by month, ledger memos)."""
    data, balance = hookland
    g = start_game(data, balance, SEED, SCENARIO)
    _open(g, None)
    kinds: list[str] = []
    memos: list[tuple[str, str]] = []
    post = Game._post

    def recording(self: Game, entries: Iterable[LedgerEntry]) -> None:
        entries = list(entries)
        memos.extend((str(self.ym), e.memo) for e in entries if e.firm_id == PLAYER)
        post(self, entries)

    Game._post = recording  # type: ignore[method-assign]
    try:
        while g.ym < (2007, 1):
            ym = g.ym
            g.turn()
            kinds += [f"{ym}:{i.kind}" for i in g.logs if i.entity_id == PLAYER]
    finally:
        Game._post = post  # type: ignore[method-assign]
    return g, kinds, memos


def test_hookland_is_data(hookland: tuple[GameData, Balance]) -> None:
    data, _ = hookland
    assert [j.key for j in city_jurisdictions(data, CITY)] == [ONSHORE, FREE_ZONE]


def test_a_two_jurisdiction_city_whose_office_picks_one(hookland: tuple[GameData, Balance]) -> None:
    data, balance = hookland
    g = start_game(data, balance, SEED, SCENARIO)
    assert not g.act(
        OpenOffice(
            actor_id=g.founder_id,
            city=CITY,
            seats=15,
            how="lateral_group",
            practice="corporate_ma",
            partners=2,
            jurisdiction="ew",
        )
    )  # fmt: skip
    _open(g, FREE_ZONE, practice="corporate_ma")
    office = _office(g)
    assert office.jurisdiction == FREE_ZONE and of_office(data, office).key == FREE_ZONE
    assert office_bar(data, office) == FZ_BAR
    assert office_forums(data, office) == (FZ_COURT, None)  # its courts are the free zone's
    team = [p for p in g.lawyers() if p.city == CITY]
    assert team and all(FZ_BAR in p.admissions for p in team)  # admitted where it chose
    for _ in range(6):
        g.turn()
    local = {c.id for c in g.state.market.clients if c.city == CITY}
    courts = {m.court for m in g.state.market.matters if m.client_id in local and m.court}
    assert courts <= {FZ_COURT, GROUP_COURT}, courts


def test_an_office_ordered_to_convert_by_a_dated_rule(
    onshore: tuple[Game, list[str], list[tuple[str, str]]],
) -> None:
    g, kinds, memos = onshore
    office = _office(g)
    assert office.jurisdiction == "" and office.is_open
    assert office.presence == "licensed_firm"  # the association converted
    assert "(2005, 10):office_order" in kinds  # announced three months ahead (data's notice)
    assert "(2006, 1):office_order_applied" in kinds  # effective in January
    assert ("(2006, 1)", "Licence: Hookland licensed_firm") in memos  # the new type's licence


def test_local_law_work_refused_at_intake(
    onshore: tuple[Game, list[str], list[tuple[str, str]]],
) -> None:
    g, kinds, _ = onshore
    local = {c.id for c in g.state.market.clients if c.city == CITY}
    in_2005 = [m for m in g.state.market.matters if m.client_id in local and m.opened_turn < 12]
    assert in_2005, "the association took some work"
    assert {m.law for m in in_2005} == {"us"}  # only US-law work while local law was closed
    assert any(k.startswith("(2005") and k.endswith(":matter_refused") for k in kinds)
    later = [m for m in g.state.market.matters if m.client_id in local and m.opened_turn >= 12]
    assert "" in {m.law for m in later}  # the licensed firm takes local-law work


def test_a_case_led_through_a_mandatory_local_advocate(
    onshore: tuple[Game, list[str], list[tuple[str, str]]],
) -> None:
    g, _, memos = onshore
    cases = [m for m in g.state.market.matters if m.court == ON_COURT and m.lead_id is not None]
    assert cases, "a case in Hookland's courts"
    assert {m.advocate for m in cases} == {ON_BAR}  # every one, though its lead is admitted
    assert any(memo.startswith("Local advocate (Hookland)") for _ym, memo in memos)
    m = cases[0]
    assert court_ok(g.state.person(m.lead_id), m, g.data, ON_BAR, (2006, 6))


def test_a_foreign_cap_transfer_and_hire_refused(
    onshore: tuple[Game, list[str], list[tuple[str, str]]],
) -> None:
    g, _, _ = onshore
    office = _office(g)
    home = [p for p in g.lawyers() if p.city == g.state.player.home_city and not p.is_founder]
    first, second = home[0], home[1]
    assert g.act(MoveLawyer(actor_id=g.founder_id, person_id=first.id, office_id=office.id))
    # the cap is one foreign lawyer: a second transfer is refused, and so is a hire
    assert not g.act(MoveLawyer(actor_id=g.founder_id, person_id=second.id, office_id=office.id))
    hire = replace(second, id=10**6 - 1, city=CITY)
    assert breach_if(g.state, office, g.data, joining=(hire,)) is not None
    local = replace(hire, admissions=(ON_BAR,))
    assert breach_if(g.state, office, g.data, joining=(local,)) is None  # a local hire is not


def test_a_dated_right_that_ends(hookland: tuple[GameData, Balance]) -> None:
    data, balance = hookland
    g = start_game(data, balance, SEED, SCENARIO)
    ny = next(p for p in g.lawyers() if p.admissions == ("us_ny",))
    reg = replace(ny, admissions=("us_ny", FZ_RFL))
    both = replace(ny, admissions=("us_dc", "us_ny", FZ_RFL))
    advice = _matter(g.state.market.clients[0].id)
    assert holds(reg, FZ_RFL, data, (2006, 12)) and not holds(reg, FZ_RFL, data, (2007, 1))
    assert holds(both, FZ_RFL, data, (2007, 1))  # another qualifying admission keeps it
    assert admitted_for(reg, advice, FZ_BAR, data, (2006, 12))
    assert not admitted_for(reg, advice, FZ_BAR, data, (2007, 1))
    case = replace(advice, court=GROUP_COURT)  # a court open to New York lawyers to 2006
    assert court_ok(ny, case, data, "us_ny", (2006, 12))
    assert not court_ok(ny, case, data, "us_ny", (2007, 1))


def test_the_stub_provider_is_asked_at_staffing(hookland: tuple[GameData, Balance]) -> None:
    data, balance = hookland
    g = start_game(data, balance, SEED, SCENARIO)
    _open(g, FREE_ZONE, practice="corporate_ma")
    office = _office(g)
    client = next(c for c in g.state.market.clients if c.city == CITY)
    m = _matter(client.id)
    reg = next(p for p in g.lawyers() if p.admissions == ("us_ny",))
    state = with_person(g.state, replace(reg, admissions=("us_ny", FZ_RFL)))
    registered = state.person(reg.id)
    ok = lead_check(state, m, data)
    assert office_bar(data, office) == FZ_BAR
    assert not ok(registered)  # local law: a registered foreign lawyer may not lead (the stub)
    assert ok(registered) is False and lead_check(state, replace(m, law="us"), data)(registered)


def test_a_regional_series_seeded_after_2025(hookland: tuple[GameData, Balance]) -> None:
    data, balance = hookland
    w1, w1b, w2 = (world_data(data, balance, s) for s in (11, 11, 12))
    path = [region_multiplier(w1.macro, REGION, "ma", (y, 7)) for y in range(2026, 2035)]
    assert path == [region_multiplier(w1b.macro, REGION, "ma", (y, 7)) for y in range(2026, 2035)]
    assert path != [region_multiplier(w2.macro, REGION, "ma", (y, 7)) for y in range(2026, 2035)]
    assert len(set(path)) > 3  # it moves after history
    held = region_multiplier(data.macro, REGION, "ma", (2025, 12))
    assert region_multiplier(w1.macro, REGION, "ma", (2025, 12)) == pytest.approx(held)
    assert region_multiplier(w1.macro, REGION, "ma", (2025, 9)) == pytest.approx(held)
    assert "hx_city" in w1.macro.regions  # a city's own series, seeded too
    # the city's series replaces its region's, and the region's driver leads antitrust
    city = data.geo.city(CITY)
    ma, antitrust = data.practice("corporate_ma"), data.practice("antitrust")
    size = city.demand * city.mix.get("corporate_ma", 1.0)
    want = size * region_multiplier(w1.macro, "hx_city", "ma", (2030, 1))
    assert local_factor(ma, city, (2030, 1), w1) == pytest.approx(want)
    size = city.demand * city.mix.get("antitrust", 1.0)
    want = size * region_multiplier(w1.macro, "hx_city", "hx_competition", (2030, 1))
    assert local_factor(antitrust, city, (2030, 1), w1) == pytest.approx(want)
