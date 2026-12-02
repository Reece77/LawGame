"""Seat holders with authority act in phase 2 (TST formulas.md 24.1-24.2; ADR-0015; PT-M8).

Ported from backend/tst/sim/org/authority.py @ 121d318a (Tech Startup Tycoon); changed:
Partner Track's seats and rules (below), reached through the same actions the player uses
(PT-M2's org actions, PT-M3a's matter actions, PT-M3b's billing actions, PT-M5's RFP pitch),
with the holder as actor; each holder has `authority.energy_per_month` for its seat's actions
this month (its own energy for anything else is left as it was); randomness is stream
`seat_act` (id 45) keyed (seat index, firm id, slot): the first uniform decides whether the
holder takes the right rule this month, with probability clamp(0.55 + 0.03 s, 0.6, 0.98)
from the TRUE seat score; the actions' own draws come after it on the same generator.

Choosing reads only what the firm can see (ADR-0015, ADR-0007): last month's hours, open
matters, its WIP, open RFPs, displayed skill ranges. A mistake is a plausible worse option:

- Practice group leader: when the group's last month ran at or above its `busy_bp`
  utilisation and it is under its headcount cap with no plan open, a hiring plan for
  `authority.hire_step` associates in the group; mistake: one fewer (none at step 1).
- General counsel: a waiver request on held (conflicted) instructions, oldest first, up to its
  monthly guardrail, never adverse to a key client (spec 9.4: that is a one-off); mistake: it
  waits a month.
- CFO: writes down the matter with the oldest unbilled time beyond its age guardrail, by its
  band; mistake: the second oldest.
- CMO: pitches open RFPs the firm is invited to, with the team it can see is strongest (the
  lead first), up to its monthly guardrail; mistake: the second-best lead.
- CHRO: in the campus register months, a campus plan of `class_size` for every practice group
  with a leader and none; mistake: one fewer.
- Pricing director: in December, next January's rate rise: the market's, plus its band when
  the firm ran at or above 85% utilisation, minus it below 70%; mistake: the market's.

Decisions are logged as `SeatDecision`s (the API shows the text, never the mistake flag) and
as `DelegateAction`-like decision-log rows, recomputed on replay (ADR-0015 section 5). The
spec 9.4 one-offs are never within authority: `act` refuses them (OneOffError).

sim-core 0.4 (SC-0017): the month's machinery is sim-core's (`simcore.org.authority`): the
acts are registered in an `AuthorityKinds` (`authority_kinds`), `run_holders` draws each
holder's quality uniform and runs its rule on a `HolderMonth`, and `keep_decisions` keeps the
last months' decisions. Partner Track keeps each seat's rule body, its acts' handlers, its
one-offs and what the firm can see.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Final

from simcore.hiring.records import with_person_states
from simcore.kernel.calendar import turn_to_ym
from simcore.org.authority import (
    ActingHolder,
    Applied,
    AuthorityKinds,
    AuthorityRun,
    Draws,
    HolderMonth,
    SeatRule,
    holders_acting,
    right_chance,
    run_holders,
)
from simcore.org.seat_models import keep_decisions
from simcore.org.seats import shown_midpoint
from simcore.people.models import fam_key

from ptk.sim.billing.actions import WriteDownMatter, apply_billing_action
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import OneOffError
from ptk.sim.firmorg.actions import CreatePlan, apply_org_action
from ptk.sim.firmorg.seat_data import SeatDef
from ptk.sim.firmorg.seat_models import PGL
from ptk.sim.firmorg.seats import (
    seat_index,
    seated_holder,
    slots,
    true_score,
    with_leadership,
)
from ptk.sim.ledger import LedgerBalances, LedgerEntry
from ptk.sim.log import LogItem
from ptk.sim.matters.actions import SeekWaiver, SetRatePolicy, apply_matter_action
from ptk.sim.matters.intake import key_clients
from ptk.sim.rivals.actions import PitchRfp, apply_rival_action
from ptk.sim.rivals.rfp import PITCH_SKILLS
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

type Act = CreatePlan | SeekWaiver | WriteDownMatter | PitchRfp | SetRatePolicy
type Kinds = AuthorityKinds[GameState, Act, LedgerEntry, LogItem]
type Holder = HolderMonth[GameState, Act, LedgerEntry, LogItem, SeatDef]
type SeatRun = AuthorityRun[GameState, LedgerEntry, LogItem]

# Spec 9.4's one-offs, by the action kinds that carry them: never within authority.
ONE_OFF_KINDS: Final = frozenset(
    {
        "propose_partner",  # partnership admissions
        "deequitise",  # de-equitisations
        "lateral_offer",  # every hire with a guarantee
        "counter",  # a counter-offer's guarantee
        "counter_approach",
        "capital_call",
        "propose_terms",  # changes to the partnership agreement
        "exco_term",
        "set_pay_policy",  # a salary-scale change
        "approach_rival",  # combinations with a rival's people (mergers are PT-M13)
    }
)
AUTHORITY_KINDS: Final = frozenset(
    {"create_plan", "seek_waiver", "write_down_matter", "pitch_rfp", "set_rate_policy"}
)
BUSY_HIGH_BP: Final = 8500  # tunable-exempt: the pricing rule's busy line (85%), TST 24.1 analogue
BUSY_LOW_BP: Final = 7000  # tunable-exempt: and its quiet line (70%)
BP: Final = 10_000  # tunable-exempt: basis points
DECEMBER: Final = 12  # tunable-exempt: calendar
TEAM_SIZE: Final = 3  # tunable-exempt: an RFP team the CMO puts up (the lead and two)


def authority_kinds(balance: Balance, data: GameData) -> Kinds:
    """The acts a seat holder may take under authority, each through the player's own action
    (the spec 9.4 one-offs are refused: OneOffError)."""
    kinds: Kinds = AuthorityKinds(ONE_OFF_KINDS)

    def plan(
        state: GameState, action: Act, draws: Draws
    ) -> Applied[GameState, LedgerEntry, LogItem]:
        assert isinstance(action, CreatePlan)
        out = apply_org_action(state, action, balance, data)
        return Applied(out.state, (), out.log_items)

    def matter(
        state: GameState, action: Act, draws: Draws
    ) -> Applied[GameState, LedgerEntry, LogItem]:
        assert isinstance(action, SeekWaiver | SetRatePolicy)
        if isinstance(action, SeekWaiver):
            _check_waiver(state, action, balance)
        m = apply_matter_action(state, action, draws, balance, data)
        return Applied(m.state, m.entries, m.log)

    def write_down(
        state: GameState, action: Act, draws: Draws
    ) -> Applied[GameState, LedgerEntry, LogItem]:
        assert isinstance(action, WriteDownMatter)
        b = apply_billing_action(state, action, draws, balance)
        return Applied(b.state, b.entries, b.log)

    def pitch_rfp(
        state: GameState, action: Act, draws: Draws
    ) -> Applied[GameState, LedgerEntry, LogItem]:
        assert isinstance(action, PitchRfp)
        r = apply_rival_action(state, action, draws, balance, data)
        return Applied(r.state, r.entries, r.log)

    kinds.register("create_plan", plan)
    kinds.register("seek_waiver", matter)
    kinds.register("set_rate_policy", matter)
    kinds.register("write_down_matter", write_down)
    kinds.register("pitch_rfp", pitch_rfp)
    return kinds


def _check_waiver(state: GameState, action: SeekWaiver, balance: Balance) -> None:
    """A waiver on a matter adverse to a key client is a one-off (spec 9.4)."""
    matter = state.market.matter(action.matter_id)
    if matter is None:
        return
    adverse = matter.adverse_client_id
    if adverse is not None and adverse in key_clients(state.market, matter.firm_id, balance):
        raise OneOffError("a waiver adverse to a key client is a one-off (spec 9.4)")


# --- What the firm can see ---------------------------------------------------------------------


def _members(state: GameState, unit_id: int) -> tuple[int, ...]:
    from ptk.sim.firmorg.actions import unit_members

    out = set(unit_members(state, unit_id))
    for u in state.org.units:
        if u.parent_id == unit_id and u.status == "active":
            out |= set(unit_members(state, u.id))
    return tuple(sorted(out))


def utilisation_bp(
    state: GameState, people: tuple[int, ...], data: GameData, balance: Balance
) -> int | None:
    """Last month's hours over capacity of these fee earners, in bp (None without capacity)."""
    from ptk.sim.matters.staffing import fee_earners

    wanted = set(people)
    capacity = sum(
        f.capacity for f in fee_earners(state, state.player.id, data, balance) if f.id in wanted
    )
    if capacity <= 0:
        return None
    hours = sum(r.tenths for r in state.market.hours if r.person_id in wanted)
    return round(BP * hours / capacity)


def shown_mid(state: GameState, firm_id: int, person_id: int, key: str) -> float:
    return shown_midpoint(state.person(person_id), state.reveal(firm_id, person_id), key)


# --- One holder's month ------------------------------------------------------------------------


def _pgl(h: Holder, b: Balance, data: GameData) -> None:
    state = h.state
    unit = state.org.unit(h.slot)
    if unit is None or unit.area is None:
        return
    members = _members(state, unit.id)
    util = utilisation_bp(state, members, data, b)
    if util is None or util < h.rail("busy_bp"):
        return
    if any(
        p.unit_id == unit.id and p.status == "active" for p in state.org.entity_plans(h.entity_id)
    ):
        return
    room = h.rail("headcount_cap") - len(members)
    want = min(b.authority.hire_step if h.right else b.authority.hire_step - 1, room)
    if want <= 0:
        return
    role = _lawyer_role(data, unit.area)
    h.act(
        CreatePlan(
            actor_id=h.person_id,
            owner_id=h.person_id,
            role=role,
            target=want,
            channel="any",
            ratio_bp=b.authority.plan_ratio_bp,
            unit_id=unit.id,
        ),
        f"opened a plan for {want} hire(s) in {unit.name} at {util / 100:.0f}% utilisation",
        mistake=not h.right,
    )


def _gc(h: Holder, b: Balance, data: GameData) -> None:
    if not h.right:
        return  # waits a month
    held = sorted(
        (
            m
            for m in h.state.market.matters
            if m.firm_id == h.entity_id and m.status == "conflicted"
        ),
        key=lambda m: (m.opened_turn, m.id),
    )
    done = 0
    for m in held:
        if done >= h.rail("waivers_per_month"):
            break
        if h.act(SeekWaiver(h.person_id, m.id), f"asked for a waiver on {m.name}"):
            done += 1


def _cfo(h: Holder, b: Balance, data: GameData) -> None:
    state = h.state
    age = h.rail("aged_months")
    aged = sorted(
        (
            e
            for e in state.billing.engagements
            if e.firm_id == h.entity_id
            and not e.closed
            and e.wip_cents > 0
            and e.writedown_bp == 0
            and e.model not in ("fixed", "retainer", "contingency")
            and state.turn - (e.last_bill_turn if e.last_bill_turn is not None else e.opened_turn)
            >= age
        ),
        key=lambda e: (
            e.last_bill_turn if e.last_bill_turn is not None else e.opened_turn,
            e.matter_id,
        ),
    )
    if not aged:
        return
    pick = aged[0] if h.right or len(aged) == 1 else aged[1]
    bp = min(h.rail("writedown_bp"), b.billing.writedown_max_bp)
    if bp <= 0:
        return
    m = state.market.matter(pick.matter_id)
    name = m.name if m is not None else f"matter {pick.matter_id}"
    h.act(
        WriteDownMatter(h.person_id, pick.matter_id, bp),
        f"wrote down {name}'s next bill by {bp / 100:.0f}%",
        mistake=pick is not aged[0],
    )


def _cmo(h: Holder, b: Balance, data: GameData) -> None:
    state = h.state
    rfps = [
        r
        for r in state.rivals.rfps
        if r.status == "open" and r.player_invited and r.pitch is None and r.award_turn > state.turn
    ]
    done = 0
    for rfp in sorted(rfps, key=lambda r: r.id):
        if done >= h.rail("rfps_per_month"):
            break
        team = _team(state, h.entity_id, rfp.practices, h.right, data)
        if not team:
            continue
        client = state.market.client(rfp.client_id).name
        if h.act(
            PitchRfp(h.person_id, rfp.id, team),
            f"pitched for {client}'s {rfp.kind} RFP",
            mistake=not h.right,
        ):
            done += 1


def _team(
    state: GameState, firm_id: int, practices: tuple[str, ...], right: bool, data: GameData
) -> tuple[int, ...]:
    """The strongest team the firm can see for an RFP: lawyers by displayed pitch skills and
    familiarity in the RFP's practices; a mistake swaps the lead for the second best."""
    scored = []
    for e in state.staff(firm_id):
        p = state.person(e.person_id)
        if e.status != "active" or data.role(p.role).kind != "lawyer" or p.is_founder:
            continue
        skills = sum(shown_mid(state, firm_id, p.id, k) for k in PITCH_SKILLS) / len(PITCH_SKILLS)
        fam = sum(shown_mid(state, firm_id, p.id, fam_key(x)) for x in practices) / len(practices)
        scored.append(((skills + fam) / 2, p.id))
    ranked = [pid for _, pid in sorted(scored, key=lambda x: (-x[0], x[1]))][:TEAM_SIZE]
    if not right and len(ranked) >= 2:
        ranked[0], ranked[1] = ranked[1], ranked[0]
    return tuple(ranked)


def _chro(h: Holder, b: Balance, data: GameData) -> None:
    state = h.state
    from ptk.sim.recruitment.rules import campus_registration_open

    if not campus_registration_open(state, b):
        return
    size = h.rail("class_size") if h.right else h.rail("class_size") - 1
    if size <= 0:
        return
    for unit in state.org.entity_units(h.entity_id):
        if unit.kind != "practice_group" or unit.leader_id is None or unit.area is None:
            continue
        if any(
            p.unit_id == unit.id and (p.channel == "campus")
            for p in h.state.org.entity_plans(h.entity_id)
        ):
            continue
        h.act(
            CreatePlan(
                actor_id=h.person_id,
                owner_id=unit.leader_id,
                role=_lawyer_role(data, unit.area),
                target=size,
                channel="campus",
                ratio_bp=b.authority.plan_ratio_bp,
                unit_id=unit.id,
            ),
            f"set {unit.name}'s campus class at {size}",
            mistake=not h.right,
        )


def _lawyer_role(data: GameData, practice: str) -> str:
    for role in data.roles:
        if role.kind == "lawyer" and role.practice == practice:
            return role.key
    return practice


def _pricing(h: Holder, b: Balance, data: GameData) -> None:
    from ptk.sim.matters.rates import market_rise_bp

    state = h.state
    if turn_to_ym(state.turn, state.save_meta.start_ym)[1] != DECEMBER:
        return
    year = turn_to_ym(state.turn, state.save_meta.start_ym)[0] + 1  # next January's
    market = market_rise_bp(year, data, b)
    band = h.rail("band_bp")
    people = tuple(e.person_id for e in state.staff(h.entity_id))
    util = utilisation_bp(state, people, data, b) or 0
    rise = market
    if h.right:
        if util >= BUSY_HIGH_BP:
            rise = market + band
        elif util < BUSY_LOW_BP:
            rise = market - band
    rise = max(b.rates.rise_min_bp, min(b.rates.rise_max_bp, rise))
    if state.firm(h.entity_id).rate_rise_bp == rise:
        return
    h.act(
        SetRatePolicy(h.person_id, rise),
        f"set January's rate rise at {rise / 100:+.1f}% (market {market / 100:+.1f}%)",
        mistake=not h.right and rise != market,
    )


type LawRule = Callable[[Holder, Balance, GameData], None]
RULES: Final[dict[str, LawRule]] = {
    PGL: _pgl,
    "general_counsel": _gc,
    "cfo": _cfo,
    "cmo": _cmo,
    "chro": _chro,
    "pricing_director": _pricing,
}


def seat_rules(
    balance: Balance, data: GameData
) -> dict[str, SeatRule[GameState, Act, LedgerEntry, LogItem, SeatDef]]:
    """Each seat's rule as sim-core runs it (on a `HolderMonth`), with the balance and data."""

    def bound(rule: LawRule) -> SeatRule[GameState, Act, LedgerEntry, LogItem, SeatDef]:
        return lambda h: rule(h, balance, data)

    return {key: bound(rule) for key, rule in RULES.items()}


def acting_holders(
    state: GameState, firm_id: int, balance: Balance, data: GameData
) -> list[ActingHolder[SeatDef]]:
    """Every seat holder with authority, in seats.yaml then slot order."""
    from ptk.sim.firmorg.seats import in_play

    return holders_acting(
        data.seats.seats,
        in_play=lambda seat: in_play(state, firm_id, seat),
        slots=lambda seat: slots(state, firm_id, seat, balance),
        authority=lambda seat, slot: state.leadership.authority(firm_id, seat.key, slot),
        seated=lambda seat, slot: seated_holder(state, firm_id, seat, slot, balance),
    )


class _Energy:
    """A holder's energy is its person state's (PT-M1b)."""

    def energy(self, state: GameState, person_id: int) -> int | None:
        return state.person_state(person_id).energy

    def set_energy(self, state: GameState, person_id: int, energy: int | None) -> GameState:
        return with_person_states(state, [replace(state.person_state(person_id), energy=energy)])


def seats_act(
    state: GameState,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
    balances: LedgerBalances,
) -> SeatRun:
    """Phase 2: each holder with authority runs its seat's rule (the player's firm only)."""
    if state.ended or not state.firms:
        return AuthorityRun(state)
    firm_id = state.player.id
    run = run_holders(
        state,
        turn=state.turn,
        entity_id=firm_id,
        holders=acting_holders(state, firm_id, balance, data),
        rules=seat_rules(balance, data),
        kinds=authority_kinds(balance, data),
        rng=rng,
        stream="seat_act",
        seat_position=lambda key: seat_index(data, key),
        chance=lambda s, h: right_chance(
            true_score(s.person(h.person_id), h.seat), balance.authority.quality
        ),
        energy=_Energy(),
        energy_per_month=balance.authority.energy_per_month,
    )
    ls = keep_decisions(
        run.state.leadership,
        run.state.turn,
        run.decisions,
        balance.authority.keep_decision_turns,
    )
    after = run.state if ls is run.state.leadership else with_leadership(run.state, ls)
    return AuthorityRun(after, run.entries, run.log, run.decisions)
