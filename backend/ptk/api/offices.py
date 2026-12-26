"""Offices endpoints and schemas (PT-M11; spec 8.8, 11.1, 5.7; TST formulas.md 19.7).

The Offices screen reads one view: the cities a firm may open in (their local market's size,
rates, pay and rent, the rivals present), the firm's offices (the home office first) with their
lease, headcount, managing partner, local clients and P&L (last month and the trailing twelve
months, from the ledger's office dimension), the bar rules of each office's jurisdiction (the
SRA, compulsory insurance, client money and LLP status in London), admissions in progress and
the UK path's training contracts and trainees.

Everything here is the firm's own books or public rules. Never in a schema: a lifted partner's
hidden portability or a rival's decision weights. Every write is one player action in its own
transaction (ADR-0014) and returns the fresh view.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from fastapi import APIRouter
from pydantic import BaseModel
from simcore.kernel.calendar import format_turn
from simcore.kernel.money import Cents
from sqlalchemy import func, select

from ptk import loader
from ptk.api.player_text import clean
from ptk.config import get_settings
from ptk.db import saves
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.models import InboxItemRow, LedgerEntryRow, LedgerLineRow
from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import NotFoundError
from ptk.sim.geo.actions import (
    CloseOffice,
    MoveLawyer,
    OfferTrainingContracts,
    OpenOffice,
    SeekAdmission,
)
from ptk.sim.geo.cities import person_office_id, rival_region
from ptk.sim.geo.models import HOME_OFFICE_ID
from ptk.sim.geo.offices import office_lawyers
from ptk.sim.ledger import REPORTING, BalanceKey, reported
from ptk.sim.state import GameState

WINDOW = 12  # tunable-exempt: the trailing months of the office P&L


class CityRivalOut(BaseModel):
    key: str
    name: str


class JurisdictionChoiceOut(BaseModel):
    """PT-M22: one jurisdiction an office in the city may choose (ADR PT-0022 12)."""

    key: str
    label: str
    presence: list[str]  # the presence types open now, by reach
    court: str | None  # its local court's label (None: the matter kind's forum)
    arbitration: str | None  # its arbitral seat's label
    advocate: bool  # its courts take every case through a local advocate


class PresenceOut(BaseModel):
    """PT-M21: a presence type open now in one of a city's jurisdictions, and its limits."""

    jurisdiction: str  # jurisdictions.yaml key
    jurisdiction_label: str
    type: str  # the presence type
    local_law: bool  # local-law work allowed (the rules provider's answer)
    practices: list[str]  # the practices it is limited to (labels; empty: none)
    limits: list[str]  # its limits in words, from the data and the rules provider
    licence_months: int | None  # a licence's months to grant (None: no licence)
    licence_cost_cents: int | None


class CityOut(BaseModel):
    key: str
    label: str
    region: str
    jurisdiction: str
    jurisdiction_label: str
    demand_pct: int  # the local market as % of the home market's
    rate_pct: int  # the local card as % of the firm's
    pay_pct: int
    rent_per_seat_cents: int
    rivals: list[CityRivalOut]  # the region's largest firms present there (a team to lift)
    has_office: bool
    is_home: bool
    # PT-M19 (ADR PT-0021, PT-0022): the city's jurisdiction on the frame
    currency: str  # its offices' functional currency
    market: str  # the jurisdiction's label (United States, England and Wales)
    presence: list[str]  # the presence types a foreign firm may take now, by reach
    fx_index_pct: int  # local prices' dollar value now as % of 2005's (100 in dollars)
    training_contracts: bool = False  # PT-M19c: its offices offer training contracts
    # PT-M19d (ADR PT-0022 12): the jurisdictions an office there may choose, its default first
    jurisdictions: list[str] = []
    choices: list[JurisdictionChoiceOut] = []  # PT-M22: the same, with their rules and forums
    # PT-M21: each open presence type in each of those jurisdictions, with its limits
    options: list[PresenceOut] = []


class PnlOut(BaseModel):
    month_fees_cents: int
    month_costs_cents: int
    month_profit_cents: int
    year_fees_cents: int  # the trailing twelve months
    year_costs_cents: int
    year_profit_cents: int


class LocalOut(BaseModel):
    """PT-M19: an office abroad's figures in its own currency (minor units)."""

    currency: str
    rate: float  # US dollars per unit, this month's average
    rent: int | None  # a month, the lease's
    lease_liability: int | None
    month_profit: int
    year_profit: int


class OfficeOut(BaseModel):
    id: int
    city: str
    label: str
    how: str
    opened: str
    seats: int | None  # None: the home office (rent per head)
    lawyers: int
    staff: int
    rent_cents: int | None
    lease_months_left: int | None
    lease_liability_cents: int | None
    managing_partner: str | None
    clients: int  # the firm's clients whose work is this office's
    pnl: PnlOut  # US dollars, each line at the rate it was posted at
    # PT-M30f (issue 70, C-4): instructions this office could not take, last 12 months
    refused: list[str] = []  # "Mar 2011: ...", newest first
    currency: str  # PT-M19: the office's functional currency
    presence: str  # PT-M19: how the firm is there (ADR PT-0022)
    jurisdiction: str = ""  # PT-M19d: the jurisdiction it chose ("": its city's default)
    jurisdiction_label: str = ""  # PT-M22: that jurisdiction's label ("" for the home office)
    local: LocalOut | None  # PT-M19: an office abroad's figures in its own currency


class RulesOut(BaseModel):
    jurisdiction: str
    label: str
    regulator: str
    insurance_min_cents: (
        int | None
    )  # compulsory cover a claim, a partnership (None: not compulsory)
    insurance_llp_min_cents: int | None  # ... an LLP or company
    client_money: str | None
    llp: bool
    foreign_lawyers: str | None
    ownership: str
    market: str  # PT-M19: the jurisdiction this bar belongs to
    currency: str
    presence: list[str]  # the presence types open now
    tax_pct: float  # firm-level tax on its offices' profit
    options: list[PresenceOut] = []  # PT-M21: the presence types open now, with their limits


class ContractOut(BaseModel):
    office_id: int
    offered: str
    starts: str
    count: int
    filled: bool


class TraineeOut(BaseModel):
    person_id: int
    name: str
    office_id: int
    seat: str
    seats: list[str]
    qualifies: str


class ExamOut(BaseModel):
    person_id: int
    name: str
    jurisdiction: str
    kind: str
    result: str


class LawyerOut(BaseModel):
    person_id: int
    name: str
    level: str
    office_id: int
    admissions: list[str]
    # PT-M20: the last month of a right to practise in the lawyer's office that ends within the
    # year (a dated registration, such as UK lawyers' EU rights after Brexit); None: none ends
    right_ends: str | None = None


class AdmissionOptionOut(BaseModel):
    """PT-M20: an admission the player may seek (SeekAdmission's route and bar), from data."""

    route: Literal["exam", "motion", "register"]
    jurisdiction: str  # the bar
    label: str


class OfficesOut(BaseModel):
    cities: list[CityOut]
    offices: list[OfficeOut]
    rules: list[RulesOut]
    contracts: list[ContractOut]
    trainees: list[TraineeOut]
    exams: list[ExamOut]
    lawyers: list[LawyerOut]
    admission_options: list[AdmissionOptionOut] = []  # PT-M20: the cities' bars, from data
    seat_sizes: list[int]
    lease_months: int
    fit_out_per_seat_cents: int
    lease_liabilities_cents: int


class OpenOfficeIn(BaseModel):
    city: str
    seats: int
    how: Literal["organic", "lateral_group", "team_lift"]
    practice: str | None = None
    partner_id: int | None = None
    rival_key: str | None = None
    partners: int = 1
    associates: int = 0
    # PT-M19: the presence type (ADR PT-0022); None: the widest the jurisdiction allows
    presence: (
        Literal[
            "representative_office",
            "association",
            "joint_venture",
            "licensed_firm",
            "full_practice",
        ]
        | None
    ) = None
    # PT-M19d: one of the city's jurisdictions (CityOut.jurisdictions); None: its default
    jurisdiction: str | None = None


class ContractsIn(BaseModel):
    count: int


class AdmissionIn(BaseModel):
    person_id: int
    jurisdiction: str
    route: Literal["exam", "motion", "register"] = "exam"


class MoveIn(BaseModel):
    person_id: int
    office_id: int


def presence_options(data: GameData, city: str, ym: tuple[int, int]) -> list[PresenceOut]:
    """PT-M21: the presence types open now in each of the city's jurisdictions, with their
    limits: local-law work (the rules provider's answer), the practices a row is limited to,
    a licence, a least share of local partners, a cap on foreign lawyers and an end date."""
    from ptk.sim.geo import jurisdictions as gj

    if not data.world.jurisdictions:
        return []
    out = []
    for jur in gj.city_jurisdictions(data, city):
        rules = gj.provider(jur)
        for kind in jur.presence_open(ym):
            row = jur.presence_rule(kind, ym)
            assert row is not None
            local = rules.local_law_allowed(kind, jur, ym)
            practices = [data.practice(p).label for p in row.practices if p in data.practice_keys]
            law = jur.label.split(" (")[0]  # the zone's law is its country's
            limits = [] if local else [f"no {law}-law work"]
            if practices and all(rules.practice_open(p, kind, jur, ym) for p in data.practice_keys):
                limits.append(f"{law} law only in {', '.join(practices)}")
            elif practices:
                limits.append(f"only {', '.join(practices)}")
            if row.local_partner_bp:
                limits.append(f"at least {row.local_partner_bp // 100}% local partners")
            if row.foreign_cap is not None:
                limits.append(f"at most {row.foreign_cap} foreign lawyers")
            if row.licence is not None:
                limits.append(f"a licence, {row.licence.months} months to grant")
            if row.to_ym is not None:
                limits.append(f"until {row.to_ym[1]}/{row.to_ym[0]}")
            out.append(
                PresenceOut(
                    jurisdiction=jur.key,
                    jurisdiction_label=jur.label,
                    type=kind,
                    local_law=local,
                    practices=practices,
                    limits=limits,
                    licence_months=row.licence.months if row.licence else None,
                    licence_cost_cents=row.licence.cost_cents if row.licence else None,
                )
            )
    return out


def _name(state: GameState, pid: int) -> str:
    p = state.person(pid)
    return f"{p.first_name} {p.last_name}"


def _pnl(
    path: Path, firm_id: int, turn: int, data: GameData, local: bool = False
) -> dict[int, tuple[int, int, int, int]]:
    """office id -> (month fees, month costs, year fees, year costs), from the saved ledger:
    in US dollars at the rates the lines were posted at, or (`local`) the lines' own amounts
    in a currency other than dollars (PT-M19)."""
    types = {a.code: a.type for a in data.accounts}
    pnl_accounts = [k for k, t in types.items() if t in ("income", "expense")]
    out: dict[int, list[int]] = {}
    with make_sessionmaker(shared_engine(path))() as session:
        rows = session.execute(
            select(
                LedgerEntryRow.turn,
                LedgerLineRow.office_id,
                LedgerLineRow.account,
                func.sum(
                    LedgerLineRow.amount_cents
                    if local
                    else func.coalesce(LedgerLineRow.reporting_cents, LedgerLineRow.amount_cents)
                ),
            )
            .join(LedgerEntryRow, LedgerLineRow.entry_id == LedgerEntryRow.id)
            .where(
                LedgerEntryRow.firm_id == firm_id,
                LedgerEntryRow.turn >= turn - WINDOW,
                LedgerEntryRow.turn < turn,
                LedgerLineRow.account.in_(pnl_accounts),
                *((LedgerLineRow.currency != REPORTING,) if local else ()),
            )
            .group_by(LedgerEntryRow.turn, LedgerLineRow.office_id, LedgerLineRow.account)
        )
        for t, office, account, total in rows:
            oid = int(office) if office is not None else HOME_OFFICE_ID
            acc = out.setdefault(oid, [0, 0, 0, 0])
            income = types[str(account)] == "income"
            amount = int(total)
            if income:
                acc[2] -= amount
                if t == turn - 1:
                    acc[0] -= amount
            else:
                acc[3] += amount
                if t == turn - 1:
                    acc[1] += amount
    return {k: (v[0], v[1], v[2], v[3]) for k, v in out.items()}


def _choices(data: GameData, city: str, ym: tuple[int, int]) -> list[JurisdictionChoiceOut]:
    """PT-M22: the city's jurisdictions with their presence types, forums and advocates."""
    from ptk.sim.geo import jurisdictions as gj

    out = []
    for j in gj.city_jurisdictions(data, city):
        court = data.courts.court(j.court).label if j.court else None
        seat = data.courts.court(j.arbitration).label if j.arbitration else None
        bar = data.geo.rules(gj.city_bar_in(data, city, j.key))
        advocate = (
            bar is not None and bar.local_advocate is not None and bar.local_advocate.required
        )
        out.append(
            JurisdictionChoiceOut(
                key=j.key,
                label=j.label,
                presence=list(j.presence_open(ym)),
                court=court,
                arbitration=seat,
                advocate=advocate,
            )
        )
    return out


def _ownership(rules: Any, ym: tuple[int, int]) -> str:
    labels = {
        "lawyers_only": "lawyers only",
        "limited_non_lawyer": "lawyers, with limited non-lawyer partners",
        "abs": "alternative business structures licensed",
        "any_owner": "any owner",
    }
    current = "lawyers only"
    for o in rules.ownership:
        if tuple(o.from_ym) <= ym:
            current = labels[o.rule]
    return current


def _refused(path: Path, firm_id: int, state: GameState) -> dict[int, list[str]]:
    """PT-M30f (C-4): each office's refused work, from the inbox's own monthly lines."""
    since = state.turn - 12  # tunable-exempt: the last year
    with make_sessionmaker(shared_engine(path))() as session:
        rows = session.scalars(
            select(InboxItemRow)
            .where(
                InboxItemRow.firm_id == firm_id,
                InboxItemRow.template == "matter_refused",
                InboxItemRow.turn >= since,
            )
            .order_by(InboxItemRow.id.desc())
        ).all()
        out: dict[int, list[str]] = {}
        for r in rows:
            line = f"{format_turn(r.turn, state.save_meta.start_ym)}: {clean(r.body)}"
            out.setdefault(r.link_id or 0, []).append(line)
        return out


def offices_out(
    state: GameState,
    path: Path,
    balances: dict[BalanceKey, Cents],
    data: GameData,
    balance: Balance,
) -> OfficesOut:
    from simcore.kernel.calendar import turn_to_ym, ym_to_turn

    from ptk.sim.firmorg.seats import holder_of
    from ptk.sim.geo import jurisdictions as gj
    from ptk.sim.geo.jurisdictions import city_currency, office_currency
    from ptk.sim.geo.local import city_rate_index
    from ptk.sim.geo.offices import lease_money
    from ptk.sim.whatnext import rights_ending

    firm = state.player
    fid = firm.id
    ym = turn_to_ym(state.turn, state.save_meta.start_ym)
    labels = {j.key: j.label for j in data.jurisdictions}
    home = data.regions.home  # PT-M19c
    open_cities = {o.city for o in state.geo.firm_offices(fid)}
    cities = []
    for c in data.geo.cities:
        present = sorted(
            (
                f
                for f in state.rivals.active
                if f.kind == "real" and rival_region(data, f.hq) == c.region
            ),
            key=lambda f: (-f.revenue_12m, f.id),
        )
        if c.region == home.key:  # the home region's firms, by their city (or the hub office)
            present = [
                f
                for f in present
                if data.geo.city_key(f.hq) == c.key or (f.ny_office and c.key == home.hub)
            ]
        cities.append(
            CityOut(
                key=c.key,
                label=c.label,
                region=c.region,
                jurisdiction=c.jurisdiction,
                jurisdiction_label=labels.get(c.jurisdiction, c.jurisdiction),
                demand_pct=round(c.demand * 100),
                rate_pct=round(c.rate_bp / 100),
                pay_pct=round(c.pay_bp / 100),
                rent_per_seat_cents=c.rent_per_seat_cents,
                rivals=[CityRivalOut(key=f.key, name=f.short) for f in present[:8]],
                has_office=c.key in open_cities,
                is_home=c.key == firm.home_city,
                currency=city_currency(data, c.key),
                market=gj.of_city(data, c.key).label if data.world.jurisdictions else c.region,
                presence=list(gj.of_city(data, c.key).presence_open(ym))
                if data.world.jurisdictions
                else ["full_practice"],
                fx_index_pct=round(city_rate_index(data, c.key, ym) * 100),
                training_contracts=gj.trains_by_contract(data, c.key),
                jurisdictions=[j.key for j in gj.city_jurisdictions(data, c.key)]
                if data.world.jurisdictions
                else [],
                choices=_choices(data, c.key, ym) if data.world.jurisdictions else [],
                options=presence_options(data, c.key, ym),
            )
        )
    pnl = _pnl(path, fid, state.turn, data)
    local_pnl = _pnl(path, fid, state.turn, data, local=True)
    last_ym = turn_to_ym(max(0, state.turn - 1), state.save_meta.start_ym)
    staff = [state.person(pid) for pid in state.staff_ids(fid)]
    city_label = {c.key: c.label for c in data.geo.cities}
    refused = _refused(path, fid, state)

    def office_row(oid: int) -> OfficeOut:
        o = state.geo.office(oid) if oid else None
        city = o.city if o is not None else firm.home_city
        mp = (
            holder_of(state, fid, "office_managing_partner", oid)
            if state.geo.firm_offices(fid)
            else None
        )
        people = [p for p in staff if person_office_id(state, fid, p) == oid]
        clients = sum(
            1
            for r in state.market.relationships
            if r.firm_id == fid
            and (
                (state.market.client(r.client_id).city == city)
                if oid
                else not state.market.client(r.client_id).city
            )
        )
        mf, mc, yf, yc = pnl.get(oid, (0, 0, 0, 0))
        left = None
        liability = None
        local_out = None
        code = office_currency(data, o)
        if o is not None:
            left = max(0, o.term_months - o.lease_month(state.turn))
            liability = left * o.rent_cents
            if code != REPORTING:
                money = lease_money(state, data, o)
                lmf, lmc, lyf, lyc = local_pnl.get(oid, (0, 0, 0, 0))
                local_out = LocalOut(
                    currency=code,
                    rate=float(data.fx.average(code, last_ym)),
                    rent=money.rent,
                    lease_liability=left * money.rent,
                    month_profit=lmf - lmc,
                    year_profit=lyf - lyc,
                )
                # the dollar figures: the lease's rent at this month's rate
                liability = money.dollars(left * money.rent)
        return OfficeOut(
            id=oid,
            city=city,
            label=city_label.get(city, city.replace("_", " ").title()),
            how=o.how if o is not None else "home",
            opened=format_turn(o.opened_turn, state.save_meta.start_ym)
            if o is not None
            else "founded",
            seats=o.seats if o is not None else None,
            lawyers=office_lawyers(state, fid, oid, data),
            staff=len(people),
            rent_cents=(
                (
                    o.rent_cents
                    if code == REPORTING
                    else lease_money(state, data, o).dollars(lease_money(state, data, o).rent)
                )
                if o is not None
                else None
            ),
            lease_months_left=left,
            lease_liability_cents=liability,
            managing_partner=_name(state, mp) if mp is not None else None,
            clients=clients,
            pnl=PnlOut(
                month_fees_cents=mf,
                month_costs_cents=mc,
                month_profit_cents=mf - mc,
                year_fees_cents=yf,
                year_costs_cents=yc,
                year_profit_cents=yf - yc,
            ),
            currency=code,
            presence=o.presence if o is not None else "home",
            jurisdiction=o.jurisdiction if o is not None else "",
            jurisdiction_label=gj.of_office(data, o).label
            if o is not None and data.world.jurisdictions
            else "",
            local=local_out,
            refused=refused.get(oid, []),
        )

    offices = [office_row(HOME_OFFICE_ID), *(office_row(o.id) for o in state.geo.firm_offices(fid))]
    juris = []
    seen: set[str] = set()
    for o in offices:
        cdef = data.geo.city(o.city) if data.geo.has_city(o.city) else None
        j = cdef.jurisdiction if cdef is not None else None
        held = state.geo.office(o.id) if o.id else None
        if held is not None and data.world.jurisdictions:
            j = gj.office_bar(data, held)  # PT-M22: the bar of the jurisdiction it chose
        rules = data.geo.rules(j) if j else None
        if rules is None or j in seen:
            continue
        seen.add(rules.key)
        ins = rules.insurance
        market = data.world.of_bar(rules.key)
        juris.append(
            RulesOut(
                jurisdiction=rules.key,
                label=rules.label,
                regulator=rules.regulator,
                insurance_min_cents=ins.min_cover_cents if ins.compulsory else None,
                insurance_llp_min_cents=ins.llp_min_cover_cents if ins.compulsory else None,
                client_money=rules.client_money or None,
                llp=rules.llp,
                foreign_lawyers=rules.foreign_lawyers or None,
                ownership=_ownership(rules, ym),
                market=market.label if market is not None else rules.label,
                currency=market.currency if market is not None else REPORTING,
                presence=list(market.presence_open(ym)) if market is not None else [],
                tax_pct=(gj.provider(market).tax_bp(market, ym) / 100) if market else 0.0,
                options=[
                    x for x in presence_options(data, o.city, ym) if x.jurisdiction == market.key
                ]
                if market is not None and cdef is not None
                else [],
            )
        )
    start = state.save_meta.start_ym
    trainees = [
        TraineeOut(
            person_id=t.person_id,
            name=_name(state, t.person_id),
            office_id=t.office_id,
            seat=data.practice(t.seat(state.turn, balance.geo.trainee_seat_months)).label,
            seats=[data.practice(s).label for s in t.seats],
            qualifies=format_turn(t.qualify_turn, start),
        )
        for t in state.geo.trainees
        if state.employment_of(t.person_id) is not None
    ]
    exams = [
        ExamOut(
            person_id=e.person_id,
            name=_name(state, e.person_id),
            jurisdiction=labels.get(e.jurisdiction, e.jurisdiction),
            kind=e.kind,
            result=format_turn(e.result_turn, start),
        )
        for e in state.geo.exams
    ]
    ends = {pid: until for pid, _, until in rights_ending(state, data)}
    lawyers = [
        LawyerOut(
            person_id=p.id,
            name=f"{p.first_name} {p.last_name}",
            level=p.level.replace("_", " "),
            office_id=person_office_id(state, fid, p),
            admissions=[labels.get(b, b) for b in p.admissions],
            right_ends=format_turn(ym_to_turn(*ends[p.id], start), start) if p.id in ends else None,
        )
        for p in staff
        if data.role(p.role).kind == "lawyer"
    ]
    options: list[AdmissionOptionOut] = []
    bars: list[str] = []
    for c in data.geo.cities:  # each city's bars, its default jurisdiction's first
        js = gj.city_jurisdictions(data, c.key) if data.world.jurisdictions else ()
        for b in [c.jurisdiction, *(b for j in js for b in j.bar)]:
            if b not in bars:
                bars.append(b)
    for b in list(bars):  # and the admissions a registration there rests on (the Irish roll)
        rules = data.geo.rules(b)
        for q in rules.registration_from if rules is not None else ():
            if q not in bars:
                bars.append(q)
    for b in bars:
        rules = data.geo.rules(b)
        if rules is None:
            continue
        name = labels.get(b, b)
        if rules.registration_of is not None:
            options.append(
                AdmissionOptionOut(route="register", jurisdiction=b, label=f"Register: {name}")
            )
            continue
        options.append(AdmissionOptionOut(route="exam", jurisdiction=b, label=f"Exam: {name}"))
        options.append(AdmissionOptionOut(route="motion", jurisdiction=b, label=f"Motion: {name}"))
    return OfficesOut(
        cities=cities,
        offices=offices,
        rules=juris,
        contracts=[
            ContractOut(
                office_id=c.office_id,
                offered=format_turn(c.offered_turn, start),
                starts=format_turn(c.start_turn, start),
                count=c.count,
                filled=c.filled,
            )
            for c in state.geo.contracts
            if c.firm_id == fid
        ],
        trainees=trainees,
        exams=exams,
        lawyers=lawyers,
        admission_options=options,
        seat_sizes=list(balance.geo.seat_sizes),
        lease_months=balance.geo.lease_months,
        fit_out_per_seat_cents=balance.geo.fit_out_per_seat_cents,
        lease_liabilities_cents=-reported(balances, fid, "2500_leases"),
    )


def _path(slug: str) -> Path:
    return saves.open_save(get_settings().resolved_save_dir(), slug)


def open_office_action(actor: int, body: OpenOfficeIn) -> OpenOffice:
    """The action the form asks for (also PT-M30f's preview of it)."""
    return OpenOffice(
        actor_id=actor,
        city=body.city,
        seats=body.seats,
        how=body.how,
        practice=body.practice,
        partner_id=body.partner_id,
        rival_key=body.rival_key,
        partners=body.partners,
        associates=body.associates,
        presence=body.presence,
        jurisdiction=body.jurisdiction,
    )


def _act(slug: str, make: Any) -> Path:
    path = _path(slug)
    state = saves.read_state(path)[0]
    actor = state.founder_of(state.player.id)
    if actor is None:
        raise NotFoundError("the firm has no player partner")
    saves.run_action(path, make(actor), loader.balance(), loader.game_data())
    return path


def _view(path: Path) -> OfficesOut:
    state, balances = saves.read_state(path)
    return offices_out(state, path, balances, loader.game_data(), loader.balance())


def make_offices_router(errors: dict[int | str, dict[str, Any]]) -> APIRouter:
    router = APIRouter()
    kw: dict[str, Any] = {"response_model": OfficesOut, "responses": errors}

    @router.get("/api/saves/{slug}/offices", operation_id="getOffices", **kw)
    def get_offices(slug: str) -> OfficesOut:
        return _view(_path(slug))

    @router.post("/api/saves/{slug}/offices", operation_id="openOffice", **kw)
    def open_office(slug: str, body: OpenOfficeIn) -> OfficesOut:
        return _view(
            _act(
                slug,
                lambda a: open_office_action(a, body),
            )
        )

    @router.post("/api/saves/{slug}/offices/{office_id}/close", operation_id="closeOffice", **kw)
    def close_office(slug: str, office_id: int) -> OfficesOut:
        return _view(_act(slug, lambda a: CloseOffice(actor_id=a, office_id=office_id)))

    @router.post(
        "/api/saves/{slug}/offices/{office_id}/training-contracts",
        operation_id="offerTrainingContracts",
        **kw,
    )
    def contracts(slug: str, office_id: int, body: ContractsIn) -> OfficesOut:
        return _view(
            _act(
                slug,
                lambda a: OfferTrainingContracts(actor_id=a, office_id=office_id, count=body.count),
            )
        )

    @router.post("/api/saves/{slug}/offices/admissions", operation_id="seekAdmission", **kw)
    def admission(slug: str, body: AdmissionIn) -> OfficesOut:
        return _view(
            _act(
                slug,
                lambda a: SeekAdmission(
                    actor_id=a,
                    person_id=body.person_id,
                    jurisdiction=body.jurisdiction,
                    route=body.route,
                ),
            )
        )

    @router.post("/api/saves/{slug}/offices/move", operation_id="moveLawyer", **kw)
    def move(slug: str, body: MoveIn) -> OfficesOut:
        return _view(
            _act(
                slug,
                lambda a: MoveLawyer(
                    actor_id=a, person_id=body.person_id, office_id=body.office_id
                ),
            )
        )

    return router
