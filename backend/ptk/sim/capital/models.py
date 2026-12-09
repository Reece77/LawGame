"""Frozen outside-capital models (ADR PT-0026). Never mutate.

An `Entity` is a company a firm forms where its rules allow (dossier Part A): an ABS of the
firm's offices admitted in one bar (`abs`; London's, Phoenix's), the whole firm as a company
(`company`; where its home bar allows), or a management-services company that owns none of the
legal practice (`mso`). Its share register is a tuple of holdings: the partnership's (`firm`),
shareholder-employees' (`person`), investors' (`investor`) and the public's (`public`).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Final, Literal

type Route = Literal["abs", "company", "mso"]
type EntityStatus = Literal["licensing", "active", "unwound"]
type HolderKind = Literal["firm", "person", "investor", "public"]

# Each holding kind's sort rank: the firm, people, investors, the public.
_RANK: Final[dict[str, int]] = {"firm": 0, "person": 1, "investor": 2, "public": 3}
HISTORY_MONTHS: Final = 24  # tunable-exempt: months of results an entity keeps (two years)


@dataclass(frozen=True, slots=True)
class Holding:
    kind: HolderKind
    holder_id: int  # a person's or investor's id; 0 for the firm and the public
    shares: int


@dataclass(frozen=True, slots=True)
class Entity:
    id: int
    firm_id: int
    route: Route
    bar: str  # the bar (bar_rules.yaml key) whose ownership rule allowed it
    jurisdiction: str  # its jurisdictions.yaml key (the corporation tax's)
    proposed_turn: int
    effective_turn: int  # licensed from this turn
    status: EntityStatus = "licensing"
    holdings: tuple[Holding, ...] = ()  # by (kind rank, holder id)
    salaries: tuple[tuple[int, int], ...] = ()  # (person id, cents a month), company only
    revenue: tuple[int, ...] = ()  # monthly fees of the offices it holds, the last 24
    profit: tuple[int, ...] = ()  # monthly profit after local tax, the last 24
    # (person id, salary paid to date, dividends paid to date), company only: the founder's
    # book posts the difference from what it has seen (ADR PT-0026 5)
    paid: tuple[tuple[int, int, int], ...] = ()
    outside_dividends_cents: int = 0  # paid to investors and the public to date
    # refreshed each month from the data (the hook reads them without it): the cities whose
    # offices it holds (abs), and its corporation tax rate (bp; ADR PT-0026 4)
    cities: tuple[str, ...] = ()
    tax_bp: int = 0
    # a company's leaver terms, fixed at conversion: share capital in cents at conversion and
    # the buy-back rates (bp of nominal) for good and bad leavers
    nominal_cents: int = 0
    good_leaver_bp: int = 0
    bad_leaver_bp: int = 0
    # at conversion, for the founder's own book: (person id, current account paid out in cash,
    # overdraft set against their shares)
    converted: tuple[tuple[int, int, int], ...] = ()
    bought_back: tuple[tuple[int, int], ...] = ()  # (person id, cents paid for their shares)
    income_tax_bp: int = 0  # the founder's tax on salary and dividends (refreshed monthly)

    @property
    def total_shares(self) -> int:
        return sum(h.shares for h in self.holdings)

    def held(self, kind: HolderKind, holder_id: int = 0) -> int:
        return sum(h.shares for h in self.holdings if h.kind == kind and h.holder_id == holder_id)

    def held_by(self, kind: HolderKind) -> int:
        return sum(h.shares for h in self.holdings if h.kind == kind)

    @property
    def outside_shares(self) -> int:
        return self.held_by("investor") + self.held_by("public")

    @property
    def outside_bp(self) -> int:
        total = self.total_shares
        return self.outside_shares * 10_000 // total if total else 0

    @property
    def active(self) -> bool:
        return self.status == "active"

    def salary(self, person_id: int) -> int:
        return next((c for p, c in self.salaries if p == person_id), 0)

    def paid_to(self, person_id: int) -> tuple[int, int]:
        return next(((s, d) for p, s, d in self.paid if p == person_id), (0, 0))


def with_holding(entity: Entity, h: Holding) -> Entity:
    rest = [x for x in entity.holdings if (x.kind, x.holder_id) != (h.kind, h.holder_id)]
    if h.shares:
        rest.append(h)
    return replace(entity, holdings=tuple(sorted(rest, key=lambda x: (_RANK[x.kind], x.holder_id))))


def add_shares(entity: Entity, kind: HolderKind, holder_id: int, shares: int) -> Entity:
    return with_holding(entity, Holding(kind, holder_id, entity.held(kind, holder_id) + shares))


def with_paid(entity: Entity, person_id: int, salary: int, dividend: int) -> Entity:
    s, d = entity.paid_to(person_id)
    rest = [x for x in entity.paid if x[0] != person_id]
    return replace(entity, paid=tuple(sorted([*rest, (person_id, s + salary, d + dividend)])))


def with_month(entity: Entity, revenue: int, profit: int) -> Entity:
    return replace(
        entity,
        revenue=(*entity.revenue, revenue)[-HISTORY_MONTHS:],
        profit=(*entity.profit, profit)[-HISTORY_MONTHS:],
    )


@dataclass(frozen=True, slots=True)
class CapitalState:
    entities: tuple[Entity, ...] = ()  # by id
    next_id: int = 1

    def entity(self, entity_id: int) -> Entity | None:
        return next((e for e in self.entities if e.id == entity_id), None)

    def of_firm(self, firm_id: int) -> tuple[Entity, ...]:
        return tuple(e for e in self.entities if e.firm_id == firm_id and e.status != "unwound")

    def company(self, firm_id: int) -> Entity | None:
        """The firm itself as an active company, if it converted whole."""
        return next((e for e in self.of_firm(firm_id) if e.route == "company" and e.active), None)


EMPTY_CAPITAL: Final = CapitalState()


def with_entity(cs: CapitalState, e: Entity) -> CapitalState:
    rest = [x for x in cs.entities if x.id != e.id]
    return replace(cs, entities=tuple(sorted([*rest, e], key=lambda x: x.id)))
