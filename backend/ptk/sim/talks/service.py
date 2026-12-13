"""Holding a conversation (ADR PT-0029): the one immediate action, `HoldTalk`, and the public
preview the Conversation screen reads.

A conversation is re-opened from its stream whenever it is read (its draws depend only on the
month, the kind and the subject), so nothing but the held record is stored. `HoldTalk` carries
every answer's claimed moves; the engine checks them, replays the talk, re-checks the outcome
with `simcore.talks.bounds` and moves only the kind's existing levers.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from typing import Final, Literal

from simcore.talks import bounds, engine, meetings, opening
from simcore.talks.meetings import Meeting, MeetingView
from simcore.talks.models import Move, Talk, TalkView

from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.firmevents.actions import ChooseEvent, apply_event_action
from ptk.sim.interfaces import bump_relationship
from ptk.sim.ledger import LedgerEntry
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.partnership.common import firm_partnership, put
from ptk.sim.partnership.models import with_lateral, with_partner
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.talks.kinds import LABELS, kind_index
from ptk.sim.talks.meeting import merger_opening
from ptk.sim.talks.models import HeldTalk, TalksState
from ptk.sim.talks.subjects import Opening, speaker
from ptk.sim.talks.subjects import opening as subject_opening

PER_TURN: Final = ("pay_talk", "merger")  # kinds held once a month on a subject; others once
# Kinds the executive committee may hold for the player (sub-task 4; note Part E). Merger talks,
# client crises and rainmaker talks are one-offs and critical events: always the player's.
DELEGABLE: Final = ("pitch", "lateral", "pay_talk")
GUARANTEE_MAX: Final = 3  # tunable-exempt: spec 5.7's guarantees of 0-3 years


@dataclass(frozen=True, slots=True)
class HoldTalk:
    """Hold a conversation: every prompt's claimed moves (move names from the kind's set)."""

    actor_id: int
    talk: str
    subject_id: int
    rounds: tuple[tuple[str, ...], ...]
    delegated: bool = False
    kind: Literal["hold_talk"] = "hold_talk"


TALK_ACTION_TYPES: Final[dict[str, type[HoldTalk]]] = {"hold_talk": HoldTalk}


@dataclass(frozen=True, slots=True)
class Result:
    state: GameState
    entries: tuple[LedgerEntry, ...] = ()
    log: tuple[LogItem, ...] = ()


def held_already(state: GameState, kind: str, subject_id: int) -> bool:
    h = state.talks.latest(state.player.id, kind, subject_id)
    return h is not None and (kind not in PER_TURN or h.turn == state.turn)


def open_conversation(
    state: GameState,
    kind: str,
    subject_id: int,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
    *,
    delegated: bool = False,
    holder: int | None = None,
) -> tuple[Opening, Talk]:
    if delegated and kind not in DELEGABLE:
        raise InvalidActionError(f"a {LABELS.get(kind, kind)} is never delegated")
    o = subject_opening(state, kind, subject_id, balance, data)
    gen = rng.stream(state.turn, "talk_open", kind_index(kind), subject_id)
    skill = o.skill
    if delegated:  # the holder's skill with a delegate's own draw (sub-task 4), on its own stream
        skill = opening.delegate_skill(
            rng.stream(state.turn, "talk_delegate", kind_index(kind), subject_id),
            o.skill if holder is None else speaker(state, holder, balance),
            balance.talks.engine,
        )
    talk = opening.open_talk(
        gen,
        balance.talks.engine,
        kind,
        (subject_id,),
        state.turn,
        o.prompts,
        skill,
        traits=o.traits,
        flags=o.flags,
    )
    return o, talk


def open_merger(
    state: GameState, deal_id: int, rng: RngFactory, balance: Balance, data: GameData
) -> Meeting:
    o = merger_opening(state, deal_id, balance, data)
    kind = balance.talks.meetings.kinds["merger"]
    even = tuple(1 / len(kind.topics) for _ in kind.topics)
    return meetings.open_meeting(
        rng.stream(state.turn, "talk_meeting", deal_id, o.round),
        balance.talks.meetings,
        "merger",
        (deal_id,),
        state.turn,
        o.parties,
        o.items,
        o.skill,
        tuple(even for _ in o.parties),
    )


def _claimed(round_: tuple[str, ...]) -> tuple[Move, ...]:
    return tuple(Move(m) for m in round_)


def _rounds(action_rounds: tuple[tuple[str, ...], ...], n: int) -> tuple[tuple[Move, ...], ...]:
    if len(action_rounds) != n:
        raise InvalidActionError(f"the conversation has {n} prompts; {len(action_rounds)} answered")
    return tuple(_claimed(r) for r in action_rounds)


def _choice(moves: tuple[str, ...], choices: tuple[str, ...], balance: Balance) -> str:
    """A crisis's answer: the event choice its moves add up to (most used; ties to the earlier
    key), or the first choice when no move maps to one."""
    mapped = Counter(
        balance.talks.crisis_choices[m]
        for m in moves
        if balance.talks.crisis_choices.get(m) in choices
    )
    if not mapped:
        return choices[0]
    return max(sorted(mapped), key=lambda k: mapped[k])


def hold(
    state: GameState, action: HoldTalk, rng: RngFactory, balance: Balance, data: GameData
) -> Result:
    kind, sid = action.talk, action.subject_id
    if held_already(state, kind, sid):
        raise InvalidActionError(f"that {LABELS.get(kind, kind)} has been held already")
    firm = state.player.id
    cfg = balance.talks
    entries: tuple[LedgerEntry, ...] = ()
    logs: tuple[LogItem, ...] = ()
    if kind == "merger":
        meeting = open_merger(state, sid, rng, balance, data)
        done_m = meetings.replay(meeting, _rounds(action.rounds, len(meeting.items)), cfg.meetings)
        assert done_m.outcome is not None
        bounds.checked_deltas(done_m.outcome.deltas, cfg.meetings.kinds["merger"])
        deltas = [d for _, d in done_m.outcome.deltas]
        goodwill = bounds.bounded(sum(deltas) / len(deltas), cfg.goodwill_step)
        values: tuple[tuple[str, float], ...] = (("goodwill", goodwill),)
        moves = tuple(m.kind for a in done_m.answers for m in a.moves)
        shown = [a.strength for a in done_m.answers]
    else:
        o, talk = open_conversation(
            state, kind, sid, rng, balance, data, delegated=action.delegated, holder=action.actor_id
        )
        done = engine.replay(talk, _rounds(action.rounds, len(talk.prompts)), cfg.engine)
        assert done.outcome is not None
        out = bounds.checked(done.outcome, cfg.engine.kinds[kind])
        values = out.values
        moves = tuple(m.kind for a in done.answers for m in a.moves)
        shown = [a.strength for a in done.answers]
        fp = firm_partnership(state, firm) if kind != "pitch" and kind != "client_crisis" else None
        if kind == "pitch":
            rfp = state.rivals.rfp(sid)
            assert rfp is not None
            if out.count("offer_fee") and rfp.kind == "matter":
                values = (*values, ("fee_cut", cfg.pitch_fee_cut_bp / 10_000))
        elif kind == "lateral" and fp is not None:
            cand = fp.lateral(sid)
            assert cand is not None
            cand = replace(
                cand,
                ask_cents=round(cand.ask_cents * (1 + out.value("ask"))),
                guarantee_ask_years=max(
                    0, min(GUARANTEE_MAX, cand.guarantee_ask_years + round(out.value("guarantee")))
                ),
            )
            state = put(state, with_lateral(fp, cand))
        elif kind in ("pay_talk", "rainmaker") and fp is not None:
            pid = sid
            if kind == "rainmaker":
                a = fp.approach(sid)
                assert a is not None
                pid = a.person_id
            p = fp.partner(pid)
            assert p is not None
            state = put(
                state, with_partner(fp, replace(p, nudge=p.nudge + out.value("confidence")))
            )
        elif kind == "client_crisis":
            event = next(e for e in state.events.events if e.id == sid)
            choice = _choice(moves, tuple(c.key for c in event.choices), balance)
            chosen = apply_event_action(state, ChooseEvent(sid, choice), balance, data)
            state, entries, logs = chosen.state, chosen.entries, chosen.log
            assert event.party_id is not None
            state = bump_relationship(state, event.party_id, firm, out.value("relationship"))
        del o
    ts = state.talks
    keep = state.turn - cfg.keep_months
    held = HeldTalk(ts.next_id, firm, kind, sid, state.turn, values, moves, action.delegated)
    kept = tuple(h for h in ts.held if h.turn > keep)
    state = replace(state, talks=TalksState(held=(*kept, held), next_id=ts.next_id + 1))
    log = inbox_item(
        state.turn,
        firm,
        "talk_held",
        title=LABELS.get(kind, kind),
        reaction=reaction(shown_strength(shown)),
    )
    return Result(state, entries, (*logs, log))


def shown_strength(strengths: list[float]) -> float:
    """The answers' mean public strength (the published table's, before any hidden scaling):
    what the inbox's and the screen's overall reaction is worded from."""
    return sum(strengths) / len(strengths) if strengths else 0.0


def reaction(strength: float) -> str:
    """The other side's shown reaction, worded from a public strength (never a hidden value)."""
    if strength >= 0.5:
        return "strong"
    if strength > 0:
        return "warm"
    if strength == 0:
        return "level"
    if strength > -0.5:
        return "cool"
    return "cold"


@dataclass(frozen=True, slots=True)
class Preview:
    """What the Conversation screen shows: public facts, the prompts, the moves the kind offers,
    and the answers so far with their shown reactions. No hidden value."""

    kind: str
    subject_id: int
    title: str
    counterpart: str
    facts: tuple[str, ...]
    view: TalkView | MeetingView
    moves: tuple[str, ...]
    reactions: tuple[str, ...]
    party_names: tuple[str, ...] = ()


def preview(
    state: GameState,
    kind: str,
    subject_id: int,
    rounds: tuple[tuple[str, ...], ...],
    rng: RngFactory,
    balance: Balance,
    data: GameData,
) -> Preview:
    cfg = balance.talks
    if kind == "merger":
        o = merger_opening(state, subject_id, balance, data)
        m = open_merger(state, subject_id, rng, balance, data)
        for r in rounds[: len(m.items)]:
            m = meetings.play_item(m, _claimed(r), cfg.meetings)
        return Preview(
            kind,
            subject_id,
            o.title,
            ", ".join(o.party_names),
            o.facts,
            MeetingView.of(replace(m, outcome=None)),
            cfg.meetings.kinds["merger"].moves,
            tuple(reaction(a.strength) for a in m.answers),
            o.party_names,
        )
    so, talk = open_conversation(state, kind, subject_id, rng, balance, data)
    for r in rounds[: len(talk.prompts)]:
        talk = engine.play(talk, _claimed(r), cfg.engine)
    return Preview(
        kind,
        subject_id,
        so.title,
        so.counterpart,
        so.facts,
        TalkView.of(replace(talk, outcome=None)),
        cfg.engine.kinds[kind].moves,
        tuple(reaction(a.strength) for a in talk.answers),
    )
