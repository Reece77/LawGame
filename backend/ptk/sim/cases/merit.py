"""Merit and what each side believes (PT-M30a sub-task 2; ADR PT-0032 1-3).

**Opening a case file.** A contested matter of the player's firm (a kind with `outcome: case`
listed in `data/cases.yaml`) gets its file in its first month's work phase. Its draws are keyed
by the matter at its opening month, so they never depend on when the file is opened: stream
`case_merit` (370) gives, in order, the side (for a kind on "either"), the merit's z, the other
side's error and the client's; stream `case_funder` (371) a funder's error. The merit replaces
`Matter.merits` (still hidden): mean `claimant_mean` for a claimant (minus it for a defendant),
sd `sd`, by kind. With `cases` off, nothing here runs and the intake's merits stand.

**Beliefs** are logit points of the firm's client's chance at trial,
`case_k x (Q_us - Q_them) + merit` (formulas.p_win), each with its own view of the terms:
- the other side knows its own counsel and sees the merit with an error;
- the firm sees its range's centre (or the kind's mean before it has a range) and assumes
  opposing counsel of the usual quality (`outcomes.opposing_mean`);
- the client follows the firm's range once it has one, and its own error before.
Every error is scaled by `narrow`, the product of the evidence's factors so far.

**The firm's range** (`Matter.assessment`) always holds the true merit: each step's interval is
centred within `centre_share` of its half-width of the truth, and a narrower step intersects the
old range with it (the intersection of two intervals holding a point holds it).
"""

from __future__ import annotations

from dataclasses import replace

from simcore.kernel import dmath

from ptk.sim.cases.config import CaseKind, CasesBalance, Side
from ptk.sim.cases.models import CaseFile
from ptk.sim.data_models import Balance, GameData
from ptk.sim.matters import formulas as fx
from ptk.sim.matters.models import Matter, MeritsAssessment
from ptk.sim.streams import RngFactory


def cases_cfg(balance: Balance) -> CasesBalance | None:
    """The `cases` section when merit is on, else None (every hook then does nothing)."""
    cfg = balance.cases
    return cfg if cfg is not None and cfg.enabled else None


def case_kind(matter: Matter, data: GameData) -> CaseKind | None:
    """The matter's merit row, for a contested kind listed in cases.yaml."""
    if data.market.kinds[matter.kind].outcome != "case":
        return None
    return data.cases.kinds.get(matter.kind_key)


def side_mean(kind: CaseKind, side: Side) -> float:
    return kind.claimant_mean if side == "claimant" else -kind.claimant_mean


def open_file(
    matter: Matter, kind: CaseKind, rng: RngFactory, cfg: CasesBalance
) -> tuple[Matter, CaseFile]:
    """The matter with its merit drawn, and its new file (see the module's docstring)."""
    gen = rng.stream(matter.opened_turn, "case_merit", matter.id)
    u_side = float(gen.random())
    z_merit, z_other, z_client = (float(x) for x in gen.standard_normal(3))
    z_funder = float(rng.stream(matter.opened_turn, "case_funder", matter.id).standard_normal())
    # tunable-exempt: an even draw for a kind on "either"
    side: Side = (
        kind.side if kind.side != "either" else ("claimant" if u_side < 0.5 else "defendant")
    )
    merit = side_mean(kind, side) + kind.sd * z_merit
    f = CaseFile(
        matter_id=matter.id,
        firm_id=matter.firm_id,
        side=side,
        opened_turn=matter.opened_turn,
        other_error=cfg.views.other_sd * z_other,
        client_error=cfg.views.client_sd * z_client,
        funder_error=cfg.views.funder_sd * z_funder,
        seen_phase=matter.phase_index,
    )
    a = matter.assessment
    if a is not None:  # assessed before its file opened: the range moves with the merit
        shift = merit - matter.merits
        a = replace(a, lo=a.lo + shift, hi=a.hi + shift)
    return replace(matter, merits=merit, assessment=a), f


def craft_now(matter: Matter, balance: Balance, prep: float = 1.0) -> float:
    """Q_us as far as the work so far shows it (no big moments: those are the trial's). Before
    any work, a firm of the usual quality (`outcomes.opposing_mean`): every view at intake is
    then the merit's alone."""
    out = balance.outcomes
    craft = (
        matter.craft_hours / matter.craft_weight if matter.craft_weight > 0 else out.opposing_mean
    )
    return fx.case_quality(craft, prep, 10.0, out)


def _merit(matter: Matter, balance: Balance) -> float:
    from ptk.sim.matters.progress import case_merits

    return case_merits(matter, balance)


def true_logit(matter: Matter, balance: Balance, prep: float = 1.0) -> float:
    out = balance.outcomes
    q = craft_now(matter, balance, prep)
    return out.case_k * (q - matter.opposing_quality) + _merit(matter, balance)


def other_logit(matter: Matter, f: CaseFile, balance: Balance) -> float:
    """The other side's view of the firm's client's chance at trial."""
    return true_logit(matter, balance) + f.other_error * f.narrow


def range_centre(matter: Matter) -> float | None:
    a = matter.assessment
    return None if a is None else (a.lo + a.hi) / 2


def firm_logit(matter: Matter, f: CaseFile, kind: CaseKind, balance: Balance) -> float:
    """The firm's view: its range's centre (the kind's mean before it has one), opposing
    counsel assumed of the usual quality."""
    out = balance.outcomes
    centre = range_centre(matter)
    m = side_mean(kind, f.side) if centre is None else centre
    return out.case_k * (craft_now(matter, balance) - out.opposing_mean) + m


def client_logit(matter: Matter, f: CaseFile, kind: CaseKind, balance: Balance) -> float:
    """The client's view: the firm's once it has a range, its own before."""
    if matter.assessment is not None:
        return firm_logit(matter, f, kind, balance)
    out = balance.outcomes
    own = _merit(matter, balance) + f.client_error * f.narrow
    return out.case_k * (craft_now(matter, balance) - out.opposing_mean) + own


def funder_p(matter: Matter, f: CaseFile, balance: Balance) -> float:
    """A funder's estimate of the client's chance at trial from its own diligence on the merit
    (the brief: "its own estimate of merit"), the firm and opposing counsel assumed of the usual
    quality: the work so far does not move it."""
    return fx.sigmoid(_merit(matter, balance) + f.funder_error)


def narrowed(
    lo: float, hi: float, merit: float, factor: float, u: float, centre_share: float
) -> tuple[float, float]:
    """The range after a step of `factor` (0-1): an interval around the truth of the old half-
    width x factor, its centre within `centre_share` of that of the truth, intersected with the
    old range. Holds `merit` whenever (lo, hi) does."""
    half = (hi - lo) / 2 * factor
    centre = merit + (2.0 * u - 1.0) * centre_share * half
    return max(lo, centre - half), min(hi, centre + half)


def first_range(merit: float, half: float, u: float, centre_share: float) -> tuple[float, float]:
    centre = merit + (2.0 * u - 1.0) * centre_share * half
    return centre - half, centre + half


def evidence_step(
    matter: Matter, f: CaseFile, step: str, u: float, turn: int, cfg: CasesBalance
) -> tuple[Matter, CaseFile]:
    """A step of evidence (a stage's end or an expert's report): every view's error shrinks by
    the step's factor; the firm's range narrows (or opens, from discovery on)."""
    factor = cfg.evidence.narrow.get(step, 1.0)
    f = replace(f, narrow=f.narrow * factor, steps=f.steps + 1)
    a = matter.assessment
    share = cfg.evidence.centre_share
    if a is not None:
        lo, hi = narrowed(a.lo, a.hi, matter.merits, factor, u, share)
    elif step != "pleadings":
        lo, hi = first_range(matter.merits, cfg.evidence.first_half * factor, u, share)
    else:
        return matter, f
    return replace(matter, assessment=MeritsAssessment(turn=turn, lo=lo, hi=hi)), f


def p_of(logit: float) -> float:
    return fx.sigmoid(logit)


def logit_of(p: float) -> float:
    p = min(1.0 - 1e-9, max(1e-9, p))  # tunable-exempt: numeric guard
    return dmath.log(p / (1.0 - p))
