"""Regions' rules providers (PT-M19d; ADR PT-0022 4, 12).

A region milestone puts its provider here (`ptk/sim/geo/rules/<region>.py`, a subclass of
`ptk.sim.geo.jurisdictions.DataRules` overriding only what its rules need) and imports it below,
registering it under the name its jurisdictions give as `provider`:

    from ptk.sim.geo.rules import asia_pacific  # registers "prc", "singapore", "japan"

The loader checks every jurisdiction names a registered provider, so a missing import fails at
start-up, not when an office opens. None yet: the US and England and Wales use `DataRules`.
"""

from ptk.sim.geo.rules import europe  # noqa: F401  (PT-M20: registers "europe")
