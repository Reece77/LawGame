# ADR PT-0022: Jurisdictions and local rules

- Status: **Accepted** (PT-M19, 2026-11-28); **amended** by PT-M19c (2026-12-01: decisions 7-11, regions as data)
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

### Amendment: regions as data (PT-M19c, 2026-12-01)

PT-M19 left about forty places outside `jurisdictions.py` that assumed the world is the US and the UK (the list is in `docs/tasks/PT-M19c-frame-fix.md`). PT-M19c removes them without changing a result.

7. **A `RegionDef`** (`regions.yaml`, `ptk/sim/geo/regions.py`) is the market a city belongs to for everything that is not a jurisdiction's rules: its key and label; its countries (ISO 3166-1 alpha-2, which `bar_rules.yaml` countries are checked against); whether it is **home**, the reporting region (exactly one, listed first); its **hub** city; its **macro** series on the home market's indices (`macro_history.yaml regions`; none for the home region, whose multiplier is 1); its **names** pool (`names.yaml`); its real clients (`clients.yaml regional_clients` under its key, made when a firm first opens in one of its cities); and the region whose **school tiers** its campus visits (`schools.yaml region`; London's are the US's, as since PT-M11). Cities, school tiers and regional clients name a region; macro series, names pools and hub cities named by a region must exist; all are checked at load.
8. **Home.** The home region is v1's market and the reporting region: its reputation and rankings are the ones kept (`HOME_REGION`, index 0), its firms are the rivals in the tables and the source of boutique spin-offs, a partner working outside it is "abroad" for flight, an unmodelled city (a rival's headquarters "elsewhere") is in it, its names pool names the founders, the home clients and judges, and its hub is where generated rivals sit and what a rival's `ny_office` means. Every modelled rival lawyer is admitted in the hub's bar (v1's rule, kept). A missing scenario's bar is the first listed bar.
9. **Pay scales are keyed.** A jurisdiction's `scale` is either the home scale's key (`salary_scale.yaml key`, `new_york`) or a key of `bar_rules.yaml scales` (`london`: trainees' salaries and associates' pay as bp of the home scale's class year). A city whose jurisdiction has a local scale pays it (`local_pay_cents`).
10. **Career path and local forums are jurisdiction fields.** `career_path` is `us_associate` (a campus class into the home office) or `uk_training_contract` (an office offers training contracts; trainees qualify into its city's bar). `court` and `arbitration` name the local court and arbitral seat (courts.yaml keys) where a case for a client of one of its cities is heard; omitted, the matter kind's forum stands.
11. **Registration bars.** A bar with `registration_of` (ew_rfl in ew) is a registration open to lawyers admitted in one of `registration_from`; a registered lawyer may lead what the registered jurisdiction's `foreign_lead` allows, and a partner who moves to a city whose bar has one registers instead of seeking admission.

A guard test (`tests/unit/test_frame_literals.py`) fails if a region, country, city, scale, currency, jurisdiction, bar or court key appears as a string literal in `ptk/sim` or `ptk/api` outside docstrings and its allowlist (data defaults and one sentinel, each with its reason); the keys are read from the data. A fixture test (`tests/integration/test_fixture_region.py`) adds a third region only as data and plays 36 months in it.

## Consequences

- PT-M20 to PT-M22 add rows to `regions.yaml`, `jurisdictions.yaml`, `currencies.yaml`, `cities.yaml` and `bar_rules.yaml` (and its `scales`), with their `names.yaml` pools, `clients.yaml regional_clients`, `schools.yaml` tiers, `courts.yaml` forums and `macro_history.yaml regions` series, and a provider only where needed.
- A campus search hires into the home office (PT-M1b), so a non-home region's school tiers are data that only a later change to that rule would draw.
- An office's presence type is part of the state (re-recorded once with PT-0021's change).
