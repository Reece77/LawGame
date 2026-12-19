"""PT-M30c: the long save `pt-2034`, a firm played for thirty years, for the screens' speed check
and the e2e that opens every screen with a December 2034 save (docs/tasks/PT-M30c).

Built, not hand-written: the balance runner's `steady` strategy (PT-M7, `ptk.balance`) plays a
new biglaw spin-out over the pure sim from January 2005 to December 2034 (critical events take
their first choice, events are written with the mock adapter), as the nightly's `steady-30y`
run does. Unlike the other practice saves, every month's inbox items, turn log, snapshot and
client and personal books are kept, so the save holds thirty years of history as a played save
does. Deterministic: the same data give the same save. Outside the sim (it writes a file); it
changes no rule and no result.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Final

from simcore.kernel.calendar import ym_to_turn

from ptk.balance.game import BANK_WARNINGS, PLAYER, Game, start_game
from ptk.db import core
from ptk.db.billing_io import write_client_book
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.founder_io import write_personal_book
from ptk.db.models import TurnSnapshotRow
from ptk.db.saves import save_path
from ptk.db.state_io import insert_new, write_billing, write_log
from ptk.events.service import write_pending_events
from ptk.sim.billing.models import ClientBookEntry
from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.errors import SaveExistsError
from ptk.sim.founder.models import PersonalEntry
from ptk.sim.ledger import LedgerEntry
from ptk.sim.log import LogItem
from ptk.sim.snapshot import TurnSnapshot
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn

LONG_KEY: Final = "pt-2034"
LONG_LABEL: Final = "December 2034: a firm played for thirty years (the steady strategy)"
LONG_SEED: Final = 1  # tunable-exempt: a seed whose steady firm reaches about 160 lawyers
LONG_UNTIL: Final = (2034, 12)  # the campaign's last month, still to play


@dataclass(slots=True)
class _Recorded(Game):
    """A balance game that also keeps what a save keeps: every ledger entry, each month's log
    items and snapshot, and the client and personal books."""

    entries: list[LedgerEntry] = field(default_factory=list)
    log_items: list[LogItem] = field(default_factory=list)
    snapshots: list[TurnSnapshot] = field(default_factory=list)
    client_book: list[ClientBookEntry] = field(default_factory=list)
    personal_book: list[PersonalEntry] = field(default_factory=list)

    def _post(self, entries: Iterable[LedgerEntry]) -> None:
        made = list(entries)
        self.entries += made
        Game._post(self, made)

    def turn(self) -> None:
        """`Game.turn`, keeping the turn's result (as `saves.run_turn` writes it)."""
        started = time.perf_counter()
        result = advance_turn(
            self.state,
            Decisions(),
            RngFactory(self.state.save_meta.master_seed),
            self.balance,
            self.data,
            self.balances,
            answer_critical=True,
        )
        seconds = time.perf_counter() - started
        self._post(result.ledger_entries)
        self.log_items += result.log_items
        self.snapshots.append(result.snapshot)
        self.client_book += result.client_book
        self.personal_book += result.personal_book
        state = result.new_state
        if not state.ended:
            state = write_pending_events(state, self.cash, self._writer, self.balance, self.data)
        self.state = state
        self.logs = list(result.log_items)
        if any(i.kind in BANK_WARNINGS for i in self.logs if i.entity_id == PLAYER):
            self.warned_turn = result.snapshot.turn
        snap = next((f for f in result.snapshot.firms if f.firm_id == PLAYER), None)
        self._record(result.snapshot.turn, snap, seconds)
        self.month_entries = []
        self.seq = 0


def play_long(
    data: GameData, balance: Balance, until_ym: tuple[int, int] = LONG_UNTIL
) -> _Recorded:
    """The steady firm from January 2005 to the start of `until_ym` (December 2034), in memory."""
    from ptk.balance.report import PLAYABLE
    from ptk.balance.seats import fill_seats

    base = start_game(data, balance, LONG_SEED)
    game = _Recorded(base.data, base.balance, base.state, base.balances)
    game._associates = base._associates
    game.entries = list(_opening_entries(data, balance))
    script = PLAYABLE["steady-30y"]
    until = ym_to_turn(*until_ym, game.state.save_meta.start_ym)
    while game.state.turn < until and not game.state.ended:
        fill_seats(game)
        script(game)
        game.turn()
    return game


def _opening_entries(data: GameData, balance: Balance) -> tuple[LedgerEntry, ...]:
    """The new game's own entries (partners' capital paid in), as `start_game` applied them."""
    from ptk.sim.setup import new_game

    made = new_game(
        name="balance",
        firm_name="Balance LLP",
        master_seed=LONG_SEED,
        scenario_id="biglaw_spinout",
        difficulty="standard",
        data=data,
        balance=balance,
    )
    return made.ledger_entries


_PLAYED: dict[tuple[int, ...], _Recorded] = {}


def create_long_save(
    save_dir: Path,
    data: GameData,
    balance: Balance,
    slug: str | None = None,
    until_ym: tuple[int, int] = LONG_UNTIL,
) -> Path:
    """Write `pt-2034` as a new save (refused if the slug exists). Played once per process."""
    name = slug or LONG_KEY
    path = save_path(save_dir, name)
    if path.exists():
        raise SaveExistsError(f"a save named {name!r} already exists")
    key = (id(data), id(balance), *until_ym)
    if key not in _PLAYED:
        _PLAYED[key] = play_long(data, balance, until_ym)
    game = _PLAYED[key]
    state = game.state
    state = replace(state, save_meta=replace(state.save_meta, name=name))
    save_dir.mkdir(parents=True, exist_ok=True)
    core.upgrade_new(path)
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        insert_new(session, state, tuple(game.entries))
        write_billing(session, state.billing)
        write_client_book(session, tuple(game.client_book))
        write_personal_book(session, tuple(game.personal_book))
        write_log(session, state, tuple(game.log_items), data.inbox_templates)
        session.add_all(
            TurnSnapshotRow(turn=s.turn, firm_id=f.firm_id, kpis_json=json.dumps(f.kpis()))
            for s in game.snapshots
            for f in s.firms
        )
    return path
