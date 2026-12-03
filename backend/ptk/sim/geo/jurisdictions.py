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
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, model_validator

if TYPE_CHECKING:
    from simcore.people.models import Person

    from ptk.sim.data_models import GameData
    from ptk.sim.geo.models import Office
    from ptk.sim.matters.models import Client, Matter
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
ANY_PRACTICE: Final = "*"  # PT-M19d: `laws`' row for every practice not listed
LOCAL_LAW: Final = ""  # PT-M19d: Matter.law for local law (the office's jurisdiction's)

type OrderKind = Literal["convert", "shrink", "close"]


@dataclass(frozen=True, slots=True)
class Order:
    """PT-M19d (ADR PT-0022 12): a rules provider's order to an open office, effective from a
    month: convert to another presence type, shrink to at most `foreign_cap` foreign lawyers
    (the rest move to the home office), or close. `notice_months` None: the balance default."""

    kind: OrderKind
    effective_ym: tuple[int, int]
    reason: str
    presence: PresenceType | None = None  # convert: the new type
    foreign_cap: int | None = None  # shrink: foreign lawyers at most
    notice_months: int | None = None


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
    # PT-M19d: months' notice of the order that ends this row (None: geo.order_notice_months)
    notice_months: int | None = Field(default=None, ge=0)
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
    # PT-M19d (ADR PT-0022 13): the governing law of its offices' matters other than local law,
    # as shares in bp by practice ("*": every practice not listed), each a jurisdiction key;
    # the rest is local law. Empty: every matter is under local law (no draw).
    laws: dict[str, dict[str, int]] = Field(default_factory=dict)
    src: str = ""

    @model_validator(mode="after")
    def _laws(self) -> JurisdictionDef:
        for practice, shares in self.laws.items():
            if sum(shares.values()) > BP or any(v < 0 for v in shares.values()):
                raise ValueError(f"{self.key}: laws for {practice} must be 0-10000 bp in all")
            if self.key in shares:
                raise ValueError(f"{self.key}: its own law is the remainder, not a share")
        return self

    def law_shares(self, practice: str) -> dict[str, int]:
        """The other-law shares (bp) for a practice's matters; empty: all local law."""
        return self.laws.get(practice, self.laws.get(ANY_PRACTICE, {}))

    def presence_rule(self, kind: PresenceType, ym: tuple[int, int]) -> PresenceRule | None:
        return next((p for p in self.presence if p.type == kind and p.open_on(ym)), None)

    def current_or_last(self, kind: PresenceType, ym: tuple[int, int]) -> PresenceRule | None:
        """PT-M19d: the type's row open on `ym`, else the last that began before it (ended)."""
        started = [p for p in self.presence if p.type == kind and p.from_ym <= ym]
        if not started:
            return None
        return next((p for p in started if p.open_on(ym)), max(started, key=lambda p: p.from_ym))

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

    # PT-M19d (ADR PT-0022 12-16): asked while an office runs, not only when it opens

    def orders(
        self,
        state: GameState,
        office: Office,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> tuple[Order, ...]:
        """Orders to the open office in force or announced on `ym` (asked monthly)."""
        ...

    def may_take(
        self,
        state: GameState,
        office: Office,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        """A reason the office may not take this matter at intake; None if it may."""
        ...

    def may_staff(
        self,
        state: GameState,
        office: Office,
        person: Person,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> bool:
        """The person may lead the office's matter (besides their admissions)."""
        ...

    def admission_route(
        self, state: GameState, person: Person, bar: str, data: GameData, ym: tuple[int, int]
    ) -> Literal["register", "aptitude", "motion", "exam"]:
        """How a lawyer who moves to an office in this jurisdiction seeks admission in `bar`."""
        ...

    def advocate_required(
        self, matter: Matter, court_bar: str, data: GameData, ym: tuple[int, int]
    ) -> bool:
        """Every case in this bar's courts goes through a local advocate."""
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

    # PT-M23 (item 7): a local-headquarters rule

    def needs_office(
        self,
        state: GameState,
        client: Client,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        """A reason a firm with no office in the client's city takes none of its work now
        (asked at intake of the city's default jurisdiction's provider); None if it may."""
        ...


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

    def needs_office(
        self,
        state: GameState,
        client: Client,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        return None  # the data has no local-headquarters rule

    def orders(
        self,
        state: GameState,
        office: Office,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> tuple[Order, ...]:
        """The data's orders: when the office's presence row ends (`to_ym`), convert to the
        widest type open the month after (or close if none is); and if the row then in force
        caps foreign lawyers, shrink to its cap. The row's `notice_months` is the notice."""
        from ptk.sim.geo.presence import foreign_count

        rule = jurisdiction.current_or_last(office.presence, ym)
        if rule is None or rule.to_ym is None:
            return ()
        after = next_ym(rule.to_ym)
        target = jurisdiction.best_presence(after)
        if target is None:
            reason = f"{jurisdiction.label} allows no foreign firm's office from {after}"
            return (Order("close", after, reason, notice_months=rule.notice_months),)
        out: list[Order] = []
        if target != office.presence:
            reason = f"{jurisdiction.label} ends the {office.presence} after {rule.to_ym}"
            out.append(Order("convert", after, reason, target, None, rule.notice_months))
        then = jurisdiction.presence_rule(target, after)
        cap = then.foreign_cap if then is not None else None
        if cap is not None and foreign_count(state, office, jurisdiction, data) > cap:
            reason = f"{jurisdiction.label} caps a {target}'s foreign lawyers at {cap}"
            out.append(Order("shrink", after, reason, None, cap, rule.notice_months))
        return tuple(out)

    def may_take(
        self,
        state: GameState,
        office: Office,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        """The data's answer: the presence row open now, its licence granted, its local-partner
        share met, the matter's practice open to it, and local-law work allowed where the
        matter is under local law."""
        from ptk.sim.geo.presence import condition_breach

        rule = jurisdiction.presence_rule(office.presence, ym)
        if rule is None:
            return f"{jurisdiction.label} no longer allows a {office.presence}"
        if breach := condition_breach(state, office, rule, jurisdiction, data):
            return breach
        if not self.practice_open(matter.practice, office.presence, jurisdiction, ym):
            return f"a {office.presence} in {jurisdiction.label} may not practise {matter.practice}"
        local = matter.law in (LOCAL_LAW, jurisdiction.key)
        if local and not self.local_law_allowed(office.presence, jurisdiction, ym):
            return f"a {office.presence} in {jurisdiction.label} may not advise on local law"
        return None

    def may_staff(
        self,
        state: GameState,
        office: Office,
        person: Person,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> bool:
        return True

    def admission_route(
        self, state: GameState, person: Person, bar: str, data: GameData, ym: tuple[int, int]
    ) -> Literal["register", "aptitude", "motion", "exam"]:
        """The data's route (PT-M19c's order): register where the jurisdiction has a
        registration bar, else an aptitude test where the lawyer qualifies for one, else on
        motion where they qualify, else the bar exam."""
        from ptk.sim.geo.admissions import motion_ok

        if data.geo.registration_for(bar) is not None:
            return "register"
        rules = data.geo.rules(bar)
        apt = rules.admission.aptitude if rules is not None else None
        if apt is not None and set(apt.from_bars) & set(person.admissions):
            return "aptitude"
        if rules is not None and motion_ok(state, person, rules, data) is None:
            return "motion"
        return "exam"

    def advocate_required(
        self, matter: Matter, court_bar: str, data: GameData, ym: tuple[int, int]
    ) -> bool:
        rules = data.geo.rules(court_bar)
        return (
            rules is not None and rules.local_advocate is not None and rules.local_advocate.required
        )


def next_ym(ym: tuple[int, int]) -> tuple[int, int]:
    return (ym[0] + 1, 1) if ym[1] == 12 else (ym[0], ym[1] + 1)  # tunable-exempt: December


# PT-M19d (ADR PT-0022 12): providers are registered by name. A region's provider module lives
# in `ptk/sim/geo/rules/` and is imported by that package's __init__ (one line a region), which
# `provider()` imports on first use; a test may register a stub with `register_provider`.
PROVIDERS: dict[str, Callable[[], RulesProvider]] = {"data": DataRules}


def register_provider(name: str, factory: Callable[[], RulesProvider]) -> None:
    PROVIDERS[name] = factory


def provider_names() -> frozenset[str]:
    import ptk.sim.geo.rules  # noqa: F401  (registers the regions' providers)

    return frozenset(PROVIDERS)


def provider(jurisdiction: JurisdictionDef) -> RulesProvider:
    factory = PROVIDERS.get(jurisdiction.provider)
    if factory is None:
        import ptk.sim.geo.rules  # noqa: F401  (registers the regions' providers)

        factory = PROVIDERS.get(jurisdiction.provider)
    if factory is None:
        raise KeyError(f"{jurisdiction.key}: no rules provider {jurisdiction.provider!r}")
    return _instance(jurisdiction.provider, factory)


_INSTANCES: dict[str, tuple[Callable[[], RulesProvider], RulesProvider]] = {}


def _instance(name: str, factory: Callable[[], RulesProvider]) -> RulesProvider:
    """One provider object a name (providers are stateless); re-made if re-registered."""
    hit = _INSTANCES.get(name)
    if hit is None or hit[0] is not factory:
        hit = _INSTANCES[name] = (factory, factory())
    return hit[1]


# --- lookups -------------------------------------------------------------------------------


def of_city(data: GameData, city: str) -> JurisdictionDef:
    """The jurisdiction a city is in (its bar jurisdiction's; PT-M19d: its default one)."""
    bar = data.geo.city(city).jurisdiction
    found = data.world.of_bar(bar)
    if found is None:
        raise KeyError(f"city {city}: bar {bar} is in no jurisdiction")
    return found


def city_jurisdictions(data: GameData, city: str) -> tuple[JurisdictionDef, ...]:
    """PT-M19d (ADR PT-0022 12): the jurisdictions an office in the city may choose, the
    city's default first."""
    out: list[JurisdictionDef] = []
    for bar in data.geo.city_bars(city):
        j = data.world.of_bar(bar)
        if j is not None and j not in out:
            out.append(j)
    return tuple(out)


def city_bar_in(data: GameData, city: str, jurisdiction: str) -> str:
    """The city's bar in a jurisdiction (the default bar for "")."""
    bars = data.geo.city_bars(city)
    if not jurisdiction:
        return bars[0]
    j = data.world.get(jurisdiction)
    return next((b for b in bars if b in j.bar), bars[0])


def of_office(data: GameData, office: Office) -> JurisdictionDef:
    """PT-M19d: the jurisdiction an office chose when it opened (its city's default for "")."""
    if office.jurisdiction:
        return data.world.get(office.jurisdiction)
    return of_city(data, office.city)


def office_bar(data: GameData, office: Office) -> str:
    """The bar where a lawyer must be admitted to lead the office's matters."""
    return city_bar_in(data, office.city, office.jurisdiction)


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


def office_forums(data: GameData, office: Office) -> tuple[str | None, str | None]:
    """PT-M19d: the local court and arbitral seat of the jurisdiction the office chose (its
    city's default's for "")."""
    if not data.world.jurisdictions or not data.geo.has_city(office.city):
        return None, None
    j = of_office(data, office)
    return j.court, j.arbitration
