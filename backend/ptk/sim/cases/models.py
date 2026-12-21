"""Frozen case models (PT-M30a; ADR PT-0032). Never mutate.

A `CaseFile` follows one contested matter of the player's firm from its first month: the side
the client takes, the beliefs of the other side, of the client and of a funder (hidden errors
around the matter's hidden merit, `Matter.merits`), the offers made and answered, an outside
expert, and the trial week if the case reaches one. The firm's own view is the matter's revealed
range (`Matter.assessment`), which always holds the true merit.

Hidden values never leave the engine: the errors here and the merit itself are `hidden_field`s,
and the API and prompts see the range in words, the offers and the trial's public record.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from simcore.kernel.hidden import hidden_field

from ptk.sim.cases.config import Approach, Side

type OfferBy = Literal["other_side", "firm"]
type OfferResult = Literal["open", "accepted", "rejected", "expired", "countered", "lapsed"]
type Ruler = Literal["client", "firm"]  # who answered an offer: the client alone, or on advice
type RulingSubject = Literal["objection", "expert_scope", "jmol"]
type TrialStatus = Literal["listed", "verdict", "settled", "ended"]


@dataclass(frozen=True, slots=True)
class CaseOffer:
    """An offer (the other side's) or a counter-offer (ours), as a share of the stakes the
    client would recover (`SettlementOffer.fraction_bp`'s unit)."""

    turn: int
    stage: str  # CASE_STAGES
    by: OfferBy
    fraction_bp: int
    result: OfferResult = "open"
    answered_by: Ruler | None = None


@dataclass(frozen=True, slots=True)
class Ruling:
    """A contested ruling during a trial: it follows the motion's strength only, never the
    judge (ADR PT-0013)."""

    step: int  # TRIAL_STEPS index
    subject: RulingSubject
    movant: Side
    granted: bool
    # the chance it was granted with (from the parties' craft): the side-bias check's
    # expectation (tests/balance/test_pt_m30a.py); hidden, as craft reads hidden traits
    chance: float = hidden_field(default=0.0)


@dataclass(frozen=True, slots=True)
class TrialStep:
    """One step of the trial week as played: who chose the approach, and how it went."""

    step: int  # TRIAL_STEPS index
    approach: Approach
    delegated: bool  # the lead chose it
    swing: float  # logit points toward the firm's client (the day's record, not the merit)
    rulings: tuple[Ruling, ...] = ()


@dataclass(frozen=True, slots=True)
class TrialWeek:
    listed_turn: int
    days: int  # court days
    prep: float  # preparation delivered by trial, 0-1 (formulas.case_quality)
    steps: tuple[TrialStep, ...] = ()
    status: TrialStatus = "listed"
    delegated: bool = False  # the player handed the rest to the lead
    verdict_turn: int | None = None

    @property
    def swing(self) -> float:
        return sum(s.swing for s in self.steps)


@dataclass(frozen=True, slots=True)
class CaseFile:
    matter_id: int
    firm_id: int
    side: Side
    opened_turn: int
    other_error: float = hidden_field(default=0.0)  # the other side's view, minus the merit
    client_error: float = hidden_field(default=0.0)  # the client's own view, minus the merit
    funder_error: float = hidden_field(default=0.0)  # a funder's estimate, minus the merit
    narrow: float = 1.0  # the evidence's factors so far (the errors' scale)
    steps: int = 0  # evidence steps so far (keys the evidence stream)
    seen_phase: int = 0  # the matter's phase index when last read
    offers: tuple[CaseOffer, ...] = ()  # oldest first
    counters: int = 0  # counter-offers to the open offer
    expert_turn: int | None = None
    expert_cents: int = 0  # its fee, a disbursement
    expert_posted: int = 0  # 0 not yet, 1 paid out, 2 recovered or absorbed
    trial: TrialWeek | None = None
    closed_turn: int | None = None
    dismissed: bool = False  # PT-M30b: ended by a motion to dismiss as pleadings ended

    @property
    def open_offer(self) -> CaseOffer | None:
        last = self.offers[-1] if self.offers else None
        return last if last is not None and last.result == "open" else None

    @property
    def rejected_bp(self) -> int | None:
        """The last offer of theirs the client turned down (T26.offer_error)."""
        for o in reversed(self.offers):
            if o.by == "other_side" and o.result in ("rejected", "expired", "countered", "lapsed"):
                return o.fraction_bp
        return None


@dataclass(frozen=True, slots=True)
class CasesState:
    files: tuple[CaseFile, ...] = ()  # sorted by matter id

    def file(self, matter_id: int) -> CaseFile | None:
        # memoised on the (immutable) tuple's identity, as MarketState.matter (T12)
        files = self.files
        hit = _INDEX.get(id(files))
        if hit is None or hit[0] is not files:
            hit = (files, {f.matter_id: f for f in files})
            if len(_INDEX) >= _INDEX_KEEP:
                _INDEX.clear()
            _INDEX[id(files)] = hit
        return hit[1].get(matter_id)


_INDEX: dict[int, tuple[tuple[CaseFile, ...], dict[int, CaseFile]]] = {}
_INDEX_KEEP = 64  # tunable-exempt: memoised tuples (a cache, not a rule)

EMPTY_CASES = CasesState()


def with_file(cases: CasesState, f: CaseFile) -> CasesState:
    files = cases.files
    if files and files[-1].matter_id < f.matter_id:  # the usual case: a new file, a higher id
        return CasesState(files=(*files, f))
    rest = [x for x in files if x.matter_id != f.matter_id]
    return CasesState(files=tuple(sorted([*rest, f], key=lambda x: x.matter_id)))
