"""Save files: create, list, open, and play a turn in one transaction (ADR-0004)."""

from __future__ import annotations

import gc
import json
import re
import secrets
import sqlite3
import threading
from collections import OrderedDict
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from simcore.kernel.calendar import format_turn, turn_to_ym
from simcore_llm.base import LLMAdapter
from sqlalchemy import func, select

from ptk.db import challenge_rankings, core, tutorial_io
from ptk.db.automation_io import write_area_decisions, write_automation
from ptk.db.billing_io import write_billing
from ptk.db.capital_io import write_capital
from ptk.db.careers_io import write_careers
from ptk.db.cases_io import write_cases
from ptk.db.challenge_rankings import ChallengeRow
from ptk.db.competitors_io import write_competitors
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.events_io import add_text_requests, write_events, write_pending
from ptk.db.finance_io import write_finance
from ptk.db.founder_io import write_founder_life
from ptk.db.geo_io import write_geo
from ptk.db.leadership_io import write_leadership, write_seat_decisions
from ptk.db.market_io import write_market
from ptk.db.mergers_io import write_mergers
from ptk.db.models import DecisionLogRow, FirmRow, SaveMetaRow, TurnSnapshotRow
from ptk.db.org_io import write_delegate_actions, write_org
from ptk.db.partnership_io import write_partnership
from ptk.db.risk_io import write_risk
from ptk.db.rivals_io import write_panels, write_rival_moves, write_rivals
from ptk.db.standing_io import write_standing
from ptk.db.state_io import (
    META_ID,
    insert_new,
    ledger_balances,
    load_state,
    write_entries,
    write_firms,
    write_log,
    write_people,
    write_turn,
)
from ptk.db.talks_io import write_talks
from ptk.db.tech_io import write_tech
from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.errors import InvalidSaveNameError, SaveExistsError, SaveNotFoundError
from ptk.sim.family.setup import FamilySpec
from ptk.sim.founding import FounderSpec
from ptk.sim.ledger import BalanceKey
from ptk.sim.modes.world import ModeSpec, start_game
from ptk.sim.player_actions import Action, action_payload, apply_action
from ptk.sim.recruitment.actions import Outcome
from ptk.sim.state import GameState
from ptk.sim.streams import MAX_SEED, RngFactory
from ptk.sim.turn import TurnResult, advance_turn

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,62}$")


@dataclass(frozen=True, slots=True)
class SaveSummary:
    slug: str
    name: str
    firm_name: str
    turn: int
    date_label: str
    game_state: str


def save_path(save_dir: Path, slug: str) -> Path:
    if not _SLUG_RE.match(slug):
        raise InvalidSaveNameError(
            f"save names use lower-case letters, digits and hyphens, got {slug!r}"
        )
    return save_dir / f"{slug}{core.SAVE_SUFFIX}"


def create_save(
    save_dir: Path,
    slug: str,
    *,
    firm_name: str,
    scenario_id: str,
    difficulty: str,
    data: GameData,
    balance: Balance,
    seed: int | None = None,
    founder: FounderSpec | None = None,
    real_people: bool | None = None,
    family: FamilySpec | None = None,
    challenge: str | None = None,
    tutorial: bool = False,
) -> GameState:
    """A new save. PT-M29: a later start plays the world to its founding month first
    (ADR PT-0030), `challenge` plays the game under a challenge (`ptk.sim.modes`), and
    `tutorial` turns the tutorial on (a row outside the game's state)."""
    path = save_path(save_dir, slug)
    if path.exists():
        raise SaveExistsError(f"a save named {slug!r} already exists")
    master_seed = secrets.randbelow(MAX_SEED + 1) if seed is None else seed
    game = start_game(
        name=slug,
        firm_name=firm_name,
        master_seed=master_seed,
        spec=ModeSpec(scenario_id=scenario_id, challenge=challenge),
        difficulty=difficulty,
        data=data,
        balance=balance,
        founder=founder,
        real_people=real_people,
        family=family,
    )
    save_dir.mkdir(parents=True, exist_ok=True)
    core.upgrade_new(path)
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        insert_new(session, game.state, game.ledger_entries)
        if tutorial:  # PT-M29: the save-level row only; the game is the same either way
            tutorial_io.write_tutorial(session, tutorial_io.Tutorial(on=True))
    return game.state


def open_save(save_dir: Path, slug: str) -> Path:
    path = save_path(save_dir, slug)
    if not path.is_file():
        raise SaveNotFoundError(f"no save named {slug!r}")
    core.wait(path)
    core.ensure_current(path)
    return path


# PT-M30c sub-task 5: a December 2034 save loads its state in about 4 s (some 10,000 people and
# their reveal records), and every screen's requests read it. Read-only callers share the last
# state read, for as long as nothing has been committed to the save since: SQLite's
# `PRAGMA data_version`, asked on a connection that never writes, changes whenever any other
# connection (in this process or another) commits, and the file's identity and size and time
# cover a file replaced from outside SQLite (a restored backup). The state is immutable; the
# balances are copied. Writers (turns, actions) still load inside their own transaction.
_CACHE_SIZE = 4  # saves whose last state is kept (a few open games in one API process)
_cache_lock = threading.Lock()
_watchers: dict[Path, tuple[tuple[int, int], sqlite3.Connection]] = {}
_cached: OrderedDict[Path, tuple[tuple[int, ...], GameState, dict[BalanceKey, int]]] = OrderedDict()


def _stamp(path: Path) -> tuple[int, ...]:
    """What changes whenever the save's contents may have (called under the lock)."""
    stat = path.stat()
    ident = (stat.st_dev, stat.st_ino)
    watcher = _watchers.get(path)
    if watcher is None or watcher[0] != ident:
        if watcher is not None:
            watcher[1].close()
        conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        watcher = (ident, conn)
        _watchers[path] = watcher
    version = int(watcher[1].execute("PRAGMA data_version").fetchone()[0])
    return (*ident, stat.st_size, stat.st_mtime_ns, version)


def forget_cached(path: Path | None = None) -> None:
    """Drop the shared state (all saves when `path` is None): tests that rewrite a file."""
    with _cache_lock:
        for key in [path] if path is not None else list(_watchers):
            _cached.pop(key, None)
            watcher = _watchers.pop(key, None)
            if watcher is not None:
                watcher[1].close()


def read_state(path: Path) -> tuple[GameState, dict[BalanceKey, int]]:
    key = path.resolve()
    with _cache_lock:
        stamp = _stamp(key)
        hit = _cached.get(key)
        if hit is not None and hit[0] == stamp:
            _cached.move_to_end(key)
            return hit[1], dict(hit[2])
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session:
        state, balances = load_state(session), ledger_balances(session)
    kept = False
    with _cache_lock:
        # kept only if nothing was committed while it loaded (else the next read loads again)
        if _stamp(key) == stamp:
            kept = True
            _cached[key] = (stamp, state, dict(balances))
            _cached.move_to_end(key)
            while len(_cached) > _CACHE_SIZE:
                old, _ = _cached.popitem(last=False)
                old_watcher = _watchers.pop(old, None)
                if old_watcher is not None:
                    old_watcher[1].close()
    if kept:
        _settle_collector()
    return state, balances


# PT-M30c: a cached December 2034 state is some 1.7 million objects, and every full pass of
# Python's cyclic garbage collector walked them all (0.4-0.6 s locally, 2.7 s once on a CI
# runner), stalling whichever request it landed in. The cached state is immutable, so after
# each new state is cached the collector clears what it can (the replaced states included)
# and then freezes what is left, which it no longer scans. Frozen objects are still freed by
# reference counting. It changes no result, only when memory is scanned.
#
# PT-M30e: every new state unfroze and rescanned every cached save, so a click in a small firm
# waited for the 2034 saves beside it (0.7 s with one, against 0.15 s; seconds on CI with
# several). Each new state now scans only what is not frozen yet. Unreachable cycles among the
# frozen objects wait for the next full pass, once they have grown by half since the last.
_collector_guard = threading.Lock()
_FULL_PASS_GROWTH = 1.5  # frozen objects, over the fewest since the last full pass
_frozen_low = 0


def _settle_collector() -> None:
    global _frozen_low
    with _collector_guard:
        gc.collect()
        gc.freeze()
        frozen = gc.get_freeze_count()
        if frozen > _FULL_PASS_GROWTH * _frozen_low:
            gc.unfreeze()
            gc.collect()
            gc.freeze()
            _frozen_low = gc.get_freeze_count()
        else:
            _frozen_low = min(_frozen_low, frozen)


# PT-M30c: one writer at a time per save, process-wide. A turn and an action, or two actions,
# each read the whole state inside their own transaction; run together, the second one's
# upgrade to a write met SQLite's "database is locked" (a stale snapshot is not waited for).
# With read_state cached, a second request reached its write soon enough to meet the first
# (m24's e2e posts lobbies while the previous answer is still writing). The second writer
# now waits for the first and then reads what it wrote.
_writer_guard = threading.Lock()
_writers: dict[Path, threading.Lock] = {}


@contextmanager
def writing(path: Path) -> Iterator[None]:
    """Hold the save's write lock for a turn or an action (blocking)."""
    key = path.resolve()
    with _writer_guard:
        lock = _writers.setdefault(key, threading.Lock())
    with lock:
        yield


def run_turn(
    path: Path,
    balance: Balance,
    data: GameData,
    *,
    answer_critical: bool = False,
    adapter: LLMAdapter | None = None,
) -> TurnResult:
    """Play one month (`_run_turn`) holding the save's write lock."""
    with writing(path):
        return _run_turn(path, balance, data, answer_critical=answer_critical, adapter=adapter)


def _run_turn(
    path: Path,
    balance: Balance,
    data: GameData,
    *,
    answer_critical: bool = False,
    adapter: LLMAdapter | None = None,
) -> TurnResult:
    """Play one month: load, advance, write everything in one transaction (ADR-0004 4).
    Then the event service writes next month's events and this month's texts in a
    transaction of its own (PT-M6); events still pending from an earlier run are written
    first. `answer_critical`: scripts and the golden seeds answer a written critical event
    with its first choice; the player's Continue is refused while one waits (spec 15)."""
    write_pending(path, balance, data, adapter=adapter)
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        state = load_state(session)
        result = advance_turn(
            state,
            Decisions(),
            RngFactory(state.save_meta.master_seed),
            balance,
            data,
            ledger_balances(session),
            answer_critical=answer_critical,
        )
        write_turn(
            session,
            result.new_state,
            result.ledger_entries,
            result.log_items,
            result.snapshot,
            data.inbox_templates,
            result.client_book,
            result.personal_book,
        )
        write_delegate_actions(session, state.turn, result.delegate_actions)
        write_rival_moves(session, state.turn, result.rival_moves)  # PT-M5
        write_seat_decisions(session, state.turn, result.seat_decisions)  # PT-M8
        write_area_decisions(session, state.turn, result.area_decisions)  # PT-M9
        add_text_requests(session, result.text_requests)
    write_pending(path, balance, data, adapter=adapter)
    _record_challenge(path, state, result.new_state, balance)  # PT-M29
    tutorial_io.tick(path, result.new_state, data)  # PT-M29: outside the turn's transaction
    if result.new_state.turn % balance.backups.every_turns == 0:
        core.periodic_backup_in_background(
            path, result.new_state.turn, balance.backups.keep_periodic
        )
    return result


def _record_challenge(path: Path, before: GameState, after: GameState, balance: Balance) -> None:
    """PT-M29 sub-task 4: a challenge judged this month adds its row to the save directory's
    rankings (`rankings.json`, outside the save and its transaction: it never changes a
    result)."""
    mode, was = after.modes.mode, before.modes.mode
    if mode is None or mode.challenge is None or mode.result is None or mode.result_turn is None:
        return
    if was is not None and was.result is not None:
        return
    year, month = turn_to_ym(mode.result_turn, after.save_meta.start_ym)
    row = ChallengeRow(
        save=core.slug_of(path),
        firm_name=after.player.name,
        challenge=mode.challenge,
        start=after.save_meta.scenario_id,
        difficulty=after.save_meta.difficulty,
        result=mode.result,
        year=year,
        month=month,
        score=mode.score,
    )
    challenge_rankings.record(path.parent, row, balance.challenges.rankings_kept)


def run_action(path: Path, action: Action, balance: Balance, data: GameData) -> Outcome:
    """Apply one player action (`_run_action`) holding the save's write lock."""
    with writing(path):
        return _run_action(path, action, balance, data)


def _run_action(path: Path, action: Action, balance: Balance, data: GameData) -> Outcome:
    """Apply one player action in its own short transaction (ADR-0014): load, apply, persist,
    append a decision_log row with the next seq of the turn. A domain error writes nothing."""
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        state = load_state(session)
        last = session.scalar(
            select(func.max(DecisionLogRow.seq)).where(DecisionLogRow.turn == state.turn)
        )
        seq = (last or 0) + 1
        outcome = apply_action(
            state,
            action,
            seq=seq,
            rng=RngFactory(state.save_meta.master_seed),
            balance=balance,
            data=data,
            ledger_balances=ledger_balances(session),
        )
        write_entries(session, outcome.entries)
        write_log(session, outcome.state, outcome.log, data.inbox_templates)
        write_firms(session, outcome.state)
        write_people(session, outcome.state)
        write_market(session, outcome.state.market, append_hours=False)
        write_events(session, outcome.state.events)
        write_billing(session, outcome.state.billing)
        write_rivals(session, outcome.state.rivals)  # PT-M5
        write_panels(session, outcome.state.market)
        write_partnership(session, outcome.state.partnership)
        write_org(session, outcome.state)  # PT-M8: a group leader's seat is the unit's leader
        write_leadership(session, outcome.state.leadership)  # PT-M8
        write_automation(session, outcome.state.automation)  # PT-M9
        write_geo(session, outcome.state.geo)  # PT-M11
        write_mergers(session, outcome.state.mergers)  # PT-M13
        write_capital(session, outcome.state.capital)  # PT-M24
        write_competitors(session, outcome.state.competitors)  # PT-M25
        write_finance(session, outcome.state.finance)  # PT-M26
        write_talks(session, outcome.state.talks)  # PT-M28
        write_careers(session, outcome.state.careers)  # PT-M30
        write_cases(session, outcome.state.cases)  # PT-M30a
        write_founder_life(session, outcome.state.founder_life, outcome.state.family)  # PT-M17
        write_standing(session, outcome.state.standing)  # PT-M16: the press, the submission
        write_tech(session, outcome.state.tech)  # PT-M14
        write_risk(session, outcome.state.risk)  # PT-M15
        session.add(
            DecisionLogRow(
                turn=state.turn,
                seq=seq,
                source="player",
                payload_json=json.dumps(action_payload(action), sort_keys=True),
            )
        )
    tutorial_io.tick(path, outcome.state, data)  # PT-M29: outside the action's transaction
    return outcome


def list_saves(save_dir: Path) -> list[SaveSummary]:
    out: list[SaveSummary] = []
    if not save_dir.is_dir():
        return out
    for path in sorted(save_dir.glob(f"*{core.SAVE_SUFFIX}")):
        sessions = make_sessionmaker(shared_engine(path))
        with sessions() as session:
            meta = session.get(SaveMetaRow, META_ID)
            firm = session.scalars(select(FirmRow).where(FirmRow.is_player)).first()
            if meta is None or firm is None:
                continue
            start = (meta.start_year, meta.start_month)
            out.append(
                SaveSummary(
                    slug=core.slug_of(path),
                    name=meta.name,
                    firm_name=firm.name,
                    turn=meta.current_turn,
                    date_label=format_turn(meta.current_turn, start),
                    game_state=meta.game_state,
                )
            )
    return out


def snapshots(path: Path, firm_id: int) -> list[tuple[int, dict[str, object]]]:
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session:
        rows = session.scalars(
            select(TurnSnapshotRow)
            .where(TurnSnapshotRow.firm_id == firm_id)
            .order_by(TurnSnapshotRow.turn)
        )
        return [(r.turn, json.loads(r.kpis_json)) for r in rows]
