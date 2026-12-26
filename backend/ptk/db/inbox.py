"""Inbox: render templated log items for the player's firm, list them, mark them read.

Ported from backend/tst/db/inbox.py @ 02fba2aa (Tech Startup Tycoon); changed: firms; no
archive, bookmarks, digest or event links (later milestones); reading is UI state (no
energy, no game effect, not in decision_log).
PT-M19e (sim-core 0.4, SC-0016; PT-M19a's cut 5): rendering is `simcore_db.inbox`'s
(`render`, `render_items`); the rows, queries and read state stay PT's, and a row's link kind
is checked against PT's `LinkKind` here.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from simcore_db.inbox import render, render_items
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ptk.db.models import InboxItemRow
from ptk.sim.data_models import InboxTemplate
from ptk.sim.log import LINK_KINDS, LogItem


@dataclass(frozen=True, slots=True)
class InboxMessage:
    id: int
    turn: int
    template: str
    title: str
    body: str
    link_kind: str | None
    link_id: int | None
    read: bool
    in_digest: bool = False  # PT-M9: from an automated area (the digest links to it)


def inbox_rows(
    items: Iterable[LogItem], player_id: int, templates: Mapping[str, InboxTemplate]
) -> list[InboxItemRow]:
    """Rows for the player firm's templated items, in emission order."""
    rows = []
    for r in render_items(items, player_id, templates):
        if r.item.link_kind is not None and r.item.link_kind not in LINK_KINDS:
            raise ValueError(f"unknown link kind {r.item.link_kind!r} on {r.template}")
        rows.append(
            InboxItemRow(
                turn=r.item.turn,
                firm_id=player_id,
                template=r.template,
                title=r.title,
                body=r.body,
                link_kind=r.item.link_kind,
                link_id=r.item.link_id,
                read=False,
                in_digest=r.item.in_digest,  # PT-M9
            )
        )
    return rows


def list_inbox(
    session: Session, firm_id: int, *, limit: int = 200, with_digest: bool = True
) -> list[InboxMessage]:
    """Newest first; without the automated areas' items when `with_digest` is off (PT-M30f: so
    `limit` counts what the inbox shows)."""
    stmt = (
        select(InboxItemRow)
        .where(InboxItemRow.firm_id == firm_id)
        .order_by(InboxItemRow.id.desc())
        .limit(limit)
    )
    if not with_digest:
        stmt = stmt.where(InboxItemRow.in_digest.is_(False))
    return [
        InboxMessage(
            id=r.id,
            turn=r.turn,
            template=r.template,
            title=r.title,
            body=r.body,
            link_kind=r.link_kind,
            link_id=r.link_id,
            read=r.read,
            in_digest=r.in_digest,
        )
        for r in session.scalars(stmt)
    ]


def mark_all_read(session: Session, firm_id: int) -> None:
    session.execute(update(InboxItemRow).where(InboxItemRow.firm_id == firm_id).values(read=True))


__all__ = ["InboxMessage", "inbox_rows", "list_inbox", "mark_all_read", "render"]
