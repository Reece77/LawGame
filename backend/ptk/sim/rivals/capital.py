"""PT-M27 work item 2 (PT-M24's follow-up): rivals take outside capital after 2025.

Each January from `capital.rivals.from_year`, an active rival its partners own may take outside
capital, by its home bar's ownership rule on that date (`ptk.sim.capital.rules.rule_on`, the
same table the player's firm converts under):

- where the bar allows outside owners and new entities (`abs` or `any_owner`: England and
  Wales from 2011, Australia), investors take a stake with chance `investors_bp` a year;
- where it allows only a management-services company (`mso`: the US from 2024), an MSO deal
  comes with chance `mso_bp` a year;
- elsewhere (lawyers only), never.

One draw a rival a January (stream `rival_capital`, keyed by its rival_key). A deal is a
rival's history line (its move log) and changes its economics, never history's path (rivals
play free from 2026): demand grows `growth_bp` (an MSO: `mso_growth_bp`) a year faster for
`growth_years` (`economy.capital_growth`); investors take `investor_share_bp` of profit, which
comes off the partners' PEP in its year records; an MSO's fee raises its cost per lawyer by
`mso_cost_bp`. A rival never returns to its partners in v3.
"""

from __future__ import annotations

from simcore.kernel.fastcopy import replace

from ptk.sim.capital.rules import OUTSIDE_RULES, rule_on
from ptk.sim.data_models import GameData
from ptk.sim.rivals import history
from ptk.sim.rivals.economy import Month
from ptk.sim.rivals.models import RivalFirm, RivalMove, RivalOwnership
from ptk.sim.state import GameState
from ptk.sim.streams import RngFactory

BP = 10_000  # tunable-exempt
JANUARY = 1  # tunable-exempt


def route(data: GameData, firm: RivalFirm, ym: tuple[int, int]) -> RivalOwnership | None:
    """The outside capital the rival's home bar allows on the date: "investors", "mso" or
    None (a firm headquartered outside the modelled cities never takes any)."""
    if not data.geo.has_city(firm.hq):
        return None
    bars = data.geo.city_bars(firm.hq)
    if not bars:
        return None
    rule = rule_on(data, bars[0], ym)
    if rule is None:
        return None
    if rule.rule in OUTSIDE_RULES and rule.new_entities:
        return "investors"
    if rule.mso:
        return "mso"
    return None


def january(
    state: GameState, rng: RngFactory, month: Month
) -> tuple[GameState, tuple[RivalMove, ...]]:
    cfg = month.balance.capital.rivals
    y, m = month.ym
    if m != JANUARY or y < cfg.from_year:
        return state, ()
    rivals = state.rivals
    moves: list[RivalMove] = []
    for firm in rivals.active:
        if firm.ownership != "partners":
            continue
        kind = route(month.data, firm, month.ym)
        if kind is None:
            continue
        chance = (cfg.investors_bp if kind == "investors" else cfg.mso_bp) / BP
        u = float(rng.stream(month.turn, "rival_capital", *firm.rival_key).random())
        if u >= chance:
            continue
        cost = firm.cost_per_lawyer_cents
        if kind == "mso":
            cost *= 1.0 + cfg.mso_cost_bp / BP
        firm = replace(firm, ownership=kind, capital_turn=month.turn, cost_per_lawyer_cents=cost)
        words = (
            "takes outside investors' capital"
            if kind == "investors"
            else "signs a management-services deal with an investor-owned company"
        )
        rivals, move = history.record(
            history.with_firm(rivals, firm),
            firm,
            month.turn,
            "outside_capital",
            f"{firm.name} {words}",
        )
        moves.append(move)
    return replace(state, rivals=rivals), tuple(moves)


def partners_share(firm: RivalFirm, investor_share_bp: int) -> float:
    """The share of the rival's profit its partners keep (investors take theirs)."""
    return 1.0 - investor_share_bp / BP if firm.ownership == "investors" else 1.0
