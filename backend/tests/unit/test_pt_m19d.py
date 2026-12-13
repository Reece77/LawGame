"""PT-M19d: the frame's hooks at their defaults, the digest's treatment of the new fields, and
the governing-law draw (seeded test and Hypothesis property)."""

from __future__ import annotations

import dataclasses
import hashlib
from dataclasses import replace
from functools import cache

from hypothesis import given, settings
from hypothesis import strategies as st

from ptk.balance import state_cache as m30
from ptk.loader import load_balance, load_game_data
from ptk.sim.billing.models import Engagement
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.jurisdictions import BP, DataRules, JurisdictionDef, PresenceRule
from ptk.sim.geo.law import draw_law, law_weights
from ptk.sim.geo.models import Office
from ptk.sim.matters.models import PRO_BONO_CLIENT, Client, Judge, Matter
from ptk.sim.rivals.models import RivalFirm
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

FRAME_JURISDICTIONS = frozenset({"us", "ew"})  # the frame's two instances (ADR PT-0022 6)
FRAME_REGIONS = frozenset({"us", "uk"})


@cache
def _loaded() -> tuple[GameData, Balance]:
    return load_game_data(m30.DATA), load_balance(m30.DATA)


def _office(**kw: object) -> Office:
    base = Office(
        id=1, firm_id=1, city="london", seats=15, opened_turn=0, how="organic",
        term_months=120, rent_cents=1, fit_out_cents=1, lease_start_turn=0,
    )  # fmt: skip
    return replace(base, **kw)  # type: ignore[arg-type]


def _matter(**kw: object) -> Matter:
    base = Matter(
        id=7, firm_id=1, client_id=3, practice="corporate_ma", kind_key="ma_deal", kind="deal",
        name="a deal", opened_turn=0, planned_months=6, expected_fees_cents=10**8,
        hours_needed_tenths=10**4,
    )  # fmt: skip
    return replace(base, **kw)  # type: ignore[arg-type]


def _client(size: str = "mid") -> Client:
    return replace(PRO_BONO_CLIENT, id=3, sector="banking", size_class=size)  # type: ignore[arg-type]


def test_default_omitted_fields_exist_with_defaults() -> None:
    """Each DEFAULT_OMITTED entry is a real compared field with a default."""
    classes = {
        "ptk.sim.geo.models.Office": Office,
        "ptk.sim.matters.models.Matter": Matter,
        "ptk.sim.state.GameState": GameState,  # PT-M24 (capital), PT-M25 (ADR PT-0027 1)
        "ptk.sim.billing.models.Engagement": Engagement,  # PT-M26: a case's portfolio deal
        "ptk.sim.rivals.models.RivalFirm": RivalFirm,  # PT-M27: a rival's outside capital
        "ptk.sim.matters.models.Judge": Judge,  # PT-M30: an appointed judge's firm and person
    }
    assert set(m30.DEFAULT_OMITTED) == set(classes)
    for name, fields in m30.DEFAULT_OMITTED.items():
        by_name = {f.name: f for f in dataclasses.fields(classes[name])}
        for field in fields:
            assert field in by_name and by_name[field].compare
            assert by_name[field].default is not dataclasses.MISSING


def test_a_hook_at_its_default_hashes_as_recorded_and_any_use_changes_it() -> None:
    cases = (
        (_office(), "jurisdiction", "ae_difc"),
        (_matter(), "law", "us"),
        (_matter(), "advocate", "ae"),
        (_matter(), "provider", "axiom"),  # PT-M25
    )
    for value, field, used in cases:
        d = m30.Digester()
        cls = type(value)
        recorded = [f.name for f in dataclasses.fields(cls) if f.compare and f.name != field]
        if cls is Matter:  # the other omitted field is at its default too
            recorded = [n for n in recorded if n not in ("law", "advocate", "provider")]
        manual = b"|".join([m30.class_label(cls), *(d.digest(getattr(value, n)) for n in recorded)])
        assert m30.Digester().digest(value) == hashlib.sha256(manual).digest()
        assert m30.Digester().digest(replace(value, **{field: used})) != d.digest(value)


def test_the_real_data_leaves_every_hook_at_its_default() -> None:
    """The US and England and Wales: no dated presence row, condition, other-law share, local
    advocate, court group, second jurisdiction, city series, driver or seeded regional series.
    PT-M22: the region milestones' rows use the hooks by design (their briefs), so the checks
    read the US's and England and Wales's rows: their jurisdictions, bars, cities and regions,
    and no seeded series of theirs."""
    data, balance = _loaded()
    jurisdictions = [j for j in data.world.jurisdictions if j.key in FRAME_JURISDICTIONS]
    assert {j.key for j in jurisdictions} == FRAME_JURISDICTIONS
    for j in jurisdictions:
        assert j.laws == {} and j.provider == "data"
        for p in j.presence:
            assert p.to_ym is None and p.licence is None and p.foreign_cap is None
            assert p.local_partner_bp == 0 and p.local_law and not p.practices
    bars = {b for j in jurisdictions for b in j.bar}
    for r in data.geo.jurisdictions:
        if r.key in bars:
            assert r.local_advocate is None and r.registration_until == {}
            assert r.admission.aptitude is None and r.registration_cost_cents is None
    assert not set(data.geo.court_access) & {c for c, b in data.geo.courts.items() if b in bars}
    cities = [c for c in data.geo.cities if c.region in FRAME_REGIONS]
    assert cities and all(not c.jurisdictions and c.macro is None for c in cities)
    regions = [r for r in data.regions.regions if r.key in FRAME_REGIONS]
    assert len(regions) == len(FRAME_REGIONS) and all(not r.drivers for r in regions)
    assert balance.macro.seeded is not None
    own = {r.macro for r in regions if r.macro} | {c.macro for c in cities if c.macro}
    assert not own & set(balance.macro.seeded.regional.series)


def test_the_data_rules_give_no_order_to_an_undated_office() -> None:
    data, _ = _loaded()
    j = data.world.get("ew")
    rules = DataRules()
    for ym in ((2005, 1), (2021, 1), (2034, 12)):
        assert rules.orders(None, _office(), j, data, ym) == ()  # type: ignore[arg-type]


def _jurisdiction(shares: dict[str, int]) -> JurisdictionDef:
    return JurisdictionDef(
        key="xx", label="X", currency="USD", bar=("us_ny",),
        presence=(PresenceRule(type="full_practice", from_ym=(2005, 1)),),
        laws={"*": shares} if shares else {},
    )  # fmt: skip


def test_the_governing_law_draw_is_seeded_and_absent_without_shares() -> None:
    data, balance = _loaded()
    j = _jurisdiction({"us": 4000, "ew": 2000})
    draws = [
        draw_law(RngFactory(5), 3, n, _matter(), _client(), j, data, balance) for n in range(40)
    ]
    again = [
        draw_law(RngFactory(5), 3, n, _matter(), _client(), j, data, balance) for n in range(40)
    ]
    assert draws == again and set(draws) == {"", "us", "ew"}
    none = _jurisdiction({})
    assert draw_law(RngFactory(5), 3, 0, _matter(), _client(), none, data, balance) == ""


@settings(max_examples=60, deadline=None)
@given(
    us=st.integers(0, BP),
    ew=st.integers(0, BP),
    large=st.booleans(),
    seed=st.integers(0, 10_000),
    n=st.integers(0, 50),
)
def test_law_weights_never_exceed_the_whole(
    us: int, ew: int, large: bool, seed: int, n: int
) -> None:
    """Shares scaled for a large client still fit in 10,000 bp, and a draw is a listed law or
    local law."""
    if us + ew > BP:
        ew = BP - us
    data, balance = _loaded()
    j = _jurisdiction({"us": us, "ew": ew})
    client = _client("large" if large else "mid")
    weights = law_weights(j, "corporate_ma", client, balance)
    assert sum(w for _, w in weights) <= BP + 1e-6
    assert draw_law(RngFactory(seed), 1, n, _matter(), client, j, data, balance) in {"", "us", "ew"}
