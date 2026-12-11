"""The finance step of the turn (PT-M26; ADR PT-0028), in phase 5 after billing and before the
partnership's financing (phase 7), so a facility's paydown is cash the revolver can cover.

Each month, for the player's firm:
1. portfolio offers lapse; new contingency cases in a portfolio's jurisdiction join it while its
   window is open; a portfolio whose window has ended and whose cases have all closed ends, and
   the advances its funder did not recover are released (4400, non-recourse);
2. PACCAR (July 2023): an England and Wales portfolio with share terms signed before the
   reversal is renegotiated to its multiple alone (the market's response; dossier C s5);
3. a facility pays its interest; a drawn balance above the base is paid down from cash; past
   its cure months it is called and repaid over `call_months`;
4. an owned arm buys a tranche each quarter and is paid out by the tranches that mature.

Nothing here runs while the finance sub-state is empty, so a game without a deal is unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass

from simcore.kernel.calendar import turn_to_ym
from simcore.kernel.fastcopy import replace
from simcore.kernel.money import pct_of

from ptk.sim.data_models import Balance, GameData
from ptk.sim.finance import arm as am
from ptk.sim.finance import facility as fc
from ptk.sim.finance import portfolio as pf
from ptk.sim.finance import rules as ru
from ptk.sim.finance.actions import FINANCE_LINK, join_cases
from ptk.sim.finance.models import Facility, FinanceState, Portfolio, Tranche
from ptk.sim.ledger import (
    ARM_INVESTMENTS,
    CASH,
    FUNDED_FEES,
    FUNDER_ADVANCES,
    FUNDING_INCOME,
    FUNDING_LOSSES,
    MONETISATION,
    MONETISATION_INTEREST,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    reported,
)
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory


@dataclass(frozen=True, slots=True)
class FinanceMonth:
    state: GameState
    entries: tuple[LedgerEntry, ...] = ()
    log: tuple[LogItem, ...] = ()


def finance_month(
    state: GameState,
    rng: RngFactory,
    balances: LedgerBalances,
    balance: Balance,
    data: GameData,
) -> FinanceMonth:
    fs = state.finance
    if fs == FinanceState():
        return FinanceMonth(state)
    run = _Month(state, rng, balances, balance, data)
    run.portfolios()
    run.facilities()
    run.arms()
    return FinanceMonth(run.state, tuple(run.entries), tuple(run.logs))


class _Month:
    def __init__(
        self,
        state: GameState,
        rng: RngFactory,
        balances: LedgerBalances,
        balance: Balance,
        data: GameData,
    ) -> None:
        self.state = state
        self.rng = rng
        self.balances = balances
        self.balance = balance
        self.data = data
        self.turn = state.turn
        self.ym = turn_to_ym(state.turn, state.save_meta.start_ym)
        self.entries: list[LedgerEntry] = []
        self.logs: list[LogItem] = []
        self.cash_used: dict[int, int] = {}

    @property
    def fs(self) -> FinanceState:
        return self.state.finance

    def set(self, fs: FinanceState) -> None:
        self.state = replace(self.state, finance=fs)

    def post(self, firm: int, memo: str, *lines: LedgerLine) -> None:
        entry = LedgerEntry(turn=self.turn, firm_id=firm, memo=memo, lines=tuple(lines))
        self.entries.append(entry)
        for line in lines:
            if line.account == CASH:
                self.cash_used[firm] = self.cash_used.get(firm, 0) - line.amount

    def cash(self, firm: int) -> int:
        return reported(self.balances, firm, CASH) - self.cash_used.get(firm, 0)

    # --- 1-2. portfolios ---------------------------------------------------------------------

    def portfolios(self) -> None:
        fs = self.fs
        offers = tuple(o for o in fs.offers if o.expires_turn > self.turn)
        if offers != fs.offers:
            self.set(replace(fs, offers=offers))
        for p in self.fs.portfolios:
            if not p.is_open:
                continue
            p = self._paccar(p)
            if self.turn <= p.window_end_turn:
                p = self._join(p)
            p = self._end(p)
            self.set(
                replace(
                    self.fs, portfolios=tuple(p if x.id == p.id else x for x in self.fs.portfolios)
                )
            )

    def _paccar(self, p: Portfolio) -> Portfolio:
        if p.share_bp <= 0 or p.renegotiated:
            return p
        rule = ru.rule_of(self.data, p.jurisdiction)
        if rule is None or rule.share_void_from is None or self.ym < rule.share_void_from:
            return p
        if pf.share_binds(p, self.state, self.rng, self.balance.finance, self.data):
            return p  # signed after the reversal
        self.logs.append(
            inbox_item(
                self.turn,
                p.firm_id,
                "paccar_renegotiated",
                link_kind=FINANCE_LINK,
                funder=_funder(self.data, p.funder),
            )
        )
        return replace(p, renegotiated=True)

    def _join(self, p: Portfolio) -> Portfolio:
        new = tuple(
            e.matter_id
            for e in pf.eligible_cases(
                self.state,
                p.firm_id,
                p.jurisdiction,
                self.data,
                self.balance.finance.portfolio.min_merits,
            )
            if e.opened_turn >= p.signed_turn
        )
        if not new:
            return p
        state, p, entries = join_cases(self.state, p, new, self.balance)
        self.state = state
        for e in entries:
            self.entries.append(e)
            for line in e.lines:
                if line.account == CASH:
                    self.cash_used[p.firm_id] = self.cash_used.get(p.firm_id, 0) - line.amount
        return p

    def _end(self, p: Portfolio) -> Portfolio:
        if self.turn < p.window_end_turn:
            return p
        open_cases = any(
            not e.closed and e.portfolio_id == p.id for e in self.state.billing.engagements
        )
        if open_cases:
            return p
        released = p.outstanding_cents
        if released > 0:
            self.post(
                p.firm_id,
                "Portfolio funding: advances the funder bears",
                LedgerLine(FUNDER_ADVANCES, released),
                LedgerLine(FUNDED_FEES, -released),
            )
        self.logs.append(
            inbox_item(
                self.turn,
                p.firm_id,
                "portfolio_ended",
                link_kind=FINANCE_LINK,
                funder=_funder(self.data, p.funder),
                paid_cents=p.paid_cents,
                released_cents=released,
            )
        )
        return replace(p, closed_turn=self.turn, released_cents=p.released_cents + released)

    # --- 3. facilities -----------------------------------------------------------------------

    def facilities(self) -> None:
        for f in self.fs.facilities:
            if f.is_open:
                f = self._facility(f)
                self.set(
                    replace(
                        self.fs,
                        facilities=tuple(f if x.id == f.id else x for x in self.fs.facilities),
                    )
                )

    def _facility(self, f: Facility) -> Facility:
        cfg = self.balance.finance.facility
        firm = f.firm_id
        if f.drawn_cents <= 0:
            return replace(f, over_months=0)
        interest = fc.monthly_interest_cents(
            f.drawn_cents, fc.rate_bp(f, self.ym[0], cfg, self.data)
        )
        if interest > 0:
            self.post(
                firm,
                "Interest on advances against WIP and receivables",
                LedgerLine(MONETISATION_INTEREST, interest),
                LedgerLine(CASH, -interest),
            )
            f = replace(f, interest_cents=f.interest_cents + interest)
        if f.status == "called":
            assert f.called_turn is not None
            left = max(1, cfg.call_months - (self.turn - f.called_turn))
            due = f.drawn_cents if left <= 1 else -(-f.drawn_cents // left)
            return self._repay(f, due, "Called advances repaid")  # recourse: whatever cash holds
        c = fc.collateral(self.state.billing, firm, self.turn, cfg)
        over = f.drawn_cents - min(f.limit_cents, c.base_cents(f))
        if over <= 0:
            return replace(f, over_months=0)
        pay = min(over, max(0, self.cash(firm)))
        f = self._repay(f, pay, "Advances paid down to the base")
        if f.drawn_cents <= min(f.limit_cents, c.base_cents(f)):
            return replace(f, over_months=0)
        f = replace(f, over_months=f.over_months + 1)
        if f.over_months > cfg.cure_months:
            self.logs.append(
                inbox_item(
                    self.turn,
                    firm,
                    "facility_called",
                    link_kind=FINANCE_LINK,
                    drawn_cents=f.drawn_cents,
                    months=cfg.call_months,
                )
            )
            f = replace(f, status="called", called_turn=self.turn)
        return f

    def _repay(self, f: Facility, amount: int, memo: str) -> Facility:
        amount = min(amount, f.drawn_cents)
        if amount <= 0:
            return f
        self.post(f.firm_id, memo, LedgerLine(MONETISATION, amount), LedgerLine(CASH, -amount))
        drawn = f.drawn_cents - amount
        status = "closed" if drawn == 0 and f.status == "called" else f.status
        return replace(f, drawn_cents=drawn, status=status)

    # --- 4. an owned arm ---------------------------------------------------------------------

    def arms(self) -> None:
        fs = self.fs
        if not fs.arms:
            return
        tranches = list(fs.tranches)
        for i, t in enumerate(tranches):
            if t.status == "open" and self.turn >= t.matures_turn:
                tranches[i] = self._mature(t)
        self.set(replace(self.fs, tranches=tuple(tranches)))
        if self.ym[1] not in am.QUARTER_MONTHS:
            return
        cfg = self.balance.finance.arm
        for arm in self.fs.arms:
            if not arm.is_open:
                continue
            entity = self.state.capital.entity(arm.entity_id)
            if entity is None or am.arm_rule(self.data, entity, self.ym) is None:
                continue  # its entity can no longer hold it: it runs off
            room = arm.commitment_cents - am.outstanding_cents(self.state, arm)
            cost = min(room, pct_of(arm.commitment_cents, cfg.tranche_bp))
            if cost <= 0:
                continue
            n = sum(1 for t in self.fs.tranches if t.arm_id == arm.id) + arm.declined
            d = am.draw_tranche(self.rng, self.turn, arm, n, cfg)
            fs = self.fs
            if d.conflict:  # independence: against one of the firm's clients
                arms = tuple(
                    replace(a, declined=a.declined + 1) if a.id == arm.id else a for a in fs.arms
                )
                self.set(replace(fs, arms=arms))
                continue
            t = am.new_tranche(arm, fs.next_id, self.turn, cost, d)
            office = _entity_office(self.state, self.data, arm.entity_id)
            self.post(
                arm.firm_id,
                "Funding arm: a tranche of others' cases bought",
                LedgerLine(ARM_INVESTMENTS, cost, office_id=office),
                LedgerLine(CASH, -cost, office_id=office),
            )
            self.set(replace(fs, tranches=(*fs.tranches, t), next_id=fs.next_id + 1))

    def _mature(self, t: Tranche) -> Tranche:
        arm = next(a for a in self.fs.arms if a.id == t.arm_id)
        office = _entity_office(self.state, self.data, arm.entity_id)
        gain = t.proceeds_cents - t.cost_cents
        lines = [
            LedgerLine(CASH, t.proceeds_cents, office_id=office),
            LedgerLine(ARM_INVESTMENTS, -t.cost_cents, office_id=office),
        ]
        if gain >= 0:
            lines.append(LedgerLine(FUNDING_INCOME, -gain, office_id=office))
        else:
            lines.append(LedgerLine(FUNDING_LOSSES, -gain, office_id=office))
        self.post(arm.firm_id, "Funding arm: a tranche matured", *lines)
        return replace(t, status="won" if gain >= 0 else "lost")


def _funder(data: GameData, key: str) -> str:
    return next((f.name for f in data.finance.funders if f.key == key), key)


def _entity_office(state: GameState, data: GameData, entity_id: int) -> int | None:
    """The holding entity's office (an ABS's first office; None, the home office, otherwise)."""
    from ptk.sim.capital.rules import entity_offices

    entity = state.capital.entity(entity_id)
    if entity is None:
        return None
    offices = entity_offices(state, data, entity)
    return min(o.id for o in offices) if offices else None
