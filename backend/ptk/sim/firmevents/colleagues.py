"""Who works together, for colleague relationships (TST formulas.md 16.7): two people on the
same open matter team form a pair; its start value comes from their temperaments and their
behaviour tags push it each month. Events read pairs (team_clash, team_bond) and change them
(pair_delta). The player sees only a label.

Ported from backend/tst/sim/people/relationships.py @ 02fba2aa (Tech Startup Tycoon) and the
monthly step of tst/sim/org/relationships.py; changed: pairs form on matter teams, not units;
no W_rel morale term yet (a follow-up); a pair is dropped when either person leaves the firm.
PT-M19d: the relationship machinery is sim-core's (`simcore.events.colleagues`); PT keeps who
works together (`team_pairs`) and the month's step with PT's people (`month`).
"""

from __future__ import annotations

from simcore.events.colleagues import colleagues_month, tag_push
from simcore.events.config import ColleaguesBalance
from simcore.kernel.fastcopy import replace

from ptk.sim.state import GameState

TEMPERAMENT = "temperament"


def team_pairs(state: GameState, firm_id: int) -> dict[tuple[int, int], int]:
    """Every pair of people on the books who share an open matter team, with the lowest such
    matter id (the matter an event about them names)."""
    staff = set(state.staff_ids(firm_id))
    out: dict[tuple[int, int], int] = {}
    for matter in state.market.open_matters(firm_id):
        ids = sorted(m.person_id for m in matter.team if m.person_id in staff)
        for i, a in enumerate(ids):
            for b in ids[i + 1 :]:
                out.setdefault((a, b), matter.id)
    return out


def month(state: GameState, cfg: ColleaguesBalance) -> GameState:
    """Phase 12, before the director: new team-mates form pairs at their start value; every
    pair whose people are both still on the player firm's books takes one monthly step; pairs
    with someone gone are dropped."""
    firm_id = state.player.id
    es = colleagues_month(
        state.events,
        team_pairs(state, firm_id),
        set(state.staff_ids(firm_id)),
        state.turn,
        cfg,
        temperament=lambda pid: state.person(pid).personality[TEMPERAMENT],
        push=lambda pid: tag_push(state.person(pid).tags, cfg),
    )
    return replace(state, events=es)
