"""PT-M21 sub-task 2: Asia-Pacific's rules providers (ADR PT-0022 4, 12-14; dossier s1).

A game is started and offices and lawyers are placed by hand in the region's cities, so each
provider is asked directly, with the state, office and matter in hand.
"""

from __future__ import annotations

from dataclasses import replace
from functools import cache

import pytest
from simcore.people.models import Person

from ptk.balance.game import start_game
from ptk.balance.report import SCENARIO
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import GameData
from ptk.sim.geo.jurisdictions import JurisdictionDef, provider
from ptk.sim.geo.models import Office, with_office
from ptk.sim.geo.presence import local_bars
from ptk.sim.geo.rules.asia_pacific import (
    PRC_RO_MONTHS_BEFORE_ASSOCIATION,
    PRC_TAX_BP_BEFORE_2008,
    PrcRules,
)
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState, with_person
from tests.matters_support import solvent

from .test_pt_m19d import _matter

ASIA = ("hk", "cn", "cn_ftz", "sg", "jp", "au")


@cache
def _base() -> tuple[GameData, GameState]:
    from ptk.balance import state_cache as m30

    data = load_game_data(m30.DATA)
    g = start_game(data, solvent(load_balance(m30.DATA)), 1, SCENARIO)
    return data, g.state


def _registration(data: GameData, jur: JurisdictionDef) -> tuple[str, ...]:
    """The jurisdiction's registration bar, if it has one."""
    return tuple(b for b in jur.bar if b not in local_bars(jur, data))[:1]


def _place(
    *,
    city: str,
    jurisdiction: str = "",
    presence: str,
    local: int = 0,
    foreign: int = 0,
    opened_turn: int = 0,
    turn: int | None = None,
    extra: tuple[Office, ...] = (),
) -> tuple[GameData, GameState, Office, list[Person]]:
    """An office of firm 1 with `local` lawyers admitted locally and `foreign` registered (the
    starting firm has four lawyers)."""
    data, state = _base()
    office = Office(
        id=50, firm_id=1, city=city, seats=15, opened_turn=opened_turn, how="organic",
        term_months=120, rent_cents=1, fit_out_cents=1, lease_start_turn=opened_turn,
        presence=presence, jurisdiction=jurisdiction,  # type: ignore[arg-type]
    )  # fmt: skip
    geo = with_office(state.geo, office)
    for o in extra:
        geo = with_office(geo, o)
    state = replace(state, geo=geo)
    if turn is not None:
        state = replace(state, turn=turn)
    jur = (
        data.world.get(jurisdiction)
        if jurisdiction
        else data.world.of_bar(data.geo.city(city).jurisdiction)
    )
    assert jur is not None
    home = sorted(local_bars(jur, data))[0]
    reg = _registration(data, jur)
    lawyers = [
        p for pid in state.staff_ids(1) if data.role((p := state.person(pid)).role).kind == "lawyer"
    ]
    placed: list[Person] = []
    for i, p in enumerate(lawyers[: local + foreign]):
        bars = (home,) if i < local else (*p.admissions, *reg)
        q = replace(p, city=city, admissions=bars)
        state = with_person(state, q)
        placed.append(q)
    return data, state, office, placed


def _jur(data: GameData, key: str) -> JurisdictionDef:
    return data.world.get(key)


def _local(m: Matter) -> Matter:
    return replace(m, law="")


def test_every_region_jurisdiction_has_its_provider_and_rows() -> None:
    data, _ = _base()
    names = {j: _jur(data, j).provider for j in ASIA}
    assert names == {
        "hk": "hong_kong_rules", "cn": "prc_rules", "cn_ftz": "prc_rules",
        "sg": "singapore_rules", "jp": "japan_rules", "au": "data",
    }  # fmt: skip
    for key in ASIA:
        assert type(provider(_jur(data, key))).__name__  # registered: the loader checked it


@pytest.mark.parametrize("presence", ["representative_office", "association"])
def test_no_prc_law_work_under_any_presence(presence: str) -> None:
    jurisdiction = "cn_ftz" if presence == "association" else ""
    city = "shanghai"
    data, state, office, _ = _place(
        city=city, jurisdiction=jurisdiction, presence=presence, foreign=2, turn=180
    )
    jur = _jur(data, jurisdiction or "cn")
    rules = provider(jur)
    for law in ("", "cn", "cn_ftz"):
        m = _matter(law=law, practice="capital_markets")
        assert rules.may_take(state, office, m, jur, data, (2020, 1)) is not None, law
    assert not rules.local_law_allowed(presence, jur, (2034, 12))  # type: ignore[arg-type]
    # foreign-law work in an open practice is taken (the RO's licence long granted)
    us = _matter(law="us", practice="capital_markets")
    assert rules.may_take(state, office, us, jur, data, (2020, 1)) is None


def test_no_jurisdiction_assigns_prc_law_to_another_office() -> None:
    data, _ = _base()
    prc = {j.key for j in data.world.jurisdictions if j.provider == "prc_rules"}
    for j in data.world.jurisdictions:
        if j.key in prc:
            continue
        for shares in j.laws.values():
            assert not prc & set(shares), j.key


def test_the_association_opens_only_in_the_zone_from_its_date_after_three_years() -> None:
    data, state = _base()
    ftz = _jur(data, "cn_ftz")
    rules = provider(ftz)
    assert any(b in ftz.bar for b in data.geo.city("shanghai").jurisdictions)
    assert not any(
        b in ftz.bar for c in data.geo.cities if c.key != "shanghai" for b in c.jurisdictions
    )
    # before December 2014: closed
    assert rules.may_open(state, 1, "shanghai", "association", ftz, data, (2014, 11))
    # from December 2014, without a PRC representative office: refused
    turn = 119  # December 2014
    s = replace(state, turn=turn)
    assert rules.may_open(s, 1, "shanghai", "association", ftz, data, (2014, 12))
    # with a Beijing representative office open three years: allowed
    ro = Office(
        id=60, firm_id=1, city="beijing", seats=15, opened_turn=turn - 36, how="organic",
        term_months=120, rent_cents=1, fit_out_cents=1, lease_start_turn=turn - 36,
        presence="representative_office",
    )  # fmt: skip
    s2 = replace(s, geo=with_office(s.geo, ro))
    assert rules.may_open(s2, 1, "shanghai", "association", ftz, data, (2014, 12)) is None
    young = replace(ro, opened_turn=turn - PRC_RO_MONTHS_BEFORE_ASSOCIATION + 1)
    s3 = replace(s, geo=with_office(s.geo, young))
    assert rules.may_open(s3, 1, "shanghai", "association", ftz, data, (2014, 12))


def test_prc_tax_is_33_percent_before_2008() -> None:
    data, _ = _base()
    cn = _jur(data, "cn")
    rules = provider(cn)
    assert rules.tax_bp(cn, (2007, 12)) == PRC_TAX_BP_BEFORE_2008
    assert rules.tax_bp(cn, (2008, 1)) == cn.tax_bp == 2500
    assert isinstance(rules, PrcRules)


def test_singapore_licence_opens_only_its_permitted_areas() -> None:
    data, state, office, _ = _place(
        city="singapore", presence="licensed_firm", local=2, foreign=2, turn=60
    )
    sg = _jur(data, "sg")
    rules = provider(sg)
    ym = (2010, 1)
    permitted = sg.presence_rule("licensed_firm", ym)
    assert permitted is not None and permitted.licence is not None and permitted.practices
    for practice in data.practice_keys:
        local = rules.may_take(state, office, _matter(law="", practice=practice), sg, data, ym)
        assert (local is None) == (practice in permitted.practices), practice
        foreign = rules.may_take(state, office, _matter(law="ew", practice=practice), sg, data, ym)
        assert foreign is None, practice  # foreign-law work is open in every practice
        assert rules.practice_open(practice, "licensed_firm", sg, ym)
    # before December 2008 there is no licence to take
    assert rules.may_open(state, 1, "singapore", "licensed_firm", sg, data, (2008, 11))
    assert rules.may_open(state, 1, "singapore", "licensed_firm", sg, data, (2008, 12)) is None


def test_singapore_licence_is_pending_for_its_months() -> None:
    data, state, office, _ = _place(
        city="singapore", presence="licensed_firm", local=2, opened_turn=60, turn=61
    )
    sg = _jur(data, "sg")
    m = _matter(law="ew", practice="corporate_ma")
    assert provider(sg).may_take(state, office, m, sg, data, (2010, 2)) is not None


def test_japan_law_work_only_with_a_bengoshi_who_leads_it() -> None:
    ym = (2006, 1)
    data, state, office, people = _place(city="tokyo", presence="licensed_firm", foreign=2, turn=12)
    jp = _jur(data, "jp")
    rules = provider(jp)
    local_m = _matter(law="", practice="corporate_ma")
    assert rules.may_take(state, office, local_m, jp, data, ym) is not None  # no bengoshi
    us_m = _matter(law="us", practice="corporate_ma")
    assert rules.may_take(state, office, us_m, jp, data, ym) is None
    data, state, office, people = _place(
        city="tokyo", presence="licensed_firm", local=1, foreign=2, turn=12
    )
    assert rules.may_take(state, office, local_m, jp, data, ym) is None
    bengoshi, gaiben = people[0], people[1]
    assert rules.may_staff(state, office, bengoshi, local_m, jp, data, ym)
    assert not rules.may_staff(state, office, gaiben, local_m, jp, data, ym)
    assert rules.may_staff(state, office, gaiben, us_m, jp, data, ym)
    # before April 2005 the gaiben office's row allows no local-law work at all
    assert not rules.local_law_allowed("licensed_firm", jp, (2005, 3))
    assert rules.local_law_allowed("licensed_firm", jp, (2005, 4))


def test_hong_kong_full_practice_keeps_one_to_one() -> None:
    ym = (2010, 1)
    hk_m = _matter(law="", practice="corporate_ma")
    data, state, office, _ = _place(
        city="hong_kong", presence="full_practice", local=1, foreign=2, turn=60
    )
    hk = _jur(data, "hk")
    rules = provider(hk)
    assert rules.may_take(state, office, hk_m, hk, data, ym) is not None  # 2 foreign > 1 local
    assert rules.may_take(state, office, _matter(law="us"), hk, data, ym) is None
    data, state, office, _ = _place(
        city="hong_kong", presence="full_practice", local=2, foreign=2, turn=60
    )
    assert rules.may_take(state, office, hk_m, hk, data, ym) is None  # 1:1
    # a registered foreign firm advises on foreign law only
    data, state, office, _ = _place(
        city="hong_kong", presence="licensed_firm", local=2, foreign=1, turn=60
    )
    assert rules.may_take(state, office, hk_m, hk, data, ym) is not None
