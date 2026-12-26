"""Hiring actions (ADR-0014): they take effect at once, in their own transaction.

Ported from backend/tst/sim/actions/hiring.py @ 02fba2aa (Tech Startup Tycoon); changed:
firms; Partner Track's channels (campus registration in January-April, campus offers only
in August, recruiter, job post, referral) with tier filters and a target level; no equity,
option pool, poach, exec, interest or city searches; scouting a
search's candidates (TST 11.12) and the firm's pay policy are hiring actions here. PT-M10 ports
TST's `Fire` as `LayOff`: the person works a notice month (ended by phase 1, as a resignation
is) and takes `pay.severance_months` of salary at once; everyone remaining loses
`morale.layoff_penalty`. Partners leave through the partnership's own actions, never this one.

PT-M19e (sim-core 0.4, SC-0015): the action bodies are sim-core's (`simcore.hiring.actions`,
lifted from this module), run with Partner Track's recruiting context (`PTRecruiting`, which
holds the checks that are law's: channels, tiers, the campus season, offices, who may be laid
off). The action types and the dispatcher stay Partner Track's: they are its decision log's
vocabulary.

Every action names an `actor_id`: the player's founding partner, or a PT-M2 delegate through
the hook in `ptk.sim.interfaces`. The actor's employer is the acting firm. Energy is spent at
once by whoever tracks it; anyone else spends none.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal

from simcore.hiring import actions as hiring
from simcore.hiring.actions import Draws
from simcore.hiring.context import SearchRequest
from simcore.hiring.models import PolicyMode

from ptk.sim.data_models import Balance, GameData
from ptk.sim.interfaces import HiringChannel
from ptk.sim.ledger import LedgerBalances, LedgerEntry
from ptk.sim.log import LogItem
from ptk.sim.recruitment.phases import PTRecruiting
from ptk.sim.state import GameState

# --- Action types ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class OpenSearch:
    actor_id: int
    role: str
    channel: HiringChannel
    level: str | None = None
    school_tiers: tuple[str, ...] = ()
    plan_id: int | None = None
    city: str | None = None  # PT-M11: hire into the firm's office in this city (None: home)
    kind: Literal["open_search"] = "open_search"


@dataclass(frozen=True, slots=True)
class CloseSearch:
    actor_id: int
    search_id: int
    kind: Literal["close_search"] = "close_search"


@dataclass(frozen=True, slots=True)
class Interview:
    actor_id: int
    candidate_id: int
    kind: Literal["interview"] = "interview"


@dataclass(frozen=True, slots=True)
class ReferenceCheck:
    actor_id: int
    candidate_id: int
    kind: Literal["reference_check"] = "reference_check"


@dataclass(frozen=True, slots=True)
class Scout:
    actor_id: int
    search_id: int
    kind: Literal["scout"] = "scout"


@dataclass(frozen=True, slots=True)
class MakeOffer:
    actor_id: int
    candidate_id: int
    salary_cents: int
    plan_id: int | None = None
    unit_id: int | None = None
    kind: Literal["make_offer"] = "make_offer"


@dataclass(frozen=True, slots=True)
class WithdrawOffer:
    actor_id: int
    offer_id: int
    kind: Literal["withdraw_offer"] = "withdraw_offer"


@dataclass(frozen=True, slots=True)
class SetPayPolicy:
    actor_id: int
    mode: PolicyMode
    pct_bp: int = 10_000  # tunable-exempt: 100% of the market
    kind: Literal["set_pay_policy"] = "set_pay_policy"


@dataclass(frozen=True, slots=True)
class LayOff:
    """PT-M10: let an associate, counsel or member of staff go (TST's fire)."""

    actor_id: int
    person_id: int
    kind: Literal["lay_off"] = "lay_off"


type HiringAction = (
    OpenSearch
    | CloseSearch
    | Interview
    | ReferenceCheck
    | Scout
    | MakeOffer
    | WithdrawOffer
    | SetPayPolicy
    | LayOff
)
# An action's result: sim-core's `Outcome` over Partner Track's state, entries and log items
# (`simcore.hiring.actions`; every PT action module returns one).
Outcome = hiring.Outcome[GameState, LedgerEntry, LogItem]

__all__ = ["Draws", "Outcome"]


def apply_hiring(
    state: GameState,
    action: HiringAction,
    draws: Draws,
    balance: Balance,
    data: GameData,
    balances: LedgerBalances,
) -> Outcome:
    """Run one hiring action through sim-core's bodies (`simcore.hiring.actions`) with
    Partner Track's recruiting context."""
    ctx = PTRecruiting(balance, data)
    match action:
        case OpenSearch():
            request = SearchRequest(
                role=action.role,
                channel=action.channel,
                level=action.level,
                tiers=action.school_tiers,
                plan_id=action.plan_id,
                place=action.city,
            )
            return hiring.open_search(state, ctx, action.actor_id, request, balances)
        case CloseSearch():
            return hiring.close_search(state, ctx, action.actor_id, action.search_id)
        case Interview():
            return hiring.check_candidate(
                state, ctx, action.actor_id, action.candidate_id, "interview", draws
            )
        case ReferenceCheck():
            return hiring.check_candidate(
                state, ctx, action.actor_id, action.candidate_id, "reference_check", draws
            )
        case Scout():
            return hiring.scout(state, ctx, action.actor_id, action.search_id)
        case MakeOffer():
            return hiring.make_offer(
                state,
                ctx,
                action.actor_id,
                action.candidate_id,
                action.salary_cents,
                action.plan_id,
                action.unit_id,
            )
        case WithdrawOffer():
            return hiring.withdraw_offer(state, ctx, action.actor_id, action.offer_id)
        case SetPayPolicy():
            return hiring.set_pay_policy(state, ctx, action.actor_id, action.mode, action.pct_bp)
        case LayOff():
            # PT-M30e: and the market hears of it
            from ptk.sim.recruitment.capacity import lay_off_pulse

            out = hiring.lay_off(state, ctx, action.actor_id, action.person_id)
            firm = state.player.id
            return replace(out, state=lay_off_pulse(out.state, firm, balance))
