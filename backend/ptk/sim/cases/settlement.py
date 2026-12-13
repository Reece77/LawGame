"""Settlement: offers and counter-offers priced from both sides' beliefs (PT-M30a sub-task 3;
ADR PT-0032 3).

All prices are shares of the stakes the firm's client would recover (`SettlementOffer`'s unit),
in basis points, read from the beliefs in `ptk.sim.cases.merit` as chances at trial:

- **The other side's offer** is its own view of the client's chance x (1 - `offers.discount`);
  it would pay up to its view plus its costs still to come (`offers.costs_bp` by stage), so a
  counter-offer at or under that **ceiling** is accepted at once.
- **The client's floor** is its view less its own costs still to come and its risk margin
  (`offers.client_margin_bp`). The firm advises: an answer from the player is the client's
  decision on that advice; an offer left unanswered past its window the client decides alone,
  accepting at or above its floor.

Offers come as each stage ends (pleadings, discovery, motions, with `offers.stage_bp`'s chance),
when a trial is listed (the courthouse steps), and at `offers.month_bp` a month in discovery and
motions, all x the judge's settlement pressure as PT-M3a reads it (procedural: it moves how
often both sides talk, never what either is offered). Arbitrations' chances are x
`offers.arbitration_mult`. Draws: stream `case_offer` (373), keyed by the matter, in the month.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace

from simcore.kernel.fastcopy import replace as fast_replace
from simcore.people.models import Person

from ptk.sim.cases.config import CaseKind, CasesBalance
from ptk.sim.cases.merit import client_logit, other_logit, p_of
from ptk.sim.cases.models import CaseFile, CaseOffer, OfferResult, Ruler
from ptk.sim.data_models import Balance, GameData
from ptk.sim.log import LogItem, inbox_item
from ptk.sim.matters.intake import with_matter
from ptk.sim.matters.models import Judge, MarketState, Matter, SettlementOffer
from ptk.sim.matters.progress import judge_factor, settle

BP = 10_000  # tunable-exempt: basis points


def offer_chance(
    stage: str, monthly: bool, judge: Judge | None, arbitration: bool, b: Balance
) -> float:
    cfg = b.cases
    assert cfg is not None
    base = (cfg.offers.month_bp if monthly else cfg.offers.stage_bp.get(stage, 0)) / BP
    j = b.judges
    mult = max(
        j.settlement_floor,
        1.0
        + j.settlement * judge_factor(judge, "settlement_pressure")
        - j.trial * judge_factor(judge, "trial_appetite"),
    )
    return base * mult * (cfg.offers.arbitration_mult if arbitration else 1.0)


def _costs(stage: str, cfg: CasesBalance) -> float:
    return cfg.offers.costs_bp.get(stage, 0) / BP


def offer_bp(matter: Matter, f: CaseFile, b: Balance, cfg: CasesBalance) -> int:
    return round(p_of(other_logit(matter, f, b)) * (1.0 - cfg.offers.discount) * BP)


def ceiling_bp(matter: Matter, f: CaseFile, stage: str, b: Balance, cfg: CasesBalance) -> int:
    """The most the other side would agree to now."""
    return min(BP, round((p_of(other_logit(matter, f, b)) + _costs(stage, cfg)) * BP))


def floor_bp(
    matter: Matter, f: CaseFile, kind: CaseKind, stage: str, b: Balance, cfg: CasesBalance
) -> int:
    """The least the client would take now, on its own view (the firm's, once it has a range)."""
    view = p_of(client_logit(matter, f, kind, b))
    return max(0, round((view - _costs(stage, cfg)) * BP) - cfg.offers.client_margin_bp)


def make_offer(
    matter: Matter, f: CaseFile, stage: str, turn: int, b: Balance, cfg: CasesBalance
) -> tuple[Matter, CaseFile, LogItem]:
    fraction = offer_bp(matter, f, b, cfg)
    offer = SettlementOffer(
        fraction_bp=fraction, made_turn=turn, expires_turn=turn + cfg.offers.window_turns
    )
    matter = replace(matter, settlement=offer)
    f = replace(
        f,
        offers=(
            *f.offers,
            CaseOffer(turn=turn, stage=stage, by="other_side", fraction_bp=fraction),
        ),
        counters=0,
    )
    item = inbox_item(
        turn,
        matter.firm_id,
        "settlement_offer",
        link_kind="matter",
        link_id=matter.id,
        matter=matter.name,
        offer_cents=matter.stakes_cents * fraction // BP,
    )
    return matter, f, item


def mark_open(f: CaseFile, result: OfferResult, by: Ruler | None) -> CaseFile:
    """The open offer answered (or lapsed)."""
    if f.open_offer is None:
        return f
    last = replace(f.offers[-1], result=result, answered_by=by)
    return replace(f, offers=(*f.offers[:-1], last))


def settle_case(
    market: MarketState,
    matter: Matter,
    f: CaseFile,
    fraction_bp: int,
    turn: int,
    by: Ruler,
    data: GameData,
    b: Balance,
    people: Mapping[int, Person],
) -> tuple[MarketState, CaseFile, LogItem]:
    """The case ends settled at `fraction_bp`: PT-M3a's `settle` (the relationship moves by the
    price against the client's true chance), and the closed matter keeps the agreed terms so
    billing reads the recovery from them."""
    terms = SettlementOffer(fraction_bp=fraction_bp, made_turn=turn, expires_turn=turn)
    market, item = settle(market, replace(matter, settlement=terms), turn, b, data, people)
    closed = market.matter(matter.id)
    assert closed is not None
    market = with_matter(market, fast_replace(closed, settlement=terms))
    f = mark_open(f, "accepted", by)
    trial = f.trial if f.trial is None else replace(f.trial, status="settled")
    return market, replace(f, closed_turn=turn, trial=trial), item


def counter_accepted(
    matter: Matter, f: CaseFile, fraction_bp: int, stage: str, b: Balance, cfg: CasesBalance
) -> bool:
    return fraction_bp <= ceiling_bp(matter, f, stage, b, cfg)


def lapse(
    matter: Matter, f: CaseFile, result: OfferResult, by: Ruler | None
) -> tuple[Matter, CaseFile]:
    """The open offer ends unaccepted."""
    return replace(matter, settlement=None), mark_open(f, result, by)
