"""Conversations endpoints and schemas (PT-M28; ADR PT-0029).

The Conversation screen reads the conversations the firm could hold now, the ones it held
(its own moves, and whether the executive committee held it), and one conversation's preview:
who, what is at stake (public facts), the prompts, the moves the kind offers and each answer's
shown reaction, worded from the published table's strength only.

Never in a schema (CLAUDE.md section 10; ADR PT-0029 5): the other side's receptiveness, the
speaker's skill factor, a personality factor, a party's priorities, or an outcome's value. A
preview is `check_public`ed before it is mapped. Holding a conversation is one player action in
its own transaction (ADR-0014). The optional classifier maps a typed answer to the kind's closed
moves; it reads only the public preview, and its moves are checked again when the talk is held.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Final

from fastapi import APIRouter
from pydantic import BaseModel, Field
from simcore.kernel.calendar import format_turn
from simcore.kernel.hidden import check_public
from simcore.talks.meetings import MeetingView

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.macro_seed import world_data
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.talks import service, subjects
from ptk.sim.talks.kinds import LABELS, move_label
from ptk.sim.talks.meeting import merger_opening

HELD_SHOWN = 24  # tunable-exempt: the screen's list length (newest first)
MAX_TEXT = 2_000  # tunable-exempt: a typed answer's characters (the classifier's input)


class TalkSubjectOut(BaseModel):
    kind: str
    label: str
    subject_id: int
    title: str
    counterpart: str


class HeldTalkOut(BaseModel):
    id: int
    kind: str
    label: str
    subject_id: int
    month: str
    moves: list[str]  # the checked moves, as labels
    delegated: bool  # held by the executive committee (the Conversations area)
    counts: str  # PT-M30f (issue 70, D-5): what it counts toward, in words


# PT-M30f (D-5): what a conversation moves and where its amounts are set. The size of the move
# is never shown: the other side's hidden traits scale it.
COUNTS: Final = {
    "pitch": "Counts toward the client's choice when the RFP is awarded.",
    "lateral": "Moves their asking terms and how likely they are to accept your offer.",
    "pay_talk": "Moves the partner's confidence in you before the profit is allocated.",
    "client_crisis": "Answers the client's complaint and moves the relationship.",
    "rainmaker": "Moves the partner's confidence. A counter-offer is still made on Partnership.",
    "merger": "Moves the other firm's goodwill before the terms are answered.",
}
AMOUNTS: Final = {
    "pitch": "Offering on fees takes {fee} off the rates of a big matter.",
    "lateral": "No amount is agreed here: you set pay and guarantee in the offer on Partnership.",
    "pay_talk": "No amount is agreed here: you set gates and adjustments in the comp round.",
    "rainmaker": "No amount is agreed here: you set pay and guarantee in the counter-offer.",
    "merger": "No split is agreed here: you put the terms on Mergers.",
}


def amounts_text(kind: str, balance: Balance) -> str:
    fee = f"{balance.talks.pitch_fee_cut_bp / 100:g}%"  # tunable-exempt: bp to per cent
    return AMOUNTS.get(kind, "").format(fee=fee)


class TalksOut(BaseModel):
    available: list[TalkSubjectOut]
    held: list[HeldTalkOut]


class TalkMoveOut(BaseModel):
    key: str
    label: str


class TalkPromptOut(BaseModel):
    n: int
    topic: str
    title: str
    text: str
    asked_by: str  # a meeting's party ('' in a one-to-one conversation)


class TalkAnswerOut(BaseModel):
    n: int
    moves: list[str]  # the checked moves' keys (a move the prompt does not bear out is neutral)
    reaction: str  # strong, warm, level, cool or cold: from the published strength only


class TalkPreviewOut(BaseModel):
    kind: str
    label: str
    subject_id: int
    title: str
    counterpart: str
    facts: list[str]
    prompts: list[TalkPromptOut]
    moves: list[TalkMoveOut]
    max_moves: int
    answers: list[TalkAnswerOut]
    reaction: str  # the answers so far, together ('level' before any)
    complete: bool  # every prompt answered: the conversation can be held
    counts: str  # PT-M30f (D-5): what it counts toward
    amounts: str  # where its amounts are set ("" when it offers none)


class TalkIn(BaseModel):
    kind: str
    subject_id: int
    rounds: list[list[str]] = Field(default_factory=list)  # each answered prompt's move keys


class TalkClassifyIn(TalkIn):
    text: str = Field(min_length=1, max_length=MAX_TEXT)


class TalkClassifyOut(BaseModel):
    moves: list[str]
    adapter: str


def _world(state: GameState, data: GameData, balance: Balance) -> GameData:
    return world_data(data, balance, state.save_meta.master_seed)  # PT-M10: the save's world


def _title(state: GameState, kind: str, sid: int, b: Balance, data: GameData) -> tuple[str, str]:
    if kind == "merger":
        m = merger_opening(state, sid, b, data)
        return m.title, ", ".join(m.party_names)
    o = subjects.opening(state, kind, sid, b, data)
    return o.title, o.counterpart


def talks_out(state: GameState, data: GameData, balance: Balance) -> TalksOut:
    data = _world(state, data, balance)
    firm = state.player.id
    available = []
    for kind, sid in subjects.available(state, balance, data):
        title, counterpart = _title(state, kind, sid, balance, data)
        available.append(TalkSubjectOut(
            kind=kind, label=LABELS[kind], subject_id=sid, title=title, counterpart=counterpart,
        ))  # fmt: skip
    mine = sorted((h for h in state.talks.held if h.firm_id == firm), key=lambda h: -h.id)
    start = state.save_meta.start_ym
    held = [
        HeldTalkOut(
            id=h.id,
            kind=h.kind,
            label=LABELS.get(h.kind, h.kind),
            subject_id=h.subject_id,
            month=format_turn(h.turn, start),
            moves=[move_label(m) for m in h.moves],
            delegated=h.delegated,
            counts=COUNTS.get(h.kind, ""),
        )
        for h in mine[:HELD_SHOWN]
    ]
    return TalksOut(available=available, held=held)


def _rounds(body: TalkIn) -> tuple[tuple[str, ...], ...]:
    return tuple(tuple(r) for r in body.rounds)


def preview_out(state: GameState, body: TalkIn, data: GameData, balance: Balance) -> TalkPreviewOut:
    data = _world(state, data, balance)
    rng = RngFactory(state.save_meta.master_seed)
    p = service.preview(state, body.kind, body.subject_id, _rounds(body), rng, balance, data)
    check_public(p)  # SC-0008: nothing hidden reaches a schema
    view = p.view
    if isinstance(view, MeetingView):
        names = p.party_names
        prompts = [
            TalkPromptOut(
                n=i.n,
                topic=i.topic,
                title=i.title,
                text=i.text,
                asked_by=names[i.party] if i.party < len(names) else "",
            )
            for i in view.items
        ]
        done = [(a.n, tuple(m.kind for m in a.moves), a.strength) for a in view.answers]
        max_moves = balance.talks.meetings.max_moves
    else:
        prompts = [
            TalkPromptOut(n=q.n, topic=q.topic, title=q.title, text=q.text, asked_by="")
            for q in view.prompts
        ]
        done = [(a.n, tuple(m.kind for m in a.moves), a.strength) for a in view.answers]
        max_moves = balance.talks.engine.max_moves
    answers = [
        TalkAnswerOut(n=n, moves=list(moves), reaction=r)
        for (n, moves, _), r in zip(done, p.reactions, strict=True)
    ]
    shown = service.shown_strength([strength for _, _, strength in done])
    return TalkPreviewOut(
        kind=p.kind,
        label=LABELS[p.kind],
        subject_id=p.subject_id,
        title=p.title,
        counterpart=p.counterpart,
        facts=list(p.facts),
        prompts=prompts,
        moves=[TalkMoveOut(key=m, label=move_label(m)) for m in p.moves],
        max_moves=max_moves,
        answers=answers,
        reaction=service.reaction(shown) if answers else "level",
        complete=len(answers) == len(prompts),
        counts=COUNTS.get(p.kind, ""),
        amounts=amounts_text(p.kind, balance),
    )


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def _state(slug: str) -> GameState:
    return saves.read_state(_path(slug))[0]


def make_talks_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    base = "/api/saves/{slug}/talks"

    @router.get(base, response_model=TalksOut, responses=errors, operation_id="getTalks")
    def get_talks(slug: str) -> TalksOut:
        return talks_out(_state(slug), loader.game_data(), loader.balance())

    @router.post(
        f"{base}/preview",
        response_model=TalkPreviewOut,
        responses=errors,
        operation_id="previewTalk",
    )
    def preview(slug: str, body: TalkIn) -> TalkPreviewOut:
        return preview_out(_state(slug), body, loader.game_data(), loader.balance())

    @router.post(f"{base}/hold", response_model=TalksOut, responses=errors, operation_id="holdTalk")
    def hold(slug: str, body: TalkIn) -> TalksOut:
        path = _path(slug)
        state = saves.read_state(path)[0]
        actor = state.founder_of(state.player.id)
        if actor is None:
            raise NotFoundError("the firm has no player partner")
        action = service.HoldTalk(actor, body.kind, body.subject_id, _rounds(body))
        saves.run_action(path, action, loader.balance(), loader.game_data())
        return talks_out(saves.read_state(path)[0], loader.game_data(), loader.balance())

    @router.post(
        f"{base}/classify",
        response_model=TalkClassifyOut,
        responses=errors,
        operation_id="classifyTalkAnswer",
    )
    def classify(slug: str, body: TalkClassifyIn) -> TalkClassifyOut:
        from ptk.conversations import classify_within_budget
        from ptk.db.events_io import default_adapter

        state = _state(slug)
        data = _world(state, loader.game_data(), loader.balance())
        b = loader.balance()
        rng = RngFactory(state.save_meta.master_seed)
        p = service.preview(state, body.kind, body.subject_id, _rounds(body), rng, b, data)
        save_dir = get_settings().resolved_save_dir()
        cap = b.talks.meetings.max_moves if body.kind == "merger" else b.talks.engine.max_moves
        moves, used = classify_within_budget(save_dir, default_adapter(save_dir), p, body.text, cap)
        return TalkClassifyOut(moves=list(moves), adapter=used)

    return router
