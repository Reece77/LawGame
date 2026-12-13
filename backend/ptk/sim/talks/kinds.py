"""The conversation kinds (ADR PT-0029), in stream-key order: append only (a kind's index keys
its draws on `talk_open` and `talk_delegate`)."""

from __future__ import annotations

from typing import Final, Literal

type TalkKindName = Literal["pitch", "lateral", "pay_talk", "merger", "client_crisis", "rainmaker"]
KINDS: Final[tuple[TalkKindName, ...]] = (
    "pitch",
    "lateral",
    "pay_talk",
    "merger",
    "client_crisis",
    "rainmaker",
)
TALK_KINDS: Final = tuple(k for k in KINDS if k != "merger")  # sim-core talks
MEETING_KINDS: Final = ("merger",)  # sim-core's meeting pattern
# What each two-sided kind moves (ADR PT-0029 3), as its outputs in balance.yaml.
OUTPUTS: Final[dict[str, tuple[str, ...]]] = {
    "pitch": ("score",),  # award-score points
    "lateral": ("accept", "ask", "guarantee"),  # logit points; share of the ask; years
    "pay_talk": ("confidence",),  # confidence points
    "client_crisis": ("relationship",),  # relationship points
    "rainmaker": ("confidence",),
}
LABELS: Final[dict[str, str]] = {
    "pitch": "Pitch meeting",
    "lateral": "Lateral interview",
    "pay_talk": "Pay talk",
    "merger": "Merger talks",
    "client_crisis": "Client crisis",
    "rainmaker": "Retention talk",
}


def move_label(move: str) -> str:
    """A move's button text: its key in words ("track_record" -> "Track record")."""
    words = move.replace("_", " ")
    return words[:1].upper() + words[1:]


def kind_index(kind: str) -> int:
    return KINDS.index(kind)
