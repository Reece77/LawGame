"""Event modifiers on Partner Track's people (TST formulas.md 23.2): a choice's lasting percent
change to a person's morale target or how fast their strain builds, on the person, their
practice group or the whole firm.

Ported from backend/tst/sim/events/modifiers.py @ 02fba2aa (Tech Startup Tycoon); changed:
targets are people, units and the firm; the stats are Partner Track's, read by
`person_factor`. PT-M19d: starting, running and expiring modifiers are sim-core's
(`simcore.events.modifiers`); PT keeps which targets reach a person.
"""

from __future__ import annotations

from simcore.events.modifiers import stat_factor

from ptk.sim.firmevents.data import SCHEME
from ptk.sim.state import GameState


def person_factor(state: GameState, person_id: int, stat: str) -> float:
    """A person stat: modifiers on the person, their unit and their firm (1.0 with none)."""
    if not state.events.modifiers:  # the common case: no event has started one
        return 1.0
    firm_id = state.employer_of(person_id)
    if firm_id is None:
        return 1.0
    targets: set[tuple[str, int | None]] = {(SCHEME.person, person_id), (SCHEME.entity, firm_id)}
    unit_id = state.org.unit_of(person_id)
    if unit_id is not None:
        targets.add((SCHEME.unit, unit_id))
    return stat_factor(state.events, state.turn, firm_id, stat, targets)
