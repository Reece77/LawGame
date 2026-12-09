"""Investors and the market (PT-M24 sub-task 3; ADR PT-0026 14-17), on sim-core's
`simcore.markets` (SC-0021).

- **Fundamentals:** an entity's last twelve months of fees (its run rate), their growth over the
  twelve before, and its margin (`Results`, sim-core's `Fundamentals` protocol).
- **Private equity** (phase 9, `offers_month`): an active, unlisted entity with a year of
  results, in a bar whose rule still allows outside owners, gets an offer for a stake with a
  month's chance that scales with the `pe` macro index (stream `capital_offer`). The offer's
  price is fair value per share less a discount; its terms are seats, a veto for large stakes,
  a margin target and an exit horizon. The managing partner answers it (`deals`).
- **The market** (phase 9, `market_month`): a listed entity's price steps monthly
  (`simcore.markets.quote.month_step`, stream `capital_market`), with the `issuance` index as
  the climate. Long under fair value, it invites a take-private bid (stream `capital_bid`).
- **Investors' months:** each investor counts months under its margin target; at its exit turn
  it sells, into the market if the entity is listed, else to a secondary buyer on the same
  terms.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from simcore.markets import formulas as mf
from simcore.markets.config import Bounds, MultipleBalance
from simcore.markets.quote import month_step, value_of

from ptk.sim.capital.config import OutsideCapitalBalance
from ptk.sim.capital.models import (
    RANKS,
    CapitalState,
    DealOffer,
    Entity,
    Investor,
    with_entity,
    with_holding,
    with_investor,
)
from ptk.sim.capital.rules import outside_cap_bp, still_allowed
from ptk.sim.data_models import Balance, GameData
from ptk.sim.log import LinkKind, LogItem, inbox_item
from ptk.sim.macro import at_turn
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

FINANCE: LinkKind = "finance"
MONTHS = 12  # tunable-exempt: months in a year
BP = 10_000  # tunable-exempt: basis points in one
TEN_PCT_BP = 1_000  # tunable-exempt: a tenth, in bp


@dataclass(frozen=True, slots=True)
class Results:
    """sim-core's `Fundamentals`: what the market reads of an entity."""

    run_rate_cents: int
    growth: float
    margin: float


def results(e: Entity, growth_cap: float | None = None) -> Results:
    year = sum(e.revenue[-MONTHS:])
    prior = sum(e.revenue[-2 * MONTHS : -MONTHS])
    profit = sum(e.profit[-MONTHS:])
    # growth needs two full years: a new entity's first year against its part-year before
    # would read as a leap (ADR PT-0026 26)
    full = len(e.revenue) >= 2 * MONTHS
    # money-exact: ratio
    growth = year / prior - 1 if full and prior > 0 else 0.0
    if growth_cap is not None:
        growth = max(-growth_cap, min(growth_cap, growth))
    # money-exact: ratio
    margin = profit / year if year > 0 else 0.0
    return Results(year, growth, margin)


def fair_value_cents(
    state: GameState, e: Entity, cfg: OutsideCapitalBalance, data: GameData
) -> int:
    lc = cfg.listing
    v = climate(state, data)
    return value_of(results(e, lc.growth_cap), lc.base_rate_pct, v, _quoted(lc.multiple, v))


def _quoted(mb: MultipleBalance, v: float) -> MultipleBalance:
    """The multiple's bounds bind the quoted multiple, the climate included (ADR PT-0026 26):
    sim-core clamps before the climate, so the bounds are divided by it here."""
    if v <= 0:
        return mb
    return mb.model_copy(update={"bounds": Bounds(lo=mb.bounds.lo / v, hi=mb.bounds.hi / v)})


def climate(state: GameState, data: GameData, series: str = "issuance") -> float:
    if not data.macro.points:
        return 1.0
    return at_turn(data, series, state.turn, state.save_meta.start_ym)


def _margin_bp(e: Entity) -> int:
    """The trailing twelve months' margin in bp (sim-core's formula)."""
    return mf.margin_bp(sum(e.profit[-MONTHS:]), sum(e.revenue[-MONTHS:]))


# --- private equity's offers ------------------------------------------------------------


def _offer_stream(rng: RngFactory, turn: int, entity_id: int):  # type: ignore[no-untyped-def]
    """The one call site of stream `capital_offer` (ADR PT-0012)."""
    return rng.stream(turn, "capital_offer", entity_id)


def _bid_stream(rng: RngFactory, turn: int, entity_id: int):  # type: ignore[no-untyped-def]
    """The one call site of stream `capital_bid` (ADR PT-0012)."""
    return rng.stream(turn, "capital_bid", entity_id)


def _market_stream(rng: RngFactory, turn: int, entity_id: int):  # type: ignore[no-untyped-def]
    """The one call site of stream `capital_market` (ADR PT-0012)."""
    return rng.stream(turn, "capital_market", entity_id)


def _name(data: GameData, i: int) -> str:
    names = data.capital.investors
    return names[i % len(names)] if names else f"Investor {i + 1}"


def offers_month(
    state: GameState, rng: RngFactory, balance: Balance, data: GameData
) -> tuple[GameState, list[LogItem]]:
    """Phase 9: offers lapse; new stakes and take-private bids arrive."""
    cs = state.capital
    if not cs.entities:
        return state, []
    cfg = balance.capital
    pe = cfg.private_equity
    logs: list[LogItem] = []
    kept = tuple(o for o in cs.offers if o.expires_turn > state.turn)
    cs = replace(cs, offers=kept)
    for e in cs.entities:
        if not e.active or any(o.entity_id == e.id for o in cs.offers):
            continue
        if e.quote is not None:
            cs, log = _maybe_bid(state, cs, e, rng, cfg, data)
            logs += log
            continue
        if len(e.revenue) < pe.min_months or e.outside_bp >= pe.max_outside_bp:
            continue
        if not still_allowed(data, e, _ym(state)) or e.outside_bp >= outside_cap_bp(
            data, e, _ym(state)
        ):
            continue
        gen = _offer_stream(rng, state.turn, e.id)
        chance = pe.offer_chance_bp * climate(state, data, "pe") / BP
        if gen.random() >= chance:
            continue
        stake = pe.stake.lo + gen.random() * (pe.stake.hi - pe.stake.lo)
        cap = outside_cap_bp(data, e, _ym(state)) / BP
        stake = min(stake, max(0.0, cap - e.outside_bp / BP))
        if stake <= 0:
            continue
        value = fair_value_cents(state, e, cfg, data)
        total = e.total_shares
        new = mf.new_shares(total, stake)
        price = mf.discount_price_cents(mf.per_share_cents(value, total), pe.discount_bp)
        lo, hi = pe.horizon_months
        horizon = lo + int(gen.integers(0, hi - lo + 1))
        stake_bp = round(stake * BP)
        offer = DealOffer(
            id=cs.next_offer_id,
            entity_id=e.id,
            kind="stake",
            name=_name(data, int(gen.integers(0, 1 << 30))),
            price_cents=price,
            shares=new,
            seats=round(pe.seats_per_10pct * stake_bp / TEN_PCT_BP),
            veto=stake_bp >= pe.veto_from_bp,
            margin_target_bp=_margin_bp(e) + pe.margin_uplift_bp,
            horizon_months=horizon,
            made_turn=state.turn,
            expires_turn=state.turn + pe.offer_months,
        )
        cs = replace(cs, offers=(*cs.offers, offer), next_offer_id=cs.next_offer_id + 1)
        logs.append(
            inbox_item(
                state.turn,
                e.firm_id,
                "capital_offer",
                link_kind=FINANCE,
                name=offer.name,
                stake_bp=stake_bp,
                price_cents=price * new,
            )
        )
    return replace(state, capital=cs), logs


def _ym(state: GameState) -> tuple[int, int]:
    from ptk.sim.partnership.common import ym

    return ym(state)


def _maybe_bid(
    state: GameState,
    cs: CapitalState,
    e: Entity,
    rng: RngFactory,
    cfg: OutsideCapitalBalance,
    data: GameData,
) -> tuple[CapitalState, list[LogItem]]:
    lc = cfg.listing
    q = e.quote
    if q is None or e.held_by("public") <= 0 or len(q.history) < lc.bid_months:
        return cs, []
    # the invitation reads public prices against the hidden value only inside the engine
    fair = mf.per_share_cents(q.value_cents, q.shares)
    if fair <= 0 or any(p * BP >= fair * lc.bid_below_bp for p in q.history[-lc.bid_months :]):
        return cs, []
    gen = _bid_stream(rng, state.turn, e.id)
    if gen.random() >= lc.bid_chance_bp / BP:
        return cs, []
    premium = mf.take_private_premium(float(gen.standard_normal()), lc.deals.take_private)
    price = mf.premium_price_cents(q.price_cents, round(premium * BP))
    pe = cfg.private_equity
    lo, hi = pe.horizon_months
    offer = DealOffer(
        id=cs.next_offer_id,
        entity_id=e.id,
        kind="take_private",
        name=_name(data, int(gen.integers(0, 1 << 30))),
        price_cents=price,
        shares=e.held_by("public"),
        seats=round(pe.seats_per_10pct * e.held_by("public") * BP / e.total_shares / TEN_PCT_BP),
        veto=True,
        margin_target_bp=_margin_bp(e) + pe.margin_uplift_bp,
        horizon_months=lo + int(gen.integers(0, hi - lo + 1)),
        made_turn=state.turn,
        expires_turn=state.turn + pe.offer_months,
    )
    log = inbox_item(
        state.turn,
        e.firm_id,
        "capital_bid",
        link_kind=FINANCE,
        name=offer.name,
        premium_bp=round(premium * BP),
    )
    return replace(cs, offers=(*cs.offers, offer), next_offer_id=cs.next_offer_id + 1), [log]


# --- the market and investors' months ---------------------------------------------------


def market_month(
    state: GameState, rng: RngFactory, balance: Balance, data: GameData
) -> tuple[GameState, list[LogItem]]:
    """Phase 9: listed prices step; investors count their margin misses and sell at their exit
    turn."""
    cs = state.capital
    if not cs.entities:
        return state, []
    lc = balance.capital.listing
    logs: list[LogItem] = []
    v = climate(state, data)
    for e in cs.entities:
        if e.active and e.quote is not None:
            gen = _market_stream(rng, state.turn, e.id)
            mb = _quoted(lc.multiple, v)
            fundamentals = results(e, lc.growth_cap)
            q = month_step(e.quote, fundamentals, lc.base_rate_pct, v, gen, mb, lc.sentiment)
            cs = with_entity(cs, replace(e, quote=q))
    for inv in cs.investors:
        if inv.status != "holding":
            continue
        held = cs.entity(inv.entity_id)
        if held is None:
            continue
        e = held
        missed = _margin_bp(e) < inv.margin_target_bp and len(e.revenue) >= MONTHS
        inv = replace(inv, below_target_months=inv.below_target_months + 1 if missed else 0)
        if state.turn >= inv.exit_turn:
            cs, log = _exit(state, cs, e, inv, balance)
            logs += log
        else:
            cs = with_investor(cs, inv)
    return replace(state, capital=cs), logs


def _exit(
    state: GameState, cs: CapitalState, e: Entity, inv: Investor, balance: Balance
) -> tuple[CapitalState, list[LogItem]]:
    """An investor sells at its horizon: into the market if listed (its shares join the
    public's), else to a secondary buyer that takes its seat and terms for another horizon."""
    shares = e.held("investor", inv.id)
    if e.quote is not None:
        from simcore.markets.register import transfer

        holdings = transfer(e.holdings, ("investor", inv.id), ("public", 0), shares, RANKS)
        cs = with_entity(cs, replace(e, holdings=holdings))
        cs = with_investor(cs, replace(inv, status="exited"))
        how = "market"
    else:
        lo, hi = balance.capital.private_equity.horizon_months
        buyer = replace(
            inv,
            id=cs.next_investor_id,
            name=f"{inv.name} (secondary)",
            invested_turn=state.turn,
            exit_turn=state.turn + (lo + hi) // 2,
            below_target_months=0,
        )
        e = with_holding(e, replace_holding(e, inv.id, 0))
        e = with_holding(e, replace_holding(e, buyer.id, shares))
        cs = replace(cs, next_investor_id=cs.next_investor_id + 1)
        cs = with_investor(with_investor(cs, replace(inv, status="exited")), buyer)
        cs = with_entity(cs, e)
        how = "secondary"
    log = inbox_item(
        state.turn, e.firm_id, "capital_exit", link_kind=FINANCE, name=inv.name, how=how
    )
    return cs, [log]


def replace_holding(e: Entity, investor_id: int, shares: int):  # type: ignore[no-untyped-def]
    from simcore.markets.register import Holding

    return Holding("investor", investor_id, shares)
