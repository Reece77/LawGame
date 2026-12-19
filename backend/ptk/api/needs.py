"""PT-M30c sub-task 4: "Needs you now", the Overview's answer to "what needs me now and why", in
order of urgency. Read-only presentation over what the player can already see: PT-M7's What
next (`ptk.sim.whatnext`, unchanged) and the decisions it leaves out (press moments to answer,
automation proposals, seat holders' pitches, trial weeks to play, offers on the desk, merger
answers, open events). Each item links to the screen that resolves it. No hidden value is read
or shown: only what each screen already shows, as counts and names.

Urgency (lower first):
0. blocking: Continue waits for it (a critical decision);
1. due: it lapses or is decided for the firm this month (an offer expiring, a moment due, a
   trial listed, a December vote, the bank's warning);
2. this month's choice: open until a later month (pitches, proposals, approaches, RFPs);
3. advice: no deadline (capacity, rights ending within the year, unread news).

PT-M30d's playtest (issue 70, A-1) found What next listing RFPs while cash read $0 with the
revolver drawn, a critical deal was on the brink and matters were starved of hours; those come
first here: cash and the revolver (from the books), major events by name, and open matters past
their due month or behind the planned pace (the Matters screen's own risk notes).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Final

from fastapi import APIRouter
from pydantic import BaseModel
from simcore.kernel.calendar import turn_to_ym
from sqlalchemy import func, select

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.models import InboxItemRow, TurnSnapshotRow
from ptk.sim.firmevents.describe import dollars
from ptk.sim.ledger import CASH, REVOLVER, LedgerBalances, reported
from ptk.sim.matters.models import PRO_BONO_CLIENT_ID
from ptk.sim.state import GameState
from ptk.sim.whatnext import Item, what_next

BLOCKING, DUE, CHOICE, ADVICE = 0, 1, 2, 3
DECEMBER: Final = 12
MATTERS_NAMED: Final = 3  # the matters named in one need before "and N more"
# What next's keys: (urgency, the screen that resolves it, or None for its own link)
_WHAT_NEXT: Final[dict[str, tuple[int, str | None]]] = {
    "critical": (BLOCKING, "inbox"),
    "bank": (DUE, "finance"),
    "settlement": (DUE, None),
    "claim": (DUE, "risk"),
    "risk": (CHOICE, "risk"),
    "rights": (ADVICE, "offices"),
    "approach": (CHOICE, "partnership"),
    "vote": (DUE, "partnership"),
    "rfp": (CHOICE, "market"),
    "busy": (ADVICE, "recruitment"),
    "idle": (ADVICE, "clients"),
}
_URGENCY_LABEL: Final = {
    BLOCKING: "Before you continue",
    DUE: "This month",
    CHOICE: "Waiting for you",
    ADVICE: "Worth a look",
}


class NeedOut(BaseModel):
    key: str
    urgency: int  # 0 blocking, 1 due this month, 2 waiting for a choice, 3 advice
    urgency_label: str
    text: str
    screen: str  # the route under /game/{slug}/ that resolves it ("" the Overview)


class NeedsOut(BaseModel):
    items: list[NeedOut]


def _what_next_screen(item: Item) -> str:
    if item.link_kind == "matter" and item.link_id is not None:
        return f"matters/{item.link_id}"
    fixed = _WHAT_NEXT.get(item.key, (ADVICE, None))[1]
    return fixed if fixed is not None else item.link_kind


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _names(names: list[str], total: int) -> str:
    """Up to MATTERS_NAMED distinct names of `total` matters, and how many more."""
    shown = names[:MATTERS_NAMED]
    more = total - len(shown)
    text = ", ".join(shown)
    return f"{text} and {more} more" if more > 0 else text


def needs(
    state: GameState,
    recent: tuple[str, ...],
    utilisation_bp: int | None,
    unread: int,
    balances: LedgerBalances | None = None,
) -> list[NeedOut]:
    """Every item, the most urgent first (then What next's own order, then the rest)."""
    data, balance = loader.game_data(), loader.balance()
    firm = state.player.id
    turn = state.turn
    out: list[tuple[int, int, str, str, str]] = []  # urgency, order, key, text, screen

    def add(urgency: int, key: str, text: str, screen: str) -> None:
        out.append((urgency, len(out), key, text, screen))

    if balances is not None:
        cash = reported(balances, firm, CASH)
        drawn = -reported(balances, firm, REVOLVER)
        if cash <= 0:
            owed = f"; the revolver is drawn to {dollars(drawn)}" if drawn > 0 else ""
            sign = "-" if cash < 0 else ""
            add(
                DUE,
                "cash",
                f"Cash is at {sign}{dollars(cash)}{owed}. "
                "Bill and collect, call capital or cut costs.",
                "finance",
            )
        elif drawn > 0:
            add(
                CHOICE,
                "revolver",
                f"The revolver is drawn to {dollars(drawn)}, at interest, with covenants to keep.",
                "partnership",
            )

    for e in state.events.events:
        if e.entity_id == firm and e.status == "open" and e.severity == "major":
            add(DUE, f"event-{e.id}", f"{e.title or 'A major event'}: answer it.", "inbox")

    # critical matters first, then the longest overdue; pro bono work has no client deadline
    late: list[tuple[bool, int, str]] = []
    slow: list[tuple[bool, int, str]] = []
    for m in state.market.open_matters(firm):
        if m.client_id == PRO_BONO_CLIENT_ID:
            continue
        due = m.opened_turn + m.planned_months
        if turn > due or not m.team:
            late.append((not m.critical, due, m.name))
        elif m.under_months:
            slow.append((not m.critical, -m.under_months, m.name))
    overdue = list(dict.fromkeys(n for *_, n in sorted(late)))
    behind = list(dict.fromkeys(n for *_, n in sorted(slow)))
    if overdue:
        add(
            DUE,
            "overdue",
            f"{_plural(len(late), 'matter is', 'matters are')} past due or unstaffed: "
            f"{_names(overdue, len(late))}. Staff them.",
            "matters",
        )
    if behind:
        add(
            CHOICE,
            "behind",
            f"{_plural(len(slow), 'matter is', 'matters are')} behind the planned pace: "
            f"{_names(behind, len(slow))}.",
            "matters",
        )

    for item in what_next(state, recent, utilisation_bp, data, balance):
        urgency = _WHAT_NEXT.get(item.key, (ADVICE, None))[0]
        if item.key == "vote" and turn_to_ym(turn, state.save_meta.start_ym)[1] != DECEMBER:
            urgency = CHOICE
        add(urgency, item.key, item.text, _what_next_screen(item))

    events = [
        e
        for e in state.events.events
        if e.entity_id == firm and e.status == "open" and e.severity == "minor"
    ]
    if events:
        add(CHOICE, "events", f"{_plural(len(events), 'event', 'events')} to answer.", "inbox")

    moments = [m for m in state.standing.press.moments if m.status == "open"]
    if moments:
        due = any(m.due_turn is not None and m.due_turn <= turn for m in moments)
        add(
            DUE if due else CHOICE,
            "press",
            f"The press wants an answer ({_plural(len(moments), 'moment', 'moments')}); "
            "unanswered, the press office answers for you.",
            "press",
        )

    for f in state.cases.files:
        trial = f.trial
        if f.firm_id != firm or trial is None or trial.status != "listed" or trial.delegated:
            continue
        matter = state.market.matter(f.matter_id)
        name = matter.name if matter is not None else "A case"
        text = f"{name} is listed for trial: play its week, or leave it to the lead."
        add(DUE, f"trial-{f.matter_id}", text, f"trials/{f.matter_id}")

    proposals = state.automation.pending(firm)
    if proposals:
        soon = any(p.expires_turn <= turn for p in proposals)
        add(
            DUE if soon else CHOICE,
            "proposals",
            f"{_plural(len(proposals), 'proposal', 'proposals')} from the people you delegated "
            "to, to approve or decline.",
            "automation",
        )

    pitches = [p for p in state.leadership.pitches if p.entity_id == firm and p.status == "pending"]
    if pitches:
        add(
            CHOICE,
            "pitches",
            f"{_plural(len(pitches), 'pitch', 'pitches')} from your leadership seats to answer.",
            "inbox",
        )

    bench = [o for o in state.careers.offers if o.firm_id == firm and o.status == "open"]
    if bench:
        add(
            DUE if any(o.expires_turn <= turn for o in bench) else CHOICE,
            "bench",
            "An appointment to the bench is offered.",
            "alumni",
        )

    funding = [o for o in state.finance.offers if o.firm_id == firm and o.expires_turn >= turn]
    if funding:
        add(
            DUE if any(o.expires_turn <= turn for o in funding) else CHOICE,
            "funding",
            "A litigation funder offers to fund a portfolio of your cases.",
            "finance",
        )

    capital = list(state.capital.offers)
    if capital:
        add(
            DUE if any(o.expires_turn <= turn for o in capital) else CHOICE,
            "capital",
            f"{_plural(len(capital), 'offer', 'offers')} for a stake in the firm.",
            "capital",
        )

    answer = [d for d in state.mergers.deals if d.stage in ("approached", "countered")]
    if answer:
        add(
            CHOICE,
            "mergers",
            "A merger approach or counter-offer waits for your answer.",
            "mergers",
        )

    if turn == 0 and not any(r[0] < ADVICE for r in out):
        add(
            ADVICE,
            "first-month",
            "Your first requests for proposals arrive next month. Until then: hire, set your "
            "rates and follow Getting started, then Continue.",
            "",
        )

    if unread:
        add(
            ADVICE,
            "unread",
            f"{_plural(unread, 'unread item', 'unread items')} in the inbox.",
            "inbox",
        )

    out.sort(key=lambda r: (r[0], r[1]))
    return [
        NeedOut(key=k, urgency=u, urgency_label=_URGENCY_LABEL[u], text=t, screen=s)
        for u, _, k, t, s in out
    ]


def make_needs_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()

    def _path(slug: str) -> Path:
        return saves.open_save(get_settings().resolved_save_dir(), slug)

    @router.get(
        "/api/saves/{slug}/needs",
        response_model=NeedsOut,
        responses=errors,
        operation_id="getNeeds",
    )
    def get_needs(slug: str) -> NeedsOut:
        path = _path(slug)
        state, balances = saves.read_state(path)
        with make_sessionmaker(shared_engine(path))() as session:
            last = session.scalars(
                select(TurnSnapshotRow)
                .where(TurnSnapshotRow.firm_id == state.player.id)
                .order_by(TurnSnapshotRow.turn.desc())
                .limit(1)
            ).first()
            raw = json.loads(last.kpis_json).get("utilisation_bp") if last else None
            util = int(raw) if isinstance(raw, int | float) else None
            recent = tuple(
                session.scalars(
                    select(InboxItemRow.template).where(InboxItemRow.turn == state.turn - 1)
                ).all()
            )
            unread = (
                session.scalar(
                    select(func.count(InboxItemRow.id)).where(
                        InboxItemRow.firm_id == state.player.id,
                        InboxItemRow.read.is_(False),
                        InboxItemRow.in_digest.is_(False),
                    )
                )
                or 0
            )
        return NeedsOut(items=needs(state, recent, util, unread, balances))

    return router
