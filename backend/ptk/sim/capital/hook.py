"""Capital's ownership hook (ADR PT-0026 1-4, 8-11): what a converted firm changes in the
partnership's books, flight, tax and the founder's own book. Installed at import by
`ptk.sim.capital`; with no entity every method gives the inert default's answer.
"""

from __future__ import annotations

from dataclasses import replace

from ptk.sim.capital.models import Entity, Holding, with_entity, with_holding
from ptk.sim.capital.people import forfeit, unvested
from ptk.sim.founder.models import (
    DIVIDENDS,
    FIRM_CAPITAL,
    GAINS,
    INCOME_TAX,
    LOSSES,
    PERSONAL_CASH,
    SALARY,
    TRUE_UP,
    PersonalBook,
    PersonalEntry,
)
from ptk.sim.geo.jurisdictions import JurisdictionDef
from ptk.sim.geo.models import Office
from ptk.sim.interfaces import PartnerAccountView
from ptk.sim.ledger import (
    CASH,
    OUTSIDE_SHARE,
    SHARE_CAPITAL,
    UNDISTRIBUTED_PROFIT,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
)
from ptk.sim.ownership import FINANCING_STEPS, NONE, OwnershipHook, set_hook
from ptk.sim.partnership.models import Vote
from ptk.sim.state import GameState

BP = 10_000  # tunable-exempt: basis points in one
GOOD_LEAVERS = frozenset({"retired"})  # a retiring partner's shares at the good-leaver price


def _company(state: GameState, firm_id: int) -> Entity | None:
    if not state.capital.entities:
        return None
    return state.capital.company(firm_id)


def outside_share_cents(e: Entity) -> int:
    """An ABS's (or MSO's, nothing: its fee is monthly) outside holders' share of its last
    twelve months' profit, taken before the partners' allocation (ADR PT-0026 2, 16)."""
    if e.route != "abs" or not e.active or e.outside_shares <= 0:
        return 0
    year = sum(e.profit[-12:])
    return year * e.outside_shares // e.total_shares if year > 0 else 0


VETOED_KINDS = frozenset({"merger", "conversion"})  # what an investor's veto blocks


class CapitalHook(OwnershipHook):
    def year_end_entries(
        self, state: GameState, firm_id: int, balances: LedgerBalances
    ) -> tuple[LedgerEntry, ...]:
        out: list[LedgerEntry] = []
        for e in state.capital.entities:
            if e.firm_id != firm_id:
                continue
            cents = outside_share_cents(e)
            if cents:
                out.append(
                    LedgerEntry.transfer(
                        turn=state.turn,
                        firm_id=firm_id,
                        memo=f"Outside holders' share of entity {e.id}'s profit",
                        debit=OUTSIDE_SHARE,
                        credit=CASH,
                        amount=cents,
                    )
                )
        return tuple(out)

    def veto(self, state: GameState, vote: Vote) -> str | None:
        if vote.kind not in VETOED_KINDS or not state.capital.investors:
            return None
        for e in state.capital.of_firm(vote.firm_id):
            for inv in state.capital.investors_in(e.id):
                if inv.veto:
                    return f"{inv.name} used its veto"
        return None

    def financing_skips(self, state: GameState, firm_id: int) -> frozenset[str]:
        return FINANCING_STEPS if _company(state, firm_id) is not None else NONE

    def tax_bp(
        self,
        state: GameState,
        office: Office,
        jurisdiction: JurisdictionDef,
        ym: tuple[int, int],
        default_bp: int,
    ) -> int:
        """An ABS's offices pay its corporation tax (a partnership's are transparent)."""
        for e in state.capital.entities:
            if e.active and e.firm_id == office.firm_id and office.city in e.cities:
                return max(default_bp, e.tax_bp)
        return default_bp

    def leave_multiplier(self, state: GameState, person_id: int) -> float:
        """A lock-in or an investor's pressure (cached monthly, `people.refresh_leave`)."""
        for firm, bp in state.capital.leave_bp:
            fp = state.partnership.of(firm)
            if fp is not None and fp.partner(person_id) is not None:
                return bp / BP
        return 1.0

    def retention_cents(self, state: GameState, person_id: int) -> int:
        """An unvested earn-out, forfeited by leaving."""
        if not state.capital.earn_outs:
            return 0
        return unvested(state.capital, person_id)

    def on_departure(
        self, state: GameState, firm_id: int, person_id: int, reason: str
    ) -> tuple[GameState, tuple[LedgerEntry, ...]]:
        """A leaver forfeits an unvested earn-out. A company buys back a leaver's shares and
        cancels them: at the good-leaver price (bp of their nominal) if they retire, the
        bad-leaver price otherwise."""
        if state.capital.earn_outs and unvested(state.capital, person_id):
            state = replace(state, capital=forfeit(state.capital, person_id))
        e = _company(state, firm_id)
        if e is None:
            return state, ()
        shares = e.held("person", person_id)
        e = replace(e, salaries=tuple(x for x in e.salaries if x[0] != person_id))
        if shares <= 0 or e.total_shares <= 0:
            return replace(state, capital=with_entity(state.capital, e)), ()
        nominal = e.nominal_cents * shares // e.total_shares
        bp = e.good_leaver_bp if reason in GOOD_LEAVERS else e.bad_leaver_bp
        price = nominal * bp // BP
        e = with_holding(e, Holding("person", person_id, 0))
        e = replace(
            e,
            nominal_cents=e.nominal_cents - nominal,
            bought_back=tuple(sorted([*e.bought_back, (person_id, price)])),
        )
        lines = [LedgerLine(SHARE_CAPITAL, nominal)]
        if price:
            lines.append(LedgerLine(CASH, -price))
        if nominal != price:  # a discount stays with the company, a premium comes out of it
            lines.append(LedgerLine(UNDISTRIBUTED_PROFIT, price - nominal))
        entries: tuple[LedgerEntry, ...] = ()
        if nominal:
            entries = (
                LedgerEntry(
                    turn=state.turn,
                    firm_id=firm_id,
                    memo=f"Leaver's shares bought back: person {person_id}",
                    lines=tuple(lines),
                ),
            )
        return replace(state, capital=with_entity(state.capital, e)), entries

    def mirror_account(
        self, state: GameState, firm_id: int, person_id: int, account: PartnerAccountView | None
    ) -> PartnerAccountView | None:
        return None if _company(state, firm_id) is not None else account

    def personal_month(
        self, state: GameState, book: PersonalBook
    ) -> tuple[PersonalBook, tuple[PersonalEntry, ...]]:
        """Salary and dividends paid since the book last saw them, and the tax on them; on
        conversion, the current account paid out and an overdraft set off; on a buy-back, the
        price for the shares (FIRM_CAPITAL holds the stake at what was paid in)."""
        if not state.capital.entities:
            return book, ()
        pid, turn = book.person_id, state.turn
        found = [
            e
            for e in state.capital.entities
            if e.route == "company" and e.status != "licensing" and e.firm_id == state.player.id
        ]
        if not found:
            return book, ()
        e = found[0]
        out: list[PersonalEntry] = []

        def move(memo: str, source: str, debit: str, credit: str, cents: int) -> None:
            if cents > 0:
                out.append(PersonalEntry.transfer(turn, pid, memo, source, debit, credit, cents))

        if turn == e.effective_turn:
            for who, paid_out, set_off in e.converted:
                if who == pid:
                    memo = "Current account paid on conversion"
                    move(memo, "true_up", PERSONAL_CASH, TRUE_UP, paid_out)
                    move("Overdrawn account set off", "true_up", TRUE_UP, FIRM_CAPITAL, set_off)
        salary, dividend = e.paid_to(pid)
        new_salary = salary + book.bal(SALARY)  # credit balances are negative
        new_dividend = dividend + book.bal(DIVIDENDS)
        move("Salary from the company", "salary", PERSONAL_CASH, SALARY, new_salary)
        move("Dividends", "dividends", PERSONAL_CASH, DIVIDENDS, new_dividend)
        tax = (max(new_salary, 0) + max(new_dividend, 0)) * e.income_tax_bp // BP
        move("Income tax on salary and dividends", "tax", INCOME_TAX, PERSONAL_CASH, tax)
        sold = next((c for who, c in e.bought_back if who == pid), None)
        stake = book.bal(FIRM_CAPITAL)
        if sold is not None and stake > 0:
            move("Shares bought back", "capital", PERSONAL_CASH, FIRM_CAPITAL, min(sold, stake))
            move("Shares sold below cost", "capital", LOSSES, FIRM_CAPITAL, stake - sold)
            if sold > stake:
                move("Shares sold above cost", "capital", PERSONAL_CASH, GAINS, sold - stake)
        if not out:
            return book, ()
        return book.posted(out), tuple(out)


set_hook(CapitalHook())
