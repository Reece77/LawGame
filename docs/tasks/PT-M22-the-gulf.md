# PT-M22: The Gulf

**Goal:** the firm can open in Dubai, Abu Dhabi, Riyadh and Doha. Each Gulf financial centre runs on English-style common law with its own courts: the DIFC from 2004, with its courts from 2006, Abu Dhabi's ADGM from 2015 and the QFC in Doha from 2005. Onshore, court work needs local advocates. Saudi Arabia long required a foreign firm to work through a Saudi-licensed partner or association, and its 2020s reforms changed that. The currencies are pegged to the US dollar. Demand follows the oil price, sovereign wealth funds, project finance and disputes in the centres' courts and arbitration.

**Outline:** `docs/v3-outline.md` (phase 1) · **Spec:** §10.4, §18 · **ADRs:** PT-0008, PT-0010, PT-0013, PT-0014, PT-0015, PT-0021, PT-0022 · **Depends on:** PT-M19 (`pt-m19-done`) for the research dossier (sub-task 1); PT-M19c and PT-M19d (`pt-m19d-done`: regions as data, then the frame's rule hooks) for everything after it · **Lane:** C, beside PT-M20 (A) and PT-M21 (B)

## Lane

- **Owns:** the Gulf's rows in `jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml` and `currencies.yaml` (AED, SAR and QAR are PT-M19's: add nothing it has); rules providers for the financial centres, onshore UAE, Saudi Arabia and Qatar (`ptk/sim/geo/rules/gulf.py`); the region's real rivals in `firms.yaml` and their history; its notables; its demand series in `macro_history.yaml` and their seeded paths, added as new series only (`energy` is PT-M12's: read it, don't retune it); a `gulf` strategy in its own balance module; RNG ids **190-199** (200-299 are sim-core's); ADR **PT-0025** if needed.
- **Owns (added by PT-M19c, ADR PT-0022 7-11):** the Gulf's rows in `regions.yaml` (one region or more: countries, hub, macro series, names pool, schools); their names pools in `names.yaml`, real clients under their region key in `clients.yaml regional_clients`, school tiers in `schools.yaml` (`region`), local courts and arbitral seats in `courts.yaml` (named by the jurisdiction's `court` and `arbitration`), local pay scales in `bar_rules.yaml scales` (named by the jurisdiction's `scale`), any registration bars (`registration_of`, `registration_from`) and each jurisdiction's `career_path`. `bar_rules.yaml london_scale` is now `scales.london`, and `clients.yaml uk_clients` is now `regional_clients.uk`. The frame-literal guard (`tests/unit/test_frame_literals.py`) must stay green: no region, city, country, scale, currency or court key as logic.
- **Hooks to use (added by PT-M19d, ADR PT-0022 12-18):** Dubai, Abu Dhabi and Doha as one city each with a second bar in `cities.yaml jurisdictions` (the DIFC, the ADGM, the QFC; an office chooses one; a city's jurisdictions share a currency, scale and career path); onshore courts' `local_advocate` (`fee_bp` about 1500, `required: true`); Saudi associations as a presence row ending December 2023 with `notice_months`, converted by the data's orders to the licence open from March 2023; the joint venture's Saudi share as `local_partner_bp`; the UAE's 20% nationals rule and Saudi Arabia's 50% Saudi lawyers and 30% referral cap in `gulf.py`'s `orders` and `may_take` (no presence field says them); the UAE's 9% tax from June 2023 in the provider's `tax_bp`; per-country series as city series (`cities.yaml macro`: Riyadh's surge, Doha's blockade) and sovereign work as a `regions.yaml drivers` entry, seeded after 2025 via `balance.yaml macro.seeded.regional.series`.
- **Must not edit:** the frame, another region's rows, existing practices' keys or existing macro series (as PT-M20's brief).
- **Shared files:** as PT-M20's brief.

## Sub-tasks (commit after each)

1. **Research dossier** `docs/research/gulf.md` (sources, S/D/A): each centre's and each country's rules for foreign firms, 2005-2034 (the DIFC's registered firms and its courts; the ADGM and its courts; the QFC; onshore UAE's licensed legal consultancies and rights of audience; Saudi Arabia's licensing, the associations with Saudi firms, and the 2020s reforms, including the regional headquarters programme), the dated changes; market size by practice and city in 2005; rates, salaries and leverage against New York; the drivers (the oil price, sovereign wealth funds, project finance, Islamic finance, the 2009 Dubai debt standstill, the 2014-16 oil crash, Vision 2030 and its giga-projects); the real rivals (regional champions, international firms' Gulf offices) with Chambers bands where published. **ADR PT-0013:** firm-level facts only, including about Saudi associations and the people behind them.
2. **Data and providers:** the jurisdictions on the frame, with each financial centre as its own jurisdiction inside its country; onshore court work requires a locally licensed advocate (an association or an instructed local firm, at the dossier's cost); Saudi presence by the dossier's dated rules (association, licensed branch with a Saudi partner share, then the reformed regime).
3. **Demand:** Gulf driver series (sovereign funds and Gulf M&A, project finance, the centres' disputes) from the dossier to 2025 and seeded after, read with PT-M12's `energy` series; the 2009 standstill as a restructuring spike; the region's clients' wallets.
4. **Rivals:** the region's real rivals at real scale, pinned to history to 2025; T11 holds for them.
5. **Strategy and readings:** a `gulf` strategy (steady opening Dubai in the DIFC in 2008 and Riyadh through an association in 2017); read T1-T19 on seeds 1-40 with it in the field.
6. **Screens:** the four cities, with each centre's courts and presence types; e2e: open in the DIFC and take a DIFC Courts dispute; open Riyadh through an association.

## Acceptance criteria

- [ ] Each centre opens only from its dated start; onshore court work never runs without a local advocate; Saudi presence follows its dated rules (tests).
- [ ] AED, SAR and QAR hold their pegs to 2034 in the region's offices' books (test).
- [ ] The 2014-16 oil crash and the 2009 standstill show in Gulf demand against the dossier (printed on seeds 1-40).
- [ ] The region's real rivals hold T11's ±15% to 2025 (seeds 1-40).
- [ ] T1-T19 hold on seeds 1-40 under CLAUDE.md §12; no hidden value reaches the API or a prompt; no real person is attached to misconduct (tests).
- [ ] T12: median of five at most 200 ms in December 2025 and at most 250 ms in December 2034, including a case with a Dubai office.
- [ ] `make check`, `make e2e` and the nightly green; `Milestone-Tag: pt-m22-done`.

## Manual check (Reece)

From `pt-2008`, open Dubai in the DIFC in 2008 and ride out the 2009 standstill.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
