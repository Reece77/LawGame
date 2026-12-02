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

6. **Resumed on PT-M19d's hooks (2026-12-02).** `pt-m19d-done` exists; `main` merged (clean). Every Gulf need in the brief's "Hooks to use" has a hook, so the lane continues.
7. **Sub-task 2: data and providers** (dossier s2, s4, s7; `tests/unit/test_gulf.py`).
   - **Jurisdictions and bars.** Six jurisdictions: `ae` (onshore UAE), `ae_difc`, `ae_adgm`, `sa`, `qa_qfc` and `qa` (onshore Qatar). Dubai, Abu Dhabi and Doha are one city each, with onshore law as the default and the centre as a second bar (`cities.yaml jurisdictions`).
     - The onshore bars (`ae`, `sa`, `qa`) admit nationals only: no exam and no motion. An office's local hires (lateral groups, lifts) are admitted there.
     - A US firm's own lawyers register as legal consultants (`ae_lc`, `sa_fl`, `qa_fl`, from the US bars and `ew`). `foreign_lead` lets them lead non-contentious work.
     - The centres' registers of practitioners (`ae_difc`, `ae_adgm`, `qa_qfc`) are a motion with no qualifying years from the US bars and `ew`, at $1,000 [A]. A firm's lawyers there are fully admitted and lead the centre's court work.
   - **Providers are registered by name, one per rule set:** `uae_onshore`, `uae_centre`, `saudi_licensing` and `qatar_onshore`, all in `ptk/sim/geo/rules/gulf.py`; the QFC uses `data`. The frame-literal guard scans `ptk/sim/geo/rules/` too, so a provider may not name a jurisdiction key. The sourced rules are module constants with their tags; they are rules, not tunables.
   - **Onshore court work.** The onshore bars' `local_advocate` is 1500 bp. It is `required` in the UAE and Qatar. In Saudi Arabia it is not required, because a Saudi lawyer of the firm may appear.
     - Every case in `uae_courts` or `qatar_courts` goes through an advocate, whoever leads it.
     - The providers' `may_take` refers out a case when no lawyer in the onshore office is admitted there: a consultant may not lead contentious work (`admitted_for`), so the case could never be staffed.
     - An association (Saudi Arabia, onshore Qatar) takes no court work; its local firm does [A, s2.5].
   - **Saudi Arabia.**
     - The association runs 2005-01 to 2023-12 with `local_law: false`; its notice is 16 months [D: from the August 2022 regulation to January 2024]. The data's orders then convert it to the March 2023 licence (licence 9 months, $60,000 [A]).
     - The joint venture runs from 2006-01 with `local_partner_bp` 2500.
     - The 2022 regulation's conditions bind a joint venture or a licensed firm from March 2023 (`saudi_licensing.may_take`): at least 50% Saudi lawyers; at least two partners in the office; and at most 30% referred abroad. The referral cap is read as at most 30% of the office's open matters under a foreign law [A].
     - `laws` (other-law shares by practice) are set for `sa` and `qa` so that an association has foreign-law work to take [A: finance and project documents are mostly under English law].
   - **The UAE.** The 20% nationals rule binds onshore offices from January 2023, and the 9% tax applies from June 2023 to all three UAE jurisdictions (provider `tax_bp`).
   - **Saudi tax.** It is a flat 2000 bp on the office's profit: `tax_bp(jurisdiction, ym)` has no state, so it cannot net off the Saudi partners' share [A].
   - **Courts.** The DIFC Courts, the ADGM Courts, the QICDRC, the onshore UAE, Saudi and Qatari courts, DIFC-LCIA (one seat, labelled "DIAC from 2021") and the SCCA are appended to `courts.yaml`. The ADGM, QFC and onshore offices' seat is the ICC. A court has no start date and a jurisdiction names one court, so a QFC office's cases go to the QICDRC from 2006 (the dossier dates its first sittings to about 2010), and an ADGM office's go to the ADGM Courts from October 2015 (sitting from June 2016) [A].
   - **The demand data** (sub-task 3's, written now so the cities load):
     - Three series in `macro_history.yaml regions`: `gulf` (region), and `gulf_riyadh` and `gulf_doha` (city series). Each is the dossier's s5.3 table times its size path, over every index, with a `sovereign` value.
     - `regions.yaml gulf drivers` puts private equity on `sovereign`.
     - All three series are listed in `balance.yaml macro.seeded.regional.series`.
     - Each point's values are the table's times the size path (interpolated where a point is only the size path's or a city's). Regional clients (21, companies only) and a `gulf` names pool are added.
   - **A test scoped to its subject.** `test_pt_m19d.py::test_the_real_data_leaves_every_hook_at_its_default` looped over every jurisdiction, bar, city and region, and its docstring names the US and England and Wales. It now reads those two jurisdictions' rows, their bars, cities and regions, and checks that none of their series is seeded. Every assertion is kept for them. The region lanes' rows use the hooks by design (each brief's "Hooks to use"); PT-M20 and PT-M21 will meet the same loop.
   - **The state cache moves, results do not.** `rivals.setup.bench` numbers real judges after the generated ones, so the 30 generated judges of the new courts shift every real judge's id: `Matter.judge_id` differs while the judge is the same. The state cache and golden snapshots are re-recorded at the end of the lane, with the reason in `CHANGELOG.md`. The US-only check (by value, never re-recorded) is identical for seed 1's first 60 months with the Gulf data in; the full check runs before merging.
   - **The RHQ rule has no hook.** From 2024 a firm without a Riyadh office loses Saudi government clients' new matters (dossier s2.5): no hook gates a client's matters on the firm's offices. The brief does not require it (sub-tasks 2-3 do not name it), so it is folded into Riyadh's series (the 2021-2025 surge) and listed as a follow-up rather than stopping the lane.

8. **Sub-task 3: demand** (`ptk/balance/gulf.py`, `uv run python -m ptk.balance.gulf demand --seeds 1-40`; `tests/balance/test_pt_m22.py`).
   - The series (decision 7) multiply the home indices for the four cities. PT-M12's `energy` index is read unchanged: the Gulf's own `energy` value is its size path alone.
   - **Episodes, the mean of seeds 1-40, $m a year (2005 standard values).** Every episode holds in the mean, and every seed shows both restructuring spikes:

     | Episode | City | Practice | Before | After |
     | --- | --- | --- | --- | --- |
     | The 2009 standstill | Dubai | Restructuring | 2008: 31.2 | 2010: 61.5 |
     | The 2009 standstill | Dubai | Real estate | 2008: 112.7 | 2010: 18.7 |
     | The 2009 standstill | Dubai | Banking | 2008: 55.3 | 2010: 32.8 |
     | The 2014-16 oil crash | Dubai | M&A | 2014: 129.4 | 2016: 112.1 |
     | The 2014-16 oil crash | Abu Dhabi | Banking | 2014: 29.8 | 2016: 19.7 |
     | The 2014-16 oil crash | Dubai | Restructuring | 2014: 30.7 | 2016: 49.7 |
     | The 2014-16 oil crash | Dubai | Arbitration | 2014: 21.3 | 2016: 26.0 |
     | The 2021-25 surge | Riyadh | M&A | 2020: 24.8 | 2025: 106.6 |
     | The blockade | Doha | M&A | 2016: 22.6 | 2019: 21.1 |

   - **City totals, seeds 1-5, $m a year:**

     | City | 2005 | 2008 | 2017 | 2025 | 2034 |
     | --- | --- | --- | --- | --- | --- |
     | Dubai | 394 | 634 | 760 | 1,152 | 930 |
     | Abu Dhabi | 114 | 186 | 228 | 378 | 287 |
     | Riyadh | 77 | 123 | 151 | 423 | 262 |
     | Doha | 67 | 110 | 117 | 201 | 152 |

     Dubai's 2017 reading is against the dossier's derived $680m (s3). After 2025 the seeded paths revert towards each series' mean over its history (the frame's AR(1), ADR PT-0022 18), so Riyadh's surge fades by 2034.

9. **Sub-task 4: rivals** (`firms.yaml`; `tests/balance/test_pt_m22.py`).
   - Six champions are added at the dossier's derived scale, with `ny_office: false`, pinned through 2025: Al Tamimi (Dubai, `regional_champion`), Hadef (Abu Dhabi, `regional_champion`), Galadari (Dubai, `litigation_boutique`), Afridi & Angell (Dubai), Sultan Al-Abdulla (Doha) and Zamakhchary (Riyadh), the last three `volume_mid_market`. Firm-level facts only; no notables (ADR PT-0013).
   - Their jurisdictions list them (`rivals`).
   - **Two dossier rows are left out:**
     - **Habib Al Mulla.** Its 2013-2022 combination with Baker McKenzie would be an `absorbed` event moving a pinned US rival's path, and its 2022 independence has no event kind: a firm founded mid-campaign needs a merger to be its parent.
     - **Clyde & Co.** It is a London firm, so its row would be the UK region's, which is another region's rows.
     - International firms' Gulf offices are not modelled: rivals compete only in their headquarters' region (PT-M19d follow-up 3).
   - **T11 for the Gulf.** No regional firm publishes revenue, so every point is `rev D` and test_pt_m5's T11 (which reads `rev S` points) checks none. `test_t11_gulf_rivals_hold_history` holds all 17 path points from 2005 to 2025 to T11's ±15%: seed 1 in `check`, seeds 2-40 nightly. Seed 1's worst gap is 2.7%.
10. **The US-only check moves (open: a question to the product manager).** With the Gulf rivals in `firms.yaml`, `tests/balance/test_us_only.py` (PT-M19's, never re-recorded) fails, for two reasons:
    - **New rows from month 0.** The fixture compares every firm's balance, and the six Gulf rivals' own ledgers (firms 166-171) are new rows.
    - **Changed results after 2025.** Over the firms the fixture holds, every value is identical through December 2025, then differs once rivals' free play (from 2026) reaches a Gulf firm:

      | Seed | First difference | Cause |
      | --- | --- | --- |
      | 1 | September 2026 | Hadef & Partners merged into a generated US rival (Hall Gonzalez) in August 2026: a free-play merger's target may be in any region |
      | 2 | November 2029 | Al Tamimi dissolved in October 2029 under the free-play collapse hazard |
      | 3 | none | all 360 months identical over the fixture's firms |

    The judges' id shift (decision 7) does not reach it (no value moves). PT-M20 and PT-M21 will meet the same when they add rivals. Whether to compare only the fixture's firms, stop at December 2025, keep free play within a region, or re-record is a change to how an earlier milestone's check is measured, so it is the product manager's or Reece's.

11. **One region a country (2026-12-02; amends decision 7).**
    - **The problem.** A region's real clients are made in every city of the region (`ptk/sim/geo/markets.py` `make_city_clients`: `regional_clients` has no city), and a client's wallet weight is its revenue to the power 0.7. With one `gulf` region, Saudi Aramco ($200bn) was a Dubai client with 24.7% of Dubai's litigation wallet, and the 21 Gulf giants held 79% of it. Small generated clients, the ones a lifted team knows, drew almost nothing: five lifted litigators in the DIFC from `pt-2008` drew no named matter in 72 months, and the strategy's offices earned no fees for years.
    - **The change.** The Gulf is now three regions in `regions.yaml`: `uae` (Dubai, Abu Dhabi; hub Dubai), `saudi` (Riyadh) and `qatar` (Doha). Each reads the `gulf` series and has the `sovereign` driver; Riyadh and Doha keep their own city series. Each country's real clients are listed under its region (`clients.yaml regional_clients`), and rivals compete in their own country.
    - **The effect.**
      - Dubai's real clients now hold 59.5% of its litigation wallet; ADNOC is the largest, at 22.6%, and it is still duplicated in Abu Dhabi.
      - The same DIFC team draws a commercial case for ADNOC in the DIFC Courts after 16 months (October 2009), with DIFC-LCIA arbitrations and dispute advice.
      - The Saudi provider is renamed `saudi_licensing`, because `saudi` is now a region key and the literal guard reads every frame key.
    - **A frame limit, listed for Reece:** a two-city region's real clients are made in both cities (ADNOC in Dubai and in Abu Dhabi).
12. **Sub-task 6: screens** (`ptk/api/offices.py`, `frontend/src/screens/OfficesScreen.tsx`, `frontend/e2e/m22.spec.ts`; PT-M19d follow-up 6).
    - **The API.**
      - Each city's `choices` lists its jurisdictions with the presence types open now, the court and seat labels, and whether its courts need a local advocate.
      - Each office row gains `jurisdiction_label`.
      - The rules panel follows the bar the office chose (`office_bar`). It read the city's default bar, so a DIFC office showed onshore UAE's rules.
    - **The Offices screen.**
      - The office table gains a Jurisdiction column.
      - The open form offers the jurisdiction (in a city with more than one) and the presence type (where more than one is open).
      - A Jurisdictions panel lists every city whose rules are more than a plain full practice.
    - **The e2e.**
      - From `pt-2008`, open Dubai in the DIFC (a two-partner litigation team lifted from Al Tamimi), then play a month at a time until a case in the DIFC Courts arrives and open it.
      - From `pt-2016`, open Riyadh as an association, by team lift from Zamakhchary.
      - Tests: `tests/integration/test_gulf_api.py`.

13. **Sub-task 5: the `gulf` strategy** (`ptk/balance/gulf.py`, registered in `ptk/balance/strategies.py` VARIANTS; `tests/balance/test_pt_m22.py::test_the_gulf_strategy`, nightly on seeds 1-40).
    - **What it does.** It plays steady and opens Dubai in the DIFC in January 2008, and Riyadh as an association in January 2017. Each is a team lift of one partner and two associates (banking and finance) from the city's champion (Al Tamimi, then Zamakhchary) into a five-seat lease. Each office hires locally when busy.
    - **Preparing for the 2024 conversion.** From the conversion's notice (September 2022), the Riyadh office takes a second partner from home and hires Saudi lawyers while fewer than half its lawyers are Saudi, so the licence it becomes in January 2024 meets the 2022 regulation.
    - **Entries tried and dropped** (CLAUDE.md §9, rule 2: a sensible player's script):
      - A lateral group of six into a 21-lawyer firm in 2008 dissolved seed 1 in the crash.
      - An organic start is introduced to no local clients (`geo.organic_clients` 0, PT-M11 decision 5), and Dubai's organic office earned nothing in 17 years.
    - **Not in T2's or T17's field.** `gulf` is a variant like PT-M11's London strategies, not one of T2's competing `STRATEGIES`: adding it would change how T2 and T17 are measured, which is Reece's decision.
    - **T1-T19** are read by the nightly on this branch.
    - **Office profit to December 2025** (office P&L: the office's clients' fees, whoever works them):

      | Seed | Dubai | Riyadh | Firm |
      | --- | --- | --- | --- |
      | 1 | −$0.4m in 2008, +$0.5m in 2009 (through the standstill), $0.4m-$3.3m a year to 2025 | $0.1m-$1.5m a year 2017-2024, −$0.8m in 2025 | alive in 2025 |
      | 2 | +$3.0m in 2008, losses from 2010 | small profits from 2022 | alive in 2025 |
      | 3 | −$0.4m in 2008, −$1.0m in 2009 | not opened | dissolved February 2010, in the crash |

14. **The product manager's decisions (Reece, 2026-12-01).**
    - **Option 1 for decision 10.** `tests/balance/test_us_only.py` compares the firms its fixture holds, through December 2025: `us_only.LAST_YM`, `compared` and `fixture_months`. A new region's rivals are excluded by key.
      - The change, its reason and the date are in the test's and the module's docstrings. The check is not listed in `docs/balance-targets.md`, so it is recorded here.
      - The fixture is not re-recorded. Currency correctness after 2025 stays covered by PT-M19's property tests.
      - A unit test checks that a new firm's rows are left out and that a change to a held firm is still found.
    - **Approved:** one region a country (decision 11), entry by team lift, and `gulf` kept out of T2's and T17's field (decision 13).
    - **Condition, met.** `test_gulf.py::test_the_gulf_data_sets_each_hook_as_the_dossier_says` is the companion of the narrowed PT-M19d test. For the Gulf's six jurisdictions, their bars, courts, cities, regions and seeded series, it asserts every hook they use at the dossier's value and every hook they leave at its default.

15. **T12 with a Dubai office** (`test_pt_m22.py::test_t12_turn_time_with_a_dubai_office`). A 150-lawyer firm with 12 of them in a DIFC office lifted from Al Tamimi, run alone (`make check-timing`, a 4-core cloud machine): median of five **128 ms** in December 2025 (budget 200) and **122 ms** in December 2034 (budget 250); gates 119 and 119 ms. The same run's other cases: 150 lawyers 115 ms (2025) and 111 ms (2034); two offices 130 ms; the 2006 merger and verein 136 ms; the 2025 merger reading 195 ms.
16. **T1-T19 on seeds 1-40** are read by the nightly (`balance` and `nightly` jobs) on the head commit; the readings are in the pull request.

## Follow-ups

For PT-M23 (the product manager, 2026-12-01):

1. **Real clients need a home city.** `ptk/sim/geo/markets.py` `make_city_clients` makes a region's real clients in every city of the region, because `clients.yaml regional_clients` has no city. In the UAE, ADNOC is a client in Dubai and in Abu Dhabi.
2. **New courts shift real judges' ids.** `ptk/sim/rivals/setup.py` `bench` numbers real judges after the generated ones, so every court a region adds moves the state hash, though no value changes.
3. **Saudi Arabia's regional-headquarters rule has no hook.** From 2024, a firm without a Riyadh office loses Saudi government clients' new matters; no hook gates a client's matters on the firm's offices. It is folded into Riyadh's series for now.
4. **The `gulf` strategy dissolves on seed 3** (February 2010, in the crash after Dubai's 2008 opening), and **Dubai loses money on seed 2** from 2010 (decision 13).
5. **Cross-region rival mergers.** Free play's merger target may be in any region, and the collapse hazard acts on every region's firms (decision 10).
6. **Missing rivals.** Habib Al Mulla (a combination and a re-founding) and Clyde & Co (a UK row) are not modelled, and international firms' Gulf offices are absent because rivals sit only in their headquarters' region (decision 9).
7. **Two dossier dates the frame cannot hold.** The QICDRC's first sittings (about 2010) and the ADGM Courts' (June 2016) are not modelled: a court has no start date (decision 7).
