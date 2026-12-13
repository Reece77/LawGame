"""PT-M29 sub-task 2 (ADR PT-0030): the frame check's hooks 1-7 and 14 and the port of TST's
modes. Each hook is inert at its default (the golden snapshots and the state cache prove it for
whole runs); here each is shown to do what a later founding and a challenge need."""

from __future__ import annotations

from dataclasses import replace

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from ptk.sim.action_checks import action_kind, check_action, registered
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import ChallengeRefusedError, InvalidModeError
from ptk.sim.firmorg.delegates import REQUEST_KINDS
from ptk.sim.ledger import CASH, FEES, PARTNERS_CAPITAL, SALARIES, apply_entries
from ptk.sim.matters.rates import client_indexes
from ptk.sim.modes import challenges, goals
from ptk.sim.modes.models import GameMode, ModesState
from ptk.sim.modes.world import (
    ModeSpec,
    clear_dormant,
    founding_rng,
    founding_turn,
    opening_entries,
    start_game,
)
from ptk.sim.recruitment.actions import LayOff
from ptk.sim.setup import found_firm, new_game, new_world
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

SEED = 4


def _new(data: GameData, balance: Balance, scenario: str = "biglaw_spinout") -> GameState:
    return new_game(
        name="t",
        firm_name="Firm",
        master_seed=SEED,
        scenario_id=scenario,
        difficulty="standard",
        data=data,
        balance=balance,
    ).state


def _world(data: GameData, balance: Balance, scenario: str = "biglaw_spinout") -> GameState:
    return new_world(
        name="t",
        firm_name="Firm",
        master_seed=SEED,
        scenario_id=scenario,
        difficulty="standard",
        data=data,
        balance=balance,
    ).state


# --- Hooks 1-6: a founding on a world, at turn 0, is the 2005 game's founding --------------------


def test_the_world_alone_has_the_games_clients_judges_and_rivals(
    data: GameData, balance: Balance
) -> None:
    game, world = _new(data, balance), _world(data, balance)
    assert world.market.clients == game.market.clients
    assert world.market.judges == game.market.judges
    assert world.rivals == game.rivals
    assert world.people == tuple(p for p in game.people if p.id >= 10_000_000)
    assert not world.market.relationships and world.partnership.of(1) is None
    assert world.player.founded_turn == 0


def test_founding_on_the_world_at_turn_0_founds_as_new_game(
    data: GameData, balance: Balance
) -> None:
    """Hooks 1-6 at turn 0: the same people, books, partnership and reputation as `new_game`."""
    game = _new(data, balance)
    founded = found_firm(
        clear_dormant(_world(data, balance)),
        scenario_id="biglaw_spinout",
        people_rng=RngFactory(SEED),
        data=data,
        balance=balance,
    )
    s = founded.state
    assert s.people == game.people
    assert s.employments == game.employments
    assert s.reveals == game.reveals
    assert s.person_states == game.person_states
    assert s.market.relationships == game.market.relationships
    assert s.partnership == game.partnership
    assert s.standing.reputation.entries == game.standing.reputation.entries
    capital = founded.ledger_entries[0]
    assert capital.turn == 0 and {ln.account for ln in capital.lines} == {CASH, PARTNERS_CAPITAL}


def test_a_firm_founded_later_counts_from_its_founding(data: GameData, balance: Balance) -> None:
    """Hooks 2, 4, 5, 6: the founding month on every record; rivals keep their standing."""
    world = replace(_world(data, balance), turn=60)
    rival = next(e for e in world.standing.reputation.entries if e.firm_id != 1)
    world = replace(
        world,
        standing=replace(
            world.standing,
            reputation=replace(
                world.standing.reputation,
                entries=tuple(
                    replace(e, value=e.value + 3.0) if e == rival else e
                    for e in world.standing.reputation.entries
                ),
            ),
        ),
    )
    founded = found_firm(
        clear_dormant(world),
        scenario_id="biglaw_spinout",
        people_rng=founding_rng(RngFactory(SEED), 60),
        data=data,
        balance=balance,
    )
    s = founded.state
    assert s.player.founded_turn == 60
    assert all(e.start_turn == 60 for e in s.employments)
    mine = [r for r in s.market.relationships if r.firm_id == 1]
    assert mine and all(r.since_turn == r.last_instructed_turn == 60 for r in mine)
    fp = s.partnership.of(1)
    assert fp is not None and all(p.admitted_turn == 60 for p in fp.partners)
    key = (rival.firm_id, rival.practice)
    kept = next(e for e in s.standing.reputation.entries if (e.firm_id, e.practice) == key)
    assert kept.value == pytest.approx(rival.value + 3.0)
    assert founded.ledger_entries[0].turn == 60


def test_a_later_founding_draws_its_people_on_its_own_stream(
    data: GameData, balance: Balance
) -> None:
    """Stream 350 seeds the founding's generator: deterministic, and not the world's draws."""
    a, b = founding_rng(RngFactory(SEED), 60), founding_rng(RngFactory(SEED), 60)
    assert a.master_seed == b.master_seed
    assert a.master_seed != founding_rng(RngFactory(SEED + 1), 60).master_seed
    assert a.master_seed != SEED


def test_found_firm_refuses_a_firm_that_is_not_dormant(data: GameData, balance: Balance) -> None:
    with pytest.raises(ValueError, match="dormant"):
        found_firm(
            _new(data, balance),
            scenario_id="biglaw_spinout",
            people_rng=RngFactory(SEED),
            data=data,
            balance=balance,
        )


# --- Hook 7: the book card counts from the founding ---------------------------------------------


def test_the_book_card_reads_the_founding_month(data: GameData, balance: Balance) -> None:
    game = _new(data, balance)
    cfg = balance.rates.card
    later = replace(
        game,
        turn=60,
        firms=(replace(game.player, founded_turn=60),),
        market=replace(
            game.market,
            relationships=tuple(replace(r, since_turn=60) for r in game.market.relationships),
        ),
    )
    at_start, founded = (
        client_indexes(game, game.player, balance),
        client_indexes(later, later.player, balance),
    )
    assert at_start.book and founded.book == at_start.book
    assert founded.fade == at_start.fade == 0.0
    aged = replace(later, turn=60 + cfg.book_months + 1)
    assert client_indexes(aged, aged.player, balance).fade > 0.0


# --- Hook 14: the pre-action check -------------------------------------------------------------


def test_only_the_challenges_check_is_registered() -> None:
    assert registered() == (challenges.check_limits,)


def test_every_delegate_request_names_its_player_action() -> None:
    from typing import get_args

    from ptk.sim.interfaces import HiringRequest
    from ptk.sim.player_actions import ACTION_TYPES

    requests = {cls.__name__ for cls in get_args(HiringRequest.__value__)}
    assert requests == set(REQUEST_KINDS)
    assert set(REQUEST_KINDS.values()) <= set(ACTION_TYPES)


def _challenged(state: GameState, challenge: str) -> GameState:
    return replace(state, modes=ModesState(mode=GameMode(kind="challenge", challenge=challenge)))


def test_a_game_without_a_challenge_refuses_nothing(data: GameData, balance: Balance) -> None:
    game = _new(data, balance)
    for kind in ("lay_off", "propose_terms", "capital_list", "open_office"):
        check_action(game, kind, data)


def test_a_challenge_refuses_its_limits_on_every_path(data: GameData, balance: Balance) -> None:
    from ptk.sim.player_actions import apply_action

    game = _challenged(_new(data, balance), "through_the_crash")
    staff = [p for p in game.people if not p.founding_member]
    action = LayOff(actor_id=1, person_id=staff[0].id)
    assert action_kind(action) == "lay_off"
    with pytest.raises(ChallengeRefusedError, match="Through the crash"):
        rng = RngFactory(SEED)
        apply_action(game, action, seq=0, rng=rng, balance=balance, data=data, ledger_balances={})
    check_action(game, "open_search", data)  # not limited


def test_a_term_limit_allows_its_values_only(data: GameData, balance: Balance) -> None:
    from ptk.sim.partnership.actions import ProposeTerms

    game = _challenged(_new(data, balance), "lockstep_and_proud")
    ok = ProposeTerms(actor_id=1, term="comp_system", value="lockstep")
    check_action(game, "propose_terms", data, ok)
    check_action(game, "propose_terms", data, ProposeTerms(1, "mp_term_years", 5))
    with pytest.raises(ChallengeRefusedError):
        bad = ProposeTerms(actor_id=1, term="comp_system", value="eat_what_you_kill")
        check_action(game, "propose_terms", data, bad)
    with pytest.raises(ChallengeRefusedError):
        check_action(game, "deequitise", data)


def test_a_judged_challenge_refuses_nothing(data: GameData, balance: Balance) -> None:
    game = _challenged(_new(data, balance), "through_the_crash")
    mode = game.modes.mode
    assert mode is not None
    done = replace(game, modes=ModesState(mode=replace(mode, result="failure", result_turn=3)))
    check_action(done, "lay_off", data)


def test_challenges_are_played_from_their_starts(data: GameData) -> None:
    solo = data.scenario("solo_founder")
    assert solo is not None
    challenges.validate("founders_firm", solo, "standard", data)
    with pytest.raises(InvalidModeError):
        challenges.validate("through_the_crash", solo, "standard", data)
    with pytest.raises(InvalidModeError):
        challenges.validate("no_such_challenge", solo, "standard", data)


# --- Goals, the judge and the score -------------------------------------------------------------


def _year(state: GameState, year: int, revenue: int, lawyers: int, pep: int) -> GameState:
    rankings = replace(state.standing.rankings, years=((year, revenue, lawyers, pep),))
    return replace(state, standing=replace(state.standing, rankings=rankings))


def test_the_judge_rules_once_at_success(data: GameData, balance: Balance) -> None:
    game = _challenged(_new(data, balance), "lockstep_and_proud")
    game = replace(game, turn=100)
    assert goals.judge(game, balance, data) is game  # no 2020 record yet
    met = goals.judge(_year(game, 2020, 10**10, 30, 200_000_000), balance, data)
    mode = met.modes.mode
    assert mode is not None and mode.result == "success" and mode.result_turn == 99
    assert mode.score > balance.challenges.score.base
    assert goals.judge(met, balance, data) is met


def test_the_judge_fails_at_the_deadline_and_on_a_broken_keep(
    data: GameData, balance: Balance
) -> None:
    game = _challenged(_new(data, balance), "lockstep_and_proud")
    deadline = challenges.deadline_turn(data.challenge("lockstep_and_proud"), (2005, 1))  # type: ignore[arg-type]
    late = goals.judge(replace(game, turn=deadline + 1), balance, data)
    assert late.modes.mode is not None and late.modes.mode.result == "failure"
    solo = _challenged(_new(data, balance, "solo_founder"), "founders_firm")
    fp = solo.partnership.of(1)
    assert fp is not None
    ousted = replace(
        solo,
        turn=5,
        partnership=replace(solo.partnership, firms=(replace(fp, mp_id=None),)),
    )
    out = goals.judge(ousted, balance, data)
    assert out.modes.mode is not None and out.modes.mode.result == "failure"


@given(spent=st.integers(min_value=0, max_value=200))
def test_the_score_falls_linearly_with_the_months_used(
    data: GameData, balance: Balance, spent: int
) -> None:
    b, d = balance, data
    found = d.challenge("lockstep_and_proud")
    assert found is not None
    mode = GameMode(kind="challenge", challenge=found.id)
    deadline = challenges.deadline_turn(found, (2005, 1))
    turn = min(deadline, spent)
    points = challenges.score(mode, found, turn, (2005, 1), "standard", b)
    cfg = b.challenges.score
    assert cfg.base <= points <= cfg.base + cfg.early
    assert points == round(cfg.base + cfg.early * (deadline - turn) / deadline)
    assert challenges.score(mode, found, turn, (2005, 1), "hard", b) >= points


# --- Opening entries ---------------------------------------------------------------------------

_accounts = st.sampled_from([CASH, FEES, SALARIES, PARTNERS_CAPITAL])


@settings(max_examples=60)
@given(
    st.lists(
        st.tuples(st.integers(1, 5), _accounts, _accounts, st.integers(1, 10**9)),
        min_size=1,
        max_size=30,
    )
)
def test_opening_entries_carry_every_rivals_balances(
    moves: list[tuple[int, str, str, int]],
) -> None:
    """Property: each opening entry balances, and they reproduce every rival's balances; the
    player's (firm 1) are dropped."""
    from ptk.sim.ledger import LedgerEntry

    entries = [
        LedgerEntry.transfer(turn=3, firm_id=f, memo="m", debit=d, credit=c, amount=a)
        for f, d, c, a in moves
        if d != c
    ]
    balances = apply_entries({}, entries)
    opening = opening_entries(balances, 60, player_id=1)
    assert all(e.turn == 60 and sum(ln.amount for ln in e.lines) == 0 for e in opening)
    carried = apply_entries({}, opening)
    expected = {k: v for k, v in balances.items() if k[0] != 1 and v}
    assert {k: v for k, v in carried.items() if v} == expected


# --- A 2010 start (ADR PT-0030) --------------------------------------------------------------


def test_the_new_york_2010_start_is_founded_in_january_2010(
    data: GameData, balance: Balance
) -> None:
    scenario = data.scenario("ny_2010_boutique")
    assert scenario is not None and founding_turn(scenario) == 60
    game = start_game(
        name="t",
        firm_name="Boutique",
        master_seed=SEED,
        spec=ModeSpec("ny_2010_boutique", "back_from_the_brink"),
        difficulty="standard",
        data=data,
        balance=balance,
    )
    s = game.state
    assert s.turn == 60 and s.save_meta.start_ym == (2005, 1)
    mode = GameMode(kind="challenge", start_turn=60, challenge="back_from_the_brink")
    assert s.modes.mode == mode
    assert s.player.founded_turn == 60 and s.player.rate_index > 1.0  # 2006-2009's rises
    staff = s.staff_ids(1)
    assert len(staff) == 1 + len(scenario.co_founders) + len(scenario.starting_staff)
    failed = {c.id for c in s.market.clients if c.real} & {
        r.client_id for r in s.market.relationships if r.firm_id == 1
    }
    from ptk.sim.macro import wallet_factors

    assert not [
        c
        for c in s.market.clients
        if c.id in failed and wallet_factors(c, 60, data, balance, (2005, 1)) is not None
    ]
    assert not [e for e in s.events.events if e.entity_id == 1]
    assert not [p for p in s.risk.policies if p.firm_id == 1]
    balances = apply_entries({}, game.ledger_entries)
    assert balances[(1, CASH, "USD")] == scenario.partners_capital_cents
    assert all(e.turn == 60 for e in game.ledger_entries)


def test_a_2005_start_without_a_challenge_is_new_game(data: GameData, balance: Balance) -> None:
    spec = ModeSpec("biglaw_spinout")
    game = start_game(
        name="t",
        firm_name="Firm",
        master_seed=SEED,
        spec=spec,
        difficulty="standard",
        data=data,
        balance=balance,
    )
    assert game.state == _new(data, balance)
    assert game.state.modes.mode is None


# --- The tutorial (sub-task 5) ---------------------------------------------------------------


def test_the_tutorial_counts_months_from_the_founding(data: GameData, balance: Balance) -> None:
    from ptk.sim.modes import tutorial

    state = _new(data, balance)
    assert tutorial.firm_month(state) == 1 and tutorial.first_december_turn(state) == 11
    later = replace(state, turn=60, modes=ModesState(GameMode(start_turn=60)))
    assert tutorial.firm_month(later) == 1 and tutorial.first_december_turn(later) == 71
    june = replace(state, turn=65, modes=ModesState(GameMode(start_turn=65)))
    assert tutorial.first_december_turn(june) == 71  # founded in June 2010


def test_the_tutorial_ticks_its_steps_from_what_the_player_can_see(
    data: GameData, balance: Balance
) -> None:
    from ptk.sim.modes import tutorial

    steps = {s.key: s for s in data.tutorial.steps}
    assert [s.key for s in data.tutorial.steps] == [
        "welcome",
        "first_hire",
        "first_matter",
        "first_bill",
        "first_pitch",
        "first_december",
    ]
    state = _new(data, balance)
    views = tutorial.progress(data.tutorial, state, (), ())
    assert not any(v.done for v in views)
    assert tutorial.current(views) is not None and tutorial.current(views).step.key == "welcome"  # type: ignore[union-attr]
    assert tutorial.step_done(steps["first_matter"], state, {"assign_to_matter"})
    assert tutorial.step_done(steps["first_pitch"], state, {"pitch_rfp"})
    assert not tutorial.step_done(steps["first_pitch"], state, {"lay_off"})
    month2 = replace(state, turn=1)
    assert tutorial.step_done(steps["welcome"], month2, ())
    assert not tutorial.step_done(steps["first_december"], replace(state, turn=11), ())
    assert tutorial.step_done(steps["first_december"], replace(state, turn=12), ())
    done = tutorial.progress(data.tutorial, state, (), ("welcome",))
    assert done[0].done and tutorial.current(done).step.key == "first_hire"  # type: ignore[union-attr]
