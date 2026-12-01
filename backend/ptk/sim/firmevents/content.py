"""ADR PT-0013's real-people rules as sim-core content rules (SC-0014): real lawyers appear by
name, but no misconduct, blame, health or burnout event is ever about one, and no event makes
one resign or reveals one's hidden tag.

- the subject rule: a `restricted` template is never about a person flagged real (the director
  drops the candidate, and a crisis template);
- the effect rule: `resign` and `reveal_tag` never land on a person flagged real (applying a
  choice skips it, a template's draft leaves it out, and an LLM draft that tries is rejected).

`CONTENT.bind(state)` gives the director, the resolver and the draft check the rules for one
state.
"""

from __future__ import annotations

from typing import Final

from simcore.events.catalog import parse_target
from simcore.events.content import ContentRules
from simcore.events.templates import EventTemplate

from ptk.sim.firmevents.data import REAL_RESTRICTED_EFFECTS, SCHEME
from ptk.sim.state import GameState

CONTENT: Final = ContentRules[GameState]()


def names_real(state: GameState, person_ids: tuple[int, ...]) -> bool:
    """Whether any of the people is a real lawyer (ADR PT-0013)."""
    ids = set(person_ids)
    return any(p.real for p in state.people if p.id in ids)


@CONTENT.subject_rule
def restricted_never_about_real(
    state: GameState, template: EventTemplate, person_ids: tuple[int, ...]
) -> bool:
    """A restricted template is never about a real person."""
    return not (template.restricted and names_real(state, person_ids))


@CONTENT.effect_rule
def real_people_kept_whole(state: GameState, effect_type: str, target: str) -> str | None:
    """`resign` and `reveal_tag` never touch a person flagged real."""
    if effect_type not in REAL_RESTRICTED_EFFECTS:
        return None
    kind, ids = parse_target(target)
    if kind == SCHEME.person and ids and names_real(state, ids[:1]):
        return f"{effect_type} may not target a real person (ADR PT-0013)"
    return None
