# ADR PT-0022: Jurisdictions and local rules

- Status: **Accepted** (PT-M19, 2026-11-28)
- Date: 2026-11-28
- Generalises: ADR PT-0010 (ownership by jurisdiction); builds on PT-M11's cities and bar rules
- Numbering: see ADR PT-0021.

## Context

PT-M11 modelled cities (a market, a rate card, salaries, a rent) and bar rules (admission, pro hac vice, insurance, discipline, dated ownership) for US states and England and Wales. v3 adds Europe, Asia-Pacific and the Gulf (PT-M20 to PT-M22), where what a foreign firm may do depends on the country: a representative office in Beijing, a licence in Singapore, full practice in London. Those milestones must add regions as data and rules without touching the frame.

## Decision

1. **A `Jurisdiction`** (`jurisdictions.yaml`, `ptk/sim/geo/jurisdictions.py`) is a legal market a firm may enter: its currency (ADR PT-0021); the bar rules it covers (`bar_rules.yaml` keys: the US states, England and Wales); the presence types a foreign firm may take and their conditions; its local salary scale and rate card (as bp of New York's, with the local scale where one exists); demand by practice (the cities' `mix`); a firm-level tax rate on its offices' profit; its local rivals (`firms.yaml` keys); and the name of its rules provider. Cities name their bar jurisdiction as before; a city's jurisdiction is the one whose `bar` lists it.
2. **Presence types**, in order of reach: `representative_office`, `association`, `joint_venture`, `licensed_firm`, `full_practice`. A type's conditions are data: dated availability (`from_ym`, `to_ym`), a licence (months to grant, cost), a minimum local-partner share or a cap on foreign lawyers, the practices open (or all), whether local-law work is allowed. An office records the presence it was opened under; the firm may choose a type the jurisdiction allows on that date.
3. **Ownership** (PT-0010) stays dated per bar jurisdiction in `bar_rules.yaml`; a jurisdiction's ownership rule on a date is its home bar's (the first in its `bar` list).
4. **A `RulesProvider`** carries what data cannot say: `may_open(...)` (a reason to refuse, or none), `practice_open(...)`, `local_law_allowed(...)` and `tax_bp(...)`, each with the data's answer as the default (`DataRules`). Providers are registered by name (`ptk.sim.geo.jurisdictions.PROVIDERS`); a jurisdiction names one in its data. The US and England and Wales use `DataRules`; PT-M20 to PT-M22 add providers only where their rules need code (the PRC's closure of local law, say).
5. **Tax** is the jurisdiction's firm-level rate on its offices' monthly profit (0 for the US and England and Wales: partnerships are transparent and partners' own tax is outside the books; dossier s5).
6. **London on the frame.** England and Wales is the second instance: full practice, sterling, the London scale, its compulsory indemnity insurance and the UK path (training contracts, the solicitor's route), read through the jurisdiction rather than the city's `region == "uk"`. A test adds a fixture jurisdiction as data with a stub provider and opens an office there with no change to the frame.

## Consequences

- PT-M20 to PT-M22 add rows to `jurisdictions.yaml`, `currencies.yaml`, `cities.yaml` and `bar_rules.yaml`, and a provider only where needed.
- An office's presence type is part of the state (re-recorded once with PT-0021's change).
