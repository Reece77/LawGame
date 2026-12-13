"""Hypothesis's profiles (PT-M27a sub-task 2; loaded by tests/conftest.py; docs/testing.md).

- `ci`, the default everywhere, CI and a session's own `make check` alike: every test draws the
  same examples on every run (derandomised from the test's own source) and saves none, so a
  failing example found on one branch never follows another lane, and a local run matches CI's.
  A test fails on a lane only when that lane's code fails one of the test's own examples.
- `explore`: fresh examples, saved nowhere (the nightly's `properties` job on `main`, with the
  run's id as `--hypothesis-seed`, so a failure can be replayed).
- `dev`: Hypothesis's own defaults with its local database, for working on one failure.

Choose with `--hypothesis-profile NAME`. Each profile prints the line that reproduces a failure.
No deadline in `ci` and `explore`: shared runners vary twofold (PT-M23a), and time is the
timing tests' job. A test's own `@settings` (its example count) still wins over the profile.
"""

from __future__ import annotations

from typing import Any

from hypothesis import HealthCheck, settings

_SHARED: dict[str, Any] = {
    "deadline": None,
    "print_blob": True,
    "suppress_health_check": [HealthCheck.too_slow],
}

# Each profile names Hypothesis's own `default` as its parent. Without it a profile inherits
# whichever profile is loaded when it is registered, and on a CI runner (the `CI` variable)
# Hypothesis loads its built-in derandomised `ci` at import, so `dev` had no database there.
_DEFAULT = settings.get_profile("default")
settings.register_profile("ci", parent=_DEFAULT, derandomize=True, database=None, **_SHARED)
settings.register_profile("explore", parent=_DEFAULT, derandomize=False, database=None, **_SHARED)
settings.register_profile("dev", parent=_DEFAULT, print_blob=True)
settings.load_profile("ci")
