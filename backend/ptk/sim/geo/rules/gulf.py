"""The Gulf's rules providers (PT-M22; ADR PT-0022 4, 12-16; docs/research/gulf.md s2, s7).

The data (`jurisdictions.yaml`, `bar_rules.yaml`) says each jurisdiction's dated presence rows,
its licences, the Saudi joint venture's least share of Saudi partners, the association that
ends in December 2023 (the data's orders convert it to the licence open from March 2023), and
the onshore courts' mandatory local advocate. These providers carry the rest, which no presence
field says (PT-M19d follow-up 2), through `may_take` and `tax_bp`:

- **uae_onshore** (onshore UAE): from January 2023, at least 20% UAE nationals among a foreign
  firm's lawyers (a 2022 Cabinet Resolution under Decree-Law No. 34 of 2022; s2.4); the UAE's
  9% corporate tax from June 2023 (s7); and court work only with a lawyer of its own admitted
  onshore to prepare it, the local advocate arguing it (rights of audience are nationals').
- **uae_centre** (the DIFC and the ADGM): the UAE's 9% corporate tax from June 2023 (a law
  firm's income from onshore clients is not qualifying free-zone income, s7 [A]).
- **saudi_licensing** (Saudi Arabia): an association takes no court work (its Saudi associate does,
  s2.5); from the March 2023 licensing regulation, a joint venture or a licensed firm needs at
  least 50% Saudi lawyers, at least two partners resident in the office, and refers at most 30%
  of its work abroad (read as: at most 30% of its open matters under a foreign law) (G1-G3);
  and (PT-M23, `needs_office`) from January 2024 the regional-headquarters rule: the Kingdom's
  government and state companies (its real clients) instruct only firms with a Riyadh office.
- **qatar_onshore** (onshore Qatar): an association takes no court work (s2.6).

The QFC uses the data's rules. A lawyer is local when admitted in one of the jurisdiction's
bars that is not a registration (`ptk.sim.geo.presence.is_local`): a national the office hired
locally, never a registered foreign legal consultant. Every number is a sourced rule or the
dossier's reading of one (tags in gulf.md), not a tunable.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from ptk.sim.geo.admissions import CONTENTIOUS
from ptk.sim.geo.jurisdictions import BP, LOCAL_LAW, DataRules, register_provider
from ptk.sim.geo.presence import PARTNERS, is_local, office_lawyers

if TYPE_CHECKING:
    from ptk.sim.data_models import GameData
    from ptk.sim.geo.jurisdictions import JurisdictionDef
    from ptk.sim.geo.models import Office
    from ptk.sim.matters.models import Client, Matter
    from ptk.sim.state import GameState

type YM = tuple[int, int]

UAE_TAX_FROM: Final[YM] = (2023, 6)  # [S·snip] gulf.md s7 (G23): financial years from 1 June 2023
UAE_TAX_BP: Final = 900  # tunable-exempt: a sourced rate, 9% above AED 375,000 (G23)
UAE_NATIONALS_FROM: Final[YM] = (
    2023,
    1,
)  # [S·snip] s2.4 (G11, G22): Decree-Law 34/2022, 2 Jan 2023
UAE_NATIONALS_BP: Final = 2000  # tunable-exempt: a sourced rule, at least 20% UAE nationals (G11)
SAUDI_RHQ_FROM: Final[YM] = (2024, 1)  # [S·snip] s2.5 (G6, G16): the regional-headquarters rule
SAUDI_REFORM_FROM: Final[YM] = (2023, 3)  # [S·snip] s2.5 (G1-G5): the regulation's first licences
SAUDI_LAWYERS_BP: Final = 5000  # tunable-exempt: a sourced rule, at least 50% Saudi lawyers (G1-G3)
SAUDI_RESIDENT_PARTNERS: Final = 2  # tunable-exempt: a sourced rule, two partners resident (G1-G3)
SAUDI_REFERRAL_BP: Final = (
    3000  # tunable-exempt: a sourced rule, at most 30% referred abroad (G1-G3)
)
ASSOCIATION: Final = "association"
REGULATED: Final = frozenset({"joint_venture", "licensed_firm"})


def _local_share(
    state: GameState, office: Office, jurisdiction: JurisdictionDef, data: GameData
) -> tuple[int, int, int]:
    """(lawyers, local lawyers, partners) in the office."""
    people = office_lawyers(state, office, data)
    local = sum(1 for p in people if is_local(p, jurisdiction, data))
    partners = sum(1 for p in people if p.level in PARTNERS)
    return len(people), local, partners


def _below(local: int, total: int, share_bp: int) -> bool:
    return total > 0 and local * BP < share_bp * total


def _foreign_law(matter: Matter, jurisdiction: JurisdictionDef) -> bool:
    return matter.law not in (LOCAL_LAW, jurisdiction.key)


def _court_work_refusal(
    state: GameState,
    office: Office,
    matter: Matter,
    jurisdiction: JurisdictionDef,
    data: GameData,
) -> str | None:
    """Onshore, court work is argued by a local advocate and prepared by a lawyer the office
    employs who is admitted there: none, and the firm refers the case out."""
    if matter.kind not in CONTENTIOUS:
        return None
    if any(is_local(p, jurisdiction, data) for p in office_lawyers(state, office, data)):
        return None
    return f"no lawyer in the office is admitted in {jurisdiction.label} to run court work"


class UaeCentreRules(DataRules):
    """The DIFC and the ADGM: the data's rules, and the UAE's corporate tax from June 2023."""

    def tax_bp(self, jurisdiction: JurisdictionDef, ym: YM) -> int:
        return UAE_TAX_BP if ym >= UAE_TAX_FROM else jurisdiction.tax_bp


class UaeOnshoreRules(UaeCentreRules):
    """Onshore UAE: the nationals rule from January 2023 and court work prepared locally."""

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
        if ym >= UAE_NATIONALS_FROM:
            total, local, _partners = _local_share(state, office, jurisdiction, data)
            if _below(local, total, UAE_NATIONALS_BP):
                return f"a firm in {jurisdiction.label} needs 20% UAE nationals among its lawyers"
        return _court_work_refusal(state, office, matter, jurisdiction, data)


class SaudiRules(DataRules):
    """Saudi Arabia: associations take no court work; the 2022 regulation's conditions on a
    joint venture or a licensed firm from March 2023."""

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
        if office.presence == ASSOCIATION and matter.kind in CONTENTIOUS:
            return f"an association in {jurisdiction.label} leaves court work to its Saudi firm"
        if office.presence in REGULATED and ym >= SAUDI_REFORM_FROM:
            total, local, partners = _local_share(state, office, jurisdiction, data)
            if _below(local, total, SAUDI_LAWYERS_BP):
                return f"a firm licensed in {jurisdiction.label} needs 50% Saudi lawyers"
            if partners < SAUDI_RESIDENT_PARTNERS:
                return f"a firm licensed in {jurisdiction.label} needs two resident partners"
            if _foreign_law(matter, jurisdiction) and _referral_over(state, office, jurisdiction):
                return f"a firm licensed in {jurisdiction.label} may refer 30% of its work abroad"
        return _court_work_refusal(state, office, matter, jurisdiction, data)

    def needs_office(
        self,
        state: GameState,
        client: Client,
        jurisdiction: JurisdictionDef,
        data: GameData,
        ym: YM,
    ) -> str | None:
        """PT-M23 (item 7): from January 2024 a multinational contracting with Saudi government
        entities needs its regional headquarters in the Kingdom (s2.5, G6). Saudi Arabia's
        real clients (clients.yaml `regional_clients.saudi`) are the state and state-controlled
        companies [A], so a firm with no Riyadh office takes none of their work."""
        if ym >= SAUDI_RHQ_FROM and client.real:
            return f"{client.name} instructs only firms with an office in {jurisdiction.label}"
        return None


def _referral_over(state: GameState, office: Office, jurisdiction: JurisdictionDef) -> bool:
    """Another foreign-law matter would put the office's open matters under a foreign law
    above the referral cap."""
    from ptk.sim.geo.cities import matter_office_id

    mine = [
        m
        for m in state.market.open_matters(office.firm_id)
        if matter_office_id(state, m) == office.id
    ]
    foreign = sum(1 for m in mine if _foreign_law(m, jurisdiction))
    return (foreign + 1) * BP > SAUDI_REFERRAL_BP * (len(mine) + 1)


class QatarOnshoreRules(DataRules):
    """Onshore Qatar: an association takes no court work (its Qatari firm does)."""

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
        if office.presence == ASSOCIATION and matter.kind in CONTENTIOUS:
            return f"an association in {jurisdiction.label} leaves court work to its Qatari firm"
        return _court_work_refusal(state, office, matter, jurisdiction, data)


register_provider("uae_centre", UaeCentreRules)
register_provider("uae_onshore", UaeOnshoreRules)
register_provider("saudi_licensing", SaudiRules)
register_provider("qatar_onshore", QatarOnshoreRules)
