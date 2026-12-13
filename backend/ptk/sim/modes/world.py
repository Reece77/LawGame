"""Starts after January 2005 (PT-M29; ADR PT-0030): the world played unseen, then the firm
founded in its month.

Ported from backend/tst/sim/modes/world.py @ 9b79e27 (Tech Startup Tycoon): `play_world` (the
world advanced month by month with the player dormant, the ledger in memory), `opening_entries`
(each rival's balances brought forward as one entry, so the save starts small) and
`found_player` (the firm founded in the start month, none of the dormant years' records kept).
Changed: Partner Track's world and firm. The dormant firm has its record but no people,
partnership record or clients (ADR PT-0030 1), and no cash is lent to it (nothing it does while
dormant reaches a rival: measured in `docs/research/scenarios.md` A2). The founding is
`ptk.sim.setup.found_firm` (the frame check's hooks 1-7), its founders and staff drawn from a
generator seeded by stream `scenario_people` (350) in the founding month, so they never share a
draw with the world's `people_gen` keys. The calendar keeps January 2005 as turn 0
(ADR PT-0030 2). TST's Sandbox (`validate`, `thin_rivals`, cash and eras options) and its
custom scenarios are not ported.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace

import numpy as np
from simcore.events.models import EventsState
from simcore.kernel.calendar import ym_to_turn

from ptk.sim.data_models import Balance, GameData, Scenario
from ptk.sim.decisions import Decisions
from ptk.sim.errors import InvalidModeError
from ptk.sim.family.setup import FamilySpec
from ptk.sim.founding import FounderSpec
from ptk.sim.ledger import (
    CHART,
    FIRM_BOOK,
    FOREIGN,
    REPORTING,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    apply_entries,
)
from ptk.sim.modes.challenges import validate as valid_challenge
from ptk.sim.modes.models import GameMode, ModesState
from ptk.sim.setup import NewGame, found_firm, new_game, new_world
from ptk.sim.state import GameState
from ptk.sim.streams import MAX_SEED, RngFactory


@dataclass(frozen=True, slots=True)
class ModeSpec:
    """A new game's mode: its start (a scenarios.yaml row) and its challenge, if any."""

    scenario_id: str
    challenge: str | None = None


def founding_turn(scenario: Scenario) -> int:
    """The month a scenario's firm is founded: turn 0, or its `founding_ym` (ADR PT-0030)."""
    if scenario.founding_ym is None:
        return 0
    return ym_to_turn(*scenario.founding_ym, scenario.start_ym)


def play_world(
    state: GameState,
    balances: LedgerBalances,
    until_turn: int,
    rng: RngFactory,
    balance: Balance,
    data: GameData,
) -> tuple[GameState, dict[tuple[int, str, str], int]]:
    """Advance month by month to `until_turn` with the player dormant and the ledger in
    memory: the world a 2005 game shows in that month."""
    from ptk.sim.turn import advance_turn

    out = dict(balances)
    while state.turn < until_turn:
        result = advance_turn(state, Decisions(), rng, balance, data, out, answer_critical=True)
        out = apply_entries(out, result.ledger_entries)
        state = result.new_state
    return state, out


def clear_dormant(state: GameState) -> GameState:
    """The dormant years' records of the player's firm dropped (ADR PT-0030 3): its events,
    month totals, insurance policies, reputation's causes, press and list rows. Counters keep
    their values (ids are never reused); rivals' records are untouched."""
    pid = state.player.id
    ev = state.events
    events = EventsState(
        events=tuple(e for e in ev.events if e.entity_id != pid),
        storylines=tuple(s for s in ev.storylines if s.entity_id != pid),
        queued=tuple(q for q in ev.queued if q.entity_id != pid),
        modifiers=tuple(m for m in ev.modifiers if m.entity_id != pid),
        colleagues=ev.colleagues,  # pairs of people: the dormant firm had none
        next_event_id=ev.next_event_id,
        next_storyline_id=ev.next_storyline_id,
        next_queued_id=ev.next_queued_id,
        next_modifier_id=ev.next_modifier_id,
    )
    billing = replace(
        state.billing, months=tuple(m for m in state.billing.months if m.firm_id != pid)
    )
    risk = replace(state.risk, policies=tuple(p for p in state.risk.policies if p.firm_id != pid))
    st = state.standing
    reputation = replace(
        st.reputation,
        entries=tuple(e for e in st.reputation.entries if e.firm_id != pid),
        causes=(),
        outcomes=(),
        practice_value=(),
        stars=(),
    )
    press = replace(st.press, moments=(), claims=(), credibility=None, cred_history=(), feuds=())
    ranks = st.rankings
    rankings = replace(
        ranks,
        tables=tuple(r for r in ranks.tables if r.firm_id != pid),
        league=tuple(r for r in ranks.league if r.firm_id != pid),
        bands=tuple(r for r in ranks.bands if r.firm_id != pid),
        people=tuple(r for r in ranks.people if r.firm_id != pid),
        places=tuple(r for r in ranks.places if r.firm_id != pid),
        submission=None,
        history=(),
        years=(),
    )
    standing = replace(st, reputation=reputation, press=press, rankings=rankings)
    return replace(state, events=events, billing=billing, risk=risk, standing=standing)


def opening_entries(balances: LedgerBalances, turn: int, player_id: int) -> tuple[LedgerEntry, ...]:
    """Each rival's balances as one opening entry a currency (each sums to zero: double
    entry). The dormant player's are dropped (ADR PT-0030 4)."""
    lines: dict[tuple[int, str], list[LedgerLine]] = defaultdict(list)
    foreign = {(f, a): v for (f, a, c), v in balances.items() if c == FOREIGN}
    currencies: dict[tuple[int, str], list[str]] = defaultdict(list)
    for (firm, account, currency), amount in balances.items():
        if currency not in (REPORTING, FOREIGN) and amount:
            currencies[(firm, account)].append(currency)
    for (firm, account, currency), amount in sorted(balances.items()):
        if firm == player_id or currency == FOREIGN or not amount:
            continue
        if CHART.book_of(account) is not FIRM_BOOK:
            raise InvalidModeError(f"a rival's {account} is not in the firm book")
        if currency == REPORTING:
            lines[(firm, currency)].append(LedgerLine(account, amount))
            continue
        if len(currencies[(firm, account)]) != 1:
            raise InvalidModeError(f"{account} of firm {firm} is held in several currencies")
        reporting = foreign.get((firm, account), 0)
        lines[(firm, currency)].append(
            LedgerLine(account, amount, currency=currency, reporting=reporting)
        )
    return tuple(
        LedgerEntry(turn=turn, firm_id=firm, memo="Balances brought forward", lines=tuple(ls))
        for (firm, _), ls in sorted(lines.items())
        if len(ls) >= 2
    )


def founding_rng(rng: RngFactory, turn: int) -> RngFactory:
    """The later founding's generator: seeded by one draw from stream `scenario_people` (350)
    in the founding month, key (0,)."""
    seed = int(
        rng.stream(turn, "scenario_people", 0).integers(0, MAX_SEED, endpoint=True, dtype=np.uint64)
    )
    return RngFactory(seed)


def start_game(
    *,
    name: str,
    firm_name: str,
    master_seed: int,
    spec: ModeSpec,
    difficulty: str,
    data: GameData,
    balance: Balance,
    founder: FounderSpec | None = None,
    real_people: bool | None = None,
    family: FamilySpec | None = None,
) -> NewGame:
    """A new game in any mode. A start in January 2005 without a challenge is `new_game`
    exactly (no mode recorded). A later start plays the world to its founding month and founds
    the firm then (ADR PT-0030); a challenge is recorded in the mode."""
    scenario = data.scenario(spec.scenario_id)
    if scenario is None or not scenario.available:
        from ptk.sim.errors import UnknownScenarioError

        raise UnknownScenarioError(f"unknown or unavailable scenario {spec.scenario_id!r}")
    if spec.challenge is not None:
        valid_challenge(spec.challenge, scenario, difficulty, data)
    turn = founding_turn(scenario)
    if turn == 0:
        game = new_game(
            name=name,
            firm_name=firm_name,
            master_seed=master_seed,
            scenario_id=spec.scenario_id,
            difficulty=difficulty,
            data=data,
            balance=balance,
            founder=founder,
            real_people=real_people,
            family=family,
        )
        if spec.challenge is None:
            return game
        mode = GameMode(kind="challenge", challenge=spec.challenge)
        return replace(game, state=replace(game.state, modes=ModesState(mode=mode)))
    world = new_world(
        name=name,
        firm_name=firm_name,
        master_seed=master_seed,
        scenario_id=spec.scenario_id,
        difficulty=difficulty,
        data=data,
        balance=balance,
        real_people=real_people,
    )
    rng = RngFactory(master_seed)
    state, balances = play_world(world.state, {}, turn, rng, balance, data)
    founded = found_firm(
        clear_dormant(state),
        scenario_id=spec.scenario_id,
        people_rng=founding_rng(rng, turn),
        data=data,
        balance=balance,
        founder=founder,
        family=family,
    )
    mode = GameMode(
        kind="campaign" if spec.challenge is None else "challenge",
        start_turn=turn,
        challenge=spec.challenge,
    )
    state = replace(founded.state, modes=ModesState(mode=mode))
    opening = opening_entries(balances, turn, state.player.id)
    return NewGame(state=state, ledger_entries=(*opening, *founded.ledger_entries))
