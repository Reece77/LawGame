"""Partner Track's rules for sim-core's people (PT-M19b; ADR PT-0020): who draws what.

sim-core's `simcore.people` (lifted from PT's `ptk/sim/people/`) generates and grows people
in general terms. Partner Track's law-specific rules are here: a lawyer draws a law school
tier first (its CA and potential shifts from schools.yaml), lawyers past trainee are admitted
in the home jurisdiction, partners draw a hidden portability, a lawyer's home practice is
their role's, names come from v1's one pool, and initial strain draws on PT's `strain` stream.
The draws and their order are exactly those of PT's former `generate_person`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Final

import numpy as np
from simcore.kernel.rng import RngFactory
from simcore.people.generator import TierRule, draw_tier, generate_person
from simcore.people.models import Person, WorkMonth
from simcore.people.phase import STRAIN_GAIN, people_month
from simcore.people.strain import initial_strain

from ptk.sim.data_models import PARTNER_LEVELS, Balance, GameData, Role
from ptk.sim.geo.regions import names_pool

if TYPE_CHECKING:
    from ptk.sim.state import GameState

STRAIN_STREAM: Final = "strain"  # PT's stream for a generated person's starting strain


def tier_rule(data: GameData, balance: Balance) -> TierRule:
    """A lawyer's law school tier: drawn by people.school_tier_weights, in balance.yaml order."""

    def shift(key: str) -> tuple[float, float]:
        tier = data.school_tier(key)
        return tier.ca_shift, tier.pa_shift

    return TierRule(weights=balance.people.school_tier_weights, shift=shift)


def draw_school_tier(gen: np.random.Generator, balance: Balance) -> str:
    return draw_tier(gen, balance.people.school_tier_weights)


def new_person(
    gen: np.random.Generator,
    data: GameData,
    balance: Balance,
    turn: int,
    role: Role,
    level: str,
    *,
    person_id: int,
    city: str,
    jurisdiction: str,
    practice: str | None = None,
    school_tier: str | None = None,
) -> Person:
    """One generated person of `role` at `level`. A lawyer's home practice is their role's;
    a paralegal's is `practice` (or none). Lawyers past trainee are admitted in
    `jurisdiction`. `school_tier` (PT-M1b: a search's tier filter or a campus visit) fixes a
    lawyer's tier; the tier is still drawn first, so the later draws do not move."""
    is_lawyer = role.kind == "lawyer"
    admitted = is_lawyer and level != "trainee"
    return generate_person(
        gen,
        data,
        balance,
        turn,
        role,
        level,
        person_id=person_id,
        city=city,
        name_pool=names_pool(data, city),  # PT-M19c: the city's region's pool
        home_area=role.practice if is_lawyer else practice,
        tiers=tier_rule(data, balance) if is_lawyer else None,
        tier=school_tier,
        portable=level in PARTNER_LEVELS,
        admissions=(jurisdiction,) if admitted else (),
    )


def starting_strain(rng: RngFactory, turn: int, person_id: int, balance: Balance) -> float:
    """Uniform in people.initial_strain (stream `strain`, key `(person_id,)`)."""
    return initial_strain(rng, turn, person_id, balance, STRAIN_STREAM)


def people_phase(
    state: GameState,
    rng: RngFactory,
    data: GameData,
    balance: Balance,
    work: Mapping[int, WorkMonth],
    mentoring: Mapping[int, float] | None = None,
) -> GameState:
    """Turn phase 8 for people (spec 4.1), with PT-M6's event modifiers on strain gains."""
    from ptk.sim.firmevents.modifiers import person_factor

    return people_month(
        state,
        state.save_meta.start_ym,
        rng,
        data,
        balance,
        work,
        mentoring,
        strain_factor=lambda pid: person_factor(state, pid, STRAIN_GAIN),
    )
