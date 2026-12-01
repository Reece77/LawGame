"""PT-M19c sub-task 4: a third region added only as data.

The fixture copies `backend/data`, adds Fixtureland to the YAML (its own pegged currency, a
jurisdiction with its bar, a local pay scale, a local court and arbitral seat, a region with its
names, real clients, school tiers and macro series, a city and a rival based there) and loads it
with the game's loader: no code changes, and the loader's validation runs. A firm opens an
office there in its first month (a team lift from the local rival) and plays 36 months: local
hiring (the lift, then a lateral search whose candidates are named from the region's pool),
intake (a case heard in the local court or seat), billing in the local currency,
consolidation, partner flight, the rankings and a merger approach to the local rival.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

from ptk.balance.game import Game, start_game
from ptk.balance.report import SCENARIO
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.geo.cities import person_region, rival_region
from ptk.sim.geo.consolidation import consolidated
from ptk.sim.geo.jurisdictions import local_forums, office_currency
from ptk.sim.geo.regions import city_region
from ptk.sim.ledger import books
from ptk.sim.mergers.actions import ApproachFirm
from ptk.sim.recruitment.actions import OpenSearch
from tests.matters_support import solvent

DATA = Path(__file__).resolve().parents[2] / "data"
CITY = "fixtureville"
REGION = "xr"
RIVAL = "fixture_partners"
CURRENCY = "XFX"
MONTHS = 36
SEED = 3


def _yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _write(path: Path, value: Any) -> None:
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(value, fh, sort_keys=False)


def add_fixture_region(folder: Path) -> None:
    """Fixtureland, as data only (every file edited is a game data file)."""
    cur = _yaml(folder / "currencies.yaml")  # appended: currencies' order is their stream key
    cur["currencies"].append(
        {
            "code": CURRENCY,
            "label": "Fixture florin",
            "minor_units": 2,
            "peg": {"rate": 4.0, "band": [4.0, 4.0]},
            "src": "[A] a fixture",
        }
    )
    _write(folder / "currencies.yaml", cur)

    sc = _yaml(folder / "scenarios.yaml")
    sc["jurisdictions"].append({"key": "xl_bar", "label": "Fixtureland bar"})
    _write(folder / "scenarios.yaml", sc)

    courts = _yaml(folder / "courts.yaml")
    courts["courts"] += [
        {"key": "xl_court", "label": "Fixtureland High Court", "kind": "state", "pace": 1.0,
         "trial_bp": 2000, "judges": 3},
        {"key": "xl_arb", "label": "Fixtureland arbitration", "kind": "arbitration", "pace": 1.0,
         "trial_bp": 4000, "judges": 3},
    ]  # fmt: skip
    _write(folder / "courts.yaml", courts)

    bar = _yaml(folder / "bar_rules.yaml")
    ny = next(j for j in bar["jurisdictions"] if j["key"] == "us_ny")
    bar["jurisdictions"].append(
        {**ny, "key": "xl_bar", "label": "Fixtureland", "country": "zz", "regulator": "Its bar"}
    )
    bar["courts"].update({"xl_court": "xl_bar", "xl_arb": None})
    bar["scales"]["xland"] = [
        {"from_ym": [2005, 1], "trainee_cents": [3000000, 3500000], "associate_bp": 6000},
        {"from_ym": [2006, 5], "trainee_cents": [3100000, 3600000], "associate_bp": 6200},
    ]
    _write(folder / "bar_rules.yaml", bar)

    world = _yaml(folder / "jurisdictions.yaml")
    world["jurisdictions"].append(
        {
            "key": "xland",
            "label": "Fixtureland",
            "currency": CURRENCY,
            "bar": ["xl_bar"],
            "presence": [{"type": "full_practice", "from_ym": [2005, 1]}],
            "scale": "xland",
            "career_path": "us_associate",
            "court": "xl_court",
            "arbitration": "xl_arb",
            "rate_bp": 8000,
            "rivals": [RIVAL],
        }
    )
    _write(folder / "jurisdictions.yaml", world)

    cities = _yaml(folder / "cities.yaml")
    london = next(c for c in cities["cities"] if c["key"] == "london")
    cities["cities"].append(
        {
            **london,
            "key": CITY,
            "label": "Fixtureville",
            "region": REGION,
            "jurisdiction": "xl_bar",
            "demand": 0.5,
            "clients": 12,
            "aliases": [],
        }
    )
    _write(folder / "cities.yaml", cities)

    regions = _yaml(folder / "regions.yaml")
    regions["regions"].append(
        {"key": REGION, "label": "Fixtureland", "countries": ["zz"], "hub": CITY, "macro": REGION,
         "names": REGION}
    )  # fmt: skip
    _write(folder / "regions.yaml", regions)

    names = _yaml(folder / "names.yaml")
    names["names"][REGION] = {
        "first": ["Alda", "Bram", "Cleo", "Dov", "Elin", "Fenn", "Gita", "Hal"],
        "last": ["Quillfeather", "Ravensworth", "Saltmarsh", "Thornbury", "Underhay", "Vellacott"],
    }
    _write(folder / "names.yaml", names)

    clients = _yaml(folder / "clients.yaml")
    clients["regional_clients"][REGION] = [
        {"name": "Fixture Bank", "sector": "banking", "revenue_bn": 30},
        {"name": "Fixture Energy", "sector": "energy", "revenue_bn": 20},
        {"name": "Fixture Industries", "sector": "industrials", "revenue_bn": 12},
    ]
    _write(folder / "clients.yaml", clients)

    schools = _yaml(folder / "schools.yaml")
    schools["school_tiers"] += [
        {"key": "xl_top", "label": "Fixtureland top", "region": REGION, "available_in": "v1",
         "ca_shift": 4, "pa_shift": 5},
        {"key": "xl_other", "label": "Fixtureland other", "region": REGION, "available_in": "v1",
         "ca_shift": -2, "pa_shift": -2},
    ]  # fmt: skip
    _write(folder / "schools.yaml", schools)

    macro = _yaml(folder / "macro_history.yaml")
    macro["regions"][REGION] = [
        {"ym": [2005, 1], "values": {"ma": 1.0, "lending": 1.0}},
        {"ym": [2006, 7], "values": {"ma": 0.8, "lending": 0.9}, "note": "a fixture slowdown"},
    ]
    _write(folder / "macro_history.yaml", macro)

    firms = _yaml(folder / "firms.yaml")
    cc = next(f for f in firms["firms"] if f["key"] == "clifford_chance")
    firms["firms"].append(
        {**cc, "key": RIVAL, "name": "Fixture Partners", "short": "Fixture", "hq": CITY}
    )
    _write(folder / "firms.yaml", firms)

    balance = _yaml(folder / "balance.yaml")  # the campus visits the region's tiers (data)
    balance["campus"]["per_tier"].update({"xl_top": 3, "xl_other": 3})
    _write(folder / "balance.yaml", balance)


@pytest.fixture(scope="module")
def fixture_data(tmp_path_factory: pytest.TempPathFactory) -> tuple[GameData, Balance]:
    folder = tmp_path_factory.mktemp("fixture_data") / "data"
    shutil.copytree(DATA, folder)
    add_fixture_region(folder)
    return load_game_data(folder), solvent(load_balance(folder))  # the books, not survival


def test_the_fixture_region_is_data(fixture_data: tuple[GameData, Balance]) -> None:
    data, _ = fixture_data
    assert data.regions.get(REGION).hub == CITY
    assert rival_region(data, CITY) == REGION
    assert local_forums(data, CITY) == ("xl_court", "xl_arb")
    assert data.geo.scale_row("xland", (2006, 6)) is not None
    # its schools: a campus in the region visits them (campus searches hire into the home
    # office, so only the home region's are drawn in play; PT-M1b's rule, unchanged)
    schools = city_region(data, CITY).school_region
    assert [t.key for t in data.school_tiers if t.region == schools] == ["xl_top", "xl_other"]


def _office_id(g: Game) -> int | None:
    o = next((o for o in g.state.geo.firm_offices(1) if o.city == CITY), None)
    return o.id if o is not None else None


def _play(data: GameData, balance: Balance) -> tuple[Game, dict[str, object]]:
    g = start_game(data, balance, SEED, SCENARIO)
    seen: dict[str, Any] = {
        "approach": False,
        "abroad": set(),
        "drawn": set(),
        "forums": set(),
        "peak": 0,
    }
    practice = data.practice_role("banking_finance").key
    for _ in range(MONTHS):
        mp = g.founder_id
        if _office_id(g) is None:
            g.act(
                OpenOffice(
                    actor_id=mp,
                    city=CITY,
                    seats=15,
                    how="team_lift",
                    practice="commercial_litigation",
                    rival_key=RIVAL,
                    partners=3,
                    associates=6,
                )
            )
        elif g.ym == (2005, 3):  # local hiring: a lateral search
            g.act(OpenSearch(actor_id=mp, role=practice, channel="recruiter", city=CITY))
        elif g.ym >= (2007, 1) and not seen["approach"]:  # the merger approach
            seen["approach"] = g.act(ApproachFirm(actor_id=mp, rival_key=RIVAL, form="verein"))
        g.turn()
        for p in g.state.people:
            if p.city == CITY and state_employed(g, p.id) is None:
                seen["drawn"].add(p.id)  # a local search's candidate (not yet on the books)
        local_clients = {c.id for c in g.state.market.clients if c.city == CITY}
        seen["forums"].update(
            m.court
            for m in g.state.market.matters
            if m.client_id in local_clients and m.court is not None
        )
        local = [p for p in g.lawyers() if p.city == CITY]
        seen["peak"] = max(seen["peak"], len(local))
        seen["abroad"].update(person_region(g.state, 1, p, data) for p in local)
    return g, seen


def state_employed(g: Game, person_id: int) -> object:
    return g.state.employment_of(person_id)


def test_the_fixture_region_plays_36_months(fixture_data: tuple[GameData, Balance]) -> None:
    data, balance = fixture_data
    g, seen = _play(data, balance)
    state = g.state
    oid = _office_id(g)
    assert oid is not None  # the office opened (a team lift from the local rival)
    office = state.geo.office(oid)
    assert office is not None and office_currency(data, office) == CURRENCY
    # hiring: the office's people, named from the region's pool
    assert seen["peak"] >= 9  # the lifted team (three partners, six associates)
    pool = data.names[REGION]
    drawn = [state.person(pid) for pid in seen["drawn"]]
    assert drawn and all(p.last_name in pool.last for p in drawn)  # local candidates, local names
    assert seen["abroad"] == {REGION}  # flight reads them as abroad (not home)
    # intake: the region's real clients, and a case heard in the local court or seat
    clients = {c.id: c for c in state.market.clients if c.city == CITY}
    assert {"Fixture Bank", "Fixture Energy"} <= {c.name for c in clients.values()}
    assert {c.country for c in clients.values()} == {REGION}
    assert seen["forums"] and seen["forums"] <= {"xl_court", "xl_arb"}  # heard locally
    # billing in the local currency, and consolidation
    local_books = {k: v for k, v in books(g.balances).items() if k[2] == CURRENCY}
    assert local_books and sum(local_books.values()) == 0  # the office's books, in florins
    out = consolidated(state, g.balances, data, 1)
    assert sum(out.lines.values()) == 0 and CURRENCY in out.net_assets
    assert any(c == CURRENCY for _f, c, _n, _h in state.geo.fx)
    # the rankings are the home region's: the local rival is not in its tables
    assert seen["approach"], "the merger approach to the local rival was made"
    assert state.standing.rankings.league or state.standing.rankings.bands
    fixture_firm = state.rivals.by_key(RIVAL)
    assert fixture_firm is not None
    in_tables = {r.firm_id for r in state.standing.rankings.league}
    assert fixture_firm.id not in in_tables
