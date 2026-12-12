from __future__ import annotations

import multiprocessing
import os
from pathlib import Path

import pytest

from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_DIR / "data"

# Never call the Anthropic API in tests (CLAUDE.md section 8).
os.environ["PTK_LLM_ADAPTER"] = "mock"
os.environ.pop("ANTHROPIC_API_KEY", None)
os.environ.setdefault("PTK_SQLITE_SYNC", "OFF")

# PT-M27a sub-task 1 (docs/testing.md): process pools start their workers from a fork server,
# never by forking the test process. An xdist worker is multi-threaded (execnet's receiver
# thread, numpy's BLAS threads), and Python warns that forking it "may lead to deadlocks in the
# child"; every nightly shard that ran to its limit held a pool of four children. The fork
# server is a single-threaded process that preloads the engine once, so a pool's children start
# quickly without inheriting the test process's threads or locks.
multiprocessing.set_start_method("forkserver", force=True)
multiprocessing.set_forkserver_preload(["ptk.sim.turn", "ptk.loader", "ptk.balance.report"])


# PT-M18 sub-task 2: `--nightly-shard K/N` and `--nightly-durations-out` (the nightly's jobs).
# PT-M19a (ADR PT-0019): `--update-golden` is sim-core's (`simcore_testing.plugin`); PT keeps
# its own golden script and snapshot files (tests/golden).
# PT-M27a: `--test-timeout` and its options (tests/timeouts.py); Hypothesis's profiles, `ci` by
# default (tests/hypothesis_profiles.py).
pytest_plugins = (
    "tests.nightly_shards",
    "tests.timeouts",
    "tests.hypothesis_profiles",
    "simcore_testing.plugin",
)


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update-state-cache",
        action="store_true",
        default=False,
        help="Re-record tests/fixtures/state_hashes.json (PT-M7's state cache; an intentional "
        "result change only, with the reason in CHANGELOG.md)",
    )


@pytest.fixture(scope="session")
def data() -> GameData:
    return load_game_data(DATA_DIR)


@pytest.fixture(scope="session")
def balance() -> Balance:
    return load_balance(DATA_DIR)


@pytest.fixture
def save_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "saves"
    monkeypatch.setenv("PTK_SAVE_DIR", str(path))
    from ptk.config import get_settings

    get_settings.cache_clear()
    return path
