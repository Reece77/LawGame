"""Partner Track's recruiting context (SC-0015): what sim-core's hiring phases and actions
(`simcore.hiring.phases`, `simcore.hiring.actions`) read of Partner Track (spec 4.1, 5.3-5.7).

Ported from backend/tst/sim/hiring/phases.py @ 02fba2aa (Tech Startup Tycoon), as Partner
Track's turn-phase steps (PT-M1b to PT-M19c). PT-M19e (sim-core 0.4): the turn-phase steps
for hiring, pay, payroll, morale and departures are sim-core's, lifted from this module;
`PTRecruiting` is Partner Track's
`RecruitingContext[GameState, LedgerEntry, LogItem]`, holding what is law's: the associate
scale and pay bands by city (`ptk.sim.recruitment.pay`), offices (PT-M11), overheads (PT-M7),
summer pay and the COO's rent (PT-M8), the campus calendar as intake rules (spec 5.7: offers
sign a year ahead and the class starts the September after; summer months scout the summer
associates; the CHRO's campus programme), Partner Track's accounts (5000 associates and
counsel, 5020 income partners, 5100 staff, 5200 benefits, 6000 rent per head, 6200
recruiting, December bonuses to 5010), morale's manager and pro bono terms and event
modifiers (PT-M6, PT-M7a), the lateral market's pull and the player's resignation factor and
recruiting term (PT-M7, PT-M17), the firm's standing in offer scores (PT-M16), and its inbox
templates and memos. Callers pass PT's stream names: `hiring`, `morale`, `resign`, `tags`,
`campus` and `people_gen`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import Final

import numpy as np
from simcore.hiring.context import (
    CostLine,
    HiringAccounts,
    HiringKeys,
    HiringText,
    IntakeGroup,
    PayrollTally,
    Posting,
    SearchRequest,
)
from simcore.hiring.formulas import monthly_salary_cents, policy_pay_cents
from simcore.hiring.models import Candidate, PayPolicy, Search
from simcore.hiring.rules import favoured_count
from simcore.kernel.calendar import YearMonth, turn_to_ym
from simcore.kernel.fastcopy import replace
from simcore.kernel.log import ParamValue
from simcore.kernel.money import Cents, pct_of
from simcore.people.models import Employment, Person, WorkMonth

from ptk.sim.data_models import Balance, ChannelBalance, GameData
from ptk.sim.errors import (
    CampusSeasonError,
    InsufficientCashError,
    InvalidActionError,
    UnknownRoleError,
)
from ptk.sim.firmevents.modifiers import person_factor
from ptk.sim.geo.regions import city_region
from ptk.sim.interfaces import (
    founder_recruiting_term,
    founder_resign_mult,
    has_sponsor,
    manager_morale_term,
    seat_effect,
)
from ptk.sim.ledger import (
    BENEFITS,
    BONUSES,
    CASH,
    INCOME_PARTNER_SALARIES,
    RECRUITING,
    RENT,
    SALARIES,
    STAFF_SALARIES,
    AccountCode,
    LedgerBalances,
    LedgerEntry,
    LedgerLine,
    account_balance,
)
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.macro import lateral_heat
from ptk.sim.matters.pro_bono import morale_term as pro_bono_morale
from ptk.sim.recruitment.channels import CHANNELS, ONE_BATCH
from ptk.sim.recruitment.costs import benefits_cents, recruiter_fee_cents, rent_cents
from ptk.sim.recruitment.pay import (
    firm_pay_cents,
    firm_scale_cents,
    local_pay_cents,
    market_bonus_cents,
    market_pay_cents,
    on_scale,
)
from ptk.sim.recruitment.rules import (
    campus_offers_open,
    campus_registration_open,
    campus_start_turn,
    prestige,
)
from ptk.sim.staff import new_person
from ptk.sim.state import GameState, with_firm

MORALE_TARGET: Final = "morale_target"  # PT-M6: an event modifier's stat
INCOME_PARTNER: Final = "income_partner"
EQUITY_PARTNER: Final = "equity_partner"
LATERAL_PARTNER_LEVELS: Final = frozenset({INCOME_PARTNER, EQUITY_PARTNER})  # PT-M4
STAFF_KINDS: Final = frozenset({"paralegal", "business_services"})
CAMPUS: Final = "campus"

# Partner Track's words for sim-core's hiring (every string as before PT-M19e)
TEXT: Final = HiringText(
    entity="firm",
    employee_left="employee_left",
    offer_declined="offer_declined",
    offer_accepted="offer_accepted",
    intake_accepted="campus_offer_accepted",
    intake_started="class_started",
    intake_pool="summer_programme",
    candidates_arrived="candidates_arrived",
    bonuses_paid="bonuses_paid",
    resigned="resigned",
    tag_revealed="tag_revealed",
    laid_off="laid_off",
    fee_memo="Recruiter fee: {name}",
    costs_memo="Monthly costs: {labels}",
    bonuses_memo="Year-end bonuses ({count})",
    severance_memo="Severance: {name}",
    founder_lay_off="a founding partner or the actor cannot be laid off",
)
KEYS: Final = HiringKeys()  # PT's attribute, tag and knowledge-action names are the defaults
ACCOUNTS: Final = HiringAccounts(cash=CASH, fees=RECRUITING, bonuses=BONUSES)


def salary_account(level: str, balance: Balance) -> AccountCode | None:
    """5000 associates, counsel and trainees; 5020 income partners; 5100 paralegals and
    business services; equity partners take no salary (ADR PT-0003)."""
    if level == EQUITY_PARTNER:
        return None
    if level == INCOME_PARTNER:
        return INCOME_PARTNER_SALARIES
    if balance.people.levels[level].kind in STAFF_KINDS:
        return STAFF_SALARIES
    return SALARIES


def month_multiplier(level: str, month: int, balance: Balance) -> float:
    """Bonus timing (spec 5.3): associates and staff leave after January's bonus; income
    partners after the April true-up."""
    table = (
        balance.resign.partner_months
        if level == INCOME_PARTNER
        else balance.resign.associate_months
    )
    return table.get(month, 1.0)


def _ym(state: GameState) -> YearMonth:
    return turn_to_ym(state.turn, state.save_meta.start_ym)


# --- PT-M11: where people work and hire ------------------------------------------------------


def person_city(state: GameState, firm_id: int, person: Person) -> str:
    """PT-M11: the city someone works or would work in: their city where the firm has an
    office there, else the firm's home city (v1)."""
    if not state.geo.offices:
        return state.firm(firm_id).home_city
    from ptk.sim.geo.cities import work_city

    return work_city(state, firm_id, person)


def city_jurisdiction(state: GameState, city: str, data: GameData, home: str) -> str:
    """PT-M11: where a lawyer hired in `city` is admitted: the city's jurisdiction, or the
    scenario's (home) one in the home city."""
    if city == "" or city == state.player.home_city or not data.geo.has_city(city):
        return home
    from ptk.sim.geo.cities import office_in  # PT-M19d: the bar of the jurisdiction it chose
    from ptk.sim.geo.jurisdictions import office_bar

    office = office_in(state, state.player.id, city)
    if office is not None and office.jurisdiction:
        return office_bar(data, office)
    return data.geo.city(city).jurisdiction


def search_city(state: GameState, search: Search) -> str:
    """PT-M11: a search's city (its office's, from OpenSearch's `city`), else home."""
    for sid, city in state.geo.search_cities:
        if sid == search.id:
            return city
    return state.firm(search.entity_id).home_city


def _jurisdiction(state: GameState, data: GameData) -> str:
    scenario = data.scenario(state.save_meta.scenario_id)
    return scenario.home_jurisdiction if scenario is not None else data.jurisdictions[0].key


# --- Phase 6's lines: pay, overheads, rent, recruiting -----------------------------------------

OVERHEAD_LINES: Final = (
    ("Support staff", STAFF_SALARIES, "support_staff"),
    ("Technology", "6100_technology", "technology"),
    ("Insurance", "6300_insurance", "insurance"),
    ("General and administrative", "6900_general_admin", "general_admin"),
)


def overhead_lines(lawyers: int, city: str, balance: Balance) -> tuple[CostLine, ...]:
    """PT-M7: each lawyer on the books carries a month's overhead (pay.overhead_per_lawyer_cents,
    by the city's pay band)."""
    pay = balance.pay
    return tuple(
        CostLine(
            label, account, lawyers * pct_of(pay.overhead_per_lawyer_cents[key], pay.city(city))
        )
        for label, account, key in OVERHEAD_LINES
        if not (key == "insurance" and balance.risk.enabled)  # PT-M15: the policy's premium
    )


def _summer_pay_cents(state: GameState, firm_id: int, balance: Balance, data: GameData) -> Cents:
    """Summer associates are paid summer_pay_bp of a first-year's monthly scale salary in each
    summer month (6200)."""
    campus = balance.campus
    ym = _ym(state)
    if not campus.summer_months.lo <= ym[1] <= campus.summer_months.hi:
        return 0
    summers = sum(
        1
        for c in state.candidates
        if c.entity_id == firm_id and c.channel == CAMPUS and c.status == "open"
    )
    if not summers:
        return 0
    policy = state.firm(firm_id).pay_policy
    monthly = monthly_salary_cents(firm_scale_cents(data, ym, campus.level, policy))
    return summers * pct_of(monthly, campus.summer_pay_bp)


def _office_rent(
    state: GameState, firm_id: int, heads: int, balance: Balance, data: GameData
) -> Cents:
    """Rent per head; PT-M8 (spec 9.1): the COO's office costs x (1 - coo_office x e)."""
    rent = rent_cents(heads, state.firm(firm_id).home_city, balance.pay)
    e = seat_effect(state, firm_id, "coo", balance, data)
    return rent if e == 0 else round(rent * (1.0 - balance.seats.effects.coo_office * e))


def _cost_lines(
    state: GameState,
    firm_id: int,
    office_id: int | None,
    tally: PayrollTally,
    balance: Balance,
    data: GameData,
) -> tuple[CostLine, ...]:
    """One firm's phase-6 costs this month (before December bonuses) over the tally of its
    people. The Overview shows the same lines as this month's payroll projection (TST 8
    pattern). PT-M11: `office_id` gives one office's lines (its people's pay and overheads at
    its city's band; rent per head only in the home office, a leased office's rent is its
    lease's); None, the whole firm's."""
    from ptk.sim.geo.cities import office_city
    from ptk.sim.geo.models import HOME_OFFICE_ID

    home = office_id is None or office_id == HOME_OFFICE_ID
    heads = tally.heads
    lawyers = sum(data.role(p.role).kind == "lawyer" for p in tally.people)
    firm = state.firm(firm_id)
    job_posts = sum(
        1
        for s in state.searches
        if s.entity_id == firm_id and s.status == "open" and s.channel == "job_post"
    )
    summer = _summer_pay_cents(state, firm_id, balance, data)
    city = firm.home_city
    if not home:  # PT-M11: a leased office pays its lease (ptk.sim.geo.offices), not per head
        assert office_id is not None
        city, heads, job_posts, summer = office_city(state, firm_id, office_id), 0, 0, 0
    return (
        CostLine("Associate and counsel salaries", SALARIES, tally.salary(SALARIES)),
        CostLine(
            "Income-partner salaries",
            INCOME_PARTNER_SALARIES,
            tally.salary(INCOME_PARTNER_SALARIES),
        ),
        CostLine("Staff salaries", STAFF_SALARIES, tally.salary(STAFF_SALARIES)),
        CostLine("Benefits", BENEFITS, tally.benefits),
        CostLine("Rent", RENT, _office_rent(state, firm_id, heads, balance, data)),
        *overhead_lines(lawyers, city, balance),
        CostLine("Job posts", RECRUITING, balance.hiring.job_post_cost_cents * job_posts),
        CostLine("Summer programme", RECRUITING, summer),
    )


def _lifted(person: Person, keys: tuple[str, ...], points: float) -> Person:
    """A campus candidate's role skills moved by `points` (the CHRO, PT-M8), clamped 1-20."""
    from simcore.kernel.scale import clamp_attr

    changes = {k: clamp_attr(person.skills[k] + points) for k in keys}
    return replace(person, skills=person.skills.updated(changes))


def _level_label(level: str) -> str:
    return level.replace("_", " ").replace("associate ", "class-year-")


def new_joiners(state: GameState) -> frozenset[int]:
    """People whose employment starts this month."""
    return frozenset(
        e.person_id
        for e in state.employments
        if e.start_turn == state.turn and e.status == "active"
    )


# --- The context ------------------------------------------------------------------------------


class PTRecruiting:
    """Partner Track's `RecruitingContext[GameState, LedgerEntry, LogItem]` (SC-0015)."""

    __slots__ = ("balance", "config", "data", "hiring", "joined", "morale", "resign")

    keys: Final = KEYS
    text: Final = TEXT
    accounts: Final = ACCOUNTS

    def __init__(
        self, balance: Balance, data: GameData, joined: frozenset[int] = frozenset()
    ) -> None:
        self.joined = joined  # PT-M30e: people who start this month (`new_joiners`)
        self.balance = balance
        self.data = data
        self.config = balance
        self.hiring = balance.hiring
        self.morale = balance.morale
        self.resign = balance.resign

    # --- Configuration ----------------------------------------------------------------------

    @property
    def tag_reveal_bp_per_month(self) -> float:
        return self.balance.tags.reveal_bp_per_month

    @property
    def tag_reveal_bp_on_check(self) -> float:
        return self.balance.tags.reveal_bp_on_check

    @property
    def bonus_month(self) -> int:
        return self.balance.pay.bonus_month

    @property
    def severance_months(self) -> int:
        return self.balance.pay.severance_months

    @property
    def pay_policy_limits(self) -> tuple[int, int]:
        limits = self.balance.pay.policy
        return limits.min_bp, limits.max_bp

    @property
    def energy_per_month(self) -> int:
        return self.balance.energy.per_month

    @property
    def intake_level(self) -> str:
        return self.balance.campus.level

    @property
    def intake_knowledge(self) -> Sequence[str]:
        return self.balance.campus.knowledge

    # --- Books ------------------------------------------------------------------------------

    def entry(
        self, turn: int, entity_id: int, memo: str, postings: tuple[Posting, ...]
    ) -> LedgerEntry:
        lines = tuple(LedgerLine(p.account, p.amount, office_id=p.place) for p in postings)
        return LedgerEntry(turn=turn, firm_id=entity_id, memo=memo, lines=lines)

    def inbox(
        self,
        turn: int,
        entity_id: int,
        template: str,
        link_kind: str | None,
        link_id: int | None,
        params: Mapping[str, ParamValue],
    ) -> LogItem:
        return inbox_item(turn, entity_id, template, link_kind=link_kind, link_id=link_id, **params)

    # --- PayRules ---------------------------------------------------------------------------

    def start(self, state: GameState) -> YearMonth:
        return state.save_meta.start_ym

    def entities(self, state: GameState) -> Sequence[int]:
        return [f.id for f in state.firms]

    def pay_policy(self, state: GameState, entity_id: int) -> PayPolicy:
        return state.firm(entity_id).pay_policy

    def with_pay_policy(self, state: GameState, entity_id: int, policy: PayPolicy) -> GameState:
        return with_firm(state, replace(state.firm(entity_id), pay_policy=policy))

    def market_pay(self, state: GameState, entity_id: int, person: Person) -> Cents:
        """The market's pay for the person's level where they work (PT-M11)."""
        city = person_city(state, entity_id, person)
        return market_pay_cents(self.data, self.balance, person.level, _ym(state), city)

    def scale_pay(self, state: GameState, entity_id: int, person: Person) -> Cents | None:
        """Associates are paid at least the firm's scale for their class year this month (a
        new year's scale or a September class-year step); PT-M11: an associate abroad is on
        the local scale (London's). None off the scale."""
        if not on_scale(person.level):
            return None
        ym = _ym(state)
        policy = state.firm(entity_id).pay_policy
        scale = firm_scale_cents(self.data, ym, person.level, policy)
        if state.geo.offices:
            city = person_city(state, entity_id, person)
            local = local_pay_cents(self.data, person.level, ym, city)
            if local is not None:
                scale = policy_pay_cents(local, policy)
        return scale

    def starting_salary(self, state: GameState, entity_id: int, person: Person) -> Cents:
        firm = state.firm(entity_id)
        return firm_pay_cents(
            self.data, self.balance, person.level, _ym(state), firm.home_city, firm.pay_policy
        )

    def intake_salary(self, state: GameState, entity_id: int, person: Person) -> Cents:
        """A campus class starts on the firm's scale salary for that year."""
        policy = state.firm(entity_id).pay_policy
        return firm_scale_cents(self.data, _ym(state), person.level, policy)

    def market_bonus(
        self, state: GameState, entity_id: int, person: Person, year: int, salary_cents: Cents
    ) -> Cents:
        """The market's by class year, or the level's discretionary share; equity partners
        get none (spec 5.4)."""
        return market_bonus_cents(self.data, self.balance, person.level, year, salary_cents)

    def bonus_follows_policy(self, person: Person) -> bool:
        return on_scale(person.level)

    def salary_account(self, person: Person) -> AccountCode | None:
        return salary_account(person.level, self.balance)

    def benefits(self, monthly_cents: Cents) -> Cents:
        return benefits_cents(monthly_cents, self.balance.pay)

    def payroll_places(self, state: GameState, entity_id: int) -> tuple[int | None, ...]:
        """PT-M11: None (the whole firm, v1) without other offices; else each office's id."""
        offices = state.geo.firm_offices(entity_id)
        if not offices:
            return (None,)
        return (0, *(o.id for o in offices))

    def place_of(self, state: GameState, entity_id: int, person: Person) -> int:
        from ptk.sim.geo.cities import person_office_id

        return person_office_id(state, entity_id, person)

    def cost_lines(
        self, state: GameState, entity_id: int, place: int | None, tally: PayrollTally
    ) -> tuple[CostLine, ...]:
        from ptk.sim.recruitment.capacity import FULL_TIME_BP, short_time_bp

        pct = short_time_bp(state, entity_id)
        if pct != FULL_TIME_BP:  # PT-M30e: pay follows hours below partner (benefits do not)
            tally = replace(
                tally,
                salaries=tuple(
                    (a, c if a == INCOME_PARTNER_SALARIES else pct_of(c, pct))
                    for a, c in tally.salaries
                ),
            )
        return _cost_lines(state, entity_id, place, tally, self.balance, self.data)

    def placement_fee(
        self, state: GameState, candidate: Candidate, person: Person, salary: Cents
    ) -> Cents:
        """A recruiter's fee by seniority (spec 5.7); the other channels charge none."""
        if candidate.channel != "recruiter":
            return 0
        return recruiter_fee_cents(salary, person.level, self.balance.hiring)

    # --- MoraleRules ------------------------------------------------------------------------

    def favoured_interests(self, person: Person) -> int:
        """Interests the person's home role favours (spec 5.3)."""
        weights = self.data.role(person.role).interest_weights
        return favoured_count(person, weights, self.balance.morale.interest_weight_from)

    def hours_target(self, person: Person) -> int:
        return self.balance.people.levels[person.level].billable_target_hours

    def has_sponsor(self, state: GameState, person_id: int) -> bool:
        return has_sponsor(state, person_id)  # PT-M4's sponsors

    def extra_morale_terms(
        self, state: GameState, employment: Employment, person: Person, work: WorkMonth | None
    ) -> Sequence[float]:
        """The manager term (spec 5.3; TST 13.4), then pro bono (PT-M7a, spec 7.8), then short
        time (PT-M30e)."""
        from ptk.sim.recruitment.capacity import morale_term as short_time_morale

        return (
            manager_morale_term(state, person.id, self.balance, self.data),
            pro_bono_morale(person.level, work.pro_bono_tenths if work else 0, self.balance),
            short_time_morale(state, employment.entity_id, person.level, self.balance),  # PT-M30e
        )

    def morale_factor(self, state: GameState, person_id: int) -> float:
        return person_factor(state, person_id, MORALE_TARGET)  # PT-M6: event modifiers

    def market_pull(self, state: GameState) -> float:
        return lateral_heat(state.turn, state.save_meta.start_ym, self.data, self.balance)

    def resign_factor(self, state: GameState, entity_id: int) -> float:
        return founder_resign_mult(state, entity_id, self.balance)  # PT-M17

    def month_mult(self, level: str, month: int) -> float:
        return month_multiplier(level, month, self.balance)

    def resigns(self, person: Person) -> bool:
        """Equity partners do not resign here (their flight is PT-M4); nor does anyone in the
        month they join (PT-M30e: the month's hires resigned with the fee just paid)."""
        return person.level != EQUITY_PARTNER and person.id not in self.joined

    # --- SearchRules ------------------------------------------------------------------------

    def channel_terms(self, channel: str) -> ChannelBalance:
        return self.balance.hiring.channels[channel]

    def closes_after_batch(self, channel: str) -> bool:
        """Referral and recruiter searches close after their batch; a job post stays open."""
        return channel in ONE_BATCH

    def level_mix(self, role: str) -> Mapping[str, float]:
        return self.balance.hiring.level_mix[self.data.role(role).kind]

    def tier_weights(self, role: str, tiers: tuple[str, ...]) -> Mapping[str, float] | None:
        """A lawyer search's school tier filter, by people.school_tier_weights."""
        if self.data.role(role).kind != "lawyer":
            return None
        return {t: self.balance.people.school_tier_weights.get(t, 1.0) for t in tiers}

    def new_person(
        self,
        state: GameState,
        gen: np.random.Generator,
        search: Search,
        level: str,
        person_id: int,
        tier: str | None,
        intake: bool,
    ) -> Person:
        """A lateral is admitted where the search's office is (PT-M11); a summer associate
        in the scenario's home jurisdiction."""
        home = _jurisdiction(state, self.data)
        city = search_city(state, search)  # PT-M11: the search's office
        bar = home if intake else city_jurisdiction(state, city, self.data, home)
        return new_person(
            gen,
            self.data,
            self.balance,
            state.turn,
            self.data.role(search.role),
            level,
            person_id=person_id,
            city=city,
            jurisdiction=bar,
            school_tier=tier,
        )

    def standing(self, state: GameState, entity_id: int, role: str | None, intake: bool) -> float:
        return prestige(state, entity_id, self.balance, role, intake)  # PT-M16

    def pitch_bonus(self, state: GameState, entity_id: int) -> float:
        return founder_recruiting_term(state, entity_id, self.balance)  # PT-M17

    def check_search(
        self, state: GameState, entity_id: int, request: SearchRequest, balances: LedgerBalances
    ) -> None:
        """Partner Track's channels (campus registration in January-April, recruiter, job
        post, referral) with tier filters and a target level."""
        data, balance = self.data, self.balance
        if request.role not in {r.key for r in data.roles}:
            raise UnknownRoleError(f"unknown role {request.role!r}")
        role = data.role(request.role)
        if request.channel not in CHANNELS:
            raise InvalidActionError(f"unknown channel {request.channel!r}")
        tiers = {t.key for t in data.school_tiers if t.available_in == "v1"}
        if bad := sorted(set(request.tiers) - tiers):
            raise InvalidActionError(f"unknown or unavailable school tiers {bad}")
        if request.tiers and role.kind != "lawyer":
            raise InvalidActionError("only a search for lawyers can filter by law school tier")
        if request.channel == CAMPUS:
            if role.kind != "lawyer":
                raise InvalidActionError("campus searches are for lawyers")
            if request.level is not None:
                raise InvalidActionError("a campus search hires first-years only")
            if not campus_registration_open(state, balance):
                months = balance.campus.register_months
                raise CampusSeasonError(
                    f"campus registration is open in months {int(months.lo)}-{int(months.hi)}"
                )
            if any(
                s.entity_id == entity_id
                and s.channel == CAMPUS
                and s.role == role.key
                and s.status == "open"
                for s in state.searches
            ):
                raise InvalidActionError(f"a campus search for {role.label} is already open")
        if request.level is not None:
            level = balance.people.levels.get(request.level)
            if level is None or level.kind != role.kind:
                raise InvalidActionError(f"a {role.label} search cannot target {request.level!r}")
            if request.level in LATERAL_PARTNER_LEVELS:
                raise InvalidActionError("lateral partners arrive with PT-M4")
        if request.channel == "job_post":
            fee = balance.hiring.job_post_cost_cents
            if account_balance(balances, entity_id, CASH) < fee:
                raise InsufficientCashError(
                    f"a job post needs at least its first month's fee in cash ({fee} cents)"
                )

    def on_search_opened(
        self, state: GameState, entity_id: int, search: Search, request: SearchRequest
    ) -> GameState:
        """PT-M11: a search in another city hires into the firm's office there."""
        city = request.place
        if city is None or city == state.firm(entity_id).home_city:
            return state
        from ptk.sim.geo.cities import office_in  # PT-M11: a local hiring pool

        if request.channel == CAMPUS:
            raise InvalidActionError("campus searches hire into the home office")
        if office_in(state, entity_id, city) is None:
            raise InvalidActionError(f"the firm has no office in {city!r}")
        geo = state.geo
        return replace(
            state, geo=replace(geo, search_cities=(*geo.search_cities, (search.id, city)))
        )

    def check_offer(self, state: GameState, candidate: Candidate) -> None:
        if candidate.channel == CAMPUS and not campus_offers_open(state, self.balance):
            raise CampusSeasonError(
                f"campus offers go out in month {self.balance.campus.offer_month} (spec 5.7)"
            )
        if state.geo.offices and self.data.world.jurisdictions:  # PT-M19d: an office's cap
            from ptk.sim.geo.cities import office_in
            from ptk.sim.geo.presence import breach_if

            person = state.person(candidate.person_id)
            office = office_in(state, state.player.id, person.city)
            if office is not None and (reason := breach_if(state, office, self.data, (person,))):
                raise InvalidActionError(reason)

    def check_lay_off(self, state: GameState, person: Person) -> None:
        """Partners leave through the partnership's own actions, never a lay-off."""
        if person.level in LATERAL_PARTNER_LEVELS:
            raise InvalidActionError("partners leave through the partnership (de-equitisation)")

    def energy_cost(self, key: str) -> int:
        return self.balance.energy.cost[key]

    def role_label(self, role: str) -> str:
        return self.data.role(role).label

    def level_label(self, level: str) -> str:
        return _level_label(level)

    def channel_label(self, channel: str) -> str:
        return channel.replace("_", " ")

    # --- IntakeRules: the campus season (spec 5.7, ADR PT-0002 section 3) -------------------

    def is_intake(self, channel: str) -> bool:
        return channel == CAMPUS

    def intake_start_turn(self, state: GameState) -> int:
        """A campus hire signs for next September."""
        return campus_start_turn(state.turn, state.save_meta.start_ym, self.balance)

    def intake_pool_open(self, state: GameState) -> bool:
        return _ym(state)[1] == self.balance.campus.pool_month

    def intake_groups(self, state: GameState, search: Search) -> Sequence[IntakeGroup]:
        """In April, per_tier[tier] summer associates from each tier the search visits (all
        v1 tiers of its office's region's schools, regions.yaml `schools`, if it names none:
        the US tiers for New York and London), keyed (year, tier index, search id)."""
        data = self.data
        year = _ym(state)[0]
        schools = city_region(data, search_city(state, search)).school_region  # PT-M19c
        tiers = [t for t in data.school_tiers if t.available_in == "v1" and t.region == schools]
        per_tier = self.balance.campus.per_tier
        return tuple(
            IntakeGroup((year, index, search.id), tier.key, per_tier.get(tier.key, 0))
            for index, tier in enumerate(data.school_tiers)
            if tier in tiers and not (search.tiers and tier.key not in search.tiers)
        )

    def intake_expires(self, state: GameState) -> int:
        """Summer associates stay until the offer month."""
        campus = self.balance.campus
        return state.turn + (campus.offer_month - campus.pool_month)

    def intake_adjuster(
        self, state: GameState, search: Search
    ) -> Callable[[Person], Person] | None:
        """PT-M8 (spec 9.1): the CHRO's campus programme draws a stronger (or weaker) class."""
        balance = self.balance
        lift = balance.seats.effects.chro_campus_points * seat_effect(
            state, search.entity_id, "chro", balance, self.data
        )
        if not lift:
            return None
        primary = self.data.role(search.role).primary
        return lambda person: _lifted(person, primary, lift)

    def trial_month(self, state: GameState) -> bool:
        """Each summer month (May-July) a firm learns its summer associates."""
        months = self.balance.campus.summer_months
        return months.lo <= _ym(state)[1] <= months.hi
