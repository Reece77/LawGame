"""Europe's rules provider (PT-M20; ADR PT-0022 4, 12-16; docs/research/europe.md part A).

France, Germany, Belgium and the EU institutions in Brussels share one provider, `europe`. The
data says the rest (presence, registration bars and their Brexit dates, the aptitude tests, the
EU courts' access, the laws an office's matters fall under); this module says three things the
data cannot:

- **Who may lead local and EU law.** A matter under the law of the office's jurisdiction, or of
  any jurisdiction this provider governs, is led only by a lawyer qualified in its area (the
  countries of every region with a city it governs: France, Germany and the Benelux are a
  region each, one area): a full admission in a bar of one of them (not a registration), or an
  admission a registration bar lists with a date that has not passed (`registration_until`: a
  UK solicitor to December 2020). A US lawyer registered under s206 BRAO, on the B-list or as an
  EU-law adviser leads only work under other laws (part A s2-s4). With a dated right, a UK-only
  solicitor loses the lead in January 2021; one also on the Irish roll keeps it (part A s5).
- **EU work needs the EU presence.** A matter under the law of another jurisdiction this
  provider governs is taken only by a firm with an open office under that jurisdiction: EU
  competition and regulatory work needs a Brussels office under the EU institutions (part A s4,
  part C s3), as German-law work in Paris needs an office in Germany.
- **A moving partner's route.** Register where the office's registration bar accepts the
  partner now; else the aptitude test where they qualify (France's Art. 100, Germany's
  Eignungspruefung); else on motion; else the exam (the data's order, with registration's
  eligibility checked first, since an EU registration does not take a US lawyer).

No region, country, bar or jurisdiction key appears here: each is read from the data.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final, Literal

from ptk.sim.geo.jurisdictions import (
    LOCAL_LAW,
    DataRules,
    JurisdictionDef,
    of_office,
    register_provider,
)

if TYPE_CHECKING:
    from simcore.people.models import Person

    from ptk.sim.data_models import GameData
    from ptk.sim.geo.models import Office
    from ptk.sim.matters.models import Matter
    from ptk.sim.state import GameState

NAME: Final = "europe"

type YM = tuple[int, int]


def _governed(jurisdiction: JurisdictionDef, data: GameData) -> frozenset[str]:
    """The jurisdictions this provider governs (the office's own among them)."""
    return frozenset(j.key for j in data.world.jurisdictions if j.provider == jurisdiction.provider)


def regional_law(matter: Matter, jurisdiction: JurisdictionDef, data: GameData) -> bool:
    """The matter is under local law or the law of a jurisdiction this provider governs."""
    return matter.law == LOCAL_LAW or matter.law in _governed(jurisdiction, data)


def area(jurisdiction: JurisdictionDef, data: GameData) -> frozenset[str]:
    """The countries of every region with a city under a jurisdiction this provider governs:
    one region a country market (France, Germany, the Benelux), one area of practice rights
    (the Establishment Directive)."""
    from ptk.sim.geo.jurisdictions import city_jurisdictions

    governed = _governed(jurisdiction, data)
    regions = {
        c.region
        for c in data.geo.cities
        if any(j.key in governed for j in city_jurisdictions(data, c.key))
    }
    return frozenset(x for r in regions for x in data.regions.get(r).countries)


def region_qualified(
    person: Person, office: Office, jurisdiction: JurisdictionDef, data: GameData, ym: YM
) -> bool:
    """A full admission in a bar of one of the provider's area's countries, or an admission a
    registration bar of the jurisdiction lists with a date not yet passed (Brexit)."""
    countries = area(jurisdiction, data)
    for bar in person.admissions:
        rules = data.geo.rules(bar)
        if rules is not None and rules.registration_of is None and rules.country in countries:
            return True
    for bar in jurisdiction.bar:
        rules = data.geo.rules(bar)
        if rules is None or rules.registration_of is None:
            continue
        for qualifying, until in rules.registration_until.items():
            if qualifying in person.admissions and ym <= until:
                return True
    return False


class EuropeRules(DataRules):
    """France, Germany, Belgium and the EU institutions (see the module docstring)."""

    def may_take(
        self,
        state: GameState,
        office: Office,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: YM,
    ) -> str | None:
        if reason := super().may_take(state, office, matter, jurisdiction, data, ym):
            return reason
        law = matter.law
        if law in (LOCAL_LAW, jurisdiction.key) or law not in _governed(jurisdiction, data):
            return None
        if any(
            o.firm_id == office.firm_id and o.is_open and of_office(data, o).key == law
            for o in state.geo.offices
        ):
            return None
        return f"{data.world.get(law).label} work needs an office there"

    def may_staff(
        self,
        state: GameState,
        office: Office,
        person: Person,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: YM,
    ) -> bool:
        if not regional_law(matter, jurisdiction, data):
            return True
        return region_qualified(person, office, jurisdiction, data, ym)

    def admission_route(
        self, state: GameState, person: Person, bar: str, data: GameData, ym: YM
    ) -> Literal["register", "aptitude", "motion", "exam"]:
        from ptk.sim.geo.admissions import motion_ok, registration_valid

        reg = data.geo.registration_for(bar)
        if (
            reg is not None
            and set(reg.registration_from) & set(person.admissions)
            and registration_valid(person, reg, ym)
        ):
            return "register"
        rules = data.geo.rules(bar)
        apt = rules.admission.aptitude if rules is not None else None
        if apt is not None and set(apt.from_bars) & set(person.admissions):
            return "aptitude"
        if rules is not None and motion_ok(state, person, rules, data) is None:
            return "motion"
        return "exam"


register_provider(NAME, EuropeRules)
