"""Partner Track's seat keys over sim-core's leadership sub-state (PT-M8; spec 9.1-9.3).

sim-core 0.4 (SC-0017): the records (`SeatHolder`, `SeatAuthority`, `SeatDecision`, `Pitch`,
the firm's committee mode and the `LeadershipState` that holds them) are sim-core's
(`simcore.org.seat_models`, lifted from this module with `firm_id` -> `entity_id`,
`exco_*` -> `committee_*` and `firms` -> `entities`; their field order and values are
unchanged, so the state digest maps them to their recorded names). Partner Track keeps its
seat keys here and the alias `FirmLeadership`: a slot is 0 for a single seat, a practice
group's unit id, or the executive committee's member slot 1..9; a practice group leader's
holder is not stored but is PT-M2's unit leader (`OrgUnit.leader_id`), so the two never
disagree; pitches carry Partner Track's kinds (`seat_data.PitchKind`) and integer cases.
"""

from __future__ import annotations

from typing import Final

from simcore.org.seat_models import EntityLeadership

EXCO: Final = "executive_committee"
PGL: Final = "practice_group_leader"
MP: Final = "managing_partner"

FirmLeadership = EntityLeadership  # a firm's executive committee mode (spec 9.2)
