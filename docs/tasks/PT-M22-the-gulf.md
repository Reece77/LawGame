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

1. **The frame blocks the region (2026-12-01).** PT-M19's frame is not region-generic, so no Gulf city can load without changing it. Reece chose a separate frame fix first (PT-M19c, a pure refactor), and the product manager (2026-11-30) told this lane to finish its dossier, edit no frame file and work around nothing, then wait for `pt-m19c-done` before sub-task 2. Sub-task 1 is done (`docs/research/gulf.md`).
2. **Frame errors and limits found** (on `main` at `3a12483`, `pt-m19-done`; the dossier's s8 has the detail):
   1. `ptk/sim/geo/data.py:23`: `Region = Literal["us", "uk"]`; `ptk/sim/geo/cities.py:22`: `US` is every unknown city's region.
   2. `ptk/sim/geo/data.py:83`: bar rules' `country: Literal["us", "gb"]`.
   3. `ptk/sim/data_models.py:1534`: `Client.country: Literal["us", "uk"]` (default `"us"` at `:1473`); `:1489`: `uk_clients` is the only regional real-client list.
   4. `ptk/sim/matters/intake.py:42-44`, `:127`: only London's cases are routed to London's court and arbitration; `:112`, `:283`: `"us"` defaults. A Gulf case can't reach the DIFC Courts, the ADGM Courts, the QICDRC or DIAC.
   5. `ptk/sim/geo/markets.py:41`, `:149-152`, `:210`: city clients' names, real clients and country come from the UK or the US only.
   6. `ptk/sim/geo/markets.py:77`: region series are keyed by a city's region, so per-country Gulf series (Doha's blockade, Riyadh's surge) need a region per country (blocked by item 1).
   7. `ptk/sim/geo/data.py:35` and `ptk/sim/geo/jurisdictions.py:206`: a city has one jurisdiction, but Dubai, Abu Dhabi and Doha each hold a financial centre and onshore law. Without an office-level choice, each centre needs a second city key with a double-counted market.
   8. `ptk/sim/geo/admissions.py:43-50` (`court_ok`): a court with no pro hac vice bars the lead outright. There is no "a local advocate appears, at a cost" path for onshore UAE, Saudi and Qatari courts.
   9. `ptk/sim/geo/admissions.py:35-36`, `:55-60`: foreign-lawyer registration (`ew`, `ew_rfl`) is England and Wales's only, so the DIFC's, the ADGM's and the QFC's registered practitioners can't use it.
   10. `ptk/sim/geo/jurisdictions.py:59-60`, `:147`, `:183`: `local_partner_bp`, `foreign_cap` and `local_law_allowed` are declared but never enforced; `practice_open` is checked only when an office opens (`ptk/sim/geo/actions.py:361`).
   11. Providers have only `may_open`: nothing re-checks an open office each month, so dated changes can't reach an office already open. Saudi associations end in 2023, and the UAE's 20% nationals rule and Saudi Arabia's 50% Saudi lawyers and 30% referral cap start in 2022-2023.
   12. `ptk/sim/geo/jurisdictions.py:52-64` (`PresenceRule`): no field for a minimum share of local lawyers, a referral cap or resident partners.
   13. `ptk/sim/geo/jurisdictions.py:30`: `Scale = Literal["new_york", "london"]`. This is a limit, not a block: the Gulf can use `new_york` with `pay_bp`.
   14. `ptk/sim/geo/jurisdictions.py:229-233`: England and Wales's fallback reads `region == "uk"`.
   15. `ptk/sim/mergers/actions.py:125`: verein members must be `us` or `uk`.
   16. `ptk/sim/interfaces.py:1199`, `ptk/sim/reputation/models.py:18`, `ptk/sim/rivals/boutiques.py:56`: rival standing, reputation regions and boutiques are US-only.
   17. `ptk/sim/partnership/flight.py:656`: only `"us"` is home (generic, but it returns the limited region strings).
   18. `ptk/api/offices.py:312`: the Offices screen branches on `c.region == "us"`.
   19. `ptk/sim/matters/setup.py:74`, `:104`, `:144`, `ptk/sim/staff.py:28`, `ptk/sim/recruitment/phases.py:978`: names and school tiers come from the US pools.
   20. `ptk/sim/geo/jurisdictions.py:189`: `DataRules.tax_bp` is undated. This is by design (a provider dates it), so it is a note, not an error.
3. **Sub-task 1's own choices** (dossier s2, s7 and s9; to confirm in sub-task 2): each financial centre is its own jurisdiction (`ae_difc`, `ae_adgm`, `qa_qfc`), beside onshore `ae`, `sa` and `qa`; the DIFC opens in January 2006 and the ADGM in October 2015; Saudi Arabia runs association (2005 to December 2023), joint venture with at least 25% Saudi partners (from 2006, [A]), then the reformed licence (from March 2023) and the RHQ demand switch (from January 2024); a local advocate costs about 15% of an onshore court matter's fees [A]; the UAE's 9% corporate tax applies from June 2023.
4. **After PT-M19c (2026-12-01).** PT-M19c settled items 1-6, 9 and 13-19 above. Items 7, 8, 10, 11 and 12 remain: one jurisdiction per city, no local-advocate path, presence conditions unenforced and checked only when an office opens. The product manager chose a further frame milestone, PT-M19d, run alone, which adds the hooks the three regions share: rules checked on open offices, governing law on matters, more than one jurisdiction per city, admissions beyond England and Wales's shape, a local advocate, and regional demand after 2025. This lane edits no frame file, waits for `pt-m19d-done`, then continues from sub-task 2 on its hooks. Any need still without a hook stops the lane and is listed here.
5. **Dossier, second pass (2026-12-01).** The research gaps were closed where a source could be reached (dossier s1 G17-G30 and s10). Values that change from the first pass:
   - city `demand` is now derived from The Lawyer's 2017 partner census: Dubai 0.035, Abu Dhabi 0.011, Riyadh 0.008 and Doha 0.007, replacing guesses about three times larger;
   - a Gulf size path of 0.55 in 2005 rising to 1.0 by mid-2008, with Riyadh rising to 1.8 in 2021-2025;
   - `rate_bp` is 7000 (Doha 6500), from the DIFC Courts' 2023 cost guide;
   - `pay_bp` is 8500, the midpoint of the New York and London scales;
   - the Saudi joint venture's 25% Saudi share is now sourced (the WTO's 75% cap on foreign equity);
   - Baker McKenzie Habib Al Mulla runs July 2013 to September 2022.

   The reasons reported for that split concern an individual and are not recorded (ADR PT-0013).

## Follow-ups

(The session records follow-ups here.)
