"""Asia-Pacific's rules providers (PT-M21; ADR PT-0022 4, 12-14; dossier
`docs/research/asia-pacific.md` s1).

Each subclasses the data's provider and overrides only what the region's rules need. Keys are
never named here (the frame-literal guard): a jurisdiction is recognised by the provider its
data names, a local lawyer by `presence.is_local` (admitted in one of the jurisdiction's bars
that is not a registration).

- **prc_rules** (mainland China and the Shanghai free-trade zone): a foreign firm never does PRC-law
  work, in any month and under any presence type (Order 338 of 2001, in force 1 January 2002,
  Arts 15-16; the 2014 Shanghai measures, Art. 9). The free-trade zone's association (the
  "joint operation", from December 2014; its own jurisdiction, listed by Shanghai) is open
  only to a firm whose PRC representative office has run three years. Enterprise income tax
  was 33% before 2008 (the 2007 Enterprise Income Tax Law).
- **singapore_rules**: a presence row's `practices` are the areas of Singapore law it may practise
  (a qualifying foreign law practice's permitted areas, from December 2008), not a limit on its
  foreign-law work, which is open in every practice.
- **japan_rules**: from April 2005 a gaikokuho-jimu-bengoshi office may employ bengoshi, who do the
  Japanese-law work: the office takes Japanese-law matters only while it employs one, and only
  a bengoshi leads them.
- **hong_kong_rules**: a firm practising Hong Kong law in its own name (a `full_practice`) may have
  no more registered foreign lawyers than Hong Kong solicitors (1:1, Cap. 159 Part IIIA); while
  it has more, it takes no Hong Kong-law matters.

In Hong Kong, Singapore and Japan local-law work needs a local lawyer in the office, and only a
local lawyer leads it (a registered foreign lawyer advises on foreign law only).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from ptk.sim.geo.jurisdictions import (
    LOCAL_LAW,
    DataRules,
    JurisdictionDef,
    of_office,
    register_provider,
)
from ptk.sim.geo.presence import foreign_count, is_local, office_lawyers

if TYPE_CHECKING:
    from simcore.people.models import Person

    from ptk.sim.data_models import GameData
    from ptk.sim.geo.jurisdictions import PresenceType
    from ptk.sim.geo.models import Office
    from ptk.sim.matters.models import Matter
    from ptk.sim.state import GameState

# The PRC's rules, statute facts rather than tuning (dossier s1.1, s4):
PRC_RO_MONTHS_BEFORE_ASSOCIATION: Final = 36  # [S] 2014 Shanghai measures: an RO for 3 years
PRC_TAX_BP_BEFORE_2008: Final = 3300  # [S] enterprise income tax 33% to December 2007
PRC_NEW_TAX_FROM: Final = (2008, 1)  # [S] the Enterprise Income Tax Law, in force 1 Jan 2008
REPRESENTATIVE_OFFICE: Final = "representative_office"
ASSOCIATION: Final = "association"
FULL_PRACTICE: Final = "full_practice"


def is_local_law(matter: Matter, jurisdiction: JurisdictionDef) -> bool:
    """The matter is under the office's jurisdiction's law."""
    return matter.law in (LOCAL_LAW, jurisdiction.key)


def local_lawyers(
    state: GameState, office: Office, jurisdiction: JurisdictionDef, data: GameData
) -> int:
    return sum(1 for p in office_lawyers(state, office, data) if is_local(p, jurisdiction, data))


class _LocalLawByLocals(DataRules):
    """Local-law work needs a local lawyer in the office, and only a local lawyer leads it."""

    def _local_refusal(
        self,
        state: GameState,
        office: Office,
        jurisdiction: JurisdictionDef,
        data: GameData,
    ) -> str | None:
        if local_lawyers(state, office, jurisdiction, data) == 0:
            return f"{jurisdiction.label}-law work needs a {jurisdiction.label} lawyer here"
        return None

    def may_take(
        self,
        state: GameState,
        office: Office,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        if why := super().may_take(state, office, matter, jurisdiction, data, ym):
            return why
        if is_local_law(matter, jurisdiction):
            return self._local_refusal(state, office, jurisdiction, data)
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
        return not is_local_law(matter, jurisdiction) or is_local(person, jurisdiction, data)


class PrcRules(DataRules):
    """No PRC-law work by a foreign firm, ever; the zone's association after three years of a
    representative office; 33% tax before 2008."""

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
        if why := super().may_open(state, firm_id, city, presence, jurisdiction, data, ym):
            return why
        if presence == ASSOCIATION and not self._ro_served(state, firm_id, jurisdiction, data):
            months = PRC_RO_MONTHS_BEFORE_ASSOCIATION
            return (
                f"an association in {jurisdiction.label} needs a PRC representative office "
                f"open {months} months"
            )
        return None

    @staticmethod
    def _ro_served(
        state: GameState, firm_id: int, jurisdiction: JurisdictionDef, data: GameData
    ) -> bool:
        for o in state.geo.firm_offices(firm_id):
            if not o.is_open or o.presence != REPRESENTATIVE_OFFICE:
                continue
            if of_office(data, o).provider != jurisdiction.provider:
                continue
            if state.turn - o.opened_turn >= PRC_RO_MONTHS_BEFORE_ASSOCIATION:
                return True
        return False

    def local_law_allowed(
        self, presence: PresenceType, jurisdiction: JurisdictionDef, ym: tuple[int, int]
    ) -> bool:
        return False

    def may_take(
        self,
        state: GameState,
        office: Office,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        if self.is_prc_law(matter, jurisdiction, data):
            return f"a foreign firm may not practise {jurisdiction.label} law"
        return super().may_take(state, office, matter, jurisdiction, data, ym)

    @staticmethod
    def is_prc_law(matter: Matter, jurisdiction: JurisdictionDef, data: GameData) -> bool:
        """Local law, or another jurisdiction whose provider is the PRC's."""
        if is_local_law(matter, jurisdiction):
            return True
        other = next((j for j in data.world.jurisdictions if j.key == matter.law), None)
        return other is not None and other.provider == jurisdiction.provider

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
        return not self.is_prc_law(matter, jurisdiction, data)

    def tax_bp(self, jurisdiction: JurisdictionDef, ym: tuple[int, int]) -> int:
        return PRC_TAX_BP_BEFORE_2008 if ym < PRC_NEW_TAX_FROM else jurisdiction.tax_bp


class SingaporeRules(_LocalLawByLocals):
    """A presence row's `practices` open Singapore law in those areas only; foreign-law work is
    open in every practice."""

    def practice_open(
        self,
        practice: str,
        presence: PresenceType,
        jurisdiction: JurisdictionDef,
        ym: tuple[int, int],
    ) -> bool:
        return jurisdiction.presence_rule(presence, ym) is not None

    def may_take(
        self,
        state: GameState,
        office: Office,
        matter: Matter,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: tuple[int, int],
    ) -> str | None:
        if why := super().may_take(state, office, matter, jurisdiction, data, ym):
            return why
        rule = jurisdiction.presence_rule(office.presence, ym)
        local = is_local_law(matter, jurisdiction)
        if local and rule is not None and rule.practices and matter.practice not in rule.practices:
            return (
                f"a {office.presence} in {jurisdiction.label} may not practise "
                f"{jurisdiction.label} law in {matter.practice}"
            )
        return None


class JapanRules(_LocalLawByLocals):
    """Japanese-law work only while the office employs a bengoshi, who leads it."""


class HongKongRules(_LocalLawByLocals):
    """A Hong Kong firm (full practice) keeps registered foreign lawyers at most 1:1 with its
    Hong Kong solicitors, or takes no Hong Kong-law work while it does not."""

    def _local_refusal(
        self,
        state: GameState,
        office: Office,
        jurisdiction: JurisdictionDef,
        data: GameData,
    ) -> str | None:
        if why := super()._local_refusal(state, office, jurisdiction, data):
            return why
        if office.presence == FULL_PRACTICE:
            local = local_lawyers(state, office, jurisdiction, data)
            if foreign_count(state, office, jurisdiction, data) > local:
                return (
                    f"a {jurisdiction.label} firm may have no more foreign lawyers than "
                    f"{jurisdiction.label} solicitors (1:1)"
                )
        return None


register_provider("prc_rules", PrcRules)
register_provider("singapore_rules", SingaporeRules)
register_provider("japan_rules", JapanRules)
register_provider("hong_kong_rules", HongKongRules)
