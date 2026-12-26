"""PT-M30c (playtest C-6): no seat's help shows a milestone id to the player."""

from __future__ import annotations

from ptk import loader
from ptk.api.player_text import clean as player_text


def test_seat_help_reads_without_milestone_ids() -> None:
    data = loader.game_data()
    for seat in data.seats.seats:
        for text in (seat.effect, seat.authority.does):
            assert "PT-M" not in player_text(text), text
    assert player_text("appeal (from a second office, PT-M11).") == "appeal (from a second office)."
    assert player_text("finds padders (PT-M15).") == "finds padders."
