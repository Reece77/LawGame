"""PT-M23, world balance: real clients' home cities (item 2)."""

from __future__ import annotations

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.markets import make_city_clients
from ptk.sim.geo.regions import city_region
from ptk.sim.streams import RngFactory
from tests.rivals_support import start


def test_every_real_client_lives_in_its_home_city(data: GameData, balance: Balance) -> None:
    """Every modelled city's market is made; each region's real clients join their home city's
    market only (the hub by default), and no client sits in another country's city."""
    state = start(data, balance, 1)
    rng = RngFactory(1)
    for city in data.geo.cities:
        if city.key == data.regions.home.hub:
            continue
        state = make_city_clients(state, city.key, rng, data, balance)
    by_region = {
        region: {r.name: r.city for r in reals}
        for region, reals in data.clients.regional_clients.items()
    }
    seen: dict[tuple[str, str], list[str]] = {}
    for client in state.market.clients:
        if not client.city:
            continue
        region = city_region(data, client.city)
        assert client.country == region.key, client.name  # no client in another country's city
        homes = by_region.get(region.key, {})
        base = client.name.removesuffix(f" ({data.geo.city(client.city).label})")
        if client.real and base in homes:
            home = homes[base] or region.hub
            assert client.city == home, (client.name, client.city, home)
            seen.setdefault((region.key, base), []).append(client.city)
    for (region, name), cities in seen.items():
        assert len(cities) == 1, (region, name, cities)  # made once, in its home city
    for region, names in by_region.items():
        if any(c.region == region for c in data.geo.cities):
            assert all((region, n) in seen for n in names), region
    assert seen[("uae", "ADNOC")] == ["abu_dhabi"]
    assert seen[("uae", "Emirates")] == ["dubai"]
    assert seen[("cn", "Baosteel")] == ["shanghai"]


def test_saudi_government_work_needs_a_riyadh_office_from_2024(
    data: GameData, balance: Balance
) -> None:
    """PT-M23 item 7: the local-headquarters hook. A firm with no office in Riyadh takes no
    work from Saudi Arabia's real (state) clients from January 2024; generated clients and other
    cities' clients are not refused, nor is anything before 2024."""
    from dataclasses import replace

    from simcore.kernel.calendar import ym_to_turn

    from ptk.sim.geo.presence import absent_refusal

    state = start(data, balance, 1)
    rng = RngFactory(1)
    for city in ("riyadh", "dubai"):
        state = make_city_clients(state, city, rng, data, balance)
    start_ym = state.save_meta.start_ym
    before = replace(state, turn=ym_to_turn(2023, 12, start_ym))
    after = replace(state, turn=ym_to_turn(2024, 1, start_ym))
    riyadh = [c for c in state.market.clients if c.city == "riyadh"]
    aramco = next(c for c in riyadh if c.real and c.name == "Saudi Aramco")
    generated = next(c for c in riyadh if not c.real)
    emirates = next(c for c in state.market.clients if c.city == "dubai" and c.real)
    assert absent_refusal(before, aramco, data) is None
    assert absent_refusal(after, aramco, data) is not None
    assert absent_refusal(after, generated, data) is None
    assert absent_refusal(after, emirates, data) is None
    home = next(c for c in state.market.clients if not c.city)
    assert absent_refusal(after, home, data) is None


def test_an_office_rfp_matter_draws_its_law_seeded() -> None:
    """PT-M23: an office abroad's RFP matter draws its governing law from the office's shares
    on the award's stream (seeded), and is local law where there are none."""
    import numpy as np

    from ptk.sim.rivals.rfp import _rfp_law
    from tests.unit.test_pt_m19d import _client, _jurisdiction, _loaded, _matter

    _, balance = _loaded()
    j = _jurisdiction({"us": 4000, "ew": 2000})
    draws = [
        _rfp_law(np.random.default_rng(n), _matter(), _client(), j, balance) for n in range(40)
    ]
    again = [
        _rfp_law(np.random.default_rng(n), _matter(), _client(), j, balance) for n in range(40)
    ]
    assert draws == again and set(draws) == {"", "us", "ew"}
    gen = np.random.default_rng(1)
    assert _rfp_law(gen, _matter(), _client(), _jurisdiction({}), balance) == ""
    assert _rfp_law(gen, _matter(), _client(), None, balance) == ""
