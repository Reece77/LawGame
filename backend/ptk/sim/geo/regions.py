"""Regions as data (PT-M19c; ADR PT-0022 8; data/regions.yaml).

A region is the market a city belongs to for everything that is not a jurisdiction's rules:
its countries (ISO 3166-1 alpha-2, which `bar_rules.yaml` countries are checked against), its
macro series on the home market's indices (none for the home region), the names pool its
generated people and clients draw from, its real clients (`clients.yaml regional_clients`
under its key), the school tiers its campus searches visit, and its hub city (where generated
rivals sit and whose office a rival's `ny_office` flag means, for the home region).

Exactly one region is the home region: the reporting region, whose market is v1's, whose
reputation and rankings are kept (`HOME_REGION`, index 0, so it is listed first), and whose
firms are the "home" rivals (boutique spin-offs, the US tables). A region milestone adds a row
here and its data elsewhere; nothing in the engine names a region.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from pydantic import BaseModel, ConfigDict, Field, model_validator

if TYPE_CHECKING:
    from ptk.sim.data_models import GameData

_KEY = r"^[a-z][a-z0-9_]*$"
HOME_REGION: Final = 0  # the home region's reputation and rankings index (listed first)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class RegionDef(_Strict):
    key: str = Field(pattern=_KEY)
    label: str = Field(min_length=1)
    countries: tuple[str, ...] = Field(min_length=1)  # ISO 3166-1 alpha-2, lower case
    home: bool = False  # the reporting region (exactly one)
    hub: str = Field(pattern=_KEY)  # cities.yaml key: the region's main city
    macro: str | None = None  # macro_history.yaml `regions` key; None: no multiplier
    names: str = Field(pattern=_KEY)  # names.yaml pool for its generated people and clients
    schools: str | None = None  # the region whose school tiers its campus visits (None: its own)
    # PT-M19d (ADR PT-0022 18): region-only demand drivers: a practice's demand in the region's
    # cities follows this value of its series (macro_history.yaml `regions`) instead of the
    # practice's home index (EU competition, sovereign work), without a new global practice
    drivers: dict[str, str] = Field(default_factory=dict)
    src: str = ""

    @property
    def school_region(self) -> str:
        return self.schools or self.key


class RegionsData(_Strict):
    regions: tuple[RegionDef, ...] = ()

    @model_validator(mode="after")
    def _check(self) -> RegionsData:
        if not self.regions:
            return self
        keys = [r.key for r in self.regions]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate region keys")
        homes = [r.key for r in self.regions if r.home]
        if len(homes) != 1:
            raise ValueError(f"exactly one region is home, not {homes}")
        if not self.regions[HOME_REGION].home:
            raise ValueError("the home region is listed first (its reputation index is 0)")
        for r in self.regions:
            if r.schools is not None and r.schools not in keys:
                raise ValueError(f"region {r.key}: unknown schools region {r.schools!r}")
            for c in r.countries:
                if len(c) != 2 or not c.isalpha() or not c.islower():
                    raise ValueError(f"region {r.key}: {c!r} is not an ISO alpha-2 code")
        return self

    def get(self, key: str) -> RegionDef:
        for r in self.regions:
            if r.key == key:
                return r
        raise KeyError(f"unknown region {key!r}")

    def has(self, key: str) -> bool:
        return any(r.key == key for r in self.regions)

    @property
    def home(self) -> RegionDef:
        return self.regions[HOME_REGION]

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(r.key for r in self.regions)

    @property
    def countries(self) -> frozenset[str]:
        return frozenset(c for r in self.regions for c in r.countries)


def home_region(data: GameData) -> RegionDef:
    return data.regions.home


def city_region(data: GameData, city: str) -> RegionDef:
    """A city's region; the home region's for a city the data does not model."""
    if data.geo.has_city(city):
        return data.regions.get(data.geo.city(city).region)
    return data.regions.home


def names_pool(data: GameData, city: str) -> str:
    """The names.yaml pool for someone or something in a city."""
    return city_region(data, city).names


def hub_bar(data: GameData) -> str:
    """The home hub's bar: where every modelled rival lawyer is admitted (v1's rule, kept)."""
    return data.geo.city(data.regions.home.hub).jurisdiction


def home_bar(data: GameData, scenario_id: str) -> str:
    """The scenario's home bar (every founding lawyer's admission); the first listed bar where
    the scenario is not known (test states)."""
    scenario = data.scenario(scenario_id)
    return scenario.home_jurisdiction if scenario is not None else data.jurisdictions[0].key
