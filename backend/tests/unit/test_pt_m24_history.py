"""PT-M24 sub-task 5 (ADR PT-0026 22): the real listed firms as capital-market history."""

from __future__ import annotations

from ptk.sim.capital.history import BP, five_year_share, history
from ptk.sim.data_models import Balance, GameData

REVENUE_BAND = (1.3, 3.0)  # T22 (docs/balance-targets.md, 2026-12-08)
EARNINGS_BAND = (7.0, 18.0)
FIVE_YEAR_BAND = (0.30, 0.70)


def test_history_to_2025_is_the_dossier(data: GameData, balance: Balance) -> None:
    views, news = history(data, balance.capital.history, 1, (2025, 12))
    by = {v.key: v for v in views}
    assert len(views) == 10
    assert by["dwf"].status == "taken_private"
    assert by["dwf"].price_minor == 100  # Inflexion's 100p
    assert by["ince"].status == "insolvent" and by["rbg"].status == "insolvent"
    assert by["slater_gordon"].status == "lenders"
    assert by["keystone"].status == "listed" and by["keystone"].price_minor == 626
    assert by["gateley"].peak_bp == 27160
    assert news == tuple(sorted(news, key=lambda n: (n.ym, n.key)))
    assert news[0].ym == (2007, 5)


def test_nothing_before_listing(data: GameData, balance: Balance) -> None:
    views, news = history(data, balance.capital.history, 1, (2012, 1))
    assert [v.key for v in views] == ["slater_gordon"]
    assert all(n.ym <= (2012, 1) for n in news)


def test_seeded_after_2025(data: GameData, balance: Balance) -> None:
    cfg = balance.capital.history
    a = history(data, cfg, 7, (2034, 12))
    assert a == history(data, cfg, 7, (2034, 12))
    later = [history(data, cfg, s, (2034, 12))[0] for s in range(1, 21)]
    prices = {tuple(v.price_bp for v in views) for views in later}
    assert len(prices) > 1  # the seed moves the survivors
    # the history to 2025 is the same on every seed
    before = {history(data, cfg, s, (2025, 12)) for s in range(1, 6)}
    assert len(before) == 1
    for views in later:
        for v in views:
            assert v.price_bp >= 1
            if v.status == "insolvent" and v.key in {"shine", "iph", "gateley", "keystone"}:
                assert v.price_bp < cfg.delist_below_bp


def test_t22_history_comparables(data: GameData, balance: Balance) -> None:
    views, _ = history(data, balance.capital.history, 1, (2025, 12))
    revenue = [v.revenue_multiple for v in views if v.revenue_multiple is not None]
    earnings = [v.earnings_multiple for v in views if v.earnings_multiple is not None]
    assert revenue and all(REVENUE_BAND[0] <= m <= REVENUE_BAND[1] for m in revenue)
    assert earnings and all(EARNINGS_BAND[0] <= m <= EARNINGS_BAND[1] for m in earnings)
    below, judged = five_year_share(views)
    assert judged == 10
    assert FIVE_YEAR_BAND[0] <= below / judged <= FIVE_YEAR_BAND[1]
    print(f"T22 history: revenue {revenue}, earnings {earnings}, five-year {below}/{judged}")


def test_firm_level_only(data: GameData) -> None:
    fields = set(type(data.capital.history[0]).model_fields)
    assert not fields & {"person", "people", "partner", "founder", "ceo", "person_id"}
    assert all(f.offer_minor > 0 and f.path for f in data.capital.history)
    assert BP == 10_000
