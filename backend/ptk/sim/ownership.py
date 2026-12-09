"""Ownership hooks (ADR PT-0026; PT-M24, the product manager's decisions of 2026-12-08).

The partnership, flight, local tax, the founder's own book and the partners' votes were built
for a firm the partners own. Outside capital (`ptk.sim.capital`) changes each of them, through
the extension points here. Each point's default is inert: while no firm converts, every result
is exactly what it was (golden snapshots and the state cache unchanged; a test checks it).

1. **Financing** (phase 7, `ptk.sim.partnership.books.financing_month`): `financing_skips`
   names the steps a company no longer runs (`capital` instalments, `draws`, the `true_up`,
   the December `allocation`); `year_end_entries` are posted in December before the year's
   profit is read, so an outside holder's share (an expense-type account) comes out of the
   partners' pool.
2. **Flight** (`ptk.sim.partnership.flight`): `leave_multiplier` scales a partner's monthly
   chance to leave (0 while locked in), `retention_cents` adds what a partner forfeits by
   leaving (unvested shares, an unearned earn-out) to the firm's side of a stay decision, and
   `on_departure` settles a leaver's shares under good-leaver and bad-leaver terms.
3. **Tax by entity type** (`ptk.sim.geo.consolidation.local_tax_entries`): `tax_bp` may
   replace an office's jurisdiction rate (a company pays corporation tax; a partnership is
   transparent).
4. **The founder's book** (`ptk.sim.founder.phase.financing`): `mirror_account` may hide a
   player's partnership account from the mirror (a shareholder-employee has no draws, capital
   or allocation; the loan still runs), and `personal_month` posts salary, dividends and
   shares to a player's own book after it.
5. **Votes** (`ptk.sim.partnership.governance` and `effects`): kinds other than the
   partnership's own are registered with `register_vote_kind` (threshold, utility, title,
   effect); `veto` lets a holder with a veto (an investor's seat) block a passed vote.

The hook is a single object (`hook()`); `ptk.sim.capital` installs its own with `set_hook` at
import. Nothing here draws randomness or reads anything but its arguments.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from ptk.sim.founder.models import PersonalBook, PersonalEntry
    from ptk.sim.geo.jurisdictions import JurisdictionDef
    from ptk.sim.geo.models import Office
    from ptk.sim.interfaces import PartnerAccountView
    from ptk.sim.ledger import LedgerBalances, LedgerEntry
    from ptk.sim.log import LogItem
    from ptk.sim.partnership.models import FirmPartnership, Partner, Vote
    from ptk.sim.state import GameState

# Phase 7's steps a company may skip (`financing_skips`).
FINANCING_STEPS: Final = frozenset({"capital", "draws", "true_up", "allocation"})
NONE: Final[frozenset[str]] = frozenset()


class OwnershipHook:
    """The inert hook: a partnership owned by its partners. `ptk.sim.capital` subclasses it."""

    # 1. financing
    def financing_skips(self, state: GameState, firm_id: int) -> frozenset[str]:
        return NONE

    def year_end_entries(
        self, state: GameState, firm_id: int, balances: LedgerBalances
    ) -> tuple[LedgerEntry, ...]:
        return ()

    # 2. flight
    def leave_multiplier(self, state: GameState, person_id: int) -> float:
        return 1.0

    def retention_cents(self, state: GameState, person_id: int) -> int:
        return 0

    def on_departure(
        self, state: GameState, firm_id: int, person_id: int, reason: str
    ) -> tuple[GameState, tuple[LedgerEntry, ...]]:
        return state, ()

    # 3. tax
    def tax_bp(
        self,
        state: GameState,
        office: Office,
        jurisdiction: JurisdictionDef,
        ym: tuple[int, int],
        default_bp: int,
    ) -> int:
        return default_bp

    # 4. the founder's book
    def mirror_account(
        self, state: GameState, firm_id: int, person_id: int, account: PartnerAccountView | None
    ) -> PartnerAccountView | None:
        return account

    def personal_month(
        self, state: GameState, book: PersonalBook
    ) -> tuple[PersonalBook, tuple[PersonalEntry, ...]]:
        return book, ()

    # 5. votes
    def veto(self, state: GameState, vote: Vote) -> str | None:
        """A reason a passed vote is vetoed (it fails), or None."""
        return None


_DEFAULT: Final = OwnershipHook()
_hook: list[OwnershipHook] = [_DEFAULT]


def hook() -> OwnershipHook:
    return _hook[0]


def set_hook(h: OwnershipHook | None) -> None:
    """Install `h` (None: the inert default)."""
    _hook[0] = h if h is not None else _DEFAULT


# --- 5. registered vote kinds ------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class VoteKindSpec:
    """A vote kind another system owns. `threshold(fp, params)` is the share of weight (bp)
    needed; `utility(state, fp, vote, partner)` a voter's utility before noise (engine-only);
    `title(state, vote)` its inbox title; `effect(state, vote)` applies a passed vote."""

    threshold: Callable[[FirmPartnership, Mapping[str, Any]], int]
    utility: Callable[[GameState, FirmPartnership, Vote, Partner], float]
    title: Callable[[GameState, Vote], str]
    effect: Callable[[GameState, Vote], tuple[GameState, list[LedgerEntry], list[LogItem]]]


_KINDS: dict[str, VoteKindSpec] = {}
VOTE_KINDS: Final[Mapping[str, VoteKindSpec]] = MappingProxyType(_KINDS)
BUILT_IN_KINDS: Final = frozenset(
    {"admission", "terms", "capital_call", "deequity", "election", "merger"}
)


def register_vote_kind(kind: str, spec: VoteKindSpec) -> None:
    if kind in BUILT_IN_KINDS:
        raise ValueError(f"vote kind {kind!r} is the partnership's own")
    _KINDS[kind] = spec


def vote_kind(kind: str) -> VoteKindSpec | None:
    return _KINDS.get(kind)
