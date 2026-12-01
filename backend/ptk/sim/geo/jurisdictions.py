"""Jurisdictions and their rules providers (PT-M19; ADR PT-0022; dossier s4-s5).

A jurisdiction (`jurisdictions.yaml`) is a legal market a firm may enter: its currency (each
office's functional currency, ADR PT-0021), the bar rules it covers (a city's bar jurisdiction
is in exactly one jurisdiction's `bar`), the presence types a foreign firm may take and their
dated conditions, its local salary scale and rate card, demand by practice, a firm-level tax
rate and its local rivals. What the data cannot say is a `RulesProvider`'s, named in the data
and registered in `PROVIDERS`; `DataRules` answers from the data alone and is the US's and
England and Wales's. A region milestone (PT-M20 to PT-M22) adds rows here and, only where its
rules need code, a provider: the frame does not change.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Final, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, model_validator

if TYPE_CHECKING:
    from ptk.sim.data_models import GameData
    from ptk.sim.geo.models import Office
    from ptk.sim.state import GameState

_KEY = r"^[a-z][a-z0-9_]*$"

type PresenceType = Literal[
    "representative_office", "association", "joint_venture", "licensed_firm", "full_practice"
]
type Scale = str  # salary_scale.yaml `key` (the home scale) or a bar_rules.yaml `scales` key
# PT-M19c: how lawyers start in a jurisdiction (ADR PT-0022 8): a campus class of associates, or
# training contracts an office offers, whose trainees qualify into the home bar
type CareerPath = Literal["us_associate", "uk_training_contract"]
TRAINING_CONTRACT: Final[CareerPath] = "uk_training_contract"

# In order of reach (ADR PT-0022 2): a firm that may take one may not claim a later one.
PRESENCE_TYPES: Final[tuple[PresenceType, ...]] = (
    "representative_office",
    "association",
    "joint_venture",
    "licensed_firm",
    "full_practice",
)
BP: Final = 10_000  # tunable-exempt: basis points in one


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Licence(_Strict):
    months: int = Field(ge=0)  # from application to grant
    cost_cents: int = Field(ge=0)  # once, to 6600 (in the reporting currency)


class PresenceRule(_Strict):
    """A presence type a foreign (US) firm may take in the jurisdiction, and its conditions."""

    type: PresenceType
    from_ym: tuple[int, int]
    to_ym: tuple[int, int] | None = None  # the last month it is open; None: still open
    licence: Licence | None = None
    local_partner_bp: int = Field(default=0, ge=0, le=BP)  # the least share of local partners
    foreign_cap: int | None = Field(default=None, ge=0)  # most foreign lawyers; None: no cap
    practices: tuple[str, ...] = ()  # open practices; empty: every practice
    local_law: bool = True  # local-law work allowed
    src: str = ""

    def open_on(self, ym: tuple[int, int]) -> bool:
        return self.from_ym <= ym and (self.to_ym is None or ym <= self.to_ym)


class JurisdictionDef(_Strict):
    key: str = Field(pattern=_KEY)
    label: str = Field(min_length=1)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    bar: tuple[str, ...] = Field(min_length=1)  # bar_rules.yaml keys; the first is home
    presence: tuple[PresenceRule, ...] = Field(min_length=1)
    scale: Scale = Field(default="new_york", pattern=_KEY)  # data default: the home scale's key
    career_path: CareerPath = "us_associate"
    court: str | None = None  # PT-M19c: courts.yaml key, its cities' clients' local court
    arbitration: str | None = None  # and its arbitral seat; None: the matter kind's forum
    rate_bp: int = Field(default=BP, gt=0)  # the default local card (a city's own wins)
    mix: dict[str, float] = Field(default_factory=dict)  # demand by practice (a city's wins)
    tax_bp: int = Field(default=0, ge=0, le=BP)  # on its offices' monthly profit
    rivals: tuple[str, ...] = ()  # firms.yaml keys based there
    provider: str = "data"
    src: str = ""

    def presence_rule(self, kind: PresenceType, ym: tuple[int, int]) -> PresenceRule | None:
        return next((p for p in self.presence if p.type == kind and p.open_on(ym)), None)

    def presence_open(self, ym: tuple[int, int]) -> tuple[PresenceType, ...]:
        """The presence types open on `ym`, in order of reach."""
        open_ = {p.type for p in self.presence if p.open_on(ym)}
        return tuple(t for t in PRESENCE_TYPES if t in open_)

    def best_presence(self, ym: tuple[int, int]) -> PresenceType | None:
        open_ = self.presence_open(ym)
        return open_[-1] if open_ else None


class JurisdictionsData(_Strict):
    jurisdictions: tuple[JurisdictionDef, ...] = ()

    @model_validator(mode="after")
    def _check(self) -> JurisdictionsData:
        keys = [j.key for j in self.jurisdictions]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate jurisdiction keys")
        bars = [b for j in self.jurisdictions for b in j.bar]
        if len(bars) != len(set(bars)):
            raise ValueError("a bar jurisdiction is in more than one jurisdiction")
        return self

    def get(self, key: str) -> JurisdictionDef:
        for j in self.jurisdictions:
            if j.key == key:
                return j
        raise KeyError(f"unknown jurisdiction {key!r}")

    def of_bar(self, bar: str) -> JurisdictionDef | None:
        return next((j for j in self.jurisdictions if bar in j.bar), None)


# --- rules providers -----------------------------------------------------------------------


class RulesProvider(Protocol):
    """What a jurisdiction's data cannot say (ADR PT-0022 4). Every method has the data's
    answer as `DataRules`'s; a provider overrides only what its rules need."""

    def may_open(
        self,
        state: GameState,
        firm_id: int,
        city: str,
        presence: PresenceType,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        """A reason the firm may not open this office under `presence` now; None if it may."""
        ...

    def practice_open(
        self,
        practice: str,
        presence: PresenceType,
        jurisdiction: JurisdictionDef,
        ym: tuple[int, int],
    ) -> bool: ...

    def local_law_allowed(
        self, presence: PresenceType, jurisdiction: JurisdictionDef, ym: tuple[int, int]
    ) -> bool: ...

    def tax_bp(self, jurisdiction: JurisdictionDef, ym: tuple[int, int]) -> int: ...


class DataRules:
    """The data's answers: a presence type is open if a rule for it is open on the date; its
    practices and local-law flag are the rule's; the tax rate is the jurisdiction's."""

    def may_open(
        self,
        state: GameState,
        firm_id: int,
        city: str,
        presence: PresenceType,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        if jurisdiction.presence_rule(presence, ym) is None:
            open_ = ", ".join(jurisdiction.presence_open(ym)) or "none"
            return f"{jurisdiction.label} does not allow a {presence} now (open: {open_})"
        return None

    def practice_open(
        self,
        practice: str,
        presence: PresenceType,
        jurisdiction: JurisdictionDef,
        ym: tuple[int, int],
    ) -> bool:
        rule = jurisdiction.presence_rule(presence, ym)
        return rule is not None and (not rule.practices or practice in rule.practices)

    def local_law_allowed(
        self, presence: PresenceType, jurisdiction: JurisdictionDef, ym: tuple[int, int]
    ) -> bool:
        rule = jurisdiction.presence_rule(presence, ym)
        return rule is not None and rule.local_law

    def tax_bp(self, jurisdiction: JurisdictionDef, ym: tuple[int, int]) -> int:
        return jurisdiction.tax_bp


PROVIDERS: dict[str, Callable[[], RulesProvider]] = {"data": DataRules}


def provider(jurisdiction: JurisdictionDef) -> RulesProvider:
    factory = PROVIDERS.get(jurisdiction.provider)
    if factory is None:
        raise KeyError(f"{jurisdiction.key}: no rules provider {jurisdiction.provider!r}")
    return factory()


# --- lookups -------------------------------------------------------------------------------


def of_city(data: GameData, city: str) -> JurisdictionDef:
    """The jurisdiction a city is in (its bar jurisdiction's)."""
    bar = data.geo.city(city).jurisdiction
    found = data.world.of_bar(bar)
    if found is None:
        raise KeyError(f"city {city}: bar {bar} is in no jurisdiction")
    return found


def city_currency(data: GameData, city: str) -> str:
    """A city's currency (the reporting currency where no jurisdictions are loaded)."""
    if not data.world.jurisdictions:
        return data.fx.reporting
    return of_city(data, city).currency


def office_currency(data: GameData, office: Office | None) -> str:
    """An office's functional currency; the home office's (None) is the reporting currency."""
    if office is None:
        return data.fx.reporting
    return city_currency(data, office.city)


def trains_by_contract(data: GameData, city: str) -> bool:
    """The jurisdiction's lawyers start on training contracts (ADR PT-0022 6, 8: London's path,
    read from the jurisdiction's `career_path`); False without jurisdictions data."""
    if not data.world.jurisdictions or not data.geo.has_city(city):
        return False
    return of_city(data, city).career_path == TRAINING_CONTRACT


def local_scale(data: GameData, city: str) -> str | None:
    """The city's local pay scale key, if its jurisdiction has one (None: the home scale)."""
    if not data.world.jurisdictions or not data.geo.has_city(city):
        return None
    scale = of_city(data, city).scale
    return scale if scale in data.geo.scales else None


def local_forums(data: GameData, city: str) -> tuple[str | None, str | None]:
    """The city's jurisdiction's local court and arbitral seat (None: the kind's forum)."""
    if not data.world.jurisdictions or not data.geo.has_city(city):
        return None, None
    j = of_city(data, city)
    return j.court, j.arbitration
