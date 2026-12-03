"""PT-M22 sub-task 2: the Gulf's jurisdictions and providers on the frame's hooks (docs/research/
gulf.md s2, s7). Each centre opens only from its dated start; onshore court work never runs
without a local advocate; Saudi presence follows its dated rules (association to December 2023,
converted by the data's orders to the March 2023 licence; the joint venture's Saudi partners;
the 2022 regulation's conditions); the UAE's nationals rule and 9% tax; the pegs hold to 2034.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from functools import cache

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from simcore.kernel.calendar import ym_to_turn

from ptk.balance.game import PLAYER, Game, start_game
from ptk.balance.report import SCENARIO
from ptk.balance.state_cache import loaded
from ptk.sim.geo.actions import OpenOffice
from ptk.sim.geo.admissions import advocate_needed, lead_check
from ptk.sim.geo.jurisdictions import BP, city_jurisdictions, of_office, provider
from ptk.sim.geo.models import Office
from ptk.sim.geo.presence import breach_if, is_local, orders_month, take_refusal
from ptk.sim.macro_seed import world_data
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState, with_person

SEED = 3
CENTRES = {"ae_difc": (2006, 1), "ae_adgm": (2015, 10), "qa_qfc": (2006, 1)}


@cache
def _game() -> Game:
    data, balance = loaded()
    return start_game(data, balance, SEED, SCENARIO)


def _fresh() -> Game:
    data, balance = loaded()
    return start_game(data, balance, SEED, SCENARIO)


def _at(state: GameState, ym: tuple[int, int]) -> GameState:
    return replace(state, turn=ym_to_turn(*ym, state.save_meta.start_ym))


def _matter(g: Game, client_id: int, **kw: object) -> Matter:
    base = Matter(
        id=10**6, firm_id=PLAYER, client_id=client_id, practice="corporate_ma",
        kind_key="ma_deal", kind="deal", name="a deal", opened_turn=g.state.turn,
        planned_months=6, expected_fees_cents=10**8, hours_needed_tenths=10**4,
    )  # fmt: skip
    return replace(base, **kw)  # type: ignore[arg-type]


def _open(g: Game, city: str, jurisdiction: str | None, **kw: object) -> Office:
    action = OpenOffice(
        actor_id=g.founder_id, city=city, seats=15, how="lateral_group",
        practice="commercial_litigation", partners=2, associates=3, jurisdiction=jurisdiction,
    )  # fmt: skip
    assert g.act(replace(action, **kw)), "refused"
    return next(o for o in g.state.geo.offices if o.city == city and o.is_open)


def test_the_cities_and_their_jurisdictions() -> None:
    data, _ = loaded()
    got = {c: [j.key for j in city_jurisdictions(data, c)] for c in ("dubai", "abu_dhabi", "doha")}
    assert got == {
        "dubai": ["ae", "ae_difc"],
        "abu_dhabi": ["ae", "ae_adgm"],
        "doha": ["qa", "qa_qfc"],
    }
    assert [j.key for j in city_jurisdictions(data, "riyadh")] == ["sa"]
    regions = {c: data.geo.city(c).region for c in ("dubai", "abu_dhabi", "riyadh", "doha")}
    assert regions == {"dubai": "uae", "abu_dhabi": "uae", "riyadh": "saudi", "doha": "qatar"}
    for key in ("uae", "saudi", "qatar"):  # one region a country, each on the Gulf series
        r = data.regions.get(key)
        assert r.macro == "gulf" and r.drivers == {"private_equity": "sovereign"}
    real = {
        r: {c.name for c in data.clients.regional_clients[r]} for r in ("uae", "saudi", "qatar")
    }
    assert "Saudi Aramco" in real["saudi"] and "Saudi Aramco" not in real["uae"]


@pytest.mark.parametrize("key", sorted(CENTRES))
def test_each_centre_opens_only_from_its_dated_start(key: str) -> None:
    data, _ = loaded()
    g = _game()
    jur = data.world.get(key)
    start = CENTRES[key]
    before = (start[0], start[1] - 1) if start[1] > 1 else (start[0] - 1, 12)
    rules = provider(jur)
    assert rules.may_open(g.state, PLAYER, "dubai", "licensed_firm", jur, data, start) is None
    assert rules.may_open(g.state, PLAYER, "dubai", "licensed_firm", jur, data, before)
    for ym in ((2025, 12), (2034, 12)):
        assert jur.best_presence(ym) == "licensed_firm"


def test_the_difc_is_refused_in_2005_and_onshore_dubai_is_not() -> None:
    g = _fresh()
    assert not g.act(
        OpenOffice(
            actor_id=g.founder_id, city="dubai", seats=15, how="lateral_group",
            practice="corporate_ma", partners=2, jurisdiction="ae_difc",
        )
    )  # fmt: skip
    office = _open(g, "dubai", None)
    assert office.jurisdiction == "" and of_office(g.data, office).key == "ae"
    team = [p for p in g.lawyers() if p.city == "dubai"]
    assert team and all("ae" in p.admissions for p in team)  # a lateral group is local


def test_onshore_court_work_never_runs_without_a_local_advocate() -> None:
    """Every case in an onshore UAE or Qatari court goes through a local advocate, whoever
    leads it; a centre's own court needs none for a lawyer registered there."""
    data, _ = loaded()
    g = _game()
    lead = g.lawyers()[0]
    m = _matter(g, g.state.market.clients[0].id, kind="case", court="uae_courts")
    for admissions in (("ae",), ("us_ny",), ("ae", "ae_lc"), ("ae_difc",)):
        person = replace(lead, admissions=admissions)
        assert advocate_needed(g.state, person, m, data, "ae", (2010, 1)) == "ae"
    qatar = replace(m, court="qatar_courts")
    assert advocate_needed(g.state, replace(lead, admissions=("qa",)), qatar, data, "qa", (2010, 1))
    difc = replace(m, court="difc_courts")
    registered = replace(lead, admissions=("us_ny", "ae_difc"))
    assert advocate_needed(g.state, registered, difc, data, "ae_difc", (2010, 1)) is None


def test_an_onshore_office_without_a_local_lawyer_refers_court_work_out() -> None:
    g = _fresh()
    office = _open(g, "dubai", None)
    state = g.state
    for p in [p for p in g.lawyers() if p.city == "dubai"]:  # make the team foreign
        state = with_person(state, replace(p, admissions=("us_ny", "ae_lc")))
    state = _at(state, (2006, 1))  # the licence granted
    client = next(c for c in state.market.clients if c.city == "dubai")
    case = _matter(g, client.id, kind="case", kind_key="commercial_case", court="uae_courts")
    deal = _matter(g, client.id)
    assert "admitted" in (take_refusal(state, office, case, g.data) or "")
    assert take_refusal(state, office, deal, g.data) is None  # consultants advise
    assert take_refusal(_at(g.state, (2006, 1)), office, case, g.data) is None  # local team


def test_a_licence_is_pending_for_its_months() -> None:
    g = _fresh()
    office = _open(g, "dubai", None)
    client = next(c for c in g.state.market.clients if c.city == "dubai")
    deal = _matter(g, client.id)
    assert "licence" in (take_refusal(g.state, office, deal, g.data) or "")  # six months
    assert take_refusal(_at(g.state, (2005, 7)), office, deal, g.data) is None


def test_the_uae_nationals_rule_from_2023() -> None:
    g = _fresh()
    office = _open(g, "dubai", None)
    client = next(c for c in g.state.market.clients if c.city == "dubai")
    deal = _matter(g, client.id)
    state = g.state
    team = [p for p in g.lawyers() if p.city == "dubai"]
    for p in team[1:]:  # one national of five: 20% exactly passes
        state = with_person(state, replace(p, admissions=("us_ny", "ae_lc")))
    assert len(team) == 5 and take_refusal(_at(state, (2023, 6)), office, deal, g.data) is None
    state = with_person(state, replace(team[0], admissions=("us_ny", "ae_lc")))  # none of five
    assert take_refusal(_at(state, (2022, 12)), office, deal, g.data) is None
    assert "20%" in (take_refusal(_at(state, (2023, 1)), office, deal, g.data) or "")


def test_the_uae_tax_from_june_2023_and_the_others() -> None:
    data, _ = loaded()
    for key in ("ae", "ae_difc", "ae_adgm"):
        jur = data.world.get(key)
        assert provider(jur).tax_bp(jur, (2023, 5)) == 0
        assert provider(jur).tax_bp(jur, (2023, 6)) == 900
    for key, bp in (("sa", 2000), ("qa", 1000), ("qa_qfc", 1000)):
        jur = data.world.get(key)
        assert provider(jur).tax_bp(jur, (2010, 1)) == bp == provider(jur).tax_bp(jur, (2034, 1))


def test_saudi_presence_follows_its_dated_rules() -> None:
    data, _ = loaded()
    sa = data.world.get("sa")
    assert sa.presence_open((2005, 1)) == ("association",)
    assert sa.presence_open((2006, 1)) == ("association", "joint_venture")
    assert sa.presence_open((2023, 3)) == ("association", "joint_venture", "licensed_firm")
    assert sa.presence_open((2024, 1)) == ("joint_venture", "licensed_firm")
    g = _game()
    rules = provider(sa)
    assert rules.may_open(g.state, PLAYER, "riyadh", "association", sa, data, (2017, 1)) is None
    assert rules.may_open(g.state, PLAYER, "riyadh", "association", sa, data, (2024, 1))
    assert rules.may_open(g.state, PLAYER, "riyadh", "licensed_firm", sa, data, (2023, 2))


def test_an_association_is_converted_to_the_licence_with_notice() -> None:
    """The data's orders: the association's row ends in December 2023, announced 16 months
    ahead (the August 2022 regulation), applied in January 2024 to the licence then open, its
    licence charged."""
    g = _fresh()
    office = _open(g, "riyadh", None, how="organic", partner_id=_partner(g), presence="association")
    assert office.presence == "association"
    _, balance = loaded()
    notice = _at(g.state, (2022, 9))
    _, _, logs = orders_month(notice, balance, g.data)
    assert [(i.kind, dict(i.params).get("order")) for i in logs] == [("office_order", "convert")]
    _, _, logs = orders_month(_at(g.state, (2022, 8)), balance, g.data)
    assert not logs
    state, entries, logs = orders_month(_at(g.state, (2024, 1)), balance, g.data)
    assert state.geo.office(office.id).presence == "licensed_firm"
    assert [e.memo for e in entries] == ["Licence: Saudi Arabia licensed_firm"]
    assert sum(e.lines[0].amount for e in entries) == 6_000_000


def _partner(g: Game) -> int:
    return next(
        p.id
        for p in g.lawyers()
        if p.level in ("equity_partner", "income_partner") and not p.is_founder
    )


def test_an_association_takes_no_court_work_nor_saudi_law() -> None:
    g = _fresh()
    office = _open(g, "riyadh", None, how="organic", partner_id=_partner(g), presence="association")
    client = next(c for c in g.state.market.clients if c.city == "riyadh")
    case = _matter(g, client.id, kind="case", kind_key="commercial_case", law="ew")
    local = _matter(g, client.id)
    english = _matter(g, client.id, law="ew")
    state = _at(g.state, (2017, 1))
    assert "court work" in (take_refusal(state, office, case, g.data) or "")
    assert "local law" in (take_refusal(state, office, local, g.data) or "")
    assert take_refusal(state, office, english, g.data) is None


def test_a_joint_venture_needs_its_saudi_partners() -> None:
    g = _fresh()
    g.state = _at(g.state, (2017, 1))
    with pytest.raises(AssertionError):  # a US partner alone breaks the 25% floor
        _open(g, "riyadh", None, how="organic", partner_id=_partner(g), presence="joint_venture")
    office = _open(g, "riyadh", None, presence="joint_venture")  # a Saudi lateral group
    assert office.presence == "joint_venture"
    team = [p for p in g.lawyers() if p.city == "riyadh"]
    jur = of_office(g.data, office)
    assert all(is_local(p, jur, g.data) for p in team)
    us = next(p for p in g.lawyers() if p.city != "riyadh" and p.level == "equity_partner")
    assert breach_if(g.state, office, g.data, joining=(us,)) is None  # 2 of 3 partners Saudi
    two = (us, replace(us, id=10**6 + 2))
    assert breach_if(g.state, office, g.data, joining=two) is None  # 2 of 4: still 25%+
    three = (*two, replace(us, id=10**6 + 3), replace(us, id=10**6 + 4), replace(us, id=10**6 + 5),
             replace(us, id=10**6 + 6), replace(us, id=10**6 + 7))  # fmt: skip
    assert "local partners" in (breach_if(g.state, office, g.data, joining=three) or "")


def test_the_2022_regulation_binds_from_march_2023() -> None:
    """At least 50% Saudi lawyers and two resident partners in a joint venture or licensed
    firm from March 2023; foreign-law work at most 30% of the office's open matters."""
    g = _fresh()
    g.state = _at(g.state, (2017, 1))
    office = _open(g, "riyadh", None, presence="joint_venture")
    client = next(c for c in g.state.market.clients if c.city == "riyadh")
    deal = _matter(g, client.id)
    english = _matter(g, client.id, law="ew")
    state = g.state
    assert take_refusal(_at(state, (2023, 3)), office, deal, g.data) is None
    team = sorted((p for p in g.lawyers() if p.city == "riyadh"), key=lambda p: p.level)
    assert len(team) == 5
    juniors = [p for p in team if p.level not in ("equity_partner", "income_partner")]
    for p in juniors[:2]:  # three Saudi lawyers of five: 60% passes
        state = with_person(state, replace(p, admissions=("us_ny", "sa_fl")))
    assert take_refusal(_at(state, (2023, 3)), office, deal, g.data) is None
    state = with_person(state, replace(juniors[2], admissions=("us_ny", "sa_fl")))  # two of five
    assert take_refusal(_at(state, (2023, 2)), office, deal, g.data) is None
    assert "50%" in (take_refusal(_at(state, (2023, 3)), office, deal, g.data) or "")
    partners = [p for p in team if p not in juniors]
    one = with_person(g.state, replace(partners[0], city=g.state.player.home_city))
    assert "two resident partners" in (
        take_refusal(_at(one, (2023, 3)), office, deal, g.data) or ""
    )
    # no open matters: a first English-law matter is 100% of the office's work
    assert "30%" in (take_refusal(_at(g.state, (2023, 3)), office, english, g.data) or "")
    assert take_refusal(_at(g.state, (2023, 2)), office, english, g.data) is None


def test_a_case_needs_a_saudi_lawyer_to_lead_it() -> None:
    g = _fresh()
    g.state = _at(g.state, (2017, 1))
    _open(g, "riyadh", None, presence="joint_venture")
    client = next(c for c in g.state.market.clients if c.city == "riyadh")
    case = _matter(g, client.id, kind="case", kind_key="commercial_case", court="saudi_courts")
    ok = lead_check(g.state, case, g.data)
    saudi = next(p for p in g.lawyers() if p.city == "riyadh")
    assert ok(saudi)
    assert not ok(replace(saudi, admissions=("us_ny", "sa_fl")))  # a consultant advises only


@settings(max_examples=40, deadline=None)
@given(seed=st.integers(1, 10_000))
def test_the_pegs_hold_to_2034(seed: int) -> None:
    """AED, SAR and QAR hold their pegs every month of the campaign, in the seeded world."""
    data, balance = loaded()
    fx = world_data(data, balance, seed).fx
    for code in ("AED", "SAR", "QAR"):
        peg = fx.currency(code).peg
        assert peg is not None
        want = 1 / Fraction(str(peg.rate))  # dollars a unit
        for year in range(2005, 2035):
            for month in (1, 6, 12):
                assert fx.average(code, (year, month)) == want
                assert fx.closing(code, (year, month)) == want


def test_referral_share_property_bound() -> None:
    """The referral cap's arithmetic: with n open matters of which f are foreign-law, one
    more foreign-law matter is refused exactly when (f + 1) / (n + 1) passes 30%."""
    from ptk.sim.geo.rules.gulf import SAUDI_REFERRAL_BP

    for n in range(0, 30):
        for f in range(0, n + 1):
            refused = (f + 1) * BP > SAUDI_REFERRAL_BP * (n + 1)
            assert refused == ((f + 1) / (n + 1) > 0.3)


def test_the_gulf_series_are_seeded_after_2025() -> None:
    """The region's and the two cities' series reach the world and move after history, by
    seed; history's last value holds to December 2025 (ADR PT-0022 18)."""
    from ptk.sim.geo.markets import region_multiplier

    data, balance = loaded()
    w1, w1b, w2 = (world_data(data, balance, s) for s in (11, 11, 12))
    for series in ("gulf", "gulf_riyadh", "gulf_doha"):
        assert series in w1.macro.regions
        path = [region_multiplier(w1.macro, series, "ma", (y, 7)) for y in range(2026, 2035)]
        again = [region_multiplier(w1b.macro, series, "ma", (y, 7)) for y in range(2026, 2035)]
        other = [region_multiplier(w2.macro, series, "ma", (y, 7)) for y in range(2026, 2035)]
        assert path == again and path != other and len(set(path)) > 3
        held = region_multiplier(data.macro, series, "ma", (2025, 7))
        assert region_multiplier(w1.macro, series, "ma", (2025, 12)) == pytest.approx(held)


def test_riyadh_and_doha_read_their_own_series_and_pe_follows_sovereign_work() -> None:
    from ptk.sim.geo.markets import local_factor, region_multiplier

    data, balance = loaded()
    w = world_data(data, balance, 5)
    for city, series in (("riyadh", "gulf_riyadh"), ("doha", "gulf_doha"), ("dubai", "gulf")):
        c = data.geo.city(city)
        ma, pe = data.practice("corporate_ma"), data.practice("private_equity")
        for ym in ((2010, 1), (2019, 1), (2024, 1)):
            size = c.demand * c.mix.get("corporate_ma", 1.0)
            want = size * region_multiplier(w.macro, series, "ma", ym)
            assert local_factor(ma, c, ym, w) == pytest.approx(want)
            size = c.demand * c.mix.get("private_equity", 1.0)
            want = size * region_multiplier(w.macro, series, "sovereign", ym)
            assert local_factor(pe, c, ym, w) == pytest.approx(want)
    # Riyadh's surge and Doha's blockade against the region's series
    surge = region_multiplier(data.macro, "gulf_riyadh", "ma", (2025, 7))
    assert surge == pytest.approx(
        1.8 * region_multiplier(data.macro, "gulf", "ma", (2025, 7)), rel=0.01
    )
    blockade = region_multiplier(data.macro, "gulf_doha", "ma", (2017, 7))  # a shared point
    assert blockade == pytest.approx(
        0.75 * region_multiplier(data.macro, "gulf", "ma", (2017, 7)), rel=0.01
    )
    # the standstill: restructuring's (credit's) spike and real estate's fall
    assert region_multiplier(data.macro, "gulf", "credit", (2010, 1)) == pytest.approx(2.0)
    assert region_multiplier(data.macro, "gulf", "real_estate", (2010, 1)) < 0.5
    # PT-M12's energy index is read, never retuned: the Gulf's energy value is its size path
    assert region_multiplier(data.macro, "gulf", "energy", (2012, 1)) == pytest.approx(1.0)


GULF_JURISDICTIONS = frozenset({"ae", "ae_difc", "ae_adgm", "sa", "qa_qfc", "qa"})
GULF_REGIONS = frozenset({"uae", "saudi", "qatar"})


def test_the_gulf_data_sets_each_hook_as_the_dossier_says() -> None:
    """PT-M22, the companion of test_pt_m19d's real-data test (which reads the US's and England
    and Wales's rows): every hook the Gulf's rows use, with the value the dossier gives, and
    every hook they leave at its default (the product manager, 2026-12-01)."""
    data, balance = loaded()
    world = {j.key: j for j in data.world.jurisdictions if j.key in GULF_JURISDICTIONS}
    assert set(world) == GULF_JURISDICTIONS
    providers = {k: j.provider for k, j in world.items()}
    assert providers == {
        "ae": "uae_onshore", "ae_difc": "uae_centre", "ae_adgm": "uae_centre",
        "sa": "saudi_licensing", "qa_qfc": "data", "qa": "qatar_onshore",
    }  # fmt: skip
    # presence rows: dated, licensed, the Saudi association's end and notice, the joint
    # venture's Saudi partners; no foreign cap or practice list anywhere
    rows = {k: [(p.type, p.from_ym, p.to_ym) for p in j.presence] for k, j in world.items()}
    assert rows["ae_difc"] == [("licensed_firm", (2006, 1), None)]
    assert rows["ae_adgm"] == [("licensed_firm", (2015, 10), None)]
    assert rows["qa_qfc"] == [("licensed_firm", (2006, 1), None)]
    assert rows["ae"] == [("licensed_firm", (2005, 1), None)]
    assert rows["qa"] == [("association", (2005, 1), None)]
    assert rows["sa"] == [
        ("association", (2005, 1), (2023, 12)),
        ("joint_venture", (2006, 1), None),
        ("licensed_firm", (2023, 3), None),
    ]
    for key, j in world.items():
        for p in j.presence:
            assert p.foreign_cap is None and not p.practices
            assert (p.licence is not None) == (p.type == "licensed_firm"), (key, p.type)
            assert p.local_law == (p.type != "association"), (key, p.type)
            assert p.local_partner_bp == (2500 if p.type == "joint_venture" else 0)
            assert p.notice_months == (16 if p.to_ym is not None else None)
    # other-law shares: only where an association needs foreign-law work, within the whole
    assert {k for k, j in world.items() if j.laws} == {"sa", "qa"}
    for j in world.values():
        for shares in j.laws.values():
            assert sum(shares.values()) <= BP and set(shares) <= {"us", "ew"}
    # bars: onshore advocates (mandatory in the UAE and Qatar), the centres' registers by
    # motion, the consultants' registrations; no aptitude, dated right or court group
    bars = {b: data.geo.rules(b) for j in world.values() for b in j.bar}
    assert all(r is not None for r in bars.values())
    advocates = {
        b: (r.local_advocate.fee_bp, r.local_advocate.required)
        for b, r in bars.items()
        if r is not None and r.local_advocate is not None
    }
    assert advocates == {"ae": (1500, True), "sa": (1500, False), "qa": (1500, True)}
    for b in ("ae_difc", "ae_adgm", "qa_qfc"):
        r = bars[b]
        assert r is not None and r.admission.motion_years == 0 and not r.admission.exam
    regs = {b: r.registration_of for b, r in bars.items() if r is not None and r.registration_of}
    assert regs == {"ae_lc": "ae", "sa_fl": "sa", "qa_fl": "qa"}
    for r in bars.values():
        assert r is not None and r.admission.aptitude is None and r.registration_until == {}
        assert r.registration_cost_cents is None
    gulf_courts = {c for c, b in data.geo.courts.items() if b in bars}
    assert gulf_courts == {
        "difc_courts",
        "adgm_courts",
        "qicdrc",
        "uae_courts",
        "saudi_courts",
        "qatar_courts",
    }
    assert not set(data.geo.court_access) & gulf_courts
    # cities: a centre beside onshore law in three; Riyadh's and Doha's own series
    cities = {c.key: c for c in data.geo.cities if c.region in GULF_REGIONS}
    assert {k: c.jurisdictions for k, c in cities.items()} == {
        "dubai": ("ae_difc",), "abu_dhabi": ("ae_adgm",), "riyadh": (), "doha": ("qa_qfc",),
    }  # fmt: skip
    assert {k: c.macro for k, c in cities.items()} == {
        "dubai": None, "abu_dhabi": None, "riyadh": "gulf_riyadh", "doha": "gulf_doha",
    }  # fmt: skip
    # regions: the sovereign driver; the three series seeded after 2025, in order
    for key in GULF_REGIONS:
        assert data.regions.get(key).drivers == {"private_equity": "sovereign"}
    assert balance.macro.seeded is not None
    # the Gulf's series first, at the positions their seeded streams key by (append only:
    # PT-M21's Asia-Pacific series follow them)
    assert balance.macro.seeded.regional.series[:3] == ("gulf", "gulf_riyadh", "gulf_doha")
