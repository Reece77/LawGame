"""The org's parts of the turn (PT-M2): applying and clearing one-off morale after phase 8.

Delegated hiring (phase 2) is `ptk.sim.firmorg.delegates`; the mentoring multiplier on growth
(phase 8) is `ptk.sim.firmorg.rules.growth_multipliers`.
"""

from __future__ import annotations

from dataclasses import replace

from simcore.hiring.records import with_person_states
from simcore.org.phase import cleared, nudged_morale

from ptk.sim.state import GameState


def clear_nudges(state: GameState) -> GameState:
    """Add this turn's one-off morale changes (TST 13.7, 13.8) to each person's current morale,
    after PT-M1b's monthly morale step, then clear them (interfaces.org_morale_changes).
    People whose morale is not tracked (founding partners, leavers) are skipped (sim-core's
    `simcore.org.phase.nudged_morale`)."""
    if not state.org.nudges:
        return state
    bumped = nudged_morale(
        state.org,
        lambda pid: state.person_state(pid).morale,
        lambda pid: state.employer_of(pid) is not None,
    )
    state = with_person_states(
        state, [replace(state.person_state(pid), morale=m) for pid, m in bumped]
    )
    return replace(state, org=cleared(state.org))
