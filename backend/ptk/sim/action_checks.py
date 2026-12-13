"""Checks run before any action is applied (PT-M29, the frame check's hook 14).

A game's rules may refuse an action before its handler runs: a challenge's limits (PT-M29,
`ptk.sim.modes.challenges`). Every path that applies an action calls `check_action` first: the
player's dispatcher (`player_actions.apply_action`, which automation's approvals also use),
the org dispatcher (`firmorg.actions.apply_org_action`) and delegates' hiring requests in the
turn (`firmorg.delegates.PTDelegation.apply`). A check raises a `SimError` to refuse; it never
changes state and draws on no stream.

No check is registered by default (`ptk.sim.modes` registers the challenges' check when it is
imported), and a check that finds no rule for the game returns at once, so a game without
rules is unchanged.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from ptk.sim.data_models import GameData
    from ptk.sim.state import GameState

type ActionCheck = Callable[["GameState", str, object, "GameData"], None]

_CHECKS: Final[list[ActionCheck]] = []


def register(check: ActionCheck) -> None:
    """Add a check (once: registering the same function again does nothing)."""
    if check not in _CHECKS:
        _CHECKS.append(check)


def registered() -> tuple[ActionCheck, ...]:
    return tuple(_CHECKS)


def action_kind(action: object) -> str:
    """An action's kind: its `kind` field (every player and org action has one)."""
    kind = getattr(action, "kind", None)
    return kind if isinstance(kind, str) else type(action).__name__


def check_action(state: GameState, kind: str, data: GameData, action: object = None) -> None:
    """Run every registered check on an action of `kind` (the action itself, for checks that
    read its fields; a delegate's request is passed as is); a check raises to refuse it."""
    for check in _CHECKS:
        check(state, kind, action, data)
