"""Regions' rules providers (PT-M19d; ADR PT-0022 4, 12).

A region milestone puts its provider here (`ptk/sim/geo/rules/<region>.py`, a subclass of
`ptk.sim.geo.jurisdictions.DataRules` overriding only what its rules need) and imports it below,
registering it under the name its jurisdictions give as `provider`:

    from ptk.sim.geo.rules import asia_pacific  # registers "prc", "singapore", "japan"

The loader checks every jurisdiction names a registered provider, so a missing import fails at
start-up, not when an office opens. The US and England and Wales use `DataRules`.
"""

# PT-M21: registers "prc_rules", "singapore_rules", "japan_rules" and "hong_kong_rules";
# PT-M22: "uae_centre", "uae_onshore", "saudi_licensing" and "qatar_onshore"
from ptk.sim.geo.rules import asia_pacific, gulf  # noqa: F401
