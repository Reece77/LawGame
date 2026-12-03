"""Rules while an office runs (PT-M19d; ADR PT-0022 12-14; brief docs/tasks/PT-M19d-frame-rules.md).

PT-M19 checked a jurisdiction's rules only when an office opened. These are the hooks that
apply them while it runs, each a no-op at the data's defaults (the US and England and Wales
have one undated `full_practice` row with no licence, cap or local-partner share):

- **orders** (phase 1): each open office's provider is asked for its orders (`orders()`; the
  data's: a presence row that ends converts the office to the widest type open after it, or
  closes it, and a cap then in force shrinks it). An order is announced `notice_months` before
  it takes effect (the row's, else `geo.order_notice_months`) and applied in its month: a
  conversion changes the office's presence type (a licensed type's licence is charged), a
  shrink moves the foreign lawyers beyond the cap (the latest to arrive first) to the home
  office, a closure closes the office as `close_office` does (its lease broken). Nothing is
  stored: the provider answers from the date and the state each month.
- **conditions**: a licence (`licence`: its cost charged when the office opens, no work until
  `months` have passed), a least share of local partners (`local_partner_bp`) and a cap on
  foreign lawyers (`foreign_cap`). A hire or transfer that would break the cap or the share is
  refused (`breach_if`); while the share is unmet or the licence pending, the office takes no
  work (the data's `may_take`).
- **intake and staffing**: `may_take(state, office, matter)` at intake (a refused matter is not
  opened; one inbox line an office a month counts them), and `may_staff(state, office, person,
  matter)` on top of a lead's admissions (`ptk.sim.geo.admissions.lead_check`).

A lawyer is *local* to a jurisdiction when admitted in one of its bars that is not a
registration (`registration_of`); everyone else in the office, a registered foreign lawyer
included, is *foreign*.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace

from simcore.kernel.calendar import ym_to_turn
from simcore.people.models import Person

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.jurisdictions import (
    BP,
    JurisdictionDef,
    Order,
    PresenceRule,
    of_city,
    of_office,
    provider,
)
from ptk.sim.geo.local import month_of
from ptk.sim.geo.models import Office, with_office
from ptk.sim.ledger import CASH, PROFESSIONAL_FEES, LedgerEntry, LedgerLine
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.models import Client, Matter
from ptk.sim.state import GameState, with_person

PARTNERS = frozenset({"equity_partner", "income_partner"})

type Step = tuple[GameState, tuple[LedgerEntry, ...], tuple[LogItem, ...]]


def local_bars(jurisdiction: JurisdictionDef, data: GameData) -> frozenset[str]:
    """The jurisdiction's bars that admit (not registrations)."""
    out = set()
    for bar in jurisdiction.bar:
        rules = data.geo.rules(bar)
        if rules is not None and rules.registration_of is None:
            out.add(bar)
    return frozenset(out)


def is_local(person: Person, jurisdiction: JurisdictionDef, data: GameData) -> bool:
    return bool(local_bars(jurisdiction, data) & set(person.admissions))


def office_lawyers(state: GameState, office: Office, data: GameData) -> list[Person]:
    """The firm's lawyers working in the office, by id."""
    out = []
    for pid in state.staff_ids(office.firm_id):
        p = state.person(pid)
        if p.city == office.city and data.role(p.role).kind == "lawyer":
            out.append(p)
    return out


def foreign_count(
    state: GameState, office: Office, jurisdiction: JurisdictionDef, data: GameData
) -> int:
    return sum(
        1 for p in office_lawyers(state, office, data) if not is_local(p, jurisdiction, data)
    )


def _shares(
    people: Iterable[Person], jurisdiction: JurisdictionDef, data: GameData
) -> tuple[int, int, int]:
    """(foreign lawyers, partners, local partners)."""
    foreign = partners = local = 0
    for p in people:
        mine = is_local(p, jurisdiction, data)
        foreign += 0 if mine else 1
        if p.level in PARTNERS:
            partners += 1
            local += 1 if mine else 0
    return foreign, partners, local


def licence_pending(state: GameState, office: Office, rule: PresenceRule) -> bool:
    return rule.licence is not None and state.turn < office.opened_turn + rule.licence.months


def condition_breach(
    state: GameState,
    office: Office,
    rule: PresenceRule,
    jurisdiction: JurisdictionDef,
    data: GameData,
) -> str | None:
    """Why the office may not take work under its presence row now (None: it may): its
    licence is pending, or its local partners are below the row's least share."""
    if licence_pending(state, office, rule):
        return f"the {jurisdiction.label} licence is not yet granted"
    if rule.local_partner_bp:
        _f, partners, local = _shares(office_lawyers(state, office, data), jurisdiction, data)
        if partners and local * BP < rule.local_partner_bp * partners:
            return f"a {office.presence} in {jurisdiction.label} needs local partners"
    return None


def breach_if(
    state: GameState,
    office: Office,
    data: GameData,
    joining: Iterable[Person] = (),
    leaving: Iterable[int] = (),
) -> str | None:
    """Why moving `joining` into the office and `leaving` out of it would break its presence
    row's cap on foreign lawyers or least share of local partners (None: it would not)."""
    jur = of_office(data, office)
    rule = jur.presence_rule(office.presence, month_of(state))
    if rule is None or (rule.foreign_cap is None and not rule.local_partner_bp):
        return None
    out = set(leaving)
    now = office_lawyers(state, office, data)
    before = _shares(now, jur, data)
    people = [p for p in now if p.id not in out]
    ids = {p.id for p in people}
    people += [p for p in joining if p.id not in ids]
    foreign, partners, local = _shares(people, jur, data)
    if rule.foreign_cap is not None and foreign > max(rule.foreign_cap, before[0]):
        cap = rule.foreign_cap
        return f"a {office.presence} in {jur.label} may have at most {cap} foreign lawyers"
    low = partners and local * BP < rule.local_partner_bp * partners
    was_low = before[1] and before[2] * BP < rule.local_partner_bp * before[1]
    if low and (not was_low or local * before[1] < before[2] * partners):
        share = f"{rule.local_partner_bp / 100:g}%"
        return f"a {office.presence} in {jur.label} needs {share} local partners"
    return None


def licence_entries(state: GameState, office: Office, data: GameData) -> tuple[LedgerEntry, ...]:
    """The licence fee of the office's presence row, once (to 6600, the office's books)."""
    jur = of_office(data, office)
    rule = jur.presence_rule(office.presence, month_of(state))
    if rule is None or rule.licence is None or rule.licence.cost_cents <= 0:
        return ()
    cost = rule.licence.cost_cents
    return (
        LedgerEntry(
            turn=state.turn,
            firm_id=office.firm_id,
            memo=f"Licence: {jur.label} {office.presence}",
            lines=(
                LedgerLine(PROFESSIONAL_FEES, cost, office_id=office.id),
                LedgerLine(CASH, -cost, office_id=office.id),
            ),
        ),
    )


# --- intake and staffing -------------------------------------------------------------------


def take_refusal(
    state: GameState, office: Office | None, matter: Matter, data: GameData
) -> str | None:
    """The office's provider's reason not to take the matter (None: it may; the home office
    always may)."""
    if office is None or not data.world.jurisdictions:
        return None
    jur = of_office(data, office)
    return provider(jur).may_take(state, office, matter, jur, data, month_of(state))


def absent_refusal(state: GameState, client: Client, data: GameData) -> str | None:
    """PT-M23 (item 7): why a firm with no office in a modelled city's client's city takes none
    of its work now (its city's default jurisdiction's provider, `needs_office`); None: it may.
    The home market's clients are never refused."""
    if not client.city or not data.world.jurisdictions:
        return None
    jur = of_city(data, client.city)
    return provider(jur).needs_office(state, client, jur, data, month_of(state))


def flow_refusal(
    state: GameState, office: Office | None, practice: str, data: GameData
) -> str | None:
    """Why the office takes no work in the practice at all this month (its presence row closed,
    its licence pending, its local-partner share unmet or the practice closed to it); None:
    it may. A matter's own law is `take_refusal`'s."""
    if office is None or not data.world.jurisdictions:
        return None
    jur = of_office(data, office)
    ym = month_of(state)
    rule = jur.presence_rule(office.presence, ym)
    if rule is None:
        return f"{jur.label} no longer allows a {office.presence}"
    if breach := condition_breach(state, office, rule, jur, data):
        return breach
    if not provider(jur).practice_open(practice, office.presence, jur, ym):
        return f"a {office.presence} in {jur.label} may not practise {practice}"
    return None


def staff_ok(
    state: GameState, office: Office | None, person: Person, matter: Matter, data: GameData
) -> bool:
    if office is None or not data.world.jurisdictions:
        return True
    jur = of_office(data, office)
    return provider(jur).may_staff(state, office, person, matter, jur, data, month_of(state))


# --- orders (phase 1) ----------------------------------------------------------------------


def orders_month(state: GameState, balance: Balance, data: GameData) -> Step:
    """Phase 1: every open office's orders, announced on their notice month and applied in
    their effective month (no office: unchanged)."""
    if not state.geo.offices or not data.world.jurisdictions:
        return state, (), ()
    ym = month_of(state)
    start = state.save_meta.start_ym
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    for office in [o for o in state.geo.offices if o.is_open]:
        jur = of_office(data, office)
        for order in provider(jur).orders(state, office, jur, data, ym):
            current = state.geo.office(office.id)
            if current is None or not current.is_open:
                break
            due = ym_to_turn(*order.effective_ym, start)
            notice = order.notice_months
            if notice is None:
                notice = balance.geo.order_notice_months
            label = data.geo.city(current.city).label
            if state.turn == max(due - notice, current.opened_turn) and state.turn < due:
                logs.append(
                    inbox_item(
                        state.turn,
                        current.firm_id,
                        "office_order",
                        link_kind="offices",
                        link_id=current.id,
                        city=label,
                        order=order.kind,
                        reason=order.reason,
                        months=due - state.turn,
                    )
                )
            if state.turn >= due:
                state, more, log = _apply(state, current, order, balance, data)
                entries.extend(more)
                logs.extend(log)
    return state, tuple(entries), tuple(logs)


def _apply(
    state: GameState, office: Office, order: Order, balance: Balance, data: GameData
) -> Step:
    from ptk.sim.geo.offices import closing_entries, lease_money

    label = data.geo.city(office.city).label
    log = inbox_item(
        state.turn,
        office.firm_id,
        "office_order_applied",
        link_kind="offices",
        link_id=office.id,
        city=label,
        order=order.kind,
        reason=order.reason,
    )
    if order.kind == "convert" and order.presence is not None:
        if order.presence == office.presence:
            return state, (), ()
        converted = replace(office, presence=order.presence)
        state = replace(state, geo=with_office(state.geo, converted))
        return state, licence_entries(state, converted, data), (log,)
    if order.kind == "shrink" and order.foreign_cap is not None:
        jur = of_office(data, office)
        foreign = [p for p in office_lawyers(state, office, data) if not is_local(p, jur, data)]
        extra = len(foreign) - order.foreign_cap
        if extra <= 0:
            return state, (), ()
        home = state.firm(office.firm_id).home_city
        for p in sorted(foreign, key=lambda p: -p.id)[:extra]:  # the latest to arrive first
            state = with_person(state, replace(p, city=home))
        return state, (), (log,)
    # close: as close_office, without the action's energy
    entries = closing_entries(office, state.turn, balance, lease_money(state, data, office))
    home = state.firm(office.firm_id).home_city
    for pid in state.staff_ids(office.firm_id):
        p = state.person(pid)
        if p.city == office.city:
            state = with_person(state, replace(p, city=home))
    closed = replace(office, status="closed", closed_turn=state.turn)
    return replace(state, geo=with_office(state.geo, closed)), entries, (log,)
