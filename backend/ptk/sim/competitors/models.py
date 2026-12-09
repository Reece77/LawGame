"""PT-M25's sub-state (ADR PT-0027): audit relationships, competitors' panel seats, panel status,
outsourcing and the firm's own centre. Empty while PT-M25's data is empty."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from ptk.sim.matters.models import MarketState, Matter

COMPETITOR_PREFIX: Final = "c:"  # tunable-exempt: a competitor's key in an RFP's contenders


def open_or_closed(market: MarketState, matter_id: int) -> Matter:
    """The matter (open or closed): one PT-M25 holds a record of always exists."""
    matter = market.matter(matter_id)
    if matter is None:
        raise KeyError(f"no matter {matter_id}")
    return matter


def competitor_key(arm: str) -> str:
    return f"{COMPETITOR_PREFIX}{arm}"


def is_competitor(key: str) -> bool:
    return key.startswith(COMPETITOR_PREFIX)


@dataclass(frozen=True, slots=True)
class Audit:
    """The Big Four arm whose network audits the client (client data, drawn once)."""

    client_id: int
    arm: str  # "" for a client no Big Four network audits


@dataclass(frozen=True, slots=True)
class Seat:
    """A Big Four arm on a client's panel."""

    client_id: int
    arm: str
    since_turn: int


@dataclass(frozen=True, slots=True)
class Centre:
    """The firm's own low-cost centre."""

    firm_id: int
    city: str
    decided_turn: int
    open_turn: int  # its first month of work
    capex_cents: int
    used_tenths: int = 0  # exposed hours it did last month, tenths
    closed_turn: int | None = None

    @property
    def is_open(self) -> bool:
        return self.closed_turn is None


@dataclass(frozen=True, slots=True)
class Outsourced:
    """A matter's exposed tasks sent to a provider (an ALSP or the firm's own centre)."""

    matter_id: int
    provider: str
    from_turn: int
    starts_turn: int  # the provider's first month of work (its lead time)
    tenths: int = 0  # exposed hours it did last month, tenths
    cost_cents: int = 0  # what it cost last month
    errors: int = 0  # quality failures so far


@dataclass(frozen=True, slots=True)
class Recovery:
    """A disbursement the client pays back next month."""

    firm_id: int
    due_turn: int
    cents: int
    full: bool = False  # the centre's fees: paid in full (else at outsourcing.recovery_bp)


@dataclass(frozen=True, slots=True)
class CompetitorsState:
    audits: tuple[Audit, ...] = ()  # by client id
    seats: tuple[Seat, ...] = ()  # by (client id, arm)
    panel_status: tuple[int, ...] = ()  # clients whose latest panel review the player won
    outsourced: tuple[Outsourced, ...] = ()  # by matter id
    centres: tuple[Centre, ...] = ()  # by firm id
    recoveries: tuple[Recovery, ...] = ()  # by (due turn, firm id)

    def auditor(self, client_id: int) -> str | None:
        return _audit_index(self.audits).get(client_id)

    def seats_of(self, client_id: int) -> tuple[str, ...]:
        return _seat_index(self.seats).get(client_id, ())

    def outsourcing(self, matter_id: int) -> Outsourced | None:
        return next((o for o in self.outsourced if o.matter_id == matter_id), None)

    def centre(self, firm_id: int) -> Centre | None:
        return next((c for c in self.centres if c.firm_id == firm_id and c.is_open), None)


EMPTY_COMPETITORS: Final = CompetitorsState()

# Indexes memoised on the tuples' identity (they are immutable): intake asks for every client
# and practice each month (T12).
_SEATS: list[tuple[tuple[Seat, ...], dict[int, tuple[str, ...]]]] = []
_AUDITS: list[tuple[tuple[Audit, ...], dict[int, str]]] = []


def _seat_index(seats: tuple[Seat, ...]) -> dict[int, tuple[str, ...]]:
    if _SEATS and _SEATS[0][0] is seats:
        return _SEATS[0][1]
    index: dict[int, list[str]] = {}
    for s in seats:
        index.setdefault(s.client_id, []).append(s.arm)
    out = {k: tuple(v) for k, v in index.items()}
    _SEATS[:] = [(seats, out)]
    return out


def _audit_index(audits: tuple[Audit, ...]) -> dict[int, str]:
    if _AUDITS and _AUDITS[0][0] is audits:
        return _AUDITS[0][1]
    out = {a.client_id: a.arm for a in audits}
    _AUDITS[:] = [(audits, out)]
    return out


def with_seats(
    cs: CompetitorsState, client_id: int, arms: tuple[str, ...], turn: int
) -> CompetitorsState:
    """The client's competitor seats become `arms` (kept seats keep their date)."""
    old = {s.arm: s for s in cs.seats if s.client_id == client_id}
    rest = [s for s in cs.seats if s.client_id != client_id]
    new = [old.get(a) or Seat(client_id, a, turn) for a in arms]
    return replace(cs, seats=tuple(sorted([*rest, *new], key=lambda s: (s.client_id, s.arm))))
