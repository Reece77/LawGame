"""Reporting lines and the org terms of morale and growth (TST formulas.md 13.1-13.5).

Ported from backend/tst/sim/org/rules.py @ 02fba2aa (Tech Startup Tycoon); changed: units
come from `GameState.org` and membership from `OrgState.members` (not the employment row);
the root's leader is the firm's own founding partner; the supervising partner is TST's
manager; teammate-tag morale (13.6), work-location policy (13.9) and the view's memo cache
are not ported. sim-core 0.4 (SC-0017): the view, the terms and their rules are sim-core's
(`simcore.org.rules`: `build_org_view`, `supervisor_terms`, `mentor_counts`,
`unit_has_mentor`); this module binds them to the game state and memoises them.

Everything here is derived from the state; nothing is stored. `org_view` resolves one firm's
reporting lines once, so a phase can look up supervisors and teammates cheaply.
"""

from __future__ import annotations

from simcore.org.rules import (
    MENTOR_TAG,
    ManagerTerms,
    OrgView,
    build_org_view,
    mentor_counts,
    supervisor_terms,
    unit_has_mentor,
)

from ptk.sim.data_models import Balance, GameData
from ptk.sim.state import GameState

_VIEWS: dict[int, tuple[tuple[object, object, object], OrgView]] = {}
_VIEWS_KEEP = 16  # tunable-exempt: memoised firms' views (a cache, not a rule)


def org_view(state: GameState, firm_id: int) -> OrgView:
    """The firm's org view, memoised on the identity of the immutable inputs it reads (the
    employments, the org and the people: PT-M10, T12, since every person's morale reads it)."""
    inputs = (state.employments, state.org, state.people)
    hit = _VIEWS.get(firm_id)
    if hit is not None and all(a is b for a, b in zip(hit[0], inputs, strict=True)):
        return hit[1]
    view = build_org_view(state.org, firm_id, state.staff_ids(firm_id), state.founder_of(firm_id))
    if len(_VIEWS) >= _VIEWS_KEEP:
        _VIEWS.clear()
    _VIEWS[firm_id] = (inputs, view)
    return view


# --- Terms for one person ---------------------------------------------------------------------


def manager_terms(
    state: GameState, view: OrgView, person_id: int, balance: Balance
) -> ManagerTerms:
    """W_mgr and M_growth from the person's supervisor's true skills (13.3-13.5).

    The founding partner has no supervisor: both terms are neutral (0 and 1).
    """
    return supervisor_terms(
        view,
        person_id,
        lambda pid: state.person(pid).skills,
        lambda pid: has_mentor_teammate(state, view, pid),
        balance.org,
    )


def has_mentor_teammate(state: GameState, view: OrgView, person_id: int) -> bool:
    """Another member of the unit truly has the `mentor` tag, noticed or not (13.5).

    PT-M14 (T12): the mentors of each unit are counted once per (immutable) view and people
    tuple, so each person's question is a lookup, not a scan of the unit; identical results."""
    is_mentor = MENTOR_TAG in state.person(person_id).tags
    return unit_has_mentor(view, person_id, _mentors(state, view), is_mentor)


_MENTORS: dict[int, tuple[OrgView, tuple[object, ...], dict[int | None, int]]] = {}


def _mentors(state: GameState, view: OrgView) -> dict[int | None, int]:
    """Members with the mentor tag, by unit (memoised on the view's and people's identity)."""
    hit = _MENTORS.get(id(view))
    if hit is not None and hit[0] is view and hit[1] is state.people:
        return hit[2]
    counts = mentor_counts(view, {p.id for p in state.people if MENTOR_TAG in p.tags})
    if len(_MENTORS) >= _MENTORS_KEEP:
        _MENTORS.clear()
    _MENTORS[id(view)] = (view, state.people, counts)
    return counts


_MENTORS_KEEP = 64  # tunable-exempt: memoised views (a cache, not a rule)


def growth_multipliers(state: GameState, balance: Balance) -> dict[int, float]:
    """M_growth for everyone on a firm's books, by person id (phase 8, 13.5)."""
    out: dict[int, float] = {}
    for firm in state.firms:
        view = org_view(state, firm.id)
        for pid in view.unit_of:
            out[pid] = manager_terms(state, view, pid, balance).growth
    return out


def lawyer_count(state: GameState, firm_id: int, data: GameData) -> int:
    """Lawyers on the firm's books, founding partners included (the practice-group gate)."""
    return sum(
        1 for pid in state.staff_ids(firm_id) if data.role(state.person(pid).role).kind == "lawyer"
    )


def practice_groups_unlocked(
    state: GameState, firm_id: int, data: GameData, balance: Balance
) -> bool:
    """Practice groups unlock at 10 lawyers (spec 3, stage 1)."""
    return lawyer_count(state, firm_id, data) >= balance.org.practice_group_unlock_lawyers


def supervisor_morale(state: GameState, person_id: int, balance: Balance) -> float:
    """W_mgr for one person (13.4): 0 for the founding partner and anyone off the books."""
    firm = state.employer_of(person_id)
    if firm is None:
        return 0.0
    return manager_terms(state, org_view(state, firm), person_id, balance).morale
