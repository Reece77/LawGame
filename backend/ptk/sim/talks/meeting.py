"""Merger talks (ADR PT-0029 2, note C.4): sim-core's meeting pattern with the other firm's
leadership. Each party (up to three of its partners, by book) asks one of the topics; their
priorities and receptiveness are drawn on `talk_meeting` (deal id, round). What the meeting does
is the goodwill the other partnership brings to its next answer: the mean of the parties'
changes, within `talks.goodwill_step`."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from simcore.kernel.hidden import hidden_field
from simcore.talks.meetings import Item
from simcore.talks.opening import skill_factor

from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.risk.common import name
from ptk.sim.state import GameState
from ptk.sim.talks.kinds import LABELS
from ptk.sim.talks.subjects import MERGER_ITEMS, MERGER_PARTIES

TALKING: Final = ("talks", "terms", "countered")  # stages at which the sides still negotiate
NO_PARTY: Final = 0  # the other side's managing partner, when no key partner is known


@dataclass(frozen=True, slots=True)
class MergerOpening:
    deal_id: int
    round: int
    title: str
    parties: tuple[int, ...]  # the other firm's people (NO_PARTY: its managing partner)
    party_names: tuple[str, ...]
    facts: tuple[str, ...]
    items: tuple[Item, ...]
    skill: float = hidden_field()


def merger_opening(
    state: GameState, deal_id: int, balance: Balance, data: GameData
) -> MergerOpening:
    deal = state.mergers.deal(deal_id)
    if deal is None or not deal.is_open or deal.stage not in TALKING:
        raise InvalidActionError(f"no merger deal {deal_id} in talks")
    firm = state.rivals.firm(deal.rival_id)
    firm_name = firm.name if firm is not None else deal.rival_key
    members = sorted(
        (m for m in state.rivals.members_of(deal.rival_id) if m.kind == "partner"),
        key=lambda m: (-m.book_cents, m.person_id),
    )[:MERGER_PARTIES]
    if members:
        from ptk.sim.rivals.people import person_of

        parties = tuple(m.person_id for m in members)
        names = tuple(name(person_of(state, m, data, balance)) for m in members)
    else:
        parties, names = (NO_PARTY,), (f"{firm_name}'s managing partner",)
    kind = balance.talks.meetings.kinds["merger"]
    items = tuple(
        Item(i, i % len(parties), topic, title, text)
        for i, (topic, title, text) in enumerate(MERGER_ITEMS)
        if topic in kind.topics
    )
    fp = state.partnership.of(state.player.id)
    mp = fp.mp_id if fp is not None and fp.mp_id is not None else state.founder_of(state.player.id)
    skill = 1.0
    if mp is not None:
        cfg = balance.talks
        skill = skill_factor(
            state.person(mp).skills.as_dict(), cfg.skill_weights, cfg.meetings.skill
        )
    return MergerOpening(
        deal_id,
        deal.rounds,
        f"{LABELS['merger']}: {firm_name}",
        parties,
        names,
        (f"Stage: {deal.stage}", f"Rounds of terms answered: {deal.rounds}"),
        items,
        skill=skill,
    )
