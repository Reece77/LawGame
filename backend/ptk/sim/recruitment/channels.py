"""Partner Track's hiring channels (spec 5.7). sim-core's hiring models carry a channel as the
game's string (PT-M19b); these are PT's."""

from __future__ import annotations

from typing import Final

from ptk.sim.interfaces import HiringChannel

CHANNELS: Final[tuple[HiringChannel, ...]] = ("campus", "recruiter", "job_post", "referral")
ONE_BATCH: Final = frozenset({"campus", "recruiter", "referral"})  # close after one batch
