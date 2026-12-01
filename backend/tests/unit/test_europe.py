"""PT-M20 sub-task 2: Europe's jurisdictions, bars and cities (docs/research/europe.md).

- every Europe row loads with each value cited or marked (S, D or A);
- a US firm opens an office in Paris, Frankfurt and Brussels under each one's dated rules: full
  practice in euros, at the local court and seat, and a partner who moves seeks the local route
  (the Art. 100 exam in Paris, s206 registration in Frankfurt, the B-list in Brussels);
- only an office in Brussels brings Brussels's market, which is EU competition and regulatory work.
"""

from __future__ import annotations

import re
from dataclasses import replace
from types import SimpleNamespace

import pytest

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo import jurisdictions as gj
from ptk.sim.geo.admissions import admitted_for
from tests.geo_support import open_london
from tests.matters_support import game

EUROPE = ("paris", "frankfurt", "brussels")
JURISDICTIONS = {"paris": "fr", "frankfurt": "de", "brussels": "be"}
TAG = re.compile(r"\[(S|D|A|D/A|S·snip)\]")


def test_rows_cite_their_source(data: GameData) -> None:
    for key in JURISDICTIONS.values():
        j = data.world.get(key)
        assert TAG.search(j.src), key
        assert all(TAG.search(p.src) for p in j.presence), key
        assert j.currency == "EUR"
        rules = data.geo.rules(key)
        assert rules is not None and TAG.search(rules.src), key
        assert all(TAG.search(o.src) for o in rules.ownership), key
        for bar in j.bar[1:]:  # registration bars
            reg = data.geo.rules(bar)
            assert reg is not None and TAG.search(reg.src), bar
    for city in EUROPE:
        c = data.geo.city(city)
        assert c.region == "eu" and TAG.search(c.src), city
        assert c.mix.keys() == {p.key for p in data.practices}, city
        rows = data.geo.scales[gj.of_city(data, city).scale]
        assert rows and all(TAG.search(r.src) for r in rows), city


def test_euro_scales_follow_the_dossier(data: GameData) -> None:
    """Frankfurt's US-firm associates near New York's scale, Paris and Brussels near half."""
    assert data.geo.scale_row("frankfurt", (2016, 7)).associate_bp == 8600  # type: ignore[union-attr]
    assert data.geo.scale_row("paris", (2024, 1)).associate_bp == 4800  # type: ignore[union-attr]


@pytest.mark.parametrize("city", EUROPE)
def test_a_us_firm_opens_each_city(city: str, data: GameData, balance: Balance) -> None:
    state = game(data, balance, 1)
    out = open_london(state, data, balance, how="organic", city=city, seats=5)
    office = next(o for o in out.state.geo.offices if o.city == city)
    assert office.presence == "full_practice"
    assert gj.office_currency(data, office) == "EUR"
    jur = gj.of_city(data, city)
    assert jur.presence_open((2005, 1)) == ("full_practice",)
    assert data.geo.city(city).jurisdiction == JURISDICTIONS[city]
    # the city's clients join the market, the region's names and country
    local = [c for c in out.state.market.clients if c.city == city]
    assert len(local) >= data.geo.city(city).clients
    assert all(c.country == "eu" for c in local if not c.real)


def test_a_moving_partner_takes_the_local_route(data: GameData, balance: Balance) -> None:
    """Paris: the Art. 100 exam (no German-style registration); Frankfurt: s206 registration,
    which leads no German-law matter; Brussels: the B-list, which leads advisory work only."""
    routes: dict[str, set[str]] = {}
    for city in EUROPE:
        state = game(data, balance, 1)
        out = open_london(state, data, balance, how="organic", city=city, seats=5)
        moved = next(p for p in out.state.people if p.city == city)
        routes[city] = set(moved.admissions) | {
            f"exam:{e.jurisdiction}" for e in out.state.geo.exams if e.person_id == moved.id
        }
    assert "exam:fr" in routes["paris"]
    assert "de_206" in routes["frankfurt"]
    assert "be_blist" in routes["brussels"]
    de, be = data.geo.rules("de"), data.geo.rules("be")
    assert de is not None and not de.foreign_lead
    assert be is not None and be.foreign_lead


def test_registration_leads_only_what_its_bar_allows(data: GameData, balance: Balance) -> None:
    """A B-list lawyer leads advisory work in Brussels, not a case; a s206 registrant leads no
    German-law matter."""
    state = game(data, balance, 1)
    person = next(p for p in state.people if p.admissions)
    for kind in ("transaction", "case"):
        matter = SimpleNamespace(kind=kind)
        for bar, base, advisory in (("de_206", "de", False), ("be_blist", "be", True)):
            registered = replace(person, admissions=(*person.admissions, bar))
            ok = admitted_for(registered, matter, base, data)  # type: ignore[arg-type]
            assert ok is (advisory and kind == "transaction"), (bar, kind)


def test_brussels_is_eu_competition_work(data: GameData) -> None:
    brussels = data.geo.city("brussels")
    assert max(brussels.mix, key=brussels.mix.__getitem__) == "antitrust"
    assert brussels.mix["financial_regulation"] > 3


def test_local_forums(data: GameData) -> None:
    assert (data.world.get("fr").court, data.world.get("fr").arbitration) == (
        "fr_commercial",
        "icc",
    )
    assert data.geo.court_jurisdiction("de_commercial") == "de"
    assert data.geo.court_jurisdiction("cepani") is None
