"""ALSPs, offshore centres and the firm's own centre (PT-M25 sub-task 3; ADR PT-0027 3).

**Exposed work.** A task is exposed at `tech.exposed_min` or more (PT-M14). A practice's exposure
is the weighted share of exposed tasks in its matter kinds' task mixes.

**Outsourcing.** The firm may send a matter's exposed tasks to a provider (data/competitors.yaml
`providers`: ALSPs and offshore centres) or to its own centre (`provider: centre`). From the
provider's start month (`lead_months` later: slower to start), the firm's lawyers do none of
the matter's exposed tasks (their hours factor counts only the rest, floored at
`outsourcing.min_firm_share` for supervision), and the provider does them: each month its hours
are the firm's hours on the matter x exposed / unexposed share of the phase's tasks. An ALSP's
hours cost `cost_bp` of the firm's junior rate, posted as a matter disbursement (Dr 1300, Cr
1000), which the client pays back the next month at `outsourcing.recovery_bp` (Dr 1000, the
rest Dr 6600, Cr 1300). A month of a provider's work fails on quality with chance `error_bp`
(stream `outsourcing`, 313, keyed by matter id): the client's relationship loses
`outsourcing.error_relationship` points.

**Own centre.** From `centre.from_year` the firm may build one centre in a cheaper city
(`centre_cities`): capex (Dr 1500, Cr 1000, depreciated to 6050 over `centre.life_months`),
`open_months` to its first work, then its capacity grows to full over `ramp_months`. It costs its
capacity's hours at `pay_bp` of the junior rate each month (Dr 5100, Cr 1000), whether used or
not, and bills the hours it does at `centre.bill_bp` of the junior rate (Dr 1300, Cr 4000; paid
the next month). A matter goes to it only while it has room.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from typing import Final

from simcore.kernel.calendar import turn_to_ym

from ptk.sim.competitors.config import CentreCity, Provider, ym_months
from ptk.sim.competitors.models import (
    Centre,
    CompetitorsState,
    Outsourced,
    Recovery,
    open_or_closed,
)
from ptk.sim.data_models import Balance, GameData
from ptk.sim.interfaces import TechHoursView, kind_task_mix
from ptk.sim.ledger import CASH, LedgerEntry, LedgerLine
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

CENTRE: Final = "centre"  # tunable-exempt: a matter's provider when it is the firm's own centre
BP: Final = 10000  # tunable-exempt
DISBURSEMENTS: Final = "1300_disbursements"
PPE: Final = "1500_ppe"
FEES: Final = "4000_fees"
STAFF: Final = "5100_staff_salaries"
DEPRECIATION: Final = "6050_depreciation"
ABSORBED: Final = "6600_professional_fees"


def exposed_tasks(data: GameData, balance: Balance) -> frozenset[str]:
    return frozenset(t.key for t in data.market.tasks if t.ai_exposure >= balance.tech.exposed_min)


def exposed_share(tasks: Mapping[str, float], exposed: frozenset[str]) -> float:
    total = sum(tasks.values())
    return sum(w for t, w in tasks.items() if t in exposed) / total if total > 0 else 0.0


def practice_exposure(practice: str, data: GameData, balance: Balance) -> float:
    exposed = exposed_tasks(data, balance)
    kinds = data.practice(practice).matter_kinds
    total = sum(k.weight for k in kinds)
    return (
        sum(k.weight * exposed_share(kind_task_mix(k.kind, data), exposed) for k in kinds) / total
    )


def junior_rate(state: GameState, firm_id: int, data: GameData) -> float:
    """The firm's junior rate this month, cents an hour (the card's median x its rate index)."""
    return data.market.rate_card["junior"].median * state.firm(firm_id).rate_index


def started(state: GameState, matter: Matter) -> bool:
    o = state.competitors.outsourcing(matter.id)
    return o is not None and o.starts_turn <= state.turn


def matter_view(
    state: GameState, matter: Matter, view: TechHoursView, data: GameData, balance: Balance
) -> TechHoursView:
    """The firm's hours view for one matter: unchanged (the same object) unless its exposed
    tasks are with a provider that has started; then the firm's lawyers spend only
    `outsourcing.min_firm_share` of an exposed task's hours (supervising the provider)."""
    if matter.provider is None or not started(state, matter):
        return view
    cb = balance.competitors
    assert cb is not None
    exposed = exposed_tasks(data, balance)
    share = cb.outsourcing.min_firm_share
    eff = {
        t.key: view.efficiency.get(t.key, 1.0) * (share if t.key in exposed else 1.0)
        for t in data.market.tasks
    }
    return replace(view, efficiency=eff)


def provider_tenths(firm_tenths: int, ex: float, share: float) -> int:
    """A provider's hours on a matter this month, from the firm's: the firm worked (1 - ex) +
    ex x share of each base hour, the provider ex x (1 - share)."""
    firm_per_base = (1.0 - ex) + ex * share
    return round(firm_tenths * ex * (1.0 - share) / firm_per_base) if firm_per_base > 0 else 0


def capacity_tenths(centre: Centre, city: CentreCity, turn: int) -> int:
    if turn < centre.open_turn:
        return 0
    done = min(1.0, (turn - centre.open_turn + 1) / city.ramp_months)
    return round(city.capacity_tenths * done)


def provider_def(key: str, data: GameData) -> Provider | None:
    return next((p for p in data.competitors.providers if p.key == key), None)


# --- The month (after work) -------------------------------------------------------------------


def after_work(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, worked: Mapping[int, int]
) -> tuple[GameState, tuple[LedgerEntry, ...], tuple[LogItem, ...]]:
    """Providers' hours, disbursements, quality failures, the centre's costs and fees, and last
    month's recoveries. `worked`: each matter's tenths worked by the firm this month."""
    cb = balance.competitors
    cs = state.competitors
    if cb is None or not (cs.outsourced or cs.centres or cs.recoveries):
        return state, (), ()
    turn = state.turn
    entries: list[LedgerEntry] = []
    logs: list[LogItem] = []
    recoveries = [r for r in cs.recoveries if r.due_turn > turn]
    for r in cs.recoveries:
        if r.due_turn <= turn:
            entries.append(_recovery(r, turn, cb.outsourcing.recovery_bp))
    exposed = exposed_tasks(data, balance)
    centre_used: dict[int, int] = {}
    outsourced: list[Outsourced] = []
    market = state.market
    for o in cs.outsourced:
        matter = open_or_closed(market, o.matter_id)
        if matter.status != "open" or matter.provider is None:
            continue  # ended with its matter
        if o.starts_turn > turn:
            outsourced.append(replace(o, tenths=0, cost_cents=0))
            continue
        kind = data.market.kinds[matter.kind]
        tasks = kind.phases[min(matter.phase_index, len(kind.phases) - 1)].tasks
        ex = exposed_share(tasks, exposed)
        firm_tenths = worked.get(matter.id, 0)
        tenths = provider_tenths(firm_tenths, ex, cb.outsourcing.min_firm_share)
        rate = junior_rate(state, matter.firm_id, data)
        firm = matter.firm_id
        if o.provider == CENTRE:
            cents = round(tenths / 10 * rate * cb.centre.bill_bp / BP)
            centre_used[firm] = centre_used.get(firm, 0) + tenths
            if cents > 0:
                entries.append(_post(firm, turn, f"centre:{matter.id}", DISBURSEMENTS, FEES, cents))
                recoveries.append(Recovery(firm, turn + 1, cents, full=True))
        else:
            p = provider_def(o.provider, data)
            assert p is not None
            cents = round(tenths / 10 * rate * p.cost_bp / BP)
            if cents > 0:
                entries.append(
                    _post(firm, turn, f"outsourced:{matter.id}", DISBURSEMENTS, CASH, cents)
                )
                recoveries.append(Recovery(firm, turn + 1, cents))
        errors = o.errors
        error_bp = cb.centre.error_bp if o.provider == CENTRE else _error_bp(o.provider, data)
        if (
            tenths > 0
            and float(rng.stream(turn, "outsourcing", matter.id).random()) < error_bp / BP
        ):
            errors += 1
            market = _hit(market, matter, cb.outsourcing.error_relationship)
            logs.append(
                inbox_item(
                    turn,
                    firm,
                    "outsourcing_error",
                    link_kind="matter",
                    link_id=matter.id,
                    matter=matter.name,
                )
            )
        outsourced.append(replace(o, tenths=tenths, cost_cents=cents, errors=errors))
    centres = []
    for c in cs.centres:
        if not c.is_open:
            centres.append(c)
            continue
        city = data.competitors.centre_city(c.city)
        rate = junior_rate(state, c.firm_id, data)
        cap = capacity_tenths(c, city, turn)
        cost = round(cap / 10 * rate * city.pay_bp / BP)
        if cost > 0:
            entries.append(_post(c.firm_id, turn, "centre:staff", STAFF, CASH, cost))
        dep = c.capex_cents // cb.centre.life_months
        if dep > 0 and turn - c.decided_turn < cb.centre.life_months:
            entries.append(_post(c.firm_id, turn, "centre:depreciation", DEPRECIATION, PPE, dep))
        centres.append(replace(c, used_tenths=centre_used.get(c.firm_id, 0)))
    cs = replace(
        cs,
        outsourced=tuple(outsourced),
        centres=tuple(centres),
        recoveries=tuple(sorted(recoveries, key=lambda r: (r.due_turn, r.firm_id))),
    )
    return replace(state, competitors=cs, market=market), tuple(entries), tuple(logs)


def _error_bp(key: str, data: GameData) -> int:
    p = provider_def(key, data)
    return p.error_bp if p is not None else 0


def _post(firm: int, turn: int, memo: str, debit: str, credit: str, cents: int) -> LedgerEntry:
    return LedgerEntry.transfer(
        turn=turn, firm_id=firm, memo=memo, debit=debit, credit=credit, amount=cents
    )


def _recovery(r: Recovery, turn: int, recovery_bp: int) -> LedgerEntry:
    paid = r.cents if r.full else r.cents * recovery_bp // BP
    lines = [LedgerLine(CASH, paid), LedgerLine(DISBURSEMENTS, -r.cents)]
    if r.cents - paid:
        lines.append(LedgerLine(ABSORBED, r.cents - paid))
    return LedgerEntry(turn, r.firm_id, "disbursement:recovered", tuple(lines))


def _hit(market, matter: Matter, points: float):  # type: ignore[no-untyped-def]
    from ptk.sim.matters.intake import with_relationship

    rel = market.relationship(matter.client_id, matter.firm_id)
    if rel is None:
        return market
    return with_relationship(market, replace(rel, score=max(0.0, rel.score - points)))


def open_centre(
    state: GameState, firm_id: int, city: CentreCity, balance: Balance
) -> tuple[GameState, LedgerEntry]:
    centre = Centre(
        firm_id=firm_id,
        city=city.key,
        decided_turn=state.turn,
        open_turn=state.turn + city.open_months,
        capex_cents=city.capex_cents,
    )
    cs: CompetitorsState = state.competitors
    rest = tuple(c for c in cs.centres if c.firm_id != firm_id or not c.is_open)
    cs = replace(
        cs, centres=tuple(sorted((*rest, centre), key=lambda c: (c.firm_id, c.decided_turn)))
    )
    entry = _post(firm_id, state.turn, f"centre:open:{city.key}", PPE, CASH, city.capex_cents)
    return replace(state, competitors=cs), entry


def year_of(state: GameState) -> int:
    return turn_to_ym(state.turn, state.save_meta.start_ym)[0]


def provider_open(p: Provider, state: GameState) -> bool:
    return ym_months(p.start) <= ym_months(turn_to_ym(state.turn, state.save_meta.start_ym))
