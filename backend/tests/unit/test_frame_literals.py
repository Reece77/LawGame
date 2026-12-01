"""PT-M19c sub-task 5: the frame stays generic.

No region, country, city, pay scale, currency, jurisdiction, bar or court key appears as a
string literal in `ptk/sim` or `ptk/api`, except docstrings and the allowlist below (data
defaults and sentinels, each with its reason). The keys are read from the game data, so a key a
region milestone adds is guarded too. A literal planted in a module is found.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path
from typing import Final

from ptk.sim.data_models import GameData

ROOT: Final = Path(__file__).resolve().parents[2] / "ptk"
SCANNED: Final = ("sim", "api")

# (path under ptk/, literal) -> why it may stay
ALLOWED: Final[dict[tuple[str, str], str]] = {
    ("sim/ledger.py", "USD"): "REPORTING: the one reporting currency (ADR PT-0021), checked "
    "against currencies.yaml `reporting` at load",
    ("sim/geo/fx.py", "USD"): "FxData.reporting's data default (currencies.yaml sets it)",
    ("api/partnership.py", "USD"): "a response field's default: the reporting currency",
    ("sim/data_models.py", "new_york"): "SalaryScale.key's data default (salary_scale.yaml)",
    ("sim/geo/jurisdictions.py", "new_york"): "JurisdictionDef.scale's data default",
    ("sim/matters/models.py", "us"): "PRO_BONO_CLIENT, a sentinel whose country is never read",
}


def frame_keys(data: GameData) -> frozenset[str]:
    """Every key that names a place, scale or currency in the data."""
    keys: set[str] = set()
    keys.update(data.regions.keys)
    keys.update(data.regions.countries)
    keys.update(r.macro for r in data.regions.regions if r.macro)
    for c in data.geo.cities:
        keys.add(c.key)
        keys.update(c.aliases)
    keys.update(j.key for j in data.geo.jurisdictions)
    keys.update(j.key for j in data.jurisdictions)
    keys.update(j.key for j in data.world.jurisdictions)
    keys.update(j.scale for j in data.world.jurisdictions)
    keys.add(data.salary_scale.key)
    keys.update(data.geo.scales)
    keys.update(c.code for c in data.fx.currencies)
    keys.update(c.key for c in data.courts.courts)
    return frozenset(keys)


def _docstrings(tree: ast.AST) -> set[int]:
    """ids of the constant nodes that are docstrings (module, class, function)."""
    out: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                out.add(id(body[0].value))
    return out


def literals(source: str, keys: frozenset[str]) -> Iterator[tuple[int, str]]:
    """(line, literal) for each string constant in the source that is a frame key."""
    tree = ast.parse(source)
    docs = _docstrings(tree)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in docs
            and node.value in keys
        ):
            yield node.lineno, node.value


def findings(keys: frozenset[str]) -> list[str]:
    out = []
    for part in SCANNED:
        for path in sorted((ROOT / part).rglob("*.py")):
            rel = path.relative_to(ROOT).as_posix()
            for line, value in literals(path.read_text(encoding="utf-8"), keys):
                if (rel, value) not in ALLOWED:
                    out.append(f"ptk/{rel}:{line}: {value!r}")
    return out


def test_no_frame_literal_in_the_engine_or_the_api(data: GameData) -> None:
    assert findings(frame_keys(data)) == []


def test_the_guard_reads_the_data(data: GameData) -> None:
    keys = frame_keys(data)
    for key in ("us", "uk", "gb", "london", "new_york", "GBP", "USD", "ew", "us_ny", "lcia"):
        assert key in keys


def test_a_planted_literal_is_found(data: GameData) -> None:
    keys = frame_keys(data)
    planted = (
        '"""Docstrings may say "uk"."""\n\ndef f(region: str) -> bool:\n    return region == "uk"\n'
    )
    assert list(literals(planted, keys)) == [(4, "uk")]
    for value in ("london", "GBP", "new_york", "gb", "ew_commercial"):
        assert list(literals(f"X = {value!r}\n", keys)) == [(1, value)]
    assert list(literals('"""Only a docstring: "london"."""\n', keys)) == []


def test_every_allowlisted_literal_is_still_there(data: GameData) -> None:
    """An allowlist entry whose literal has gone is removed (the list only shrinks)."""
    keys = frame_keys(data)
    for (rel, value), _why in ALLOWED.items():
        found = {v for _, v in literals((ROOT / rel).read_text(encoding="utf-8"), keys)}
        assert value in found, f"ptk/{rel}: {value!r} is allowlisted but gone"
