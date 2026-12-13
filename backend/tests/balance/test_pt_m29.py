"""PT-M29's acceptance readings for the New York 2010 start (sub-task 3; ADR PT-0030).

- Survival (acceptance criterion 2): `steady` plays the start from its founding month on
  standard difficulty; the firm has not dissolved by its 36th month on 80-95% of seeds 1-40
  (printed and gated; `ptk.balance.later_starts.survival`).
- The world (acceptance criterion 1): the start's world in January 2010 against a 2005 game's on
  the same seed (every real rival's trailing revenue, status and year records, and the macro
  history), then T11's measure on the start played to December 2025 (printed; sizes within
  T11's band, status and the macro history equal, gated).

The gate arithmetic is tested in `check` on made-up rows; the runs are nightly.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ptk.balance import later_starts
from ptk.balance.later_starts import Survival, WorldCompare
from ptk.balance.report import RivalCheck
from ptk.balance.seeds import SEEDS
from ptk.db import saves
from ptk.sim.data_models import Balance, GameData
from tests.golden.test_golden import SNAPSHOTS, _fingerprint

WORLD_SEEDS = (1, 2, 3)  # tunable-exempt: the world printout's seeds (each plays to 2025)


def _row(seed: int, alive: bool) -> Survival:
    return Survival(seed, "standard", alive, 36, 20, 1, 0, 1, 0.0)


def test_the_survival_band_is_80_to_95_percent_of_seeds() -> None:
    rows = [_row(s, s > 4) for s in SEEDS]  # 36 of 40 alive
    assert later_starts.survival_gate(rows) == (36, 32, 38)
    assert later_starts.print_survival(rows)
    assert not later_starts.print_survival([_row(s, s > 9) for s in SEEDS])  # 31: too few
    assert not later_starts.print_survival([_row(s, s > 1) for s in SEEDS])  # 39: too easy


@pytest.mark.nightly
def test_the_new_york_2010_start_survives_its_first_three_years() -> None:
    rows = later_starts.survival(SEEDS)
    assert later_starts.print_survival(rows), "outside the 80-95% band"


@pytest.mark.nightly
def test_the_2010_world_is_a_2005_game_s_world_in_january_2010(balance: Balance) -> None:
    """The 2005 game's player moves a little work from rivals (their `offset_cents`), so sizes
    are compared within T11's band, not for equality; status and the macro history are equal."""
    rows = later_starts.world(WORLD_SEEDS)
    later_starts.print_world(rows)
    for r in rows:
        assert r.rivals > 0 and r.macro_equal and r.status_diffs == 0, r
        assert r.worst_gap <= balance.rivals.pin.band, r
    assert any(r.t11 is not None for r in rows), "no firm reached December 2025"


def test_the_world_printout_reads_its_rows(capsys: pytest.CaptureFixture[str]) -> None:
    rows = [WorldCompare(1, 30, 0.0, 0, 0, True, RivalCheck(0.12, 1, 9))]
    later_starts.print_world(rows)
    out = capsys.readouterr().out
    assert "30 real rivals" in out and "misses 1" in out and "top-10 kept 9" in out


@pytest.mark.nightly
def test_golden_seed_1_with_the_tutorial_on(
    save_dir: Path, data: GameData, balance: Balance
) -> None:
    """Sub-task 5 (the tutorial changes no result): golden seed 1 played to December 2034 with
    the tutorial on matches its snapshot, recorded with it off. Nightly, not in tests/golden:
    the determinism workflow runs that folder twice within a 15-minute limit."""
    saves.create_save(
        save_dir,
        "g1-tutorial",
        firm_name="Founders LLP",
        scenario_id="biglaw_spinout",
        difficulty="standard",
        data=data,
        balance=balance,
        seed=1,
        tutorial=True,
    )
    got = _fingerprint(saves.open_save(save_dir, "g1-tutorial"), balance, data)
    assert json.loads((SNAPSHOTS / "seed_1.json").read_text()) == got
