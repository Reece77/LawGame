"""The in-game glossary (PT-M30c sub-task 2): `data/glossary.yaml`, validated at load. Help text,
not game data: no rule reads it and it is not part of `GameData`, so it changes no result."""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from ptk.config import get_settings
from ptk.sim.errors import InvalidDataError

GLOSSARY_FILE = "glossary.yaml"
_ID = re.compile(r"^[a-z][a-z0-9_]*$")


class GlossaryTerm(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    term: str = Field(min_length=1)  # the words as the screens show them
    text: str = Field(min_length=10)  # one or two plain sentences
    match: tuple[str, ...] = Field(min_length=1)  # where the e2e finds it on a screen

    @field_validator("match")
    @classmethod
    def _patterns(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        for pattern in value:
            re.compile(pattern)
        return value


class GlossaryFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    terms: dict[str, GlossaryTerm]

    @field_validator("terms")
    @classmethod
    def _ids(cls, value: dict[str, GlossaryTerm]) -> dict[str, GlossaryTerm]:
        bad = [k for k in value if not _ID.match(k)]
        if bad:
            raise ValueError(f"glossary ids are lower-case words joined by _: {bad}")
        return value


def load_glossary(data_dir: Path) -> dict[str, GlossaryTerm]:
    path = data_dir / GLOSSARY_FILE
    with path.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    try:
        return dict(GlossaryFile.model_validate(raw).terms)
    except ValidationError as exc:
        raise InvalidDataError(f"invalid {GLOSSARY_FILE}: {exc}") from exc


@lru_cache(maxsize=1)
def glossary() -> dict[str, GlossaryTerm]:
    return load_glossary(get_settings().data_dir)
