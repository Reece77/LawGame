"""Partner Track's org kinds and constants (PT-M2; spec 5.7, TST 13.10). PT-M19b (ADR PT-0020):
the org models themselves are sim-core's (`simcore.org.models`, lifted from this module); PT's
unit kinds, plan channels and focus levels are here, with the empty org state.
"""

from __future__ import annotations

from typing import Final, Literal

from simcore.org.models import OrgState, PlanFocus

type UnitKind = Literal["practice_group", "team"]
# PT's hiring channels (spec 5.7); "any" searches with a job post (13.10 step 1)
type PlanChannel = Literal["job_post", "recruiter", "referral", "campus", "any"]

UNIT_KINDS: tuple[UnitKind, ...] = ("practice_group", "team")
PLAN_CHANNELS: tuple[PlanChannel, ...] = ("job_post", "recruiter", "referral", "campus", "any")
PLAN_FOCUSES: tuple[PlanFocus, ...] = ("current", "potential")
# focus potential considers only these levels (13.10; TST's junior and mid)
POTENTIAL_LEVELS: frozenset[str] = frozenset(
    {"paralegal", "trainee", "associate_1", "associate_2", "associate_3", "staff"}
)
CAMPUS_LEVEL = "associate_1"  # a campus plan hires next September's first-year class (spec 5.7)


EMPTY_ORG: Final = OrgState()
