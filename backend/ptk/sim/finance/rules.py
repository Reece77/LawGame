"""Where and when funding exists (PT-M26 sub-task 4; ADR PT-0028 4, 6): dated rules by
jurisdiction from `data/finance.yaml`, PACCAR's dated effect and its seeded reversal.

A case's jurisdiction is its office's (the client's office, PT-M11), through the office's bar
(`jurisdictions.yaml`). A jurisdiction with no rule keeps PT-M12's behaviour unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final, Literal

from simcore.kernel.calendar import turn_to_ym

from ptk.sim.finance.config import YM, FinanceBalance, FundingRule

if TYPE_CHECKING:
    from ptk.sim.data_models import GameData
    from ptk.sim.matters.models import Matter
    from ptk.sim.state import GameState
    from ptk.sim.streams import RngFactory

WILDCARD: Final = "*"
NEVER: Final = (9999, 12)  # tunable-exempt: a reversal that never passes


def office_jurisdiction_key(state: GameState, firm_id: int, office_id: int, data: GameData) -> str:
    """The jurisdictions.yaml key of an office's bar ("" if the data knows none)."""
    from ptk.sim.geo.cities import office_jurisdiction

    bar = office_jurisdiction(state, firm_id, office_id, data)
    j = data.world.of_bar(bar)
    return j.key if j is not None else ""


def matter_jurisdiction(state: GameState, matter: Matter, data: GameData) -> str:
    """A case's jurisdiction: its office's."""
    from ptk.sim.geo.cities import matter_office_id

    return office_jurisdiction_key(state, matter.firm_id, matter_office_id(state, matter), data)


def rule_of(data: GameData, jurisdiction: str) -> FundingRule | None:
    return data.finance.rule(jurisdiction)


type ContingencyTerms = Literal["open", "cfa", "dba"]


def contingency_terms(rule: FundingRule | None, ym: YM) -> ContingencyTerms:
    """How a no-win-no-fee case is paid in the jurisdiction: `open` (PT-M12's terms, no
    rule), `cfa` (England and Wales before April 2013: a conditional fee, read as PT-M12's
    terms, uncapped) or `dba` (a damages-based agreement within its caps)."""
    if rule is None or not rule.contingency_cap_bp:
        return "open"
    if rule.dba_from is not None and ym < rule.dba_from:
        return "cfa"
    return "dba"


def contingency_cap_bp(rule: FundingRule | None, practice: str) -> int | None:
    """The cap on a contingency fee in the jurisdiction (bp of the recovery), or None."""
    if rule is None or not rule.contingency_cap_bp:
        return None
    caps = rule.contingency_cap_bp
    return caps.get(practice, caps.get(WILDCARD))


def single_allowed(rule: FundingRule | None, ym: YM) -> bool:
    return rule is None or ym >= rule.single_from


def portfolio_allowed(rule: FundingRule | None, ym: YM) -> bool:
    return rule is not None and ym >= rule.portfolio_from


def ate_applies(rule: FundingRule | None) -> bool:
    return rule is not None and rule.ate


def ate_recoverable(rule: FundingRule | None, ym: YM) -> bool:
    """Before LASPO (April 2013) the loser paid the winner's ATE premium."""
    return (
        rule is not None and rule.ate_recoverable_to is not None and ym <= rule.ate_recoverable_to
    )


def paccar_reversal(rng: RngFactory, cfg: FinanceBalance) -> YM:
    """The seeded month the forward-only reversal of PACCAR takes effect, or `NEVER` (stream
    `paccar`, 321, keyed () at turn 0: a seeded-world event, ADR PT-0015; the same for every
    start month of a save's seed)."""
    gen = rng.stream(0, "paccar")
    never, when = (float(x) for x in gen.random(2))
    p = cfg.paccar
    if never < p.never_bp / 10_000:
        return NEVER
    lo = p.reversal_from[0] * 12 + p.reversal_from[1] - 1
    hi = p.reversal_to[0] * 12 + p.reversal_to[1] - 1
    m = lo + min(hi - lo, int(when * (hi - lo + 1)))
    return (m // 12, m % 12 + 1)


def share_enforceable(rule: FundingRule | None, signed: YM, ym: YM, reversal: YM) -> bool:
    """Whether a deal's share-of-recoveries terms bind in month `ym`. PACCAR (July 2023) made
    them unenforceable; the reversal is forward-only, so it saves only deals signed from it."""
    if rule is None or rule.share_void_from is None:
        return True
    if ym < rule.share_void_from:
        return True
    return signed >= reversal and ym >= reversal


def share_terms_offered(rule: FundingRule | None, ym: YM, reversal: YM) -> bool:
    """A funder offers share terms where they would bind on the day of signing."""
    return (
        rule is not None
        and rule.share_void_from is not None
        and share_enforceable(rule, ym, ym, reversal)
    )


def ym_of(state: GameState, turn: int) -> YM:
    return turn_to_ym(turn, state.save_meta.start_ym)
