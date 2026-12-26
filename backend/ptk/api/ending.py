"""PT-M30f (issue 70, D-1): the end of the campaign: the firm's story and its score.

One read-only view for the screen a finished save opens on: how it ended (thirty years played,
or the firm dissolved, the election lost for good, or the exit), the firm's first, best and last
full years, its place among the rival firms, the founder's legacy score with its parts (the
Founder screen's own, `ptk.sim.founder.legacy`), who led it and the firm's milestones (History's
timeline, without the market's). Everything here is already on another screen: no hidden value
is read, and nothing is written.
"""

from __future__ import annotations

from typing import Any, Final

from fastapi import APIRouter
from pydantic import BaseModel
from simcore.kernel.calendar import format_turn, turn_to_ym
from simcore.people.models import Person

from ptk import loader
from ptk.api.history import TimelineItemOut, timeline_view, years_view
from ptk.config import get_settings
from ptk.db import saves
from ptk.sim.founder.legacy import legacy_of
from ptk.sim.state import GameState

TOP: Final = 5  # tunable-exempt: the rivals listed beside the firm
ROUTINE: Final = ("market", "class_started", "rfp_won")  # counted or left out, never listed
MILESTONES: Final = 24  # tunable-exempt: the story's lines at most (the rest is on History)
OUTCOME: Final[dict[str, str]] = {
    "campaign_complete": "The campaign is complete",
    "dissolved": "The firm was dissolved",
    "election_lost": "You lost the managing partner's election",
    "exit": "The firm became part of another",
}


class EndingYearOut(BaseModel):
    year: int
    revenue_cents: int
    pep_cents: int | None
    equity_partners: int
    rank: int | None
    firms_ranked: int


class ScorePartOut(BaseModel):
    label: str
    points: int


class RankedFirmOut(BaseModel):
    rank: int
    name: str
    revenue_cents: int
    is_you: bool


class LeaderOut(BaseModel):
    name: str
    from_label: str
    to_label: str | None  # None: to the end


class EndingOut(BaseModel):
    ended: bool  # False: the campaign still runs, and the rest is the story so far
    outcome: str
    title: str
    ended_label: str
    firm_name: str
    story: list[str]  # plain sentences, from public figures only
    score: int
    score_parts: list[ScorePartOut]
    lawyers: int
    first_year: EndingYearOut | None
    best_year: EndingYearOut | None
    last_year: EndingYearOut | None
    ranking_year: int | None
    ranking: list[RankedFirmOut]  # the largest firms that year, and yours
    leaders: list[LeaderOut]
    milestones: list[TimelineItemOut]


def _name(person: Person) -> str:
    return f"{person.first_name} {person.last_name}"


def _ranking(state: GameState, year: int, revenue: int) -> list[RankedFirmOut]:
    rows = [
        (h.revenue_cents, f.name, False)
        for f in state.rivals.firms
        for h in f.history
        if h.year == year
    ]
    rows.append((revenue, state.player.name, True))
    rows.sort(key=lambda r: (-r[0], r[1]))
    return [
        RankedFirmOut(rank=i, name=n, revenue_cents=v, is_you=you)
        for i, (v, n, you) in enumerate(rows, start=1)
        if i <= TOP or you
    ]


def _count(n: int, one: str, many: str) -> str:
    return f"{n:,} {one if n == 1 else many}"


def make_ending_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()

    @router.get(
        "/api/saves/{slug}/ending",
        response_model=EndingOut,
        responses=errors,
        operation_id="getEnding",
    )
    def get_ending(slug: str) -> EndingOut:
        path = saves.open_save(get_settings().resolved_save_dir(), slug)
        state = saves.read_state(path)[0]
        data, balance = loader.game_data(), loader.balance()
        firm, start = state.player, state.save_meta.start_ym
        years = years_view(state, saves.snapshots(path, firm.id))
        full = [
            EndingYearOut(**y.model_dump(include=set(EndingYearOut.model_fields)))
            for y in years
            if y.complete
        ]
        first = full[0] if full else None
        last = full[-1] if full else None
        best = max(full, key=lambda y: (y.revenue_cents, -y.year)) if full else None
        lawyers = sum(
            1
            for pid in state.staff_ids(firm.id)
            if data.role(state.person(pid).role).kind == "lawyer"
        )
        outcome = state.save_meta.game_state
        last_month = state.save_meta.ended_turn
        shown = state.turn if last_month is None else last_month
        milestones = [t for t in timeline_view(path, state, data) if t.kind != "market"]

        story = [
            f"{firm.name} opened in {turn_to_ym(0, start)[0]} and "
            f"{'played to' if outcome == 'campaign_complete' else 'ran to'} "
            f"{format_turn(shown, start)}, with {_count(lawyers, 'lawyer', 'lawyers')} at the end."
        ]
        if best is not None:
            rank = (
                f", ranked {best.rank} of {best.firms_ranked} firms"
                if best.rank is not None
                else ""
            )
            story.append(f"Its best year was {best.year}{rank}.")
        admitted = sum(1 for t in milestones if t.kind == "partner_admitted")
        laterals = sum(1 for t in milestones if t.kind == "lateral_joined")
        left = sum(1 for t in milestones if t.kind == "partner_leaving")
        won = sum(1 for t in milestones if t.kind == "rfp_won")
        if admitted or laterals or left:
            story.append(
                f"It made {_count(admitted, 'partner', 'partners')} of its own, hired "
                f"{_count(laterals, 'lateral partner', 'lateral partners')} and lost "
                f"{_count(left, 'partner', 'partners')} to other firms or careers."
            )
        if won:
            story.append(f"It won {_count(won, 'competitive pitch', 'competitive pitches')}.")

        known = {p.id: p for p in state.people}
        leaders = [
            LeaderOut(
                name=_name(known[x.person_id]),
                from_label=format_turn(x.since_turn, start),
                to_label=format_turn(x.until_turn, start) if x.until_turn is not None else None,
            )
            for x in sorted(state.founder_life.lives, key=lambda x: (x.since_turn, x.person_id))
            if x.person_id in known
        ]
        you = state.founder_of(firm.id)
        parts: list[ScorePartOut] = []
        score = 0
        if you is not None:
            leg = legacy_of(state, you, balance)
            score = leg.total
            parts = [
                ScorePartOut(label=label, points=round(points))
                for label, points in (
                    ("The firm's best year", leg.firm),
                    ("Your name on the door", leg.name_on_door),
                    ("Giving", leg.giving),
                    ("Your reputation", leg.persona),
                    ("Family", leg.family),
                    ("Bar office", leg.bar),
                    ("The bench", leg.bench),
                )
            ]
        return EndingOut(
            ended=outcome != "active",
            outcome=outcome,
            title=OUTCOME.get(outcome, "The story so far"),
            ended_label=format_turn(shown, start),
            firm_name=firm.name,
            story=story,
            score=score,
            score_parts=parts,
            lawyers=lawyers,
            first_year=first,
            best_year=best,
            last_year=last,
            ranking_year=last.year if last is not None else None,
            ranking=_ranking(state, last.year, last.revenue_cents) if last is not None else [],
            leaders=leaders,
            milestones=[t for t in milestones if t.kind not in ROUTINE][-MILESTONES:],
        )

    return router
