"""Practice saves (PT-M7): ready-made positions to learn on. `pt-2008` is a 60-lawyer firm in
June 2008, three months before Lehman, with a corporate associate who is a partnership
candidate in December 2008 (the brief's manual check: get the firm through the crash).
`pt-2022` (PT-M14) is a 120-lawyer firm (stage 3) in December 2022, a month after ChatGPT:
decide the firm's AI strategy. `pt-risk` (PT-M15) is `pt-2008` with a malpractice claim whose
claimant has just offered to settle, a second claim about to surface, and a client-account
shortfall found at the month's reconciliation (its critical event arrives next month).
`pt-brussels` (PT-M20) is `pt-2008` with a Brussels office under the EU institutions (a
competition team lifted from Stibbe, through the engine's own OpenOffice action) and an EU
merger filing open there for one of Brussels's clients, made through intake's own calls
(`new_matter`, `open_checked`). It tests the path, not the market: no seed reaches a Brussels
competition matter by normal play (PT-M20 decision 8; a frame defect owned by PT-M23).

Built, not hand-written: the biglaw spin-out plays from January 2005 to June 2008 over the pure
sim (critical events take their first choice, events written with the mock adapter), so the
macro history, the rivals and the market are 2008's; then the firm grows at once to about 60
lawyers: lateral equity partners through PT-M4's arrival hook with their clients, income
partners and associates at their levels, panels worth the firm's capacity and the partners'
capital. Deterministic: the same data give the same save. Outside the sim (it writes a file).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

import numpy as np
from simcore.hiring.models import PersonState
from simcore.hiring.records import with_people, with_person_states, with_reveals
from simcore.kernel.calendar import turn_to_ym, ym_to_turn
from simcore.kernel.money import Cents
from simcore.people.generator import people_gen_stream
from simcore.people.models import Employment
from simcore.people.reveal import new_reveal_state
from simcore_llm.offline import MockLLMAdapter
from simcore_llm.settings import LLMSettings

from ptk.db import core
from ptk.db.billing_io import write_client_book
from ptk.db.core import make_sessionmaker, shared_engine
from ptk.db.saves import save_path
from ptk.db.state_io import insert_new, write_billing
from ptk.events.service import Writer, write_pending_events
from ptk.sim.billing.models import ClientBookEntry
from ptk.sim.data_models import Balance, GameData
from ptk.sim.decisions import Decisions
from ptk.sim.errors import InvalidActionError, SaveExistsError
from ptk.sim.geo.regions import home_bar
from ptk.sim.interfaces import LateralArrival, partner_flight
from ptk.sim.ledger import CASH, PARTNERS_CAPITAL, BalanceKey, LedgerEntry, apply_entries, reported
from ptk.sim.matters.intake import with_relationship
from ptk.sim.matters.models import Relationship
from ptk.sim.recruitment.pay import firm_pay_cents
from ptk.sim.setup import new_game
from ptk.sim.staff import new_person
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory
from ptk.sim.turn import advance_turn

SETTLED_MONTHS: Final = 24  # tunable-exempt: months the grown firm runs before the save opens
PARTNER_LEVELS: Final = ("equity_partner", "income_partner")
CANDIDATE_LEVEL: Final = "associate_7"
MAX_CLIENT_FEES_CENTS: Final = 400_000_000  # tunable-exempt: no one client above $4M a year
PRACTICE_SEARCH: Final = 950  # people_gen search id for practice saves' staff (no real search)
CANDIDATE_PRACTICE: Final = "corporate_ma"
# The grown firm by practice: (practice, lateral equity partners, income partners, associates)
GROWTH: Final = (
    (
        "corporate_ma",
        3,
        2,
        (
            "associate_1",
            "associate_1",
            "associate_2",
            "associate_2",
            "associate_3",
            "associate_4",
            "associate_5",
            "associate_6",
            "associate_7",
        ),
    ),
    (
        "private_equity",
        2,
        1,
        ("associate_1", "associate_2", "associate_3", "associate_4", "associate_6"),
    ),
    (
        "banking_finance",
        1,
        1,
        ("associate_1", "associate_2", "associate_2", "associate_3", "associate_5"),
    ),
    ("capital_markets", 1, 0, ("associate_1", "associate_4")),
    (
        "commercial_litigation",
        2,
        2,
        (
            "associate_1",
            "associate_1",
            "associate_2",
            "associate_3",
            "associate_4",
            "associate_5",
            "associate_6",
        ),
    ),
    ("restructuring", 1, 0, ("associate_2", "associate_3", "associate_4")),
    ("real_estate", 1, 1, ("associate_1", "associate_1", "associate_3", "associate_5")),
    ("white_collar", 1, 0, ("associate_2", "associate_3")),
)


@dataclass(frozen=True, slots=True)
class PracticeSave:
    key: str
    label: str
    seed: int
    scenario: str
    until_ym: tuple[int, int]
    capital_cents: int  # partners' capital paid in at the jump
    lateral_comp_cents: int
    lateral_book_cents: int
    fees_per_lawyer_cents: int  # the panels the firm is given, a year per lawyer at standard
    copies: int = 1  # PT-M14: the GROWTH table hired this many times (pt-2022: stage 3)
    risk_demo: bool = False  # PT-M15: stage a claim, a second on its way and a shortfall
    brussels_demo: bool = False  # PT-M20: a Brussels office with an EU merger filing open
    capital_demo: str = ""  # PT-M24: "london" (a London office) or "offer" (an ABS, an offer)
    funding_demo: bool = False  # PT-M26: open mass-torts cases a funder will take as a portfolio
    cases_demo: bool = False  # PT-M30a: a case with an offer to settle and one listed for trial


PRACTICE_SAVES: Final = {
    "pt-2008": PracticeSave(
        key="pt-2008",
        label="June 2008: a 60-lawyer firm before the crash",
        seed=2008,
        scenario="biglaw_spinout",
        until_ym=(2008, 6),
        capital_cents=1_500_000_000,  # tunable-exempt: the practice save's own setting, $15M
        lateral_comp_cents=150_000_000,  # tunable-exempt: $1.5M
        lateral_book_cents=250_000_000,  # tunable-exempt: $2.5M
        fees_per_lawyer_cents=80_000_000,  # tunable-exempt: $800k
    ),
    # PT-M15 (the e2e): a claim to settle under the policy and a client-account shortfall
    "pt-risk": PracticeSave(
        key="pt-risk",
        label="June 2008: a malpractice claim on the desk and a client-account shortfall",
        seed=2008,
        scenario="biglaw_spinout",
        until_ym=(2008, 6),
        capital_cents=1_500_000_000,  # tunable-exempt: as pt-2008
        lateral_comp_cents=150_000_000,  # tunable-exempt: as pt-2008
        lateral_book_cents=250_000_000,  # tunable-exempt: as pt-2008
        fees_per_lawyer_cents=80_000_000,  # tunable-exempt: as pt-2008
        risk_demo=True,
    ),
    # PT-M20 (the e2e): staff an EU merger filing in a Brussels office (the path, not the market)
    "pt-brussels": PracticeSave(
        key="pt-brussels",
        label="June 2008: a Brussels office with an EU merger filing to staff",
        seed=2008,
        scenario="biglaw_spinout",
        until_ym=(2008, 6),
        capital_cents=1_500_000_000,  # tunable-exempt: as pt-2008
        lateral_comp_cents=150_000_000,  # tunable-exempt: as pt-2008
        lateral_book_cents=250_000_000,  # tunable-exempt: as pt-2008
        fees_per_lawyer_cents=80_000_000,  # tunable-exempt: as pt-2008
        brussels_demo=True,
    ),
    # PT-M19 (the e2e): open London a month before the referendum and watch sterling fall
    "pt-2016": PracticeSave(
        key="pt-2016",
        label="May 2016: a 60-lawyer firm a month before the EU referendum",
        seed=2022,  # tunable-exempt: a seed whose unmanaged firm is alive in May 2016
        scenario="biglaw_spinout",
        until_ym=(2016, 5),
        capital_cents=2_500_000_000,  # tunable-exempt: the practice save's own setting, $25M
        lateral_comp_cents=200_000_000,  # tunable-exempt: $2M
        lateral_book_cents=350_000_000,  # tunable-exempt: $3.5M
        fees_per_lawyer_cents=100_000_000,  # tunable-exempt: $1M
    ),
    # PT-M24 (the e2e): convert a London office to an ABS; take a private-equity stake in one
    "pt-london": PracticeSave(
        key="pt-london",
        label="May 2016: a London office that may become an ABS",
        seed=2022,  # tunable-exempt: as pt-2016
        scenario="biglaw_spinout",
        until_ym=(2016, 5),
        capital_cents=2_500_000_000,  # tunable-exempt: as pt-2016
        lateral_comp_cents=200_000_000,  # tunable-exempt: as pt-2016
        lateral_book_cents=350_000_000,  # tunable-exempt: as pt-2016
        fees_per_lawyer_cents=100_000_000,  # tunable-exempt: as pt-2016
        capital_demo="london",
    ),
    "pt-capital": PracticeSave(
        key="pt-capital",
        label="November 2017: a London ABS with a private-equity offer on the desk",
        seed=2022,  # tunable-exempt: as pt-2016
        scenario="biglaw_spinout",
        until_ym=(2016, 5),
        capital_cents=2_500_000_000,  # tunable-exempt: as pt-2016
        lateral_comp_cents=200_000_000,  # tunable-exempt: as pt-2016
        lateral_book_cents=350_000_000,  # tunable-exempt: as pt-2016
        fees_per_lawyer_cents=100_000_000,  # tunable-exempt: as pt-2016
        capital_demo="offer",
    ),
    # PT-M26 (the e2e): take a portfolio deal over contingency cases; draw against receivables
    "pt-funding": PracticeSave(
        key="pt-funding",
        label="June 2016: contingency cases a funder will take as a portfolio",
        seed=2022,  # tunable-exempt: as pt-2016
        scenario="biglaw_spinout",
        until_ym=(2016, 5),
        capital_cents=2_500_000_000,  # tunable-exempt: as pt-2016
        lateral_comp_cents=200_000_000,  # tunable-exempt: as pt-2016
        lateral_book_cents=350_000_000,  # tunable-exempt: as pt-2016
        fees_per_lawyer_cents=100_000_000,  # tunable-exempt: as pt-2016
        funding_demo=True,
    ),
    # PT-M30a (the e2e): settle one commercial case and take another to a verdict
    "pt-cases": PracticeSave(
        key="pt-cases",
        label="June 2016: a case with an offer to settle and another listed for trial",
        seed=2022,  # tunable-exempt: as pt-2016
        scenario="biglaw_spinout",
        until_ym=(2016, 5),
        capital_cents=2_500_000_000,  # tunable-exempt: as pt-2016
        lateral_comp_cents=200_000_000,  # tunable-exempt: as pt-2016
        lateral_book_cents=350_000_000,  # tunable-exempt: as pt-2016
        fees_per_lawyer_cents=100_000_000,  # tunable-exempt: as pt-2016
        cases_demo=True,
    ),
    # PT-M14 (the brief's manual check): decide the firm's AI strategy a month after ChatGPT
    "pt-2022": PracticeSave(
        key="pt-2022",
        label="December 2022: a 120-lawyer firm as generative AI arrives",
        seed=2022,
        scenario="biglaw_spinout",
        until_ym=(2022, 12),
        capital_cents=3_000_000_000,  # tunable-exempt: the practice save's own setting, $30M
        lateral_comp_cents=250_000_000,  # tunable-exempt: $2.5M
        lateral_book_cents=400_000_000,  # tunable-exempt: $4M
        fees_per_lawyer_cents=110_000_000,  # tunable-exempt: $1.1M
        copies=2,
    ),
}


def build(
    spec: PracticeSave, data: GameData, balance: Balance
) -> tuple[GameState, list[LedgerEntry]]:
    """The practice position in memory: its state and every ledger entry since January 2005."""
    made = new_game(
        name=spec.key,
        firm_name="Practice & Partners LLP",
        master_seed=spec.seed,
        scenario_id=spec.scenario,
        difficulty="standard",
        data=data,
        balance=balance,
    )
    state, entries = made.state, list(made.ledger_entries)
    balances = dict(apply_entries({}, entries))
    rng = RngFactory(spec.seed)
    writer = Writer(MockLLMAdapter(), LLMSettings(), lambda: 1_000_000.0)
    until = ym_to_turn(*spec.until_ym, state.save_meta.start_ym)
    grown = until - SETTLED_MONTHS
    while state.turn < until and not state.ended:
        if state.turn >= grown:
            state, more = _grow(state, spec, rng, data, balance, balances, state.turn == grown)
            entries += more
            balances = dict(apply_entries(balances, more))
        result = advance_turn(
            state, Decisions(), rng, balance, data, balances, answer_critical=True
        )
        entries += result.ledger_entries
        balances = dict(apply_entries(balances, result.ledger_entries))
        state = write_pending_events(
            result.new_state, reported(balances, state.player.id, CASH), writer, balance, data
        )
    state, more = _grow(state, spec, rng, data, balance, balances, False)
    entries += more
    state = _candidate(state, data)
    return _at_stage(state, data, balance), entries


def _at_stage(state: GameState, data: GameData, balance: Balance) -> GameState:
    """PT-M8: the grown firm opens at the stage its lawyers give (spec 3), as phase 10 would
    set it at the month's end, so the seats of its stage can be filled at once."""
    from ptk.sim.firmorg.rules import lawyer_count
    from ptk.sim.partnership.formulas import stage_for
    from ptk.sim.state import with_firm

    firm = state.player
    stage = max(
        firm.stage, stage_for(lawyer_count(state, firm.id, data), balance.partnership.stages)
    )
    return with_firm(state, replace(firm, stage=stage))


def _roster(state: GameState, data: GameData) -> dict[tuple[str, str], int]:
    """The firm's lawyers by practice and kind: equity partner, income partner or associate."""
    out: dict[tuple[str, str], int] = {}
    for e in state.staff(state.player.id):
        p = state.person(e.person_id)
        role = data.role(p.role)
        if role.kind == "lawyer" and role.practice and e.status == "active":
            kind = p.level if p.level in PARTNER_LEVELS else "associate"
            key = (role.practice, kind)
            out[key] = out.get(key, 0) + 1
    return out


def _grow(
    state: GameState,
    spec: PracticeSave,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
    balances: dict[BalanceKey, Cents],
    first: bool,
) -> tuple[GameState, list[LedgerEntry]]:
    """The firm brought to the GROWTH table: all of it when it jumps (`first`, with the
    partners' capital and the clients to feed it), and its leavers replaced each month after."""
    firm = state.player
    entries: list[LedgerEntry] = []
    if first:
        entries.append(
            LedgerEntry.transfer(
                turn=state.turn,
                firm_id=firm.id,
                memo="Partners' capital (practice save)",
                debit=CASH,
                credit=PARTNERS_CAPITAL,
                amount=spec.capital_cents,
            )
        )
        balances = dict(apply_entries(balances, entries))
    n = 0

    def person(practice: str, level: str):
        nonlocal n
        n += 1
        pid = max(p.id for p in state.people) + 1
        return new_person(
            people_gen_stream(rng, state.turn, PRACTICE_SEARCH, n),
            data,
            balance,
            state.turn,
            data.practice_role(practice),
            level,
            person_id=pid,
            city=firm.home_city,
            jurisdiction=home_bar(data, state.save_meta.scenario_id),
        )

    def observe(st: GameState, p) -> GameState:
        reveal = new_reveal_state(
            observer_id=firm.id, person=p, turn=st.turn, rng=rng, data=data, balance=balance
        )
        return with_reveals(st, [reveal])

    have: dict[tuple[str, str], int] = {} if first else _roster(state, data)
    for practice, equity, income, associates in GROWTH:
        want_equity = equity * spec.copies - have.get((practice, "equity_partner"), 0)
        for _ in range(want_equity):
            p = replace(person(practice, "equity_partner"), book_cents=spec.lateral_book_cents)
            state = observe(with_people(state, [p]), p)
            res = partner_flight().arrive(
                state,
                LateralArrival(p.id, firm.id, None, spec.lateral_comp_cents, 0),
                draws=_draws(rng, state.turn, p.id),
                balance=balance,
                data=data,
                balances=balances,
            )
            state = res.state
            entries += res.entries
            balances = dict(apply_entries(balances, res.entries))
        juniors = associates * spec.copies
        gone = 0 if first else have.get((practice, "associate"), 0)
        want_income = max(0, income * spec.copies - have.get((practice, "income_partner"), 0))
        # a leaver's replacement comes in at the table's middle
        middle = associates[len(associates) // 2 :] * spec.copies
        hires = juniors if first else middle[: max(0, len(juniors) - gone)]
        for level in ("income_partner",) * want_income + hires:
            p = person(practice, level)
            state = observe(with_people(state, [p]), p)
            salary = firm_pay_cents(
                data,
                balance,
                level,
                turn_to_ym(state.turn, state.save_meta.start_ym),
                firm.home_city,
                firm.pay_policy,
            )
            employment = Employment(
                id=state.next_id("employment"),
                person_id=p.id,
                entity_id=firm.id,
                start_turn=state.turn,
                salary_cents=salary,
            )
            state = replace(state, employments=(*state.employments, employment))
            state = with_person_states(
                state, [PersonState(person_id=p.id, morale=balance.morale.start)]
            )
    return _panels(state, spec, data, balance), entries


def _candidate(state: GameState, data: GameData) -> GameState:
    """The save's partnership candidate: a strong seventh-year in corporate (an eighth-year
    from September, up for the December vote), the firm's most senior corporate associate."""
    role = data.practice_role(CANDIDATE_PRACTICE).key
    mine = [
        state.person(e.person_id)
        for e in state.staff(state.player.id)
        if e.status == "active"
        and state.person(e.person_id).role == role
        and state.person(e.person_id).level not in PARTNER_LEVELS
    ]
    p = max(mine, key=lambda p: (p.level <= CANDIDATE_LEVEL, p.level, -p.id))
    return with_people(
        state,
        [
            replace(
                p,
                level=CANDIDATE_LEVEL,
                skills=type(p.skills)(tuple((k, max(v, 13.0)) for k, v in p.skills.items)),
            )
        ],
    )


def _draws(rng: RngFactory, turn: int, person_id: int) -> Callable[[], np.random.Generator]:
    return lambda: rng.stream(turn, "misc", person_id)


def _panels(
    state: GameState,
    spec: PracticeSave,
    data: GameData,
    balance: Balance,
) -> GameState:
    """Clients for the grown firm, largest first, each in a partner's practice, until the
    clients' wallets in those practices reach the firm's capacity (a rough panel size)."""
    from ptk.sim.matters.market import base_monthly_demand, firm_reputation, player_share, wallets
    from ptk.sim.rivals.market import appeal_table

    firm = state.player.id
    grown = {practice for practice, *_ in GROWTH}
    partners = [
        (e.person_id, practice)
        for e in sorted(state.staff(firm), key=lambda e: e.person_id)
        if e.status == "active"
        and state.person(e.person_id).level in PARTNER_LEVELS
        and (practice := data.role(state.person(e.person_id).role).practice) in grown
    ]
    lawyers = sum(
        1 for e in state.staff(firm) if data.role(state.person(e.person_id).role).kind == "lawyer"
    )
    target = lawyers * spec.fees_per_lawyer_cents
    shares = wallets(state.market.clients, data, balance, state.turn, state.save_meta.start_ym)
    demand = base_monthly_demand(data)
    keys = data.practice_keys
    have = {r.client_id for r in state.market.relationships if r.firm_id == firm}
    reps = {p: firm_reputation(state, firm, p, balance) for p in keys}
    # the live table (a rival formed this month is on panels before the month's own is made)
    appeals = dict(appeal_table(state.rivals, data, balance).appeals) or None

    def expected(rel: Relationship) -> float:
        client = state.market.client(rel.client_id)
        return sum(
            shares.wallet(rel.client_id, keys.index(p), demand)
            * 12
            * player_share(client, rel, p, reps[p], False, data, balance, appeals)
            for p in rel.practices
        )

    total = sum(expected(r) for r in state.market.relationships if r.firm_id == firm)
    market = state.market
    i = 0
    for client in sorted(market.clients, key=lambda c: (-c.revenue_bn, c.id)):
        if total >= target or not partners:
            break
        if client.id in have or (client.real and _failing(client.name, data)):
            continue
        pid, practice = partners[i % len(partners)]
        rel = Relationship(
            client_id=client.id,
            firm_id=firm,
            score=55.0,
            partner_id=pid,
            practices=(practice,),
            since_turn=state.turn,
            last_instructed_turn=state.turn,
        )
        fees = expected(rel)
        if not 0 < fees <= MAX_CLIENT_FEES_CENTS:
            continue
        market = with_relationship(market, rel)
        total += fees
        i += 1
    return replace(state, market=market)


def _failing(name: str, data: GameData) -> bool:
    """History's failing clients are left out of the practice panels (the save is for learning
    the crash, not for losing its first clients to it)."""
    return any(c.name == name and c.fails is not None for c in data.clients.real_clients)


# PT-M12: a practice position is built once per process and data (deterministic, and the
# state is immutable): later saves and copies (`slug`) start from it instead of replaying
# from January 2005 (pt-2022 replays 216 months)
_BUILT: dict[tuple[str, int, int], tuple[GameState, tuple[LedgerEntry, ...]]] = {}


def _built(
    spec: PracticeSave, data: GameData, balance: Balance
) -> tuple[GameState, list[LedgerEntry]]:
    key = (spec.key, id(data), id(balance))
    if key not in _BUILT:
        made, made_entries = build(spec, data, balance)
        _BUILT[key] = (made, tuple(made_entries))
    state, entries = _BUILT[key]
    return state, list(entries)


def create_practice_save(
    save_dir: Path, key: str, data: GameData, balance: Balance, slug: str | None = None
) -> Path:
    """Write the practice save `key` as a new save (refused if the slug exists)."""
    spec = PRACTICE_SAVES[key]
    path = save_path(save_dir, slug or spec.key)
    if path.exists():
        raise SaveExistsError(f"a save named {slug or spec.key!r} already exists")
    state, entries = _built(spec, data, balance)
    book: tuple[ClientBookEntry, ...] = ()
    if spec.risk_demo:
        state, more, book = risk_demo(state, spec, data, balance, entries)
        entries += more
    if spec.brussels_demo:
        state, more = brussels_demo(state, spec, data, balance, entries)
        entries += more
    if spec.capital_demo:
        state, more = capital_demo(state, spec, data, balance, entries)
        entries += more
    if spec.funding_demo:
        state, more = funding_demo(state, spec, data, balance, entries)
        entries += more
    if spec.cases_demo:
        state, more = cases_demo(state, spec, data, balance, entries)
        entries += more
    meta = replace(state.save_meta, name=slug or spec.key)
    state = replace(state, save_meta=meta)
    save_dir.mkdir(parents=True, exist_ok=True)
    core.upgrade_new(path)
    sessions = make_sessionmaker(shared_engine(path))
    with sessions() as session, session.begin():
        insert_new(session, state, tuple(entries))
        write_billing(session, state.billing)
        write_client_book(session, book)  # PT-M15: the demo's money on account and shortfall
    return path


def risk_demo(
    state: GameState,
    spec: PracticeSave,
    data: GameData,
    balance: Balance,
    entries: list[LedgerEntry],
) -> tuple[GameState, list[LedgerEntry], tuple[ClientBookEntry, ...]]:
    """PT-M15's demo, staged through the engine with the chances forced (the rules, not the
    luck, are what the save shows): $500k on account for the firm's largest client; two
    escaped errors on two clients' open matters become claims, the first walked from notice to the
    claimant's offer, the second surfacing next month; the month's reconciliation finds a
    posting error (made good from firm cash; the critical event is queued for next month)."""
    from ptk.sim.billing.books import ClientBook
    from ptk.sim.billing.models import ClientFunds
    from ptk.sim.risk import claims as cl
    from ptk.sim.risk import insurance, trust
    from ptk.sim.risk.common import Books
    from ptk.sim.risk.config import Span
    from ptk.sim.risk.models import with_claim

    rng = RngFactory(spec.seed)
    firm = state.player.id
    balances = dict(apply_entries({}, entries))
    books = Books(firm, state.turn, reported(balances, firm, CASH))
    state = insurance.insurance_month(state, firm, books, balance, data)
    # PT-M30e: the settled firm has claims of its own; the demo's are two new ones
    held = {c.id for c in state.risk.claims}
    suing = {c.client_id for c in state.risk.claims}  # a client sues once
    weights = balance.risk.claims.practice_weight
    picked: dict[int, int] = {}  # client -> matter: two matters of two clients
    for m in state.market.open_matters(firm):
        if m.client_id in suing or weights.get(m.practice, 1.0) < 1.0:
            continue
        if m.team and m.lead_id is not None and m.client_id not in picked and len(picked) < 2:
            picked[m.client_id] = m.id
    chosen = set(picked.values())
    after = replace(
        state,
        market=replace(
            state.market,
            matters=tuple(
                replace(m, errors_escaped=m.errors_escaped + 1) if m.id in chosen else m
                for m in state.market.matters
            ),
        ),
    )
    r = balance.risk
    zero = Span(lo=0, hi=0)
    c = r.claims.model_copy(
        update={
            "from_error_bp": 10_000,
            "delay_months": zero,
            "drop_bp": 0,
            "offer_bp": 10_000,
            "stages": r.claims.stages.model_copy(
                update={"notice": zero, "investigation": zero, "defence": Span(lo=6, hi=6)}
            ),
        }
    )
    forced = balance.model_copy(update={"risk": r.model_copy(update={"claims": c})})
    state = cl.make_claims(state, after, rng, forced, data)
    first, second = (x for x in state.risk.claims if x.firm_id == firm and x.id not in held)
    state = replace(state, risk=with_claim(state.risk, replace(second, surfaces_turn=state.turn)))
    claim = first
    for _ in range(6):  # notice, investigation, defence, the offer: one stage a step
        state, claim = cl.claim_month(state, claim, rng, books, forced, data)
        state = replace(state, risk=with_claim(state.risk, claim))
        if claim.stage == "offer":
            break
    client = max(
        (x for x in state.market.relationships if x.firm_id == firm),
        key=lambda x: (x.score, -x.client_id),
    ).client_id
    deposit = ClientBook(state.turn, firm)
    deposit.receive("Money on account", client, 50_000_000)
    funds = (
        *state.billing.funds,
        ClientFunds(client_id=client, firm_id=firm, owed_cents=50_000_000),
    )
    state = replace(state, billing=replace(state.billing, funds=funds))
    t = r.trust.model_copy(update={"error_bp": 10_000})
    shortfall = balance.model_copy(update={"risk": r.model_copy(update={"trust": t})})
    state, made_good, _ = trust.reconcile(state, rng, books, shortfall, data)
    return state, list(books.entries), (*deposit.entries(), *made_good)


# PT-M20: the Brussels demo's office (a team lifted from the Benelux's competition champion)
BRUSSELS: Final = {
    "city": "brussels",
    "jurisdiction": "eu",  # the EU institutions (cities.yaml jurisdictions)
    "rival_key": "stibbe",
    "practice": "antitrust",
    "kind": "merger_clearance",
}
BRUSSELS_SEATS: Final = 10  # tunable-exempt: the demo's lease
BRUSSELS_TEAM: Final = (2, 3)  # tunable-exempt: partners and associates lifted


def brussels_demo(
    state: GameState,
    spec: PracticeSave,
    data: GameData,
    balance: Balance,
    entries: list[LedgerEntry],
) -> tuple[GameState, list[LedgerEntry]]:
    """PT-M20's demo, through the engine's own calls: open Brussels under the EU institutions
    by a team lifted from Stibbe in competition (`apply_action(OpenOffice)`), give the lifted
    lead partner Brussels's largest competition client, then open an EU merger filing for it
    with intake's own `new_matter` and `open_checked` (the conflicts check and the default
    staffing included). Nothing is written to the state by hand but the relationship, as
    `_panels` gives every practice save its clients."""
    from ptk.sim.geo.actions import OpenOffice
    from ptk.sim.geo.cities import office_in
    from ptk.sim.matters.conflicts import conflict_index
    from ptk.sim.matters.intake import key_clients, new_matter, open_checked
    from ptk.sim.matters.market import client_weight
    from ptk.sim.mergers.verein import verein_clients
    from ptk.sim.player_actions import apply_action

    rng = RngFactory(spec.seed)
    firm = state.player.id
    founder = state.founder_of(firm)
    assert founder is not None
    partners, associates = BRUSSELS_TEAM
    balances = dict(apply_entries({}, entries))
    out = apply_action(
        state,
        OpenOffice(
            actor_id=founder,
            city=BRUSSELS["city"],
            seats=BRUSSELS_SEATS,
            how="team_lift",
            practice=BRUSSELS["practice"],
            rival_key=BRUSSELS["rival_key"],
            partners=partners,
            associates=associates,
            jurisdiction=BRUSSELS["jurisdiction"],
        ),
        seq=1,
        rng=rng,
        balance=balance,
        data=data,
        ledger_balances=balances,
    )
    state, more = out.state, list(out.entries)
    office = office_in(state, firm, BRUSSELS["city"])
    assert office is not None
    practice = data.practice(BRUSSELS["practice"])
    lead = min(
        (
            p
            for p in state.people
            if p.city == BRUSSELS["city"]
            and p.level == "equity_partner"
            and state.employment_of(p.id) is not None
        ),
        key=lambda p: p.id,
    )
    client = max(
        (c for c in state.market.clients if c.city == BRUSSELS["city"]),
        key=lambda c: (client_weight(c, practice.key, data, balance), -c.id),
    )
    rel = state.market.relationship(client.id, firm)
    rel = Relationship(
        client_id=client.id,
        firm_id=firm,
        score=55.0,
        partner_id=lead.id,
        practices=tuple(sorted({*(rel.practices if rel else ()), practice.key})),
        since_turn=state.turn,
        last_instructed_turn=state.turn,
    )
    state = replace(state, market=with_relationship(state.market, rel))
    kind = next(k for k in practice.matter_kinds if k.key == BRUSSELS["kind"])
    matter = new_matter(
        state.market.next_matter_id,
        firm,
        client,
        rel,
        practice,
        kind,
        kind.median_cents,
        rng.stream(state.turn, "misc", client.id),
        state.market,
        state.turn,
        data,
        balance,
    )
    key = key_clients(state.market, firm, balance)
    index = conflict_index(state.market, firm, state.turn, balance, verein_clients(state, firm))
    state, _ = open_checked(state, matter, index, data, balance, key)
    return state, more


LONDON: Final = {"city": "london", "practice": "banking_finance", "rival_key": "clifford_chance"}
LONDON_SEATS: Final = 15  # tunable-exempt: the demo's lease (PT-M11's London lift)
LONDON_TEAM: Final = (3, 7)  # tunable-exempt: partners and associates lifted (PT-M11's)
RESULTS_MONTHS: Final = 12  # tunable-exempt: the year of results a private-equity offer needs


def capital_demo(
    state: GameState,
    spec: PracticeSave,
    data: GameData,
    balance: Balance,
    entries: list[LedgerEntry],
) -> tuple[GameState, list[LedgerEntry]]:
    """PT-M24's demos, through the engine's own calls. `london`: open London by a banking team
    lifted from Clifford Chance (`apply_action(OpenOffice)`), May 2016. `offer`: then propose
    the London ABS (`ProposeConversion`), with its vote made unanimous by hand (the partners'
    vote is the partnership's, tested there), play on until the ABS has a year of results
    (November 2017), and run phase 9's offers once with every entity offered a stake (a copy of
    the balance with the month's chance at 100%), so the e2e answers an offer at once."""
    from ptk.sim.capital.conversion import ProposeConversion
    from ptk.sim.capital.market import offers_month
    from ptk.sim.geo.actions import OpenOffice
    from ptk.sim.partnership.common import put
    from ptk.sim.partnership.models import with_vote
    from ptk.sim.player_actions import apply_action

    rng = RngFactory(spec.seed)
    firm = state.player.id
    founder = state.founder_of(firm)
    assert founder is not None
    partners, associates = LONDON_TEAM
    balances = dict(apply_entries({}, entries))
    out = apply_action(
        state,
        OpenOffice(
            actor_id=founder,
            city=LONDON["city"],
            seats=LONDON_SEATS,
            how="team_lift",
            practice=LONDON["practice"],
            rival_key=LONDON["rival_key"],
            partners=partners,
            associates=associates,
        ),
        seq=1,
        rng=rng,
        balance=balance,
        data=data,
        ledger_balances=balances,
    )
    state, more = out.state, list(out.entries)
    if spec.capital_demo == "london":
        return state, more
    balances = dict(apply_entries(balances, more))
    out = apply_action(
        state,
        ProposeConversion(actor_id=founder, route="abs", bar="ew"),
        seq=2,
        rng=rng,
        balance=balance,
        data=data,
        ledger_balances=balances,
    )
    state = out.state
    more += out.entries
    balances = dict(apply_entries(balances, out.entries))
    fp = state.partnership.of(firm)
    assert fp is not None
    for v in fp.votes:
        if v.kind == "conversion" and v.status == "open":
            fp = with_vote(fp, replace(v, threshold_bp=0))
    state = put(state, fp)
    writer = Writer(MockLLMAdapter(), LLMSettings(), lambda: 1_000_000.0)
    while not state.ended:
        entity = next(iter(state.capital.of_firm(firm)), None)
        if entity is not None and entity.active and len(entity.revenue) >= RESULTS_MONTHS:
            break
        result = advance_turn(
            state, Decisions(), rng, balance, data, balances, answer_critical=True
        )
        more += result.ledger_entries
        balances = dict(apply_entries(balances, result.ledger_entries))
        state = write_pending_events(
            result.new_state, reported(balances, firm, CASH), writer, balance, data
        )
    cap = balance.capital
    sure = balance.model_copy(
        update={
            "capital": cap.model_copy(
                update={
                    "private_equity": cap.private_equity.model_copy(
                        update={"offer_chance_bp": 10_000}
                    )
                }
            )
        }
    )
    state, _ = offers_month(state, rng, sure, data)
    return state, more


FUNDING_PRACTICE: Final = "mass_torts"
FUNDING_KIND: Final = "plaintiff_class_action"
FUNDING_CASES: Final = 5  # tunable-exempt: the demo's cases (a funder needs three unfunded)


def _open_matters(
    state: GameState,
    rng: RngFactory,
    practice_key: str,
    kind_key: str,
    count: int,
    data: GameData,
    balance: Balance,
    keep: Callable[[GameState, int], bool] | None = None,
) -> GameState:
    """Open `count` matters of `kind_key` for the largest clients in `practice_key` that the
    conflicts check clears, through intake's own calls (`new_matter`, `open_checked`). Only the
    relationships are written by hand, as `_panels` gives every practice save its clients.
    With `keep` (PT-M30a), each matter's case file is opened at once (the cases step's own
    `before_work`, the same draws as the month's) and only matters `keep` accepts count: the
    others stay open, as they would in play."""
    from ptk.sim.cases.phase import before_work
    from ptk.sim.matters.conflicts import conflict_index
    from ptk.sim.matters.intake import key_clients, new_matter, open_checked
    from ptk.sim.matters.market import client_weight
    from ptk.sim.mergers.verein import verein_clients

    firm = state.player.id
    founder = state.founder_of(firm)
    assert founder is not None
    practice = data.practice(practice_key)
    kind = next(k for k in practice.matter_kinds if k.key == kind_key)
    opened = 0
    clients = sorted(
        state.market.clients,
        key=lambda c: (-client_weight(c, practice.key, data, balance), c.id),
    )
    for client in clients:
        if opened >= count:
            break
        rel = state.market.relationship(client.id, firm)
        rel = Relationship(
            client_id=client.id,
            firm_id=firm,
            score=rel.score if rel else 55.0,
            partner_id=rel.partner_id if rel else founder,
            practices=tuple(sorted({*(rel.practices if rel else ()), practice.key})),
            since_turn=rel.since_turn if rel else state.turn,
            last_instructed_turn=state.turn,
        )
        market = with_relationship(state.market, rel)
        matter = new_matter(
            market.next_matter_id,
            firm,
            client,
            rel,
            practice,
            kind,
            kind.median_cents,
            rng.stream(state.turn, "misc", client.id),
            market,
            state.turn,
            data,
            balance,
        )
        key = key_clients(market, firm, balance)
        index = conflict_index(market, firm, state.turn, balance, verein_clients(state, firm))
        before = replace(state, market=market)
        after, _ = open_checked(before, matter, index, data, balance, key)
        m = after.market.matter(matter.id)
        if m is None or m.status == "conflicted":
            continue
        state = after
        if keep is not None:
            state = before_work(state, rng, data, balance)
            if not keep(state, matter.id):
                continue
        opened += 1
    return state


def _play_month(
    state: GameState, rng: RngFactory, data: GameData, balance: Balance, entries: list[LedgerEntry]
) -> tuple[GameState, list[LedgerEntry]]:
    """One month over the pure sim, critical events answered, events written by the mock."""
    firm = state.player.id
    balances = dict(apply_entries({}, entries))
    writer = Writer(MockLLMAdapter(), LLMSettings(), lambda: 1_000_000.0)
    result = advance_turn(state, Decisions(), rng, balance, data, balances, answer_critical=True)
    balances = dict(apply_entries(balances, result.ledger_entries))
    state = write_pending_events(
        result.new_state, reported(balances, firm, CASH), writer, balance, data
    )
    return state, list(result.ledger_entries)


def funding_demo(
    state: GameState,
    spec: PracticeSave,
    data: GameData,
    balance: Balance,
    entries: list[LedgerEntry],
) -> tuple[GameState, list[LedgerEntry]]:
    """PT-M26's demo, through the engine's own calls: the founder takes plaintiff class actions
    for the largest clients in mass torts that the conflicts check clears (`_open_matters`, as
    `brussels_demo`) until five are cases a funder would take (PT-M30a: funders screen merit),
    then the month is played once so billing draws their terms (most become contingency cases,
    unfunded)."""
    from ptk.sim.cases.funders import accepts
    from ptk.sim.cases.merit import cases_cfg

    rng = RngFactory(spec.seed)

    def fundable(st: GameState, matter_id: int) -> bool:  # PT-M30a: a funder screens merit
        return accepts(st, matter_id, balance)

    keep = fundable if cases_cfg(balance) is not None else None
    state = _open_matters(
        state, rng, FUNDING_PRACTICE, FUNDING_KIND, FUNDING_CASES, data, balance, keep
    )
    return _play_month(state, rng, data, balance, entries)


CASES_PRACTICE: Final = "commercial_litigation"
CASES_KIND: Final = "commercial_case"
CASES_OPENED: Final = 2  # tunable-exempt: the demo's cases: one to settle, one to try


def cases_demo(
    state: GameState,
    spec: PracticeSave,
    data: GameData,
    balance: Balance,
    entries: list[LedgerEntry],
) -> tuple[GameState, list[LedgerEntry]]:
    """PT-M30a's demo: two commercial cases opened through intake's own calls
    (`_open_matters`) and a month played, so each is staffed and has its case file (its
    merit drawn, its first range). Then, through the cases engine's own calls with the timing
    forced (the rules, not the luck, are what the save shows): the other side offers to settle
    the first (`settlement.make_offer` at its stage), and the second is listed for trial this
    month (`trial.list_trial`, an expert instructed) for the player to play step by step."""
    from ptk.sim.cases.merit import case_kind, cases_cfg
    from ptk.sim.cases.models import with_file
    from ptk.sim.cases.phase import instruct
    from ptk.sim.cases.settlement import lapse, make_offer
    from ptk.sim.cases.trial import list_trial
    from ptk.sim.matters.intake import with_matter

    cfg = cases_cfg(balance)
    if cfg is None:
        # PT-M30a ships merit off: the save is for the e2e and for PT-M30b (PTK_CASE_MERIT=1)
        raise InvalidActionError("the pt-cases save needs case merit on (PTK_CASE_MERIT=1)")
    rng = RngFactory(spec.seed)
    first_id = state.market.next_matter_id
    state = _open_matters(state, rng, CASES_PRACTICE, CASES_KIND, CASES_OPENED, data, balance)
    state, more = _play_month(state, rng, data, balance, entries)
    ids = [
        m.id
        for m in state.market.open_matters(state.player.id)
        if m.id >= first_id and m.kind_key == CASES_KIND and state.cases.file(m.id) is not None
    ][:CASES_OPENED]
    assert len(ids) == CASES_OPENED, ids
    settle_id, trial_id = ids
    market, cases = state.market, state.cases
    m, f = market.matter(settle_id), cases.file(settle_id)
    assert m is not None and f is not None
    if f.open_offer is None:
        phases = data.market.kinds[m.kind].phases
        stage = phases[min(m.phase_index, len(phases) - 1)].key
        m, f, _ = make_offer(m, f, stage, state.turn, balance, cfg)
    market, cases = with_matter(market, m), with_file(cases, f)
    m, f = market.matter(trial_id), cases.file(trial_id)
    assert m is not None and f is not None
    kind = case_kind(m, data)
    assert kind is not None
    if f.open_offer is not None:
        m, f = lapse(m, f, "lapsed", None)
    f = replace(f, trial=list_trial(m, kind, 1.0, 0.5, state.turn))
    f = instruct(f, m, state.turn, cfg)
    market, cases = with_matter(market, m), with_file(cases, f)
    return replace(state, market=market, cases=cases), more
