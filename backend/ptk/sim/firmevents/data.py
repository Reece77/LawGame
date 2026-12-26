"""Partner Track's event vocabulary and the events balance, validated at load (sim-core 0.4,
SC-0014: the template schema, its checks and the shared balance types are `simcore.events`').

Ported from backend/tst/sim/events/data.py @ 02fba2aa (Tech Startup Tycoon); changed: Partner
Track's categories (spec 15), triggers, effect types and placeholders replace TST's tech and
industry ones; templates carry a `restricted` flag (ADR PT-0013: never about a real person);
the events balance lives here (TST keeps it in data_models) so the catalog and its caps are
checked together. PT-M19e: the vocabulary is one `EventCatalog` (`CATALOG`) and the target
words one `TargetScheme` (`SCHEME`: `firm`, `client`, `matter` and the extra `partnership`);
`LawTemplate` binds the catalog to sim-core's `EventTemplate`, and `template_problems` is
sim-core's, called with `CATALOG`.

Templates are the offline mode and the LLM fallback, so the checks make sure every drawn
trigger has a minor template, every critical trigger a critical one, every placeholder can be
filled from the trigger's targets, and every effect is in the catalog within its caps.
"""

from __future__ import annotations

from typing import ClassVar, Final

from pydantic import BaseModel, ConfigDict, Field, model_validator
from simcore.events.catalog import EffectKind, EventCatalog, TargetScheme
from simcore.events.config import TriggerBalance
from simcore.events.models import SEVERITIES
from simcore.events.templates import EventTemplate
from simcore.people.config import Span

# Spec 15's categories. Each has at least one template of every severity (the brief).
CATEGORIES: Final = (
    "client",
    "matter",
    "people",
    "partnership",
    "market",
    "regulatory",
    "press",
    "technology",
)

# Triggers the director computes from state each month, in table order (formulas: triggers.py).
TRIGGERS: Final = (
    # people
    "low_morale",
    "high_strain",
    "burnout",
    "star_associate",
    "tag_noticed",
    "anniversary",
    "team_clash",
    "team_bond",
    "associate_error",
    # clients
    "client_cooling",
    "big_instruction",
    "gc_demand",
    "panel_review",
    "fee_dispute",
    # matters
    "deadline_slip",
    "deal_on_brink",
    "settlement_offer",
    "matter_won",
    "matter_lost",
    # partnership
    "credit_dispute",
    "partner_retiring",
    # market
    "scale_move",
    "demand_shift",
    # regulatory
    "conflict_surfaced",
    "annual_audit",
    "bar_complaint",
    # technology
    "tech_pitch",
    "quiet_month",
)
QUIET: Final = "quiet_month"  # fills a month whose candidates are all cooling down
# Drawn per open case matter on the events stream after the crises (matter_draws in
# triggers.py): a document turns up, a judge rules on a motion.
MATTER_DRAWS: Final = ("smoking_gun", "judge_ruling")
# Crises (TST 23.3): checked in phase 12 apart from the drawn triggers; each brings its
# critical template whenever it holds and no critical event came in the critical gap.
CRISIS_TRIGGERS: Final = ("key_exit", "client_walkout", "verdict_due")
# Queued by the engine (a later milestone's system) by template id, never drawn: spec 15's
# critical set whose systems arrive later (partnership votes and covenants PT-M4; trust
# accounts, malpractice, AI eras and the press in v2). sim-core's `queue_event` queues them.
ENGINE_QUEUED: Final = (
    "partner_group_exit",
    "no_confidence",
    "merger_vote",
    "covenant_breach",
    "market_shock",  # PT-M30e: dated crises (macro_history.yaml `news`)
    "trust_shortfall",
    "malpractice_claim",
    "ai_sanction",
    "press_storm",
)

_PEOPLE: Final = ("person", "other", "unit", "firm")
# The effect types, in catalog order, with the template target words each may use.
EFFECTS: Final = (
    EffectKind("morale_delta", _PEOPLE),  # morale points
    EffectKind("relationship_delta", ("client",)),  # client relationship score points (0-100)
    EffectKind("pair_delta", ("pair",)),  # colleague relationship points (TST 16.7)
    EffectKind("cash_delta", ("firm",), money=True),  # cents; capped in bp of the cash base
    EffectKind("reputation_delta", ("firm",)),  # reputation points (PT-M5's rankings hook)
    EffectKind("hours_pct", ("matter",)),  # percent change to the hours a matter still needs
    EffectKind("strain_delta", _PEOPLE),  # strain points (spec 5.6)
    # percent of a matter's WIP written down (PT-M3b's billing interface); only where the
    # template writes down WIP (a fee dispute, an error)
    EffectKind("wip_writedown", ("matter",), non_negative=True, template_only=True),
    EffectKind("merits_shift", ("matter",)),  # logit points on a case's hidden merits
    EffectKind("confidence_delta", ("partnership",)),  # partners' confidence in the MP
    EffectKind("growth_boost", ("person", "other"), non_negative=True),  # skill points, once
    EffectKind("reveal_tag", ("person", "other"), valueless=True),  # a hidden tag is revealed
    EffectKind("salary_change", ("person", "other"), non_negative=True),  # percent raise
    # the person gives notice: major and critical only (TST 16.3), where the template has it
    EffectKind("resign", ("person", "other"), valueless=True, not_minor=True, template_only=True),
    # a counter-offer withdraws someone's notice: critical only (TST 23.3)
    EffectKind("retain", ("person",), valueless=True, critical_only=True, template_only=True),
    EffectKind("follow_up", ("",), valueless=True),  # a critical event's follow-up (TST 16.3)
    EffectKind("modifier", _PEOPLE),  # a lasting percent change to one stat (TST 23.2)
)
EFFECT_TYPES: Final = tuple(e.name for e in EFFECTS)
EFFECT_TARGETS: Final[dict[str, tuple[str, ...]]] = {e.name: e.targets for e in EFFECTS}
VALUELESS: Final = tuple(e.name for e in EFFECTS if e.valueless)  # no size: happen or not
NON_NEGATIVE: Final = tuple(e.name for e in EFFECTS if e.non_negative)  # never negative
# ADR PT-0013: effects never applied to a person flagged real (a real career ends by retirement;
# no tags are revealed about a real person). The validator rejects drafts that try
# (`ptk.sim.firmevents.content`).
REAL_RESTRICTED_EFFECTS: Final = ("resign", "reveal_tag")

# What a modifier can change (TST 23.2), and the target words each stat accepts. A firm
# target reaches everyone on the firm's books.
MODIFIER_STATS: Final[dict[str, tuple[str, ...]]] = {
    "morale_target": _PEOPLE,
    "strain_gain": _PEOPLE,
}
STAT_LABELS: Final[dict[str, str]] = {
    "morale_target": "morale target",
    "strain_gain": "strain build-up",
}

# What each trigger can name. Firm, founder, partnership and amount can always be asked for.
ALWAYS: Final = frozenset({"firm", "founder", "partnership", "amount"})
_PERSON = frozenset({"person", "pair", "unit"})
_MATTER = frozenset({"matter", "client", "gc", "practice"})
TRIGGER_SUPPLIES: Final[dict[str, frozenset[str]]] = {
    "low_morale": _PERSON,
    "high_strain": _PERSON,
    "burnout": _PERSON,
    "star_associate": _PERSON,
    "tag_noticed": _PERSON,
    "anniversary": _PERSON,
    "team_clash": _PERSON | {"other"} | _MATTER,
    "team_bond": _PERSON | {"other"} | _MATTER,
    "associate_error": _PERSON | _MATTER,
    "client_cooling": _PERSON | frozenset({"client", "gc"}),
    "big_instruction": _PERSON | _MATTER,
    "gc_demand": _PERSON | frozenset({"client", "gc"}),
    "panel_review": _PERSON | frozenset({"client", "gc", "months"}),
    "fee_dispute": _PERSON | _MATTER,
    "deadline_slip": _PERSON | _MATTER,
    "deal_on_brink": _PERSON | _MATTER,
    "settlement_offer": _PERSON | _MATTER,
    "matter_won": _PERSON | _MATTER,
    "matter_lost": _PERSON | _MATTER,
    "credit_dispute": _PERSON | {"other"} | _MATTER,
    "partner_retiring": _PERSON,
    "scale_move": frozenset(),
    "demand_shift": frozenset({"practice"}),
    "conflict_surfaced": _PERSON | _MATTER,
    "annual_audit": frozenset(),
    "bar_complaint": _PERSON | _MATTER,
    "tech_pitch": frozenset(),
    "quiet_month": frozenset(),
    "smoking_gun": _PERSON | _MATTER,
    "judge_ruling": _PERSON | _MATTER | {"court"},
    "key_exit": _PERSON,
    "client_walkout": _PERSON | frozenset({"client", "gc"}),
    "verdict_due": _PERSON | _MATTER | {"court"},
    # Engine-queued (later milestones say what they supply; the firm and founder until then).
    **{trigger: frozenset() for trigger in ENGINE_QUEUED},
}
PLACEHOLDERS: Final = (
    "person",
    "other",
    "unit",
    "firm",
    "founder",
    "client",
    "gc",  # the client's general counsel (generated, spec 7.3)
    "matter",
    "practice",
    "court",
    "amount",
    "months",
    "partnership",
)

CATALOG: Final = EventCatalog(
    categories=CATEGORIES,
    triggers=TRIGGERS,
    effects=EFFECTS,
    placeholders=PLACEHOLDERS,
    draws=MATTER_DRAWS,
    crises=CRISIS_TRIGGERS,
    engine_queued=ENGINE_QUEUED,
    quiet=QUIET,
    modifier_stats=MODIFIER_STATS,
    stat_labels=STAT_LABELS,
    supplies=TRIGGER_SUPPLIES,
    always=ALWAYS,
)
SCHEME: Final = TargetScheme(
    entity="firm", party="client", project="matter", extras=("partnership",)
)


class LawTemplate(EventTemplate):
    """sim-core's event template bound to Partner Track's catalog (`data/events/*.yaml`).
    `restricted` (ADR PT-0013): misconduct, blame, health and burnout events; never about a
    real person (`ptk.sim.firmevents.content`)."""

    catalog: ClassVar[EventCatalog | None] = CATALOG


# --- Balance (balance.yaml `events:`; `colleagues:` is sim-core's ColleaguesBalance) --------


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class CrisisBalance(_Frozen):
    """Critical events from crises (TST 23.3, with Partner Track's crises)."""

    key_exit_top_fraction: float = Field(gt=0, le=1)  # staff by current ability whose exit counts
    walkout_share: float = Field(gt=0, le=1)  # a client this share of 12-month fees is key
    walkout_below: float = Field(ge=0, le=100)  # relationship score below which it walks
    verdict_months: int = Field(ge=1)  # months a key matter's verdict event is not repeated


class EventsBalance(_Frozen):
    """Event director, effect caps and storylines (TST formulas.md 16); fits sim-core's
    `DirectorTerms` and `CapTerms`."""

    count_weights: tuple[float, ...]
    category_repeat_factor: float = Field(ge=0)
    template_cooldown_turns: int = Field(ge=0)
    person_cooldown_turns: int = Field(ge=0)
    matter_cooldown_turns: int = Field(ge=0)
    client_cooldown_turns: int = Field(ge=0)
    critical_gap_turns: int = Field(ge=0)
    major_from: float = Field(ge=0, le=1)
    light_tone_chance_bp: int = Field(ge=0, le=10_000)  # tunable-exempt: basis-point scale
    max_storylines: int = Field(ge=0)
    summary_words: int = Field(gt=0)
    body_words: int = Field(gt=0)
    recent_summaries: int = Field(ge=0)
    trigger: dict[str, TriggerBalance]
    caps: dict[str, tuple[float, float, float]]
    modifier_months: tuple[int, int, int]
    cash_revenue_months: float = Field(ge=0)
    cash_gain_share: float = Field(ge=0, le=1)
    effect_size_bounds: Span
    crisis: CrisisBalance
    texts: TextsBalance

    @model_validator(mode="after")
    def _check(self) -> EventsBalance:
        tolerance = 1e-9  # tunable-exempt: float tolerance
        if not self.count_weights or abs(sum(self.count_weights) - 1) > tolerance:
            raise ValueError("events.count_weights: probabilities of 0, 1, 2 ... events, sum 1")
        wanted = sorted((*TRIGGERS, *MATTER_DRAWS))
        if sorted(self.trigger) != wanted:
            raise ValueError(f"events.trigger must cover exactly {wanted}")
        sized = sorted(set(EFFECT_TYPES) - set(VALUELESS))
        if sorted(self.caps) != sized:
            raise ValueError(f"events.caps must cover exactly {sized}")
        for effect, caps in self.caps.items():
            if any(c <= 0 for c in caps) or list(caps) != sorted(caps):
                raise ValueError(f"events.caps.{effect}: three rising positive caps")
        months = self.modifier_months
        if any(m < 1 for m in months) or list(months) != sorted(months):
            raise ValueError("events.modifier_months: three rising positive month counts")
        return self

    def cap(self, effect: str, severity: str) -> float:
        return self.caps[effect][SEVERITIES.index(severity)]

    def max_months(self, severity: str) -> int:
        """The longest a modifier of this severity runs (TST 23.2)."""
        return self.modifier_months[SEVERITIES.index(severity)]

    def fixed(self, trigger: str) -> float:
        """A trigger's fixed strength (0 when it has none)."""
        return float(self.trigger[trigger].strength or 0.0)


class TextsBalance(_Frozen):
    """Read-only LLM texts (TST 16.8; spec 15's text kinds)."""

    brief_min_cents: int = Field(ge=0)  # expected fees from which a new matter gets a briefing
    briefs_per_month: int = Field(ge=0)
    pitch_letters_per_month: int = Field(ge=0)
    memo_months: tuple[int, ...]  # calendar months of the partners' memo (comp letters)
    year_end_month: int = Field(ge=1, le=12)  # tunable-exempt: calendar


EventsBalance.model_rebuild()
