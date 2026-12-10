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

from simcore.markets.quote import Quote
from simcore.markets.register import Holding as Holding

type Route = Literal["abs", "company", "mso"]
type EntityStatus = Literal["licensing", "active", "unwound"]
type HolderKind = Literal["firm", "person", "investor", "public"]
type OfferKind = Literal["stake", "take_private"]
type InvestorStatus = Literal["holding", "exited"]

# Each holding kind's sort rank: the firm, people, investors, the public.
_RANK: Final[dict[str, int]] = {"firm": 0, "person": 1, "investor": 2, "public": 3}
HISTORY_MONTHS: Final = 24  # tunable-exempt: months of results an entity keeps (two years)


RANKS: Final = ("firm", "person", "investor", "public")  # a register's holder kinds, in order
# (`Holding` is sim-core's: kind, holder id (a person's or investor's; 0 for the firm and the
# public), shares)


@dataclass(frozen=True, slots=True)
class Investor:
    """A private-equity house holding shares in an entity (ADR PT-0026 14). Its terms are fixed
    when it invests: board seats, a veto over mergers and further conversions, a margin it
    expects and the turn it plans to sell."""

    id: int
    entity_id: int
    name: str  # generated (data/capital.yaml); never a real house
    invested_turn: int
    paid_cents: int  # what it paid for its shares
    seats: int
    veto: bool
    margin_target_bp: int
    exit_turn: int
    status: InvestorStatus = "holding"
    below_target_months: int = 0  # consecutive months the entity's margin missed the target


@dataclass(frozen=True, slots=True)
class EarnOut:
    id: int
    entity_id: int
    person_id: int
    total_cents: int
    vested_cents: int
    start_turn: int
    months: int
    forfeited: bool = False

    @property
    def unvested_cents(self) -> int:
        return 0 if self.forfeited else self.total_cents - self.vested_cents


@dataclass(frozen=True, slots=True)
class DealOffer:
    """An offer waiting for the managing partner's answer: a stake by private equity, or a bid
    for every public share (a take-private). Shown with its terms; expires unanswered."""

    id: int
    entity_id: int
    kind: OfferKind
    name: str
    price_cents: int  # a share
    shares: int  # new shares (a stake) or the public's shares (a take-private)
    seats: int
    veto: bool
    margin_target_bp: int
    horizon_months: int
    made_turn: int
    expires_turn: int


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
    quote: Quote | None = None  # while listed (sim-core's: sentiment and value hidden)
    listed_turn: int | None = None
    delisted_turn: int | None = None
    lock_until_turn: int = 0  # holders who were partners may not sell before this turn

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


def with_investor(cs: CapitalState, i: Investor) -> CapitalState:
    rest = [x for x in cs.investors if x.id != i.id]
    return replace(cs, investors=tuple(sorted([*rest, i], key=lambda x: x.id)))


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
    investors: tuple[Investor, ...] = ()  # by id
    offers: tuple[DealOffer, ...] = ()  # by id, open only
    next_investor_id: int = 1
    next_offer_id: int = 1
    approved: tuple[tuple[str, int, int], ...] = ()  # passed deals for phase 1: (deal, id, float)
    earn_outs: tuple[EarnOut, ...] = ()  # by id
    next_earn_out_id: int = 1
    leave_bp: tuple[tuple[int, int], ...] = ()  # (firm id, bp) leave multipliers, monthly

    def entity(self, entity_id: int) -> Entity | None:
        return next((e for e in self.entities if e.id == entity_id), None)

    def of_firm(self, firm_id: int) -> tuple[Entity, ...]:
        return tuple(e for e in self.entities if e.firm_id == firm_id and e.status != "unwound")

    def company(self, firm_id: int) -> Entity | None:
        """The firm itself as an active company, if it converted whole."""
        return next((e for e in self.of_firm(firm_id) if e.route == "company" and e.active), None)

    def investors_in(self, entity_id: int) -> tuple[Investor, ...]:
        return tuple(
            i for i in self.investors if i.entity_id == entity_id and i.status == "holding"
        )

    def offer(self, offer_id: int) -> DealOffer | None:
        return next((o for o in self.offers if o.id == offer_id), None)


EMPTY_CAPITAL: Final = CapitalState()


def with_entity(cs: CapitalState, e: Entity) -> CapitalState:
    rest = [x for x in cs.entities if x.id != e.id]
    return replace(cs, entities=tuple(sorted([*rest, e], key=lambda x: x.id)))
