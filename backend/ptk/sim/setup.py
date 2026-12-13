"""Game creation: the initial state, its people and the turn-0 capital entry (ADR PT-0003).

PT-M1a: the founding partners (the player's and the scenario's co-founders, spec 2.1) and
the scenario's starting staff, employed by the player's firm from turn 0. The firm knows its
founding partners exactly; it knows its starting staff as it would a hire it interviewed
(stranger ranges narrowed by one interview with the player's founding partner as scout).

PT-M29 (ADR PT-0030): a start after January 2005 plays the world with the player's firm
dormant. `new_world` builds that world (the firm's record, the client universe, rivals and
standing, but no people, books, partnership record or capital), and `found_firm` founds the
firm on it in a later month: people, books, the partnership's record, its own reputation and
the founders' capital, at that turn. `new_game` is unchanged: a 2005 game founds at turn 0
with the world, in the order it always has.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from simcore.hiring.phases import starting_pay
from simcore.kernel.money import BP_DENOMINATOR, pct_of
from simcore.people.generator import people_gen_stream
from simcore.people.models import Employment, Person, RevealState
from simcore.people.reveal import apply_knowledge_action, new_reveal_state

from ptk.sim.data_models import Balance, Difficulty, GameData, Scenario
from ptk.sim.errors import UnknownDifficultyError, UnknownScenarioError
from ptk.sim.family.setup import FamilySpec, start_family
from ptk.sim.founding import FounderSpec, build_founder
from ptk.sim.ledger import CASH, PARTNERS_CAPITAL, LedgerEntry
from ptk.sim.macro_seed import world_data
from ptk.sim.matters.rates import starting_card
from ptk.sim.matters.setup import founders_books, new_market
from ptk.sim.partnership.setup import founding_firm, founding_partnership
from ptk.sim.recruitment.phases import PTRecruiting
from ptk.sim.reputation.phase import seed as seed_reputation
from ptk.sim.rivals.setup import new_rivals
from ptk.sim.staff import new_person, starting_strain
from ptk.sim.state import FirmState, GameState, SaveMeta, with_firm
from ptk.sim.streams import RngFactory

PLAYER_FIRM_ID = 1
STARTING_STAFF_SEARCH = 0  # people_gen key: search 0 is a scenario's starting staff
HIRE_ACTION = "interview"  # what the firm learnt of its starting staff when it hired them


@dataclass(frozen=True, slots=True)
class NewGame:
    state: GameState
    ledger_entries: tuple[LedgerEntry, ...]


def new_game(
    *,
    name: str,
    firm_name: str,
    master_seed: int,
    scenario_id: str,
    difficulty: str,
    data: GameData,
    balance: Balance,
    founder: FounderSpec | None = None,
    real_people: bool | None = None,
    family: FamilySpec | None = None,
) -> NewGame:
    data = world_data(data, balance, master_seed)  # PT-M10: the save's world
    scenario, level = _checked(scenario_id, difficulty, data)
    meta = _meta(name, master_seed, scenario, level)
    firm = _firm(firm_name, scenario, level, data, balance, founded_turn=0)
    state = GameState(save_meta=meta, turn=0, firms=(firm,))
    state = _found_people(state, scenario, founder, level, RngFactory(master_seed), data, balance)
    # PT-M3a: the client universe, judges and the founding partners' clients
    state = replace(
        state, market=new_market(state, firm.id, RngFactory(master_seed), data, balance)
    )
    # PT-M5: rival firms, their key people and real judges (ADR PT-0013's world.real_people)
    real = balance.world.real_people if real_people is None else real_people
    state = new_rivals(state, RngFactory(master_seed), data, balance, real)
    capital = pct_of(scenario.partners_capital_cents, level.capital_mult_bp)
    # PT-M4: the founders' agreement, capital accounts and the revolver's facility
    state = replace(
        state, partnership=founding_partnership(state, firm.id, capital, scenario, balance, data)
    )
    state = seed_reputation(state, data, balance)  # PT-M16: 2005's standing (spec 12.1)
    if family is not None:  # PT-M17: the player's family (default none: no record)
        state = start_family(state, family, RngFactory(master_seed), balance, data)
    return NewGame(state=state, ledger_entries=_capital_entries(firm.id, capital, 0))


def new_world(
    *,
    name: str,
    firm_name: str,
    master_seed: int,
    scenario_id: str,
    difficulty: str,
    data: GameData,
    balance: Balance,
    real_people: bool | None = None,
) -> NewGame:
    """PT-M29 (ADR PT-0030 1): the world at turn 0 with the player's firm dormant: its record
    (name, home city, card), but no people, books, partnership record or capital. The same
    seed draws the same clients, judges and rivals as `new_game` (their streams do not read
    the player's people)."""
    data = world_data(data, balance, master_seed)
    scenario, level = _checked(scenario_id, difficulty, data)
    meta = _meta(name, master_seed, scenario, level)
    firm = _firm(firm_name, scenario, level, data, balance, founded_turn=0)
    state = GameState(save_meta=meta, turn=0, firms=(firm,))
    state = replace(
        state,
        market=new_market(state, firm.id, RngFactory(master_seed), data, balance, books=False),
    )
    real = balance.world.real_people if real_people is None else real_people
    state = new_rivals(state, RngFactory(master_seed), data, balance, real)
    return NewGame(state=seed_reputation(state, data, balance), ledger_entries=())


def found_firm(
    state: GameState,
    *,
    scenario_id: str,
    people_rng: RngFactory,
    data: GameData,
    balance: Balance,
    founder: FounderSpec | None = None,
    family: FamilySpec | None = None,
) -> NewGame:
    """PT-M29 (ADR PT-0030 3): the dormant player's firm founded this month (`state.turn`)
    on a played world, as `new_game` founds it at turn 0: its founders and staff (drawn from
    `people_rng`, the caller's), their books from this month's clients and wallets, the
    partnership's record, its own reputation (rivals keep theirs) and the founders' capital,
    posted this month. The caller clears the dormant years' records first."""
    data = world_data(data, balance, state.save_meta.master_seed)
    scenario, level = _checked(scenario_id, state.save_meta.difficulty, data)
    turn = state.turn
    player = state.player
    if state.next_id("person") != 1 or state.next_id("employment") != 1:
        raise ValueError("found_firm needs a dormant firm: the player's ids must be free")
    firm = replace(
        _firm(player.name, scenario, level, data, balance, founded_turn=turn),
        rate_index=player.rate_index,  # the market's card rises reached the dormant firm
        rate_rise_bp=player.rate_rise_bp,
    )
    state = with_firm(state, firm)
    alone = GameState(save_meta=state.save_meta, turn=turn, firms=state.firms)
    alone = _found_people(alone, scenario, founder, level, people_rng, data, balance)
    state = replace(
        state,
        people=tuple(sorted((*state.people, *alone.people), key=lambda p: p.id)),
        employments=tuple(sorted((*state.employments, *alone.employments), key=lambda e: e.id)),
        reveals=tuple(
            sorted((*state.reveals, *alone.reveals), key=lambda r: (r.observer_id, r.person_id))
        ),
        person_states=tuple(
            sorted((*state.person_states, *alone.person_states), key=lambda p: p.person_id)
        ),
    )
    rng = RngFactory(state.save_meta.master_seed)
    books = founders_books(state, state.market.clients, firm.id, rng, data, balance, turn=turn)
    relationships = tuple(
        sorted((*state.market.relationships, *books), key=lambda r: (r.client_id, r.firm_id))
    )
    state = replace(state, market=replace(state.market, relationships=relationships))
    capital = pct_of(scenario.partners_capital_cents, level.capital_mult_bp)
    record = founding_firm(state, firm.id, capital, scenario, balance, data, turn=turn)
    firms = tuple(sorted((*state.partnership.firms, record), key=lambda f: f.firm_id))
    state = replace(state, partnership=replace(state.partnership, firms=firms))
    state = seed_reputation(state, data, balance, only=firm.id)
    if family is not None:
        state = start_family(state, family, rng, balance, data)
    return NewGame(state=state, ledger_entries=_capital_entries(firm.id, capital, turn))


def _checked(scenario_id: str, difficulty: str, data: GameData) -> tuple[Scenario, Difficulty]:
    scenario = data.scenario(scenario_id)
    if scenario is None or not scenario.available:
        raise UnknownScenarioError(f"unknown or unavailable scenario {scenario_id!r}")
    level = data.difficulty(difficulty)
    if level is None:
        raise UnknownDifficultyError(f"unknown difficulty {difficulty!r}")
    return scenario, level


def _meta(name: str, master_seed: int, scenario: Scenario, level: Difficulty) -> SaveMeta:
    return SaveMeta(
        name=name,
        master_seed=master_seed,
        scenario_id=scenario.id,
        difficulty=level.id,
        start_ym=scenario.start_ym,
    )


def _firm(
    firm_name: str,
    scenario: Scenario,
    level: Difficulty,
    data: GameData,
    balance: Balance,
    *,
    founded_turn: int,
) -> FirmState:
    return FirmState(
        id=PLAYER_FIRM_ID,
        name=firm_name,
        is_player=True,
        stage=0,
        founded_turn=founded_turn,
        home_city=scenario.home_city,
        rate_card=starting_card(level.id, data, balance),  # PT-M7b: a new firm's card
    )


def _found_people(
    state: GameState,
    scenario: Scenario,
    founder: FounderSpec | None,
    level: Difficulty,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
) -> GameState:
    """The founders and starting staff at `state.turn`, on a state holding only the firm
    (starting pay sets every employment it holds), with the difficulty's books."""
    people, employments, reveals = _starting_people(
        scenario, founder, rng, data, balance, state.turn
    )
    if level.books_mult_bp != BP_DENOMINATOR:  # PT-M7b: the difficulty's books
        people = tuple(
            replace(p, book_cents=pct_of(p.book_cents, level.books_mult_bp))
            if p.founding_member
            else p
            for p in people
        )
    state = replace(state, people=people, employments=employments, reveals=reveals)
    return starting_pay(state, PTRecruiting(balance, data))  # PT-M1b: salaries, morale, energy


def _capital_entries(firm_id: int, capital: int, turn: int) -> tuple[LedgerEntry, ...]:
    if not capital:
        return ()
    return (
        LedgerEntry.transfer(
            turn=turn,
            firm_id=firm_id,
            memo="Founding partners' capital",
            debit=CASH,
            credit=PARTNERS_CAPITAL,
            amount=capital,
        ),
    )


def _starting_people(
    scenario: Scenario,
    founder: FounderSpec | None,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
    turn: int = 0,
) -> tuple[tuple[Person, ...], tuple[Employment, ...], tuple[RevealState, ...]]:
    city, bar = scenario.home_city, scenario.home_jurisdiction
    specs = [founder or FounderSpec(background=scenario.default_background)]
    specs += [FounderSpec(background=c.background, age=c.age) for c in scenario.co_founders]
    founders = [
        build_founder(
            spec,
            rng,
            data,
            balance,
            turn,
            person_id=index + 1,
            founder_index=index,
            city=city,
            jurisdiction=bar,
        )
        for index, spec in enumerate(specs)
    ]
    staff = []
    for n, spec in enumerate(scenario.starting_staff):
        person_id = len(founders) + n + 1
        person = new_person(
            people_gen_stream(rng, turn, STARTING_STAFF_SEARCH, n),
            data,
            balance,
            turn,
            data.role(spec.role),
            spec.level,
            person_id=person_id,
            city=city,
            jurisdiction=bar,
            practice=spec.practice,
        )
        staff.append(replace(person, strain=starting_strain(rng, turn, person_id, balance)))
    scout = founders[0].skills["judgment_of_talent"]
    skill_keys = frozenset(data.skill_keys)
    reveals = []
    for person in (*founders, *staff):
        known = new_reveal_state(
            observer_id=PLAYER_FIRM_ID,
            person=person,
            turn=turn,
            rng=rng,
            data=data,
            balance=balance,
            knows_exactly=person.founding_member,
        )
        if not person.founding_member:
            known = apply_knowledge_action(
                known, HIRE_ACTION, scout, balance, turn=turn, skill_keys=skill_keys
            )
        reveals.append(known)
    people = (*founders, *staff)
    employments = tuple(
        Employment(id=p.id, person_id=p.id, entity_id=PLAYER_FIRM_ID, start_turn=turn)
        for p in people
    )
    return people, employments, tuple(reveals)
