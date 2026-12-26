"""PT-M30 (T25): the balance report's careers rows (ptk.balance.careers.t25_rows) and which runs
read them (ptk.balance.report)."""

from __future__ import annotations

import pytest

from ptk.balance import careers as pc
from ptk.balance import report as rp
from ptk.balance.careers import Reading


def _reading(seed: int, new: int, alumni: int, dest: dict[tuple[str, str], int]) -> Reading:
    return Reading(
        strategy="steady-30y",
        seed=seed,
        turns=360,
        new_work=new,
        alumni_work=alumni,
        destinations=tuple(
            (g, d, dest.get((g, d), 0)) for g in ("associate", "partner") for d in pc.DESTINATIONS
        ),
        to_clients=dest.get(("associate", "in_house"), 0) // 2,
        posts=2,
        returned=1,
        appointed=1,
    )


def test_t25_rows_pool_seeds_and_merge_the_dossier_columns() -> None:
    long_rows = [
        _reading(
            1,
            100,
            10,
            {
                ("associate", "firm"): 30,
                ("associate", "rival"): 18,
                ("associate", "in_house"): 24,
                ("associate", "government"): 8,
                ("associate", "public"): 5,
                ("associate", "out"): 15,
                ("partner", "rival"): 60,
                ("partner", "bench"): 2,
                ("partner", "government"): 2,
                ("partner", "retired"): 22,
                ("partner", "in_house"): 7,
                ("partner", "out"): 7,
            },
        ),
        _reading(2, 100, 14, {("associate", "firm"): 1}),
    ]
    steady = [Reading("steady", 1, 132, 50, 5, from_turn=96)]
    programme = [Reading(pc.PROGRAMME_RUN, 1, 132, 50, 7, from_turn=96)]
    rows = {r[0]: r for r in pc.t25_rows(long_rows, steady, programme)}
    assert rows["T25.share"][2] == pytest.approx(0.12) and rows["T25.share"][4] is True
    assert rows["T25.programme"][2] == pytest.approx(0.04) and rows["T25.programme"][4] is True
    assert rows["T25.associate.firm"][2] == pytest.approx(49 / 101)  # a rival is another firm
    assert rows["T25.partner.government"][2] == pytest.approx(0.04)  # the bench with government
    assert rows["T25.partner.firm"][2] == pytest.approx(0.6)
    assert "T25.associate.rival" not in rows and "T25.partner.bench" not in rows
    assert rows["T25.real"][2] == 0 and rows["T25.real"][4] is True
    assert pc.t25_rows([], steady, programme) == []


def test_the_report_reads_careers_from_steady_and_the_pseudo_run() -> None:
    # the long steady runs from 2009; steady's 132-month runs from 2013; nothing else
    assert pc.LONG_RUN in rp.LONG_STRATEGIES and pc.LONG_RUN.startswith("steady")
    assert pc.PROGRAMME_FROM_TURN == 96 and rp.TURNS == 132
    results = [
        rp.RunResult(
            strategy=pc.PROGRAMME_RUN,
            seed=1,
            difficulty="standard",
            turns=132,
            seconds=0.0,
            game_state="reading",
            ended_turn=None,
            months=(),
            class_size=0,
            class_equity=0,
            rivals=None,
            careers=Reading(pc.PROGRAMME_RUN, 1, 132, 10, 2, from_turn=96),
        )
    ]
    # with no long run there is no T25 row, and the pseudo-run reaches no other row
    assert rp._careers_rows(results) == []


def test_t25_gates_and_the_partner_rows_known_misses() -> None:
    from ptk.balance.known_misses import known_miss, verdict

    for target in ("T25.share", "T25.programme", "T25.to_client", "T25.associate.out", "T25.real"):
        assert pc.t25_gated(target), target
    for target in ("T25.partner.firm", "T25.partner.retired", "T25.revolving", "T25.bench"):
        assert not pc.t25_gated(target), target
    assert pc.t25_score(0.80, "55-75%") == pytest.approx(0.80)
    assert pc.t25_score(0.07, "15-30%") == pytest.approx(-0.07)
    assert pc.t25_score(0.20, "15-30%") is None and pc.t25_score(0.0, "0") is None
    for target in ("T25.partner.firm", "T25.partner.retired", "T25.partner.out"):
        miss = known_miss(target)
        assert miss is not None and miss.owner == "PT-M32"  # PT-M30b: approved rows
    # within the bound a known miss; past it a failure (printed rows never fail the runner)
    row = rp.Row("T25.partner.firm", "m", "78%", "55-75%", False, score=0.78)
    assert verdict(row) == "known"
    assert verdict(rp.Row("T25.partner.firm", "m", "90%", "55-75%", False, score=0.90)) == "fail"


def test_the_programme_row_pools_seeds() -> None:
    # two seeds with no referred work either way and one with 6 of 50 against 1 of 50: a median
    # seed reads 0, pooled reads 5 of 150 (the product manager, 2026-12-13)
    long_rows = [_reading(1, 100, 10, {("associate", "firm"): 1})]
    steady = [Reading("steady", s, 132, 50, a, from_turn=96) for s, a in ((1, 0), (2, 0), (3, 1))]
    programme = [
        Reading(pc.PROGRAMME_RUN, s, 132, 50, a, from_turn=96) for s, a in ((1, 0), (2, 0), (3, 6))
    ]
    rows = {r[0]: r for r in pc.t25_rows(long_rows, steady, programme)}
    assert rows["T25.programme"][2] == pytest.approx(5 / 150)
    assert rows["T25.programme"][4] is True  # 3.3%: in its band (a median seed: 0, out)


@pytest.mark.parametrize(
    ("target", "at", "past"),
    [
        ("T17", 26 / 40, 27 / 40),
        ("T4.steady", 1.4373, 1.45),
        ("PT-M24.leavers", 0.0208, 0.022),  # 58.4% against 56.3% (0.020755)
        ("PT-M26.cases", 0.5, 1.0),
        ("T9.heeded", 6 / 40, 7 / 40),
        # PT-M30e (Reece, 2026-12-26): these three, and T4.steady, T17 and PT-M26.cases above,
        # at the nightly on 743159b
        ("T8.corporate", -0.0995, -0.09),
        ("PT-M26.cash", 0.063, 0.07),
        ("T24.return", 0.0733, 0.08),
    ],
)
def test_the_rows_left_for_reece_are_known_misses_at_their_readings(
    target: str, at: float, past: float
) -> None:
    # PT-M30b (the product manager, 2026-12-20): PT-M32's, bounded at the nightly on d8e4aed
    from ptk.balance.known_misses import known_miss, verdict

    miss = known_miss(target)
    assert miss is not None and miss.owner == "PT-M32"
    assert verdict(rp.Row(target, "m", "-", "-", False, score=at)) == "known"
    assert verdict(rp.Row(target, "m", "-", "-", False, score=past)) == "fail"


@pytest.mark.parametrize(
    "target",
    # PT-M30e (Reece, 2026-12-26): T24.return and PT-M26.cash miss again and have rows above
    ["T13", "T22.five_year", "PT-M24.growth", "PT-M14.fixed_fees"],
)
def test_the_rows_pt_m30b_closed_have_no_known_miss(target: str) -> None:
    from ptk.balance.known_misses import known_miss

    assert known_miss(target) is None
