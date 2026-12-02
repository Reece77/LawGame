"""PT-M21 sub-task 4: Asia-Pacific's real rivals and their history (dossier s6-s8.5).

Firm-level facts only (ADR PT-0013): no notable is attached to a region rival. Each rival sits
in one of the region's cities; Australia's combinations and JSM's merger are dated events; a
2005 firm's path is held within T11's band on the way to 2025 (the nightly reads seeds 1-40).
"""

from __future__ import annotations

from functools import cache

import pytest

from ptk.balance import state_cache as m30
from ptk.balance.game import start_game
from ptk.balance.report import SCENARIO
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.cities import rival_region
from tests.matters_support import solvent

REGIONS = ("hk", "cn", "sg", "jp", "au")


@cache
def _loaded() -> tuple[GameData, Balance]:
    return load_game_data(m30.DATA), solvent(load_balance(m30.DATA))


def _region_firms(data: GameData) -> list[str]:
    return [f.key for f in data.rivals.firms.firms if rival_region(data, f.hq) in REGIONS]


def test_every_region_has_local_rivals_and_no_notables() -> None:
    data, _ = _loaded()
    keys = _region_firms(data)
    regions = {rival_region(data, f.hq) for f in data.rivals.firms.firms if f.key in keys}
    assert regions == set(REGIONS)
    assert not {n.firm for n in data.rivals.people.notables} & set(keys)  # firm-level only


def test_the_combinations_are_dated_renames() -> None:
    """Each combination keeps the firm practising in its region under its new name: no merger
    or absorption moves people or queues a press moment in another region's game."""
    data, _ = _loaded()
    keys = set(_region_firms(data))
    events = {e.key: e for e in data.rivals.firms.events if e.firm in keys}
    assert all(e.kind == "rename" for e in events.values())
    for key, firm, name, ym in (
        ("kwm_king_wood", "king_wood", "King & Wood Mallesons", (2012, 3)),
        ("kwm_mallesons", "mallesons", "King & Wood Mallesons (Australia)", (2012, 3)),
        ("freehills_herbert_smith", "freehills", "Herbert Smith Freehills (Australia)", (2012, 10)),
        ("blake_dawson_ashurst_rename", "blake_dawson", "Ashurst Australia", (2012, 3)),
        ("jsm_mayer_brown", "jsm", "Mayer Brown JSM", (2008, 1)),
        ("allens_linklaters", "allens", "Allens", (2012, 5)),
    ):
        e = events[key]
        assert (e.firm, e.name, e.ym) == (firm, name, ym)


@pytest.mark.nightly  # 252 months
def test_region_rivals_hold_t11_to_2025() -> None:
    data, balance = _loaded()
    keys = set(_region_firms(data))
    g = start_game(data, balance, 1, SCENARIO)
    for _ in range(252):  # to December 2025
        g.turn()
    band = balance.rivals.pin.band
    checked = 0
    for f in data.rivals.firms.firms:
        if f.key not in keys:
            continue
        firm = g.state.rivals.by_key(f.key)
        assert firm is not None
        for p in f.path:
            record = next((h for h in firm.history if h.year == p.year), None)
            if p.revenue_cents and p.src.startswith("rev S") and record is not None:
                assert abs(record.revenue_cents / p.revenue_cents - 1) <= band, (f.key, p.year)
                checked += 1
    assert checked >= 20
