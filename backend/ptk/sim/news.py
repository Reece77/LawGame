"""Dated history as headlines and events (PT-M30e, playtest N-2): the credit crunch, Lehman, the
euro crisis and the Brexit vote, whose effect on work the indices already carry
(`ptk.sim.macro`). Each `news` row of macro_history.yaml is an inbox item in its month; one with
an `event` also puts that critical event to the player. The rows are pinned history, so every
save sees them; nothing is drawn."""

from __future__ import annotations

from dataclasses import replace

from simcore.events.director import queue_event
from simcore.kernel.calendar import turn_to_ym

from ptk.sim.data_models import GameData
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.state import GameState


def month(state: GameState, data: GameData) -> tuple[GameState, tuple[LogItem, ...]]:
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    firm = state.player.id
    logs = []
    for item in data.macro.news:
        if item.ym != ym:
            continue
        logs.append(
            inbox_item(
                state.turn,
                firm,
                "world_news",
                link_kind="market",
                link_id=0,
                headline=item.headline,
                story=item.story,
            )
        )
        if item.event is not None:
            es = queue_event(state.events, firm, item.event, state.turn + 1)
            state = replace(state, events=es)
    return state, tuple(logs)
