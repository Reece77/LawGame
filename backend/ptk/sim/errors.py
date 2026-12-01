"""Domain errors. Each has a stable `code` that the API returns in its error body.

Ported from tst/sim/errors.py @ 02fba2aa; changed: generic errors only (TST's domain errors
dropped); Partner Track's own errors are appended by the milestone that needs them. PT-M19a
(ADR PT-0019): the base class and the kernel's own errors are sim-core's
(`simcore.kernel.errors`, the same `code` strings), re-exported here so PT's errors subclass
them and a sim-core error is caught as PT's.
"""

from __future__ import annotations

from simcore.kernel.errors import (
    InsufficientEnergyError as InsufficientEnergyError,
)
from simcore.kernel.errors import (
    InterviewRequiredError as InterviewRequiredError,
)
from simcore.kernel.errors import (
    InvalidActionError as InvalidActionError,
)
from simcore.kernel.errors import (
    InvalidDataError as InvalidDataError,
)
from simcore.kernel.errors import (
    InvalidDateError as InvalidDateError,
)
from simcore.kernel.errors import (
    InvalidMoneyError as InvalidMoneyError,
)
from simcore.kernel.errors import (
    InvalidPersonError as InvalidPersonError,
)
from simcore.kernel.errors import (
    InvalidSeedError as InvalidSeedError,
)
from simcore.kernel.errors import (
    NotFoundError as NotFoundError,
)
from simcore.kernel.errors import (
    OfferExistsError as OfferExistsError,
)
from simcore.kernel.errors import (
    SimError as SimError,
)
from simcore.kernel.errors import (
    UnbalancedEntryError as UnbalancedEntryError,
)
from simcore.kernel.errors import (
    UnknownCandidateError as UnknownCandidateError,
)
from simcore.kernel.errors import (
    UnknownKnowledgeActionError as UnknownKnowledgeActionError,
)
from simcore.kernel.errors import (
    UnknownOfferError as UnknownOfferError,
)
from simcore.kernel.errors import (
    UnknownPersonError as UnknownPersonError,
)
from simcore.kernel.errors import (
    UnknownSearchError as UnknownSearchError,
)
from simcore.kernel.errors import (
    UnknownStreamError as UnknownStreamError,
)


class UnknownScenarioError(SimError):
    code = "unknown_scenario"


class UnknownDifficultyError(SimError):
    code = "unknown_difficulty"


class InvalidSaveNameError(SimError):
    code = "invalid_save_name"


class SaveNotFoundError(SimError):
    code = "save_not_found"


class SaveExistsError(SimError):
    code = "save_exists"


class SaveBusyError(SimError):
    code = "save_busy"


class GameOverError(SimError):
    """The campaign has ended; reads still work (ADR PT-0007 section 4)."""

    code = "game_over"


class InvalidFounderError(SimError):
    """A founding partner build breaks a rule (formulas.md 5; spec 2.1)."""

    code = "invalid_founder"


# --- Hiring and actions (PT-M1b; TST's names). PT-M19d (sim-core 0.4, SC-0015): the errors
# hiring's lifted actions raise are sim-core's, re-exported above (the same codes).


class InsufficientCashError(SimError):
    code = "insufficient_cash"


class CampusSeasonError(SimError):
    """A campus step outside its months (spec 5.7, ADR PT-0002 section 3)."""

    code = "campus_season"


class UnknownRoleError(SimError):
    code = "unknown_role"


# --- Org (PT-M2) -------------------------------------------------------------------------------


class OrgRuleError(SimError):
    """An org action would break a rule of TST formulas.md 13.1 (or 13.7-13.10)."""

    code = "org_rule"


class UnknownUnitError(NotFoundError):
    code = "unknown_unit"


class UnknownPlanError(NotFoundError):
    code = "unknown_plan"


class OrgActionError(SimError):
    """An org action's values are invalid (an unknown role, a target below one, ...)."""

    code = "invalid_org_action"


class DelegateRefusedError(SimError):
    """A delegate's hiring step was refused (no hiring system, no candidate, ...)."""

    code = "delegate_refused"


# --- Clients and matters (PT-M3a) ------------------------------------------------------------


class UnknownMatterError(NotFoundError):
    code = "unknown_matter"


class UnknownClientError(NotFoundError):
    code = "unknown_client"


class ConflictError(SimError):
    """A matter would be adverse to a current client without a waiver (ADR PT-0009 2)."""

    code = "conflict"


class StaffingError(SimError):
    """A staffing change breaks a rule (not a fee earner, not on the team, the lead...)."""

    code = "staffing"


class OverCapacityError(StaffingError):
    """An assignment would plan a person above matters.max_load x their capacity."""

    code = "over_capacity"


class MatterActionError(SimError):
    """A matter or client action is not allowed now (no offer, not conflicted, ...)."""

    code = "invalid_matter_action"


# --- Events (PT-M6) -------------------------------------------------------------------------


class UnknownEventError(NotFoundError):
    code = "unknown_event"


class EventActionError(SimError):
    """An event cannot be answered that way (already answered, no such choice)."""

    code = "invalid_event_action"


class CriticalEventOpenError(SimError):
    """Continue is refused while a critical event waits for the player (spec 15)."""

    code = "critical_event_open"

    def __init__(self, message: str, event_id: int) -> None:
        super().__init__(message)
        self.event_id = event_id


# --- PT-M3b: billing -----------------------------------------------------------------------


class UnknownBillError(NotFoundError):
    """No such bill for the acting firm."""


class BillingActionError(SimError):
    """A billing action a rule forbids (a write-down out of range, a bill not disputed)."""


# --- PT-M4: the partnership ------------------------------------------------------------------


class PartnershipError(SimError):
    """A partnership rule forbids the action (votes, comp, capital, laterals, flight)."""

    code = "partnership_rule"


class NotManagingPartnerError(PartnershipError):
    """Only the managing partner may do this (ADR PT-0007 3: a player who lost the election
    keeps their own practice and votes)."""

    code = "not_managing_partner"


class UnknownVoteError(NotFoundError):
    code = "unknown_vote"


class UnknownApproachError(NotFoundError):
    code = "unknown_approach"


# --- PT-M8: seats, authority and pitches ----------------------------------------------------


class SeatRuleError(SimError):
    """A seat rule forbids the action (stage, eligibility, one seat each, guardrails)."""

    code = "seat_rule"


class UnknownSeatError(NotFoundError):
    code = "unknown_seat"


class UnknownPitchError(NotFoundError):
    code = "unknown_pitch"


class OneOffError(SimError):
    """Spec 9.4's one-offs are always the player's proposals, never within authority."""

    code = "one_off"


# --- PT-M9: automation ------------------------------------------------------------------------


class AutomationError(SimError):
    """An automation rule forbids the action (who may own an area, a limit, a proposal)."""

    code = "automation"


class UnknownAreaError(NotFoundError):
    code = "unknown_area"


class UnknownProposalError(NotFoundError):
    code = "unknown_proposal"


# --- PT-M17: the founder's life, family and succession ---------------------------------------


class FounderLifeError(SimError):
    """A founder-life rule forbids the action (the personal book, foundation, bar politics)."""

    code = "founder_life"


class FamilyError(SimError):
    """A family rule forbids the action (education, a child joining, estate planning)."""

    code = "family"


class SuccessionError(SimError):
    """A succession rule forbids the action (who may succeed, when)."""

    code = "succession"


# --- PT-M14: legal technology and AI -----------------------------------------------------------


class TechActionError(SimError):
    """A technology action a rule forbids (an era not begun, a product before stage 3)."""

    code = "tech_action"


class RiskActionError(SimError):
    """A risk action a rule forbids (no offer to answer, a limit below the minimum; PT-M15)."""

    code = "risk_action"
