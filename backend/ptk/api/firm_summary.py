"""PT-M30f (issue 70, A-3): the Overview's firm summary row: lawyers, revenue, PEP, the
revolver and lockup, the figures the playtest pack asks the player to read there. Read-only,
from what Finance, Partnership and History already show; no hidden value is read."""

from __future__ import annotations

from typing import Any, Final

from fastapi import APIRouter
from pydantic import BaseModel

from ptk import loader
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.ledger import REVOLVER, reported

MONTHS: Final = 12  # tunable-exempt: the trailing year


class FirmSummaryOut(BaseModel):
    lawyers: int
    lawyers_year_ago: int | None  # None: the firm is younger than a year
    revenue_12m_cents: int  # fees over the last twelve months played, accrual view
    revenue_months: int  # how many months that is
    pep_cents: int | None  # trailing profit per equity partner (Partnership's Explain)
    revolver_drawn_cents: int
    lockup_days: int | None


def _int(value: object) -> int | None:
    return int(value) if isinstance(value, int | float) else None


def make_summary_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()

    @router.get(
        "/api/saves/{slug}/summary",
        response_model=FirmSummaryOut,
        responses=errors,
        operation_id="getFirmSummary",
    )
    def get_summary(slug: str) -> FirmSummaryOut:
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        state, balances = saves.read_state(path)
        firm = state.player.id
        data = loader.game_data()
        lawyers = sum(
            1 for pid in state.staff_ids(firm) if data.role(state.person(pid).role).kind == "lawyer"
        )
        year = saves.snapshots(path, firm)[-MONTHS:]
        latest = year[-1][1] if year else {}
        fp = state.partnership.of(firm)
        points = fp.pnl if fp is not None else ()
        ago = next((p.lawyers for p in points if p.turn == state.turn - MONTHS - 1), None)
        return FirmSummaryOut(
            lawyers=lawyers,
            lawyers_year_ago=ago,
            revenue_12m_cents=sum(_int(k.get("revenue_cents")) or 0 for _, k in year),
            revenue_months=len(year),
            pep_cents=_int(latest.get("pep_cents")),
            revolver_drawn_cents=max(0, -reported(balances, firm, REVOLVER)),
            lockup_days=_int(latest.get("lockup_days")),
        )

    return router
