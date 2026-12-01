"""Partner Track's events in phase 12 (TST formulas.md 16.1, 16.6, 23.3; ADR-0005): sim-core's
`Director` (`simcore.events.director`) decides how many events next month brings, which
templates, about whom and how severe, on stream `events` with key (turn,). Draw order: the
count; the matter draws (per open case matter by id); one uniform draw per pick; then one tone
draw per queued event in queue order (follow-ups and engine events, storyline steps, the
crisis, then picks).

Ported from backend/tst/sim/events/director.py @ 02fba2aa (Tech Startup Tycoon); changed:
targets are people, a practice group, a client, a matter and a practice; matter and client
cooldowns beside TST's template and person cooldowns; a restricted template never names a
person flagged real (ADR PT-0013); engine-queued events for later milestones; read-only text
requests (spec 15's kinds); no press, persona or public names. PT-M19d: the machinery is
sim-core's; PT keeps its world (`LawWorld`: triggers, crises, matter draws, how a matter names
its client, practice and court, placeholder names), the cash base and the text requests.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from simcore.events.config import SlotCooldowns
from simcore.events.director import Director, Subject, TriggerHit
from simcore.events.formulas import cash_base_cents
from simcore.events.models import EventRequest, TextRequest
from simcore.kernel.calendar import turn_to_ym
from simcore.kernel.money import Cents

from ptk.sim.data_models import Balance, GameData
from ptk.sim.firmevents.content import CONTENT
from ptk.sim.firmevents.data import CATALOG, SCHEME
from ptk.sim.firmevents.render import subject_names
from ptk.sim.firmevents.triggers import crisis_hits, matter_draws, triggers
from ptk.sim.firmorg.rules import org_view
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

STREAM = "events"


@dataclass(frozen=True, slots=True)
class LawWorld:
    """What the director asks Partner Track about this month (sim-core's `DirectorWorld`)."""

    state: GameState
    start: GameState  # the state at the start of the turn (for changes this month)
    balance: Balance
    data: GameData

    @property
    def head_id(self) -> int | None:
        return self.state.founder_of(self.state.player.id)

    def trigger_hits(self) -> list[TriggerHit]:
        return triggers(self.state, self.start, self.balance, self.data)

    def crisis_hits(self) -> list[TriggerHit]:
        return crisis_hits(self.state, self.balance, self.data)

    def draws(self, gen: np.random.Generator) -> list[TriggerHit]:
        return matter_draws(self.state, gen, self.balance, self.data)

    def fill(self, needs: frozenset[str], subject: Subject) -> Subject | None:
        """A matter names its client and practice; None if the template names a matter, a
        client (or its GC), a practice or a court the subject cannot."""
        pid = subject.project_id
        matter = self.state.market.matter(pid) if pid is not None else None
        if SCHEME.project in needs and matter is None:
            return None
        party_id = subject.party_id
        if party_id is None and matter is not None:
            party_id = matter.client_id
        if (SCHEME.party in needs or "gc" in needs) and party_id is None:
            return None
        area = subject.area or (matter.practice if matter is not None else None)
        if "practice" in needs and area is None:
            return None
        if "court" in needs and (matter is None or matter.court is None):
            return None
        return replace(subject, party_id=party_id, area=area)

    def unit_of(self, person_id: int) -> int | None:
        return org_view(self.state, self.state.player.id).unit_of.get(person_id)

    def names(self, subject: Subject) -> dict[str, str]:
        return subject_names(self.state, self.data, self.state.player.id, subject)


def director(balance: Balance, data: GameData) -> Director:
    """sim-core's director with Partner Track's catalog, words, templates and cooldowns."""
    ev = balance.events
    return Director(
        CATALOG,
        SCHEME,
        data.event_templates,
        ev,
        SlotCooldowns(party=ev.client_cooldown_turns, project=ev.matter_cooldown_turns),
    )


def monthly_fees_cents(state: GameState, firm_id: int) -> Cents:
    """Standard value of last month's hours by the firm's people (the cash base's revenue)."""
    staff = set(state.staff_ids(firm_id))
    return sum(h.value_cents for h in state.market.hours if h.person_id in staff)


def direct(
    state: GameState,
    start: GameState,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
    cash: Cents,
) -> tuple[GameState, tuple[EventRequest, ...]]:
    """Phase 12: next month's events for the player (16.1), as pending GameEvents; money
    effects are capped against max(cash, cash_revenue_months x monthly fees)."""
    if state.ended or not data.event_templates:
        return state, ()
    fid = state.player.id
    ev = balance.events
    es, requests = director(balance, data).direct(
        state.events,
        entity_id=fid,
        turn=state.turn,
        staff_ids=set(state.staff_ids(fid)),
        world=LawWorld(state, start, balance, data),
        rng=rng,
        stream=STREAM,
        cash_base=cash_base_cents(cash, monthly_fees_cents(state, fid), ev.cash_revenue_months),
        content=CONTENT.bind(state),
    )
    return replace(state, events=es), requests


def text_requests(state: GameState, balance: Balance) -> tuple[TextRequest, ...]:
    """Phase 12's read-only texts for the month just played (spec 15): the legal headlines
    every month; a briefing on each large new matter (largest first, up to briefs_per_month);
    a pitch letter to each new client (up to pitch_letters_per_month); the partners' memo in
    memo_months; the year-end letter to the partners."""
    if state.ended:
        return ()
    cfg = balance.events.texts
    fid = state.player.id
    turn = state.turn
    month = turn_to_ym(turn, state.save_meta.start_ym)[1]
    out = [TextRequest("headlines", fid, turn)]
    new = sorted(
        (
            m
            for m in state.market.open_matters(fid)
            if m.opened_turn == turn and m.expected_fees_cents >= cfg.brief_min_cents
        ),
        key=lambda m: (-m.expected_fees_cents, m.id),
    )
    out += [TextRequest("matter_brief", fid, turn, m.id) for m in new[: cfg.briefs_per_month]]
    clients = sorted(
        r.client_id
        for r in state.market.relationships
        if r.firm_id == fid and r.since_turn == turn and turn > 0
    )
    letters = clients[: cfg.pitch_letters_per_month]
    out += [TextRequest("pitch_letter", fid, turn, c) for c in letters]
    if month in cfg.memo_months:
        out.append(TextRequest("partner_memo", fid, turn))
    if month == cfg.year_end_month:
        out.append(TextRequest("year_end_letter", fid, turn))
    return tuple(out)
