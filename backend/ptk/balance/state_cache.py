"""The state cache (PT-M7; TST M30's long state-cache check, ported): three scripted strategies
on seeds 1-3 for v1's 132 months (January 2005 to December 2015), the engine in memory
(`ptk.balance.game`), the full state and the ledger balances hashed after every month.
`tests/fixtures/state_hashes.json` holds the recorded hashes (`--update-state-cache`); the
nightly test compares a run with them month by month and names the first month that differs.
A speed-up never changes a result; an intentional change of results re-records it, with the
reason in CHANGELOG.md (CLAUDE.md section 8, as golden snapshots).

Ported from backend/tst/balance/m30.py @ 121d318a (Tech Startup Tycoon); changed: Partner
Track's strategies (steady, pyramid, boutique), 132 turns, its data loader and fixture path; the
Digester, `month_digest`, `first_difference` and the fixture format as TST's.

The digest is canonical: dataclasses by their compared fields in order, tuples and lists in
order (their order is the engine's iteration order, so it is part of the result), sets and
mappings sorted (their order is not). Floats are hashed exactly (`repr`), so the fixture is
recorded and checked on Linux (CI); libm's last bits can differ on another platform.

Immutable sub-objects are shared between one month's state and the next, so their digests are
memoised by identity for the month after (`Digester`): hashing a late state then costs what
changed, not the whole state.
"""

from __future__ import annotations

import dataclasses
import enum
import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from typing import Final

from ptk.balance.game import Game, start_game
from ptk.balance.report import SCENARIO
from ptk.balance.seats import fill_seats
from ptk.loader import load_balance, load_game_data
from ptk.sim.data_models import Balance, GameData

SEEDS: Final = (1, 2, 3)
# Growth with delegates and practice groups, high leverage with income partners, and a small
# premium firm: between them every system v1's turn runs.
STRATEGIES: Final = ("steady", "pyramid", "boutique")
TURNS: Final = 132  # January 2005 to December 2015
DATA: Final = Path(__file__).resolve().parents[2] / "data"
HASH_FILE: Final = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "state_hashes.json"
HEX: Final = 16  # characters of each month's sha256 kept in the fixture

type Hashes = dict[str, list[str]]  # "strategy/seed" -> one hex digest per month played


@cache
def loaded() -> tuple[GameData, Balance]:
    return load_game_data(DATA), load_balance(DATA)


_FIELDS: dict[type, tuple[str, ...]] = {}

# PT-M19b (Reece, 2026-11-28): classes lifted into sim-core, and PT's own state classes whose
# package was renamed so as not to shadow sim-core's (`org` is `firmorg`), are digested under
# the names they had when the fixture was recorded, so moving a class changes no hash while a
# change to any of its values or fields still does. One class to one recorded name; a test
# checks each side is unique, each class exists and no live ptk class has a recorded name.
LIFTED: Final[Mapping[str, str]] = {
    "simcore.org.seat_models.EntityLeadership": "ptk.sim.org.seat_models.FirmLeadership",
    "simcore.org.seat_models.LeadershipState": "ptk.sim.org.seat_models.LeadershipState",
    "simcore.org.seat_models.Pitch": "ptk.sim.org.seat_models.Pitch",
    "simcore.org.seat_models.SeatAuthority": "ptk.sim.org.seat_models.SeatAuthority",
    "simcore.org.seat_models.SeatDecision": "ptk.sim.org.seat_models.SeatDecision",
    "simcore.org.seat_models.SeatHolder": "ptk.sim.org.seat_models.SeatHolder",
    "simcore.events.models.ColleaguePair": "ptk.sim.events.models.ColleaguePair",
    "simcore.events.models.Effect": "ptk.sim.events.models.Effect",
    "simcore.events.models.EventChoice": "ptk.sim.events.models.EventChoice",
    "simcore.events.models.EventRequest": "ptk.sim.events.models.EventRequest",
    "simcore.events.models.EventsState": "ptk.sim.events.models.EventsState",
    "simcore.events.models.GameEvent": "ptk.sim.events.models.GameEvent",
    "simcore.events.models.Modifier": "ptk.sim.events.models.Modifier",
    "simcore.events.models.QueuedEvent": "ptk.sim.events.models.QueuedEvent",
    "simcore.events.models.Storyline": "ptk.sim.events.models.Storyline",
    "simcore.events.models.TextRequest": "ptk.sim.events.models.TextRequest",
    "simcore.org.models.HiringPlan": "ptk.sim.org.models.HiringPlan",
    "simcore.org.models.Membership": "ptk.sim.org.models.Membership",
    "simcore.org.models.MoraleNudge": "ptk.sim.org.models.MoraleNudge",
    "simcore.org.models.OrgPerson": "ptk.sim.org.models.OrgPerson",
    "simcore.org.models.OrgState": "ptk.sim.org.models.OrgState",
    "simcore.org.models.OrgUnit": "ptk.sim.org.models.OrgUnit",
    "simcore.org.models.PlanActivity": "ptk.sim.org.models.PlanActivity",
    "simcore.hiring.models.Candidate": "ptk.sim.hiring.models.Candidate",
    "simcore.hiring.models.Offer": "ptk.sim.hiring.models.Offer",
    "simcore.hiring.models.PayPolicy": "ptk.sim.hiring.models.PayPolicy",
    "simcore.hiring.models.PersonState": "ptk.sim.hiring.models.PersonState",
    "simcore.hiring.models.Search": "ptk.sim.hiring.models.Search",
    "simcore.people.models.Employment": "ptk.sim.people.models.Employment",
    "simcore.people.models.Familiarity": "ptk.sim.people.models.Familiarity",
    "simcore.people.models.HiddenTraits": "ptk.sim.people.models.HiddenTraits",
    "simcore.people.models.Person": "ptk.sim.people.models.Person",
    "simcore.people.models.Personality": "ptk.sim.people.models.Personality",
    "simcore.people.models.RevealRecord": "ptk.sim.people.models.RevealRecord",
    "simcore.people.models.RevealState": "ptk.sim.people.models.RevealState",
    "simcore.people.models.Skills": "ptk.sim.people.models.Skills",
    "simcore.people.models.WorkMonth": "ptk.sim.people.models.WorkMonth",
}
_LABELS: dict[type, bytes] = {}

# PT-M19d (ADR PT-0022 17): fields added after the fixture was recorded whose default means
# "the hook is not used". A field listed here is left out of its object's digest while it holds
# its default, and digested (after the recorded fields, by name) once it holds anything else, so
# a run that never uses a hook hashes exactly as recorded while any use of one changes the hash.
# A test checks each entry names a real field with a default.
DEFAULT_OMITTED: Final[Mapping[str, tuple[str, ...]]] = {
    "ptk.sim.geo.models.Office": ("jurisdiction",),
    "ptk.sim.matters.models.Matter": ("law", "advocate", "provider"),
    # PT-M24: hashed once a firm converts; PT-M25 (ADR PT-0027 1); PT-M26: once used
    # PT-M28 (ADR PT-0029): hashed once a conversation is held
    # PT-M30 (ADR PT-0031 1): careers, and a judge's origin, hashed once used
    # PT-M30a: case files, hashed once a case file opens
    "ptk.sim.state.GameState": (
        "capital",
        "competitors",
        "finance",
        "talks",
        "careers",
        "cases",
        "modes",
    ),  # PT-M29: modes
    "ptk.sim.matters.models.Judge": ("firm_id", "person_id"),
    "ptk.sim.billing.models.Engagement": ("portfolio_id",),  # PT-M26: hashed once in a deal
    # PT-M27 (work item 2): hashed once a rival takes outside capital (from 2026)
    "ptk.sim.rivals.models.RivalFirm": ("ownership", "capital_turn"),
}
_UNSET: Final = object()


def class_label(cls: type) -> bytes:
    """A dataclass's name in the digest: its recorded name if lifted, else module.qualname."""
    label = _LABELS.get(cls)
    if label is None:
        name = f"{cls.__module__}.{cls.__qualname__}"
        label = _LABELS[cls] = f"dc:{LIFTED.get(name, name)}".encode()
    return label


def _fields(cls: type) -> tuple[str, ...]:
    names = _FIELDS.get(cls)
    if names is None:
        omitted = set(DEFAULT_OMITTED.get(f"{cls.__module__}.{cls.__qualname__}", ()))
        names = tuple(
            f.name for f in dataclasses.fields(cls) if f.compare and f.name not in omitted
        )
        _FIELDS[cls] = names
    return names


_OMITTED: dict[type, tuple[tuple[str, object], ...]] = {}


def omitted_defaults(cls: type) -> tuple[tuple[str, object], ...]:
    """(name, default) of the class's DEFAULT_OMITTED fields, in their listed order."""
    out = _OMITTED.get(cls)
    if out is None:
        names = DEFAULT_OMITTED.get(f"{cls.__module__}.{cls.__qualname__}", ())
        by_name = {f.name: f for f in dataclasses.fields(cls)}
        out = _OMITTED[cls] = tuple((n, by_name[n].default) for n in names)
    return out


class Digester:
    """Canonical digests of engine values. Dataclass instances and tuples are memoised by
    identity, holding the object so its id cannot be reused; `next_month` keeps only what
    the last digest saw, so the memo never outgrows one state."""

    def __init__(self, skip: Mapping[type, frozenset[str]] | None = None) -> None:
        self._memo: dict[int, tuple[object, bytes]] = {}
        self._seen: dict[int, tuple[object, bytes]] = {}
        # M37: fields left out of the digest, by class (fields a later milestone added, to
        # compare a run with a fixture recorded before them: tst.balance.m37)
        self._skip = skip or {}

    def next_month(self) -> None:
        self._memo, self._seen = self._seen, {}

    def digest(self, value: object) -> bytes:
        key = id(value)
        hit = self._seen.get(key)
        if hit is not None and hit[0] is value:
            return hit[1]
        hit = self._memo.get(key)
        if hit is not None and hit[0] is value:
            self._seen[key] = hit
            return hit[1]
        out = hashlib.sha256(self._encode(value)).digest()
        if isinstance(value, tuple) or dataclasses.is_dataclass(value):
            self._seen[key] = (value, out)
        return out

    def _encode(self, value: object) -> bytes:
        if value is None or isinstance(value, bool | int | str):
            return f"{type(value).__name__}:{value!r}".encode()
        if isinstance(value, float):
            return f"float:{value!r}".encode()
        if isinstance(value, enum.Enum):
            return f"enum:{type(value).__name__}.{value.name}".encode()
        if dataclasses.is_dataclass(value) and not isinstance(value, type):
            cls = type(value)
            parts = [class_label(cls)]
            left_out = self._skip.get(cls, frozenset())
            parts += [
                self.digest(getattr(value, name)) for name in _fields(cls) if name not in left_out
            ]
            for name, default in omitted_defaults(cls):  # PT-M19d: only once used
                got = getattr(value, name, _UNSET)
                if got != default and name not in left_out:
                    parts.append(f"set:{name}".encode() + self.digest(got))
            return b"|".join(parts)
        if isinstance(value, tuple | list):
            return b"seq:" + b"".join(self.digest(v) for v in value)
        if isinstance(value, frozenset | set):
            return b"set:" + b"".join(sorted(self.digest(v) for v in value))
        if isinstance(value, Mapping):
            items = sorted(self.digest(k) + self.digest(v) for k, v in value.items())
            return b"map:" + b"".join(items)
        raise TypeError(f"no canonical digest for {type(value).__qualname__}")


def month_digest(digester: Digester, game: Game) -> str:
    """The digest of the game's full state and ledger balances after a month."""
    state = digester.digest(game.state)
    balances = digester.digest(game.balances)
    digester.next_month()
    return hashlib.sha256(state + balances).hexdigest()[:HEX]


def strategy(name: str) -> Callable[[Game], None]:
    from ptk.balance.strategies import PLAYABLE

    return PLAYABLE[name]


def run_hashes(job: tuple[str, int], turns: int = TURNS) -> list[str]:
    """One strategy's game on one seed: a digest after every month played."""
    name, seed = job
    data, balance = loaded()
    game = start_game(data, balance, seed, SCENARIO)
    script = strategy(name)
    digester = Digester()
    out: list[str] = []
    while game.state.turn < turns and not game.state.ended:
        if name != "do_nothing":
            fill_seats(game)  # PT-M8: as report.play
        script(game)
        game.turn()
        out.append(month_digest(digester, game))
    return out


def key(name: str, seed: int) -> str:
    return f"{name}/{seed}"


def jobs() -> list[tuple[str, int]]:
    return [(name, seed) for name in STRATEGIES for seed in SEEDS]


def all_hashes(workers: int = 1, turns: int = TURNS) -> Hashes:
    todo = jobs()
    if workers <= 1:
        return {key(*j): run_hashes(j, turns) for j in todo}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        runs = pool.map(run_hashes, todo, [turns] * len(todo))
        return {key(*j): r for j, r in zip(todo, runs, strict=True)}


def recorded() -> Hashes:
    out: Hashes = json.loads(HASH_FILE.read_text(encoding="utf-8"))
    return out


def write(hashes: Hashes) -> None:
    HASH_FILE.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(hashes, indent=0, sort_keys=True) + "\n"
    HASH_FILE.write_text(text, encoding="utf-8", newline="\n")


def first_difference(got: Sequence[str], want: Sequence[str]) -> str | None:
    """None when the runs are identical, else the first month that differs (turn 0 is
    January 2005: the n-th digest is the state after turn n-1)."""
    for turn, (g, w) in enumerate(zip(got, want, strict=False)):
        if g != w:
            return f"first differs after turn {turn}: {g} != {w}"
    if len(got) != len(want):
        return f"{len(got)} months played, {len(want)} recorded"
    return None
