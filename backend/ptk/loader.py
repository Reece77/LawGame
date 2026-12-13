"""Reads and validates backend/data YAML (ADR-0008). Outside the sim; invalid data fails."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from ptk.config import get_settings
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidDataError
from ptk.sim.geo.fx import load_fx


def _read(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as fh:
        loaded = yaml.safe_load(fh)
    if not isinstance(loaded, dict):
        raise InvalidDataError(f"{path.name} must hold a mapping")
    return loaded


def _optional(path: Path) -> dict[str, Any]:
    """A data file a milestone may leave out (PT-M25: an absent competitors.yaml is off)."""
    return _read(path) if path.exists() else {}


def _event_templates(folder: Path) -> tuple[dict[str, Any], ...]:
    """Every events/*.yaml file's templates, files in name order (PT-M6)."""
    out: list[dict[str, Any]] = []
    for path in sorted(folder.glob("*.yaml")):
        out += _read(path)["templates"]
    return tuple(out)


def load_game_data(data_dir: Path) -> GameData:
    try:
        scenarios = _read(data_dir / "scenarios.yaml")
        personality = _read(data_dir / "personality.yaml")
        backgrounds = _read(data_dir / "backgrounds.yaml")
        practices = _read(data_dir / "practices.yaml")
        market = {k: v for k, v in practices.items() if k != "practices"}
        return GameData(
            accounts=tuple(_read(data_dir / "accounts.yaml")["accounts"]),
            scenarios=tuple(scenarios["scenarios"]),
            difficulties=tuple(scenarios["difficulties"]),
            jurisdictions=tuple(scenarios["jurisdictions"]),
            skills=tuple(_read(data_dir / "skills.yaml")["skills"]),
            personality=tuple(personality["personality"]),
            hidden=tuple(personality["hidden"]),
            work_styles=tuple(personality["work_styles"]),
            interests=tuple(_read(data_dir / "interests.yaml")["interests"]),
            practices=tuple(practices["practices"]),
            school_tiers=tuple(_read(data_dir / "schools.yaml")["school_tiers"]),
            roles=tuple(_read(data_dir / "roles.yaml")["roles"]),
            tags=tuple(_read(data_dir / "tags.yaml")["tags"]),
            backgrounds=tuple(backgrounds["backgrounds"]),
            personality_presets=tuple(backgrounds["personality_presets"]),
            names=_read(data_dir / "names.yaml")["names"],
            salary_scale=_read(data_dir / "salary_scale.yaml"),
            inbox_templates=_read(data_dir / "inbox_templates.yaml")["templates"],
            market=market,
            clients=_read(data_dir / "clients.yaml"),
            courts=_read(data_dir / "courts.yaml"),
            rivals={  # PT-M5
                "firms": _read(data_dir / "firms.yaml"),
                "people": {
                    **_read(data_dir / "notables.yaml"),
                    **_read(data_dir / "judges.yaml"),
                },
            },
            event_templates=_event_templates(data_dir / "events"),
            macro=_read(data_dir / "macro_history.yaml"),  # PT-M7
            seats=_read(data_dir / "seats.yaml"),  # PT-M8
            legal_eras=_read(data_dir / "legal_eras.yaml"),  # PT-M14
            geo={**_read(data_dir / "cities.yaml"), **_read(data_dir / "bar_rules.yaml")},  # PT-M11
            insurance=_read(data_dir / "insurance.yaml"),  # PT-M15
            capital=_read(data_dir / "capital.yaml"),  # PT-M24
            finance=_read(data_dir / "finance.yaml"),  # PT-M26
            cases=_optional(data_dir / "cases.yaml"),  # PT-M30a
            fx=load_fx(_read(data_dir / "currencies.yaml"), _read(data_dir / "fx_history.yaml")),
            world=_read(data_dir / "jurisdictions.yaml"),  # PT-M19
            regions=_read(data_dir / "regions.yaml"),  # PT-M19c
            competitors=_optional(data_dir / "competitors.yaml"),  # PT-M25
            careers=_optional(data_dir / "careers.yaml"),  # PT-M30
            challenges=tuple(scenarios.get("challenges", ())),  # PT-M29
            tutorial=_optional(data_dir / "tutorial.yaml"),  # PT-M29
        )
    except (ValidationError, KeyError, FileNotFoundError) as exc:
        raise InvalidDataError(f"invalid seed data: {exc}") from exc


def load_balance(data_dir: Path) -> Balance:
    try:
        return Balance.model_validate(_read(data_dir / "balance.yaml"))
    except ValidationError as exc:
        raise InvalidDataError(f"invalid balance.yaml: {exc}") from exc


@lru_cache(maxsize=1)
def game_data() -> GameData:
    return load_game_data(get_settings().data_dir)


@lru_cache(maxsize=1)
def balance() -> Balance:
    return with_case_merit(load_balance(get_settings().data_dir), case_merit_env())


def case_merit_env() -> bool | None:
    """PT-M30a (the product manager, 2026-12-13: merit ships off): `PTK_CASE_MERIT=1` turns case
    merit on over `balance.yaml cases.enabled`, `0` turns it off; unset or empty, the file decides.
    The e2e server and merit's own tests set it; PT-M30b turns merit on in the file. It is read
    here, not in `ptk/config.py`, because that file is vendored AS IS from TST."""
    raw = os.environ.get("PTK_CASE_MERIT", "").strip().lower()
    if not raw:
        return None
    if raw in ("1", "true", "yes", "on"):
        return True
    if raw in ("0", "false", "no", "off"):
        return False
    raise InvalidDataError(f"PTK_CASE_MERIT must be 1 or 0, not {raw!r}")


def with_case_merit(balance: Balance, on: bool | None) -> Balance:
    """PT-M30a: `balance` with case merit switched on or off (`PTK_CASE_MERIT`); None keeps the
    file's `cases.enabled`. A balance with no `cases` section stays without one."""
    if on is None or balance.cases is None:
        return balance
    return balance.model_copy(update={"cases": balance.cases.model_copy(update={"enabled": on})})
