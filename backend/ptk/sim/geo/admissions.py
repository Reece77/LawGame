"""Bar admissions (PT-M11; spec 11.1; bar_rules.yaml).

A lawyer may lead a matter only where they are admitted: the jurisdiction of the office whose
client it is (the home office: the scenario's home jurisdiction). In England and Wales a
solicitor (`ew`) may lead anything; a registered foreign lawyer (`ew_rfl`, a US lawyer in
London) only non-contentious work. A case in a court of another jurisdiction also needs its
lead admitted there, or admitted for that case alone (pro hac vice: a one-off fee to 6600,
where the jurisdiction offers it; none in England and Wales). Arbitration needs no admission.

Admission elsewhere comes by a bar exam (sat in the jurisdiction's exam months, the result
after `results_months`; stream `bar_exam`, 101, keyed (exam id,); its cost to 6200 and study
hours each month until the sitting), on motion after `motion_years` in practice where admitted
in a jurisdiction that counts, or by registering as a foreign lawyer in England and Wales.

PT-M19d (ADR PT-0022 15-16): registration is data for any jurisdiction (a bar with
`registration_of`), at its own cost where it gives one; an aptitude test is a route where a bar
offers one (`admission.aptitude`, its result by the same stream, keyed by the test's id); a
registration's right can end on a date for a lawyer with no other qualifying admission
(`registration_until`); a court can be open to a group of bars, dated (`court_access`); the
office's rules provider can forbid a lead (`may_staff`); and where no one may appear in a court
whose bar offers a local advocate (`local_advocate`), the lead leads through one, charged once
to the case (or always, where the provider makes it mandatory).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Final

from simcore.kernel.calendar import MONTHS_PER_YEAR, turn_to_ym
from simcore.people.models import Person

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.cities import matter_office_id, office_jurisdiction, person_office_id
from ptk.sim.geo.data import JurisdictionRules
from ptk.sim.geo.local import month_of
from ptk.sim.geo.models import AdmissionRecord, Exam, ExamKind, ProHacVice, with_admission
from ptk.sim.ledger import CASH, PROFESSIONAL_FEES, LedgerEntry, LedgerLine
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.models import Matter
from ptk.sim.state import GameState, with_person
from ptk.sim.streams import RngFactory

CONTENTIOUS: Final = frozenset({"case", "investigation"})

type YM = tuple[int, int]


def required_jurisdiction(state: GameState, matter: Matter, data: GameData) -> str:
    return office_jurisdiction(state, matter.firm_id, matter_office_id(state, matter), data)


def holds(person: Person, bar: str, data: GameData, ym: YM) -> bool:
    """PT-M19d: the person holds the bar's rights on `ym`: admitted in it, and, for a
    registration, still resting on a qualifying admission (`registration_until`)."""
    if bar not in person.admissions:
        return False
    rules = data.geo.rules(bar)
    if rules is None or rules.registration_of is None or not rules.registration_until:
        return True
    return registration_valid(person, rules, ym)


def registration_valid(person: Person, rules: JurisdictionRules, ym: YM) -> bool:
    if not rules.registration_from:
        return True
    for bar in rules.registration_from:
        until = rules.registration_until.get(bar)
        if bar in person.admissions and (until is None or ym <= until):
            return True
    return False


def court_access(person: Person, court: str, data: GameData, ym: YM) -> bool | None:
    """PT-M19d: a court open to a group of bars (None: the court has no such list)."""
    rows = data.geo.court_access.get(court)
    if rows is None:
        return None
    return any(r.open_on(ym) and any(holds(person, b, data, ym) for b in r.bars) for r in rows)


def court_ok(person: Person, matter: Matter, data: GameData, base: str, ym: YM) -> bool:
    """The matter's court admits the person: admitted there, arbitration, open to a bar they
    hold (PT-M19d), pro hac vice offered (granted at a fee when they lead), or a local
    advocate offered (instructed when they lead, PT-M19d)."""
    if matter.court is None:
        return True
    group = court_access(person, matter.court, data, ym)
    if group:
        return True
    cj = data.geo.court_jurisdiction(matter.court)
    if cj is None:
        return group is None
    if cj == base or cj in person.admissions:
        return True
    rules = data.geo.rules(cj)
    return rules is not None and (
        rules.pro_hac_vice_cents is not None or rules.local_advocate is not None
    )


def admitted_for(person: Person, matter: Matter, jurisdiction: str, data: GameData, ym: YM) -> bool:
    """Admitted where the matter's office is, or registered there as a foreign lawyer where
    the jurisdiction lets one lead non-contentious work (the RFL rule for London; PT-M19c:
    bar_rules.yaml `registration_of`; PT-M19d: while the registration's right lasts)."""
    if jurisdiction in person.admissions:
        return True
    reg = data.geo.registration_for(jurisdiction)
    if reg is not None and holds(person, reg.key, data, ym):
        rules = data.geo.rules(jurisdiction)
        return rules is not None and rules.foreign_lead and matter.kind not in CONTENTIOUS
    return False


def may_lead(state: GameState, person: Person, matter: Matter, data: GameData) -> bool:
    return lead_check(state, matter, data)(person)


def lead_check(state: GameState, matter: Matter, data: GameData) -> Callable[[Person], bool]:
    """The staffing rule's filter for a matter's lead: admitted, the court open to them, and
    (PT-M19d) the office's rules provider's `may_staff`."""
    if not data.geo.jurisdictions:
        return lambda _p: True
    from ptk.sim.geo.presence import staff_ok

    base = required_jurisdiction(state, matter, data)
    ym = month_of(state)
    office = state.geo.office(matter_office_id(state, matter))
    return lambda p: (
        admitted_for(p, matter, base, data, ym)
        and court_ok(p, matter, data, base, ym)
        and staff_ok(state, office, p, matter, data)
    )


def needs_pro_hac_vice(
    person: Person, matter: Matter, data: GameData, base: str, ym: YM
) -> str | None:
    """The court's bar where the lead is not admitted and must appear some other way."""
    if matter.court is not None and court_access(person, matter.court, data, ym):
        return None
    cj = data.geo.court_jurisdiction(matter.court)
    if cj is None or cj == base or cj in person.admissions:
        return None
    return cj


def advocate_needed(
    state: GameState, person: Person, matter: Matter, data: GameData, base: str, ym: YM
) -> str | None:
    """PT-M19d: the bar whose local advocate leads this case in court (None: none): where the
    court's jurisdiction's provider makes one mandatory, or where the lead may not appear and
    the court's bar offers no pro hac vice but a local advocate."""
    from ptk.sim.geo.jurisdictions import provider

    cj = data.geo.court_jurisdiction(matter.court)
    if cj is None:
        return None
    rules = data.geo.rules(cj)
    if rules is None or rules.local_advocate is None:
        return None
    jur = data.world.of_bar(cj) if data.world.jurisdictions else None
    if jur is not None and provider(jur).advocate_required(matter, cj, data, ym):
        return cj
    if needs_pro_hac_vice(person, matter, data, base, ym) is None:
        return None
    return cj if rules.pro_hac_vice_cents is None else None


def pro_hac_vice_month(
    state: GameState, data: GameData
) -> tuple[GameState, tuple[LedgerEntry, ...], tuple[LogItem, ...]]:
    """Phase 4, after staffing: each case led by someone not admitted in its court is admitted
    for it (once a lead and case), at the jurisdiction's fee to 6600."""
    if not data.geo.jurisdictions:
        return state, (), ()
    firm_id = state.player.id
    granted = {(g.matter_id, g.person_id) for g in state.geo.pro_hac_vice}
    new: list[ProHacVice] = []
    entries: list[LedgerEntry] = []
    ym = month_of(state)
    advised: list[Matter] = []
    for m in state.market.open_matters(firm_id):
        if m.lead_id is None or m.court is None or (m.id, m.lead_id) in granted:
            continue
        lead = state.person(m.lead_id)
        base = required_jurisdiction(state, m, data)
        if m.advocate is None and (bar := advocate_needed(state, lead, m, data, base, ym)):
            advised.append(replace(m, advocate=bar))  # PT-M19d: a local advocate, once
            entries.extend(_advocate_fee(state, m, bar, data))
            continue
        if m.advocate is not None:
            continue
        cj = needs_pro_hac_vice(lead, m, data, base, ym)
        if cj is None:
            continue
        rules = data.geo.rules(cj)
        if rules is None or rules.pro_hac_vice_cents is None:
            continue
        new.append(ProHacVice(m.id, lead.id, cj, state.turn))
        office = matter_office_id(state, m) or None
        if rules.pro_hac_vice_cents:
            entries.append(
                LedgerEntry(
                    turn=state.turn,
                    firm_id=firm_id,
                    memo=f"Pro hac vice: {m.name}",
                    lines=(
                        LedgerLine(PROFESSIONAL_FEES, rules.pro_hac_vice_cents, office_id=office),
                        LedgerLine(CASH, -rules.pro_hac_vice_cents, office_id=office),
                    ),
                )
            )
    if advised:
        from ptk.sim.matters.intake import with_matter

        market = state.market
        for m in advised:
            market = with_matter(market, m)
        state = replace(state, market=market)
    if not new:
        return state, tuple(entries), ()
    rows = tuple(sorted((*state.geo.pro_hac_vice, *new), key=lambda g: (g.matter_id, g.person_id)))
    return replace(state, geo=replace(state.geo, pro_hac_vice=rows)), tuple(entries), ()


def _advocate_fee(
    state: GameState, matter: Matter, bar: str, data: GameData
) -> tuple[LedgerEntry, ...]:
    """PT-M19d: the local advocate's fee, once, at the bar's rate on the case's expected fees
    (to 6600, the matter's office)."""
    rules = data.geo.rules(bar)
    assert rules is not None and rules.local_advocate is not None
    fee = matter.expected_fees_cents * rules.local_advocate.fee_bp // 10_000  # tunable-exempt: bp
    if fee <= 0:
        return ()
    office = matter_office_id(state, matter) or None
    return (
        LedgerEntry(
            turn=state.turn,
            firm_id=matter.firm_id,
            memo=f"Local advocate ({rules.label}): {matter.name}",
            lines=(
                LedgerLine(PROFESSIONAL_FEES, fee, office_id=office),
                LedgerLine(CASH, -fee, office_id=office),
            ),
        ),
    )


# --- Admission elsewhere ------------------------------------------------------------------------


def years_admitted(state: GameState, person: Person, data: GameData) -> float:
    """Years in practice: from the person's qualification (their class year or birth estimate)."""
    rec = [r for r in state.geo.admissions if r.person_id == person.id]
    if rec:
        return (state.turn - min(r.turn for r in rec)) / MONTHS_PER_YEAR + _years_before(person)
    return _years_before(person)


def _years_before(person: Person) -> float:
    """A lawyer's years of practice at game start or hire, from their level (ADR PT-0006 1)."""
    level = person.level
    if level.startswith("associate_"):
        return float(int(level.rsplit("_", 1)[1]) - 1)
    return {
        "senior_associate": 8.0,
        "counsel": 9.0,
        "income_partner": 9.0,
        "equity_partner": 12.0,
    }.get(level, 0.0)  # tunable-exempt: the ladder's years (spec 5.2)


def next_sitting(turn: int, start: tuple[int, int], months: tuple[int, ...]) -> int:
    """The first turn after `turn` whose month is an exam month."""
    for k in range(1, MONTHS_PER_YEAR + 1):
        if turn_to_ym(turn + k, start)[1] in months:
            return turn + k
    return turn + MONTHS_PER_YEAR


def start_admission(
    state: GameState,
    person_id: int,
    jurisdiction: str,
    kind: str,
    data: GameData,
    balance: Balance,
) -> tuple[GameState, tuple[LedgerEntry, ...], tuple[LogItem, ...]]:
    """Enter a lawyer for a bar exam or apply on motion; or register a foreign lawyer (at once).
    Raises ValueError where the rules do not allow it."""
    person = state.person(person_id)
    rules = data.geo.rules(jurisdiction)
    if rules is None:
        raise ValueError(f"no bar rules for {jurisdiction!r}")
    if jurisdiction in person.admissions:
        raise ValueError(f"already admitted in {rules.label}")
    if any(e.person_id == person_id and e.jurisdiction == jurisdiction for e in state.geo.exams):
        raise ValueError("an admission is already in progress")
    firm_id = state.player.id
    office = person_office_id(state, firm_id, person) or None
    turn = state.turn
    adm = rules.admission
    if rules.registration_of is not None:  # PT-M19c: a registration, not an admission
        if not registration_valid(person, rules, month_of(state)) or not (
            set(rules.registration_from) & set(person.admissions)
        ):
            allowed = list(rules.registration_from)
            raise ValueError(f"{rules.label} registers lawyers admitted in {allowed}")
        state = admit(state, person_id, jurisdiction, "rfl")
        cost = rules.registration_cost_cents  # PT-M19d: the bar's own fee, where it gives one
        if cost is None:
            cost = balance.geo.rfl_cost_cents
        return state, _fee(turn, firm_id, "Registration as a foreign lawyer", cost, office), ()
    if kind == "motion":
        if reason := motion_ok(state, person, rules, data):
            raise ValueError(reason)
        result, cost = turn + adm.motion_months, adm.motion_cost_cents
    elif kind == "aptitude":  # PT-M19d: a transfer test
        apt = adm.aptitude
        if apt is None:
            raise ValueError(f"{rules.label} has no aptitude test")
        if not set(apt.from_bars) & set(person.admissions):
            raise ValueError(
                f"{rules.label}'s aptitude test is for lawyers of {list(apt.from_bars)}"
            )
        result, cost = turn + apt.months, apt.cost_cents
    else:
        if not adm.exam:
            raise ValueError(f"{rules.label} has no exam")
        result = next_sitting(turn, state.save_meta.start_ym, adm.exam_months) + adm.results_months
        cost = adm.exam_cost_cents
    geo = state.geo
    exam_kind: ExamKind = (
        "motion" if kind == "motion" else "aptitude" if kind == "aptitude" else "exam"
    )
    exam = Exam(geo.next_exam_id, person_id, jurisdiction, exam_kind, turn, result)
    state = replace(state, geo=replace(geo, exams=(*geo.exams, exam), next_exam_id=exam.id + 1))
    memo = f"{_MEMOS[exam_kind]}: {rules.label}"
    return state, _fee(turn, firm_id, memo, cost, office), ()


_MEMOS: Final[dict[str, str]] = {
    "motion": "Admission on motion",
    "exam": "Bar exam",
    "aptitude": "Aptitude test",
}


def motion_ok(
    state: GameState, person: Person, rules: JurisdictionRules, data: GameData
) -> str | None:
    """Why the bar does not admit the person on motion (None: it does)."""
    adm = rules.admission
    if adm.motion_years is None:
        return f"{rules.label} does not admit on motion"
    if not set(adm.motion_from) & set(person.admissions):
        return f"{rules.label} admits on motion only from {list(adm.motion_from)}"
    if years_admitted(state, person, data) < adm.motion_years:
        return f"motion needs {adm.motion_years} years in practice"
    return None


def _fee(
    turn: int, firm_id: int, memo: str, cost: int, office: int | None
) -> tuple[LedgerEntry, ...]:
    from ptk.sim.ledger import RECRUITING

    if cost <= 0:
        return ()
    return (
        LedgerEntry(
            turn=turn,
            firm_id=firm_id,
            memo=memo,
            lines=(
                LedgerLine(RECRUITING, cost, office_id=office),
                LedgerLine(CASH, -cost, office_id=office),
            ),
        ),
    )


def admit(state: GameState, person_id: int, jurisdiction: str, how: str) -> GameState:
    person = state.person(person_id)
    if jurisdiction in person.admissions:
        return state
    bars = tuple(sorted({*person.admissions, jurisdiction}))
    state = with_person(state, replace(person, admissions=bars))
    record = AdmissionRecord(person_id, jurisdiction, state.turn, how)  # type: ignore[arg-type]
    return replace(state, geo=with_admission(state.geo, record))


def exams_month(
    state: GameState, rng: RngFactory, data: GameData
) -> tuple[GameState, tuple[LogItem, ...]]:
    """Phase 8: results due this month (a motion is granted; an exam passes by its draw)."""
    due = [e for e in state.geo.exams if e.result_turn <= state.turn]
    if not due:
        return state, ()
    logs: list[LogItem] = []
    staff = set(state.staff_ids(state.player.id))
    for exam in due:
        if exam.person_id not in staff:
            continue
        rules = data.geo.rules(exam.jurisdiction)
        assert rules is not None
        if exam.kind == "motion":
            passed = True
        else:
            u = float(rng.stream(state.turn, "bar_exam", exam.id).random())
            apt = rules.admission.aptitude
            pass_bp = apt.pass_bp if exam.kind == "aptitude" and apt else rules.admission.pass_bp
            passed = u < pass_bp / 10_000  # tunable-exempt: bp
        if passed:
            state = admit(state, exam.person_id, exam.jurisdiction, exam.kind)
        person = state.person(exam.person_id)
        logs.append(
            inbox_item(
                state.turn,
                state.player.id,
                "bar_admitted" if passed else "bar_failed",
                link_kind="person",
                link_id=person.id,
                name=f"{person.first_name} {person.last_name}",
                jurisdiction=rules.label,
            )
        )
    left = tuple(e for e in state.geo.exams if e.result_turn > state.turn)
    return replace(state, geo=replace(state.geo, exams=left)), tuple(logs)


def studying(state: GameState, data: GameData) -> dict[int, int]:
    """Study hours a month (tenths) of those with an exam still to sit (non-billable)."""
    out: dict[int, int] = {}
    for e in state.geo.exams:
        if e.kind == "motion":
            continue
        rules = data.geo.rules(e.jurisdiction)
        if rules is None:
            continue
        apt = rules.admission.aptitude
        hours = apt.study_hours if e.kind == "aptitude" and apt else rules.admission.study_hours
        out[e.person_id] = out.get(e.person_id, 0) + hours * 10
    return out
