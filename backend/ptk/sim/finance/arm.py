"""An owned funding arm (PT-M26 sub-task 5; ADR PT-0028 5).

Where a company structure allows it (one of the firm's active PT-M24 entities, an ABS or the
firm as a company, in a bar `data/finance.yaml arms` lists from its date), the firm commits
capital to an arm that funds **others'** cases. Each quarter it buys a tranche of third-party
cases with `tranche_bp` of its commitment, while what it has outstanding stays within the
commitment. A tranche's life, outcome and multiple are seeded (stream `arm_tranche`, 322,
keyed (arm_id, n)); at maturity it pays its proceeds: a loss recovers a little of its cost
(6760), a win a multiple of it (4500).

Conflict and independence rules (ADR PT-0028 5):
- **Own cases are refused.** Funding the firm's own clients' cases through its own arm is an
  own-interest conflict (the SRA's 2026 guidance has no consent exception; ABA Model Rules
  1.8(e), 1.8(i), 5.4), and inside one set of books it moves no risk off the firm.
- **Independence:** a tranche whose case is against one of the firm's clients is declined
  (`conflict_bp`), and the arm's money is ring-fenced on its own account (1520), posted to the
  holding entity's office.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from simcore.kernel.money import pct_of

from ptk.sim.finance.config import YM, ArmRule
from ptk.sim.finance.models import Arm, Tranche

if TYPE_CHECKING:
    from ptk.sim.capital.models import Entity
    from ptk.sim.data_models import GameData
    from ptk.sim.finance.config import ArmBalance
    from ptk.sim.state import GameState
    from ptk.sim.streams import RngFactory

QUARTER_MONTHS = (1, 4, 7, 10)  # tunable-exempt: the months a quarter starts


def arm_rule(data: GameData, entity: Entity, ym: YM) -> ArmRule | None:
    """The rule letting this entity hold an arm now, or None."""
    if entity.status != "active":
        return None
    return next(
        (
            r
            for r in data.finance.arms
            if r.bar == entity.bar and entity.route in r.routes and ym >= r.from_ym
        ),
        None,
    )


def holding_entity(state: GameState, data: GameData, firm_id: int, ym: YM) -> Entity | None:
    """The firm's first entity (by id) allowed to hold an arm, or None."""
    return next(
        (e for e in state.capital.of_firm(firm_id) if arm_rule(data, e, ym) is not None), None
    )


def outstanding_cents(state: GameState, arm: Arm) -> int:
    return sum(
        t.cost_cents for t in state.finance.tranches if t.arm_id == arm.id and t.status == "open"
    )


@dataclass(frozen=True, slots=True)
class TrancheDraw:
    conflict: bool
    months: int
    lost: bool
    proceeds_bp: int  # bp of its cost paid at maturity


def draw_tranche(rng: RngFactory, turn: int, arm: Arm, n: int, cfg: ArmBalance) -> TrancheDraw:
    gen = rng.stream(turn, "arm_tranche", arm.id, n)
    u_conf, u_months, u_lost, u_value = (float(x) for x in gen.random(4))
    lo, hi = cfg.months
    lost = u_lost < cfg.loss_bp / 10_000
    vlo, vhi = cfg.recovery_bp if lost else cfg.multiple_bp
    return TrancheDraw(
        conflict=u_conf < cfg.conflict_bp / 10_000,
        months=round(lo + (hi - lo) * u_months),
        lost=lost,
        proceeds_bp=round(vlo + (vhi - vlo) * u_value),
    )


def new_tranche(arm: Arm, tid: int, turn: int, cost: int, d: TrancheDraw) -> Tranche:
    return Tranche(
        id=tid,
        arm_id=arm.id,
        bought_turn=turn,
        cost_cents=cost,
        matures_turn=turn + d.months,
        proceeds_cents=pct_of(cost, d.proceeds_bp),
        status="open",
    )
