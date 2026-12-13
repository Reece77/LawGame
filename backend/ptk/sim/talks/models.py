"""Held conversations (ADR PT-0029 4): what each one moved, kept `talks.keep_months` so the
systems that read a conversation's value (an award, an offer, an answer) find it. The talk
itself is not stored: it is re-opened from its stream and replayed from the decision log."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class HeldTalk:
    id: int
    firm_id: int
    kind: str
    subject_id: int  # the RFP, candidate, partner, deal, event or approach
    turn: int
    values: tuple[tuple[str, float], ...]  # what it moved, by name, within its bounds
    moves: tuple[str, ...] = ()  # the checked moves, every answer's, in order
    delegated: bool = False  # held by the executive committee (PT-M28 sub-task 4)

    def value(self, name: str) -> float:
        return dict(self.values).get(name, 0.0)


@dataclass(frozen=True, slots=True)
class TalksState:
    held: tuple[HeldTalk, ...] = ()  # sorted by id
    next_id: int = 1

    def latest(self, firm_id: int, kind: str, subject_id: int) -> HeldTalk | None:
        found = [
            h for h in self.held if (h.firm_id, h.kind, h.subject_id) == (firm_id, kind, subject_id)
        ]
        return found[-1] if found else None


EMPTY_TALKS: Final = TalksState()


def talk_value(talks: TalksState, firm_id: int, kind: str, subject_id: int, value: str) -> float:
    """The hook other systems read (ADR PT-0029 3): what the latest conversation on this subject
    moved, 0.0 when none was held, so a game without conversations plays exactly as before."""
    h = talks.latest(firm_id, kind, subject_id)
    return 0.0 if h is None else h.value(value)
