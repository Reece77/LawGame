"""The hooks matters' progress reads (PT-M30a; ADR PT-0032 6), kept apart from the cases step so
`ptk.sim.matters.progress` can import them without a cycle. With `cases` off they say no."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ptk.sim.cases.merit import cases_cfg

if TYPE_CHECKING:
    from ptk.sim.data_models import Balance, KindDef
    from ptk.sim.matters.models import Matter
    from ptk.sim.state import GameState


def court_case(kind: KindDef) -> bool:
    """A kind that goes to trial (practices.yaml `case`: pleadings, discovery, motions, trial)."""
    return any(p.key == "trial" for p in kind.phases)


def defers_trial(state: GameState, matter: Matter, kind: KindDef, balance: Balance) -> bool:
    """Whether the cases step, not `progress.resolve`, decides this matter at its trial: a
    court case with a file, merit on."""
    return (
        cases_cfg(balance) is not None
        and court_case(kind)
        and state.cases.file(matter.id) is not None
    )
