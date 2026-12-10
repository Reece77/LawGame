"""People under outside capital (PT-M24 sub-task 4; ADR PT-0026 18-21).

- **Lock-ins:** from a stake or a listing, the firm's equity partners are bound for
  `people.lock_months`: their monthly chance to leave is scaled by `lock_leave_multiplier`.
- **Earn-outs:** a stake or a listing pays `people.earn_out_bp` of the cash raised to the equity
  partners of the day, vesting monthly over `people.earn_out_months` (to their current accounts
  in a partnership, in cash in a company); a leaver forfeits what has not vested, which counts
  on the firm's side of a stay decision (the hook's `retention_cents`).
- **Shareholder pressure:** while an investor's margin target has been missed for
  `people.pressure_months`, a company cuts its shareholder-employees' salaries by
  `pressure_cut_bp` (once a year, in January) and every partner's chance to leave is scaled by
  `pressure_leave_multiplier`. Partners leave through PT-M4's flight machinery, which compares
  their (lower) comp with offers.
- **Recruiting with shares:** an equity partner admitted to a company after conversion is
  granted `people.grant_bp` of the register in new shares when put on salary.
"""

from __future__ import annotations

from dataclasses import replace

from ptk.sim.capital.config import PeopleBalance
from ptk.sim.capital.models import (
    CapitalState,
    EarnOut,
    Entity,
    add_shares,
    with_entity,
    with_paid,
)
from ptk.sim.ledger import CASH, PARTNER_CURRENT, UNDISTRIBUTED_PROFIT, LedgerEntry
from ptk.sim.partnership.common import put
from ptk.sim.partnership.models import with_partner
from ptk.sim.state import GameState

BP = 10_000  # tunable-exempt: basis points in one


def grant_earn_outs(
    state: GameState, e: Entity, raised_cents: int, cfg: PeopleBalance
) -> GameState:
    """A stake or a listing: earn-outs for the firm's equity partners and the lock-in."""
    fp = state.partnership.of(e.firm_id)
    cs = state.capital
    e = replace(e, lock_until_turn=max(e.lock_until_turn, state.turn + cfg.lock_months))
    cs = with_entity(cs, e)
    pool = raised_cents * cfg.earn_out_bp // BP
    if fp is not None and pool > 0 and fp.equity_partners:
        people = sorted(p.person_id for p in fp.equity_partners)
        each, left = divmod(pool, len(people))
        outs = list(cs.earn_outs)
        nid = cs.next_earn_out_id
        for i, pid in enumerate(people):
            cents = each + (1 if i < left else 0)
            outs.append(EarnOut(nid, e.id, pid, cents, 0, state.turn, cfg.earn_out_months))
            nid += 1
        cs = replace(cs, earn_outs=tuple(outs), next_earn_out_id=nid)
    return replace(state, capital=cs)


def vest_month(state: GameState) -> tuple[GameState, list[LedgerEntry]]:
    """Phase 6: each earn-out vests a month (the last month takes the remainder)."""
    cs = state.capital
    if not cs.earn_outs:
        return state, []
    entries: list[LedgerEntry] = []
    outs: list[EarnOut] = []
    for eo in cs.earn_outs:
        if eo.forfeited or eo.vested_cents >= eo.total_cents:
            outs.append(eo)
            continue
        due = eo.total_cents // eo.months
        months_in = state.turn - eo.start_turn + 1
        if months_in >= eo.months:
            due = eo.total_cents - eo.vested_cents
        due = min(due, eo.total_cents - eo.vested_cents)
        if due <= 0:
            outs.append(eo)
            continue
        e = cs.entity(eo.entity_id)
        if e is None:
            outs.append(eo)
            continue
        state, cs, entry = _pay(state, cs, e, eo.person_id, due)
        entries.append(entry)
        outs.append(replace(eo, vested_cents=eo.vested_cents + due))
    cs = replace(cs, earn_outs=tuple(outs))
    return replace(state, capital=cs), entries


def _pay(
    state: GameState, cs: CapitalState, e: Entity, person_id: int, cents: int
) -> tuple[GameState, CapitalState, LedgerEntry]:
    company = cs.company(e.firm_id)
    fp = state.partnership.of(e.firm_id)
    partner = fp.partner(person_id) if fp is not None else None
    if company is None and fp is not None and partner is not None:
        fp = with_partner(fp, replace(partner, current_cents=partner.current_cents + cents))
        state = put(replace(state, capital=cs), fp)
        credit = PARTNER_CURRENT
    else:
        if company is not None:
            cs = with_entity(cs, with_paid(company, person_id, 0, cents))
        credit = CASH
    entry = LedgerEntry.transfer(
        turn=state.turn,
        firm_id=e.firm_id,
        memo=f"Earn-out vested: person {person_id}",
        debit=UNDISTRIBUTED_PROFIT,
        credit=credit,
        amount=cents,
    )
    return state, cs, entry


def forfeit(cs: CapitalState, person_id: int) -> CapitalState:
    outs = tuple(
        replace(eo, forfeited=True) if eo.person_id == person_id and eo.unvested_cents else eo
        for eo in cs.earn_outs
    )
    return replace(cs, earn_outs=outs)


def unvested(cs: CapitalState, person_id: int) -> int:
    return sum(eo.unvested_cents for eo in cs.earn_outs if eo.person_id == person_id)


def pressured(cs: CapitalState, firm_id: int, cfg: PeopleBalance) -> bool:
    for e in cs.of_firm(firm_id):
        for inv in cs.investors_in(e.id):
            if inv.below_target_months >= cfg.pressure_months:
                return True
    return False


def locked(state: GameState, firm_id: int) -> bool:
    return any(e.lock_until_turn > state.turn for e in state.capital.of_firm(firm_id))


def released(state: GameState, firm_id: int, cfg: PeopleBalance) -> bool:
    """In the `release_months` after a lock ends (ADR PT-0026 26)."""
    return any(
        e.lock_until_turn > 0
        and e.lock_until_turn <= state.turn < e.lock_until_turn + cfg.release_months
        for e in state.capital.of_firm(firm_id)
    )


def grant_shares(e: Entity, person_id: int, cfg: PeopleBalance) -> Entity:
    """New shares for a partner admitted to a company: `grant_bp` of the register."""
    if e.held("person", person_id) > 0 or cfg.grant_bp <= 0:
        return e
    n = e.total_shares * cfg.grant_bp // BP
    return add_shares(e, "person", person_id, n) if n > 0 else e


def refresh_leave(state: GameState, cfg: PeopleBalance) -> GameState:
    """Each firm's leave multiplier in bp, cached for the hook (which reads no balance)."""
    cs = state.capital
    firms = sorted({e.firm_id for e in cs.entities})
    out: list[tuple[int, int]] = []
    for firm in firms:
        mult = BP
        if locked(state, firm):
            mult = mult * cfg.lock_leave_bp // BP
        elif released(state, firm, cfg):
            mult = mult * cfg.release_leave_bp // BP
        if pressured(cs, firm, cfg):
            mult = mult * cfg.pressure_leave_bp // BP
        if mult != BP:
            out.append((firm, mult))
    if tuple(out) == cs.leave_bp:
        return state
    return replace(state, capital=replace(cs, leave_bp=tuple(out)))
