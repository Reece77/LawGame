"""PT-M27a sub-task 2: a failing example found on one branch does not fail another's check.

The tests run pytest in a subprocess on a planted property test whose code under test is a
separate module, so a "branch" and "main" share the test's source (and so Hypothesis's key for
it) and differ only in that module:

- the branch's code fails every number from 1000; main's fails only 1000 itself, a latent bug
  no draw of `ci` reaches;
- under `dev` (Hypothesis's local database, as sessions ran before PT-M27a) the branch's run
  saves the shrunk example 1000, and main's next run replays it and fails: one branch's example
  turns another red;
- under `ci` (every CI job and `make check`) the branch still fails on its own bug, but saves
  nothing, and main's run passes.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from hypothesis import settings

BACKEND = Path(__file__).resolve().parents[2]

TEST = """
from hypothesis import given, strategies as st

from planted_code import check


@given(st.integers(0, 10**9))
def test_planted_property(x: int) -> None:
    check(x)
"""
# `int("1000")`: Hypothesis draws the integer literals it finds in the code under test, and
# would find main's latent bug on its own
BRANCH = 'def check(x: int) -> None:\n    assert x < int("1000")\n'
MAIN = 'def check(x: int) -> None:\n    assert x != int("1000")\n'


def _run(tmp_path: Path, code: str, profile: str) -> subprocess.CompletedProcess[str]:
    (tmp_path / "test_planted.py").write_text(TEST)
    (tmp_path / "planted_code.py").write_text(code)
    env = {**os.environ, "PYTHONPATH": f"{BACKEND}{os.pathsep}{tmp_path}"}
    cmd = [sys.executable, "-m", "pytest", "-p", "tests.hypothesis_profiles", "-o", "addopts="]
    cmd += ["-p", "no:cacheprovider", "--rootdir", str(tmp_path), "-q"]
    cmd += ["--hypothesis-profile", profile, "test_planted.py"]
    return subprocess.run(cmd, cwd=tmp_path, env=env, capture_output=True, text=True, timeout=120)


def test_ci_is_the_default_profile_derandomised_and_without_a_database() -> None:
    current = settings()
    assert current.derandomize is True
    assert current.database is None
    assert current.print_blob is True


def test_under_dev_a_branch_example_turns_main_red(tmp_path: Path) -> None:
    branch = _run(tmp_path, BRANCH, "dev")
    assert branch.returncode == 1 and "x=1000" in branch.stdout, branch.stdout
    assert (tmp_path / ".hypothesis").is_dir()
    main = _run(tmp_path, MAIN, "dev")
    assert main.returncode == 1 and "x=1000" in main.stdout, main.stdout


def test_under_ci_a_branch_example_does_not_fail_main(tmp_path: Path) -> None:
    branch = _run(tmp_path, BRANCH, "ci")
    assert branch.returncode == 1 and "x=1000" in branch.stdout, branch.stdout
    assert not (tmp_path / ".hypothesis" / "examples").exists()
    main = _run(tmp_path, MAIN, "ci")
    assert main.returncode == 0, main.stdout
    again = _run(tmp_path, MAIN, "ci")  # and the same examples on every run
    assert again.returncode == 0, again.stdout


def test_dev_and_explore_draw_fresh_examples_even_on_a_ci_runner() -> None:
    # Hypothesis loads its built-in `ci` profile at import on a runner with `CI` set; ours
    # inherit from Hypothesis's `default` (PT-M27a's first CI run found `dev` without a database)
    assert settings.get_profile("dev").derandomize is False
    assert settings.get_profile("dev").database is not None
    assert settings.get_profile("explore").derandomize is False
