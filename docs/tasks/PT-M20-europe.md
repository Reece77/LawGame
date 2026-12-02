# PT-M20: Europe

**Goal:** the firm can open in Paris, Frankfurt and Brussels under each country's rules, in euros, and compete there with Europe's own champions and the Magic Circle. Brussels is where EU competition work is done; Paris is a centre for arbitration; Frankfurt is Germany's finance market. The euro crisis, EU merger control and Brexit each show in European demand and in who may practise where.

**Outline:** `docs/v3-outline.md` (phase 1) · **Spec:** §10.4 (offices), §18 · **ADRs:** PT-0008 (rivals pinned to history), PT-0010, PT-0013 (real people), PT-0014, PT-0015, PT-0021 (currencies), PT-0022 (jurisdictions and local rules) · **Depends on:** PT-M19 (`pt-m19-done`) for the research dossier (sub-task 1); PT-M19c and PT-M19d (`pt-m19d-done`: regions as data, then the frame's rule hooks) for everything after it · **Lane:** A, beside PT-M21 (B) and PT-M22 (C)

## Lane

- **Owns:** Europe's rows in `jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml` and `currencies.yaml` (the euro is already there: add nothing PT-M19 has); a rules provider for France, Germany or Belgium only where data cannot say it (`ptk/sim/geo/rules/europe.py`); Europe's real rivals in `firms.yaml` and their history; Europe's notables; Europe's demand series in `macro_history.yaml` and their seeded paths, added as new series only; a `europe` strategy in its own balance module (one line in `ptk/balance/strategies.py`); RNG ids **170-179**; ADR **PT-0023** if needed.
- **Owns (added by PT-M19c, ADR PT-0022 7-11):** Europe's rows in `regions.yaml` (one region or more: countries, hub, macro series, names pool, schools); their names pools in `names.yaml`, real clients under their region key in `clients.yaml regional_clients`, school tiers in `schools.yaml` (`region`), local courts and arbitral seats in `courts.yaml` (named by the jurisdiction's `court` and `arbitration`), local pay scales in `bar_rules.yaml scales` (named by the jurisdiction's `scale`), any registration bars (`registration_of`, `registration_from`) and each jurisdiction's `career_path`. `bar_rules.yaml london_scale` is now `scales.london`, and `clients.yaml uk_clients` is now `regional_clients.uk`. The frame-literal guard (`tests/unit/test_frame_literals.py`) must stay green: no region, city, country, scale, currency or court key as logic.
- **Hooks to use (added by PT-M19d, ADR PT-0022 12-18):** Brexit as dated rights: the French, German and Belgian registration bars list `ew` in `registration_from` with `registration_until: {ew: [2020, 12]}`, so a UK-only solicitor loses EU rights in January 2021 while one also on the Irish roll keeps them; the routes as data (France's Art. 100 exam as `admission.aptitude`, Germany's §206 and Belgium's B- and E-lists as registration bars with their own `registration_cost_cents`); the EU courts as `bar_rules.yaml court_access` (the EU and EEA bars, `ew` to December 2020); Brussels's EU institutions as a second bar in `cities.yaml jurisdictions` (an office chooses it), EU law as a `laws` share, and "only firms with a Brussels presence can staff fully" in `europe.py`'s `may_take` or `may_staff`; EU competition, restructuring and sovereign work as `regions.yaml drivers` on Europe's series, listed in `balance.yaml macro.seeded.regional.series` for paths after 2025.
- **Must not edit:** the frame (`ptk/sim/geo/` outside your provider, the ledger, consolidation; PT-M19's, now the balance milestone's under CLAUDE.md §12 rule 6), another region's rows, existing practices' keys or existing macro series.
- **Shared files:** the YAML files above get rows from all three lanes; keep both sides when merging and re-chain migrations if another lane merged first.

## Sub-tasks (commit after each)

1. **Research dossier** `docs/research/europe.md` (sources, S/D/A): each country's rules for foreign lawyers and firms, 2005-2034 (France's single profession of avocat since 1992 and foreign lawyers at the Paris bar; Germany's Rechtsanwalt and the registration of foreign lawyers; Belgium's bars; the EU Establishment Directive 98/5/EC and what UK solicitors lost when the Brexit transition ended on 31 December 2020, with the Irish roll's surge); legal-market size by practice and city in 2005; rates, salaries and leverage against New York; the euro crisis (2010-2012), EU merger control and antitrust fines, Paris's arbitration (the ICC), Frankfurt's banks and the ECB's supervision from 2014; the real rivals by city (French, German and Benelux champions, the Magic Circle's and US firms' offices) with Chambers bands and revenue where published. **ADR PT-0013:** firm-level facts only.
2. **Data:** the three jurisdictions on PT-M19's frame (presence types, dated conditions, the local scale and card, demand by practice, tax, ownership by bar); cities with rents and markets; Brussels's EU work as competition and regulatory demand that only firms with a Brussels presence can staff fully.
3. **Brexit:** a UK-qualified lawyer's right to practise in the EU under the Establishment Directive ends in January 2021, unless the person is also admitted in an EU state (the Irish roll), and a firm's EU offices must be led by EU-admitted partners from then. Give UK lawyers the option to join the Irish roll before then, with the costs and times from the dossier.
4. **Demand:** new driver series for Europe (European M&A and capital markets, EU competition, the euro crisis's restructuring and sovereign work) from the dossier to 2025, seeded after; European clients' wallets (real clients in `clients.yaml` by sector, generated clients by city).
5. **Rivals:** Europe's real rivals at real scale, pinned to history to 2025 (PT-0008), with their history's mergers and offices; T11 holds for them.
6. **Strategy and readings:** a `europe` strategy (steady opening Brussels for competition work in 2008 and Paris in 2012); read T1-T19 on seeds 1-40 with it in the field.
7. **Screens:** the three cities on Offices with their presence types and rules; the Brexit choice in Needs you; e2e: open Brussels and staff an EU merger filing.

## Acceptance criteria

- [ ] The three jurisdictions load with every value cited or marked; a foreign firm opens each under its dated rules (tests).
- [ ] After January 2021, no UK-only-qualified lawyer practises EU law in an EU office, and an Irish-roll admission keeps the right (tests).
- [ ] The euro crisis shows in European restructuring and sovereign demand in 2011-2012, and EU merger work follows the merger control cycle (printed on seeds 1-40 against the dossier).
- [ ] Europe's real rivals hold T11's ±15% to 2025 (seeds 1-40).
- [ ] T1-T19 hold on seeds 1-40 under CLAUDE.md §12; no hidden value reaches the API or a prompt; no real person is attached to misconduct (tests).
- [ ] T12: median of five at most 200 ms in December 2025 and at most 250 ms in December 2034, including a case with a Brussels office.
- [ ] `make check`, `make e2e` and the nightly green; `Milestone-Tag: pt-m20-done`.

## Manual check (Reece)

From `pt-2008`, open Brussels in 2009, staff an EU merger review, and play through the euro crisis.

## Decisions made

1. **Paused after sub-task 1 for PT-M19c (Reece and the product manager, 2026-11-30 and 2026-12-01).** Europe cannot be added as data and a provider alone, because PT-M19's frame names the US and the UK in code. PT-M19c generalises the frame as a pure refactor. Lane A finished the research dossier (`docs/research/europe.md`), edited no frame file and worked around nothing, and waits for `pt-m19c-done` before sub-task 2. The table lists every frame error or limit lane A hit, as of `main` at `3a12483` (pt-m19-done); line numbers are at that commit.

   | # | File:line | What is hard-coded | What Europe needs |
   | --- | --- | --- | --- |
   | F1 | `backend/ptk/sim/geo/data.py:23` | `Region = Literal["us", "uk"]`: an `eu` city fails validation | regions read from data |
   | F2 | `backend/ptk/sim/geo/data.py:83` | `JurisdictionRules.country: Literal["us", "gb"]` | `fr`, `de`, `be`, `ie` (the Irish roll) |
   | F3 | `backend/ptk/sim/data_models.py:1534` | `SchoolTier.country: Literal["us", "uk"]` | schools by country, if Europe recruits locally |
   | F4 | `backend/ptk/sim/geo/cities.py:22`, `:95` | an unknown city's region defaults to `US` | (fine as a default; noted) |
   | F5 | `backend/ptk/sim/geo/markets.py:41`, `:149-150` | generated clients' names come from the `uk` pool only when `region == "uk"`, else `us` | a name pool per region or country |
   | F6 | `backend/ptk/sim/geo/markets.py:152`; `backend/ptk/sim/data_models.py:1489` | real clients only from `clients.yaml uk_clients`, a fixed `ClientsData` field | real clients per region or city (sub-task 4: European clients by sector) |
   | F7 | `backend/ptk/sim/geo/markets.py:210` | `Client.country` set to `uk` or `us` | the city's country |
   | F8 | `backend/ptk/sim/geo/markets.py:77` | `local_factor`: only non-`us` regions read `macro_history.yaml regions` | works for `eu` once F1 is fixed; regional series apply per practice index only (see F17) |
   | F9 | `backend/ptk/sim/geo/admissions.py:35-36`, `:57-59` | `admitted_for` knows one exception, the registered foreign lawyer in England and Wales (`SOLICITOR = "ew"`, `FOREIGN = "ew_rfl"`) | a provider hook for who may lead in an office abroad. Brexit needs it: a UK solicitor registered under Directive 98/5/EC leads EU work until December 2020, and only an EU admission (the Irish roll) keeps the right from January 2021 |
   | F10 | `backend/ptk/sim/geo/admissions.py:183-184` | registration as a foreign lawyer is England and Wales's alone and needs a `us_` admission | registration routes per jurisdiction: France's Art. 100 exam, Germany's §206 BRAO, Belgium's B-list (non-EU) and E-list (EU), Directive 98/5 |
   | F11 | `backend/ptk/sim/geo/actions.py:452-453` (and `:540`) | `_admit_where`: a moving partner registers only in London; elsewhere it tries a motion, then the exam | the provider chooses the admission route |
   | F12 | `backend/ptk/sim/geo/jurisdictions.py:229-232`; used at `backend/ptk/sim/geo/uk.py:51`, `backend/ptk/sim/recruitment/pay.py:68` | `is_england_and_wales` (scale `== "london"`, or `region == "uk"`) carries the UK path and the local pay scale | local salary scales other than New York's and London's (`Scale = Literal["new_york", "london"]`, `jurisdictions.py:28`) for Paris, Frankfurt and Brussels pay |
   | F13 | `backend/ptk/sim/geo/jurisdictions.py` (`practice_open`, `local_law_allowed`); read only at `backend/ptk/sim/geo/actions.py:361`, `backend/ptk/api/offices.py:449`, `backend/ptk/sim/geo/consolidation.py:163` | a presence type's practices and its local-law flag are checked only when an office opens; intake and staffing never ask | a staffing or intake hook. Brussels's EU competition work needs one ("only firms with a Brussels presence can staff fully"), and so do lane B's representative offices |
   | F14 | `backend/ptk/sim/matters/intake.py:42-44`, `:112`, `:127-129`, `:283` | a case's forum moves to London's (`ew_commercial`, `lcia`) only when `region == "uk"`; the home market's region is `"us"` | forums per jurisdiction from data (the Paris commercial court, the ICC in Paris, German courts, the EU courts) |
   | F15 | `backend/ptk/sim/mergers/actions.py:125` | a verein member's region must be `us` or `uk` | any modelled region |
   | F16 | `backend/ptk/sim/interfaces.py:1199`; `backend/ptk/sim/rivals/boutiques.py:56`; `backend/ptk/api/offices.py:312` | US tables and boutiques read `region == "us"` (probably right); the Offices screen branches on `us` | confirm these stay US-only; the Offices screen needs a generic branch |
   | F17 | `backend/ptk/sim/geo/markets.py:52-79` (`region_multiplier` by `practice.index`) | a region's series multiply an existing practice index; there is no way to add a region-only driver | new `eu_competition`, `eu_restructuring` and `eu_sovereign` series (sub-task 4) need a region-only index or a per-practice regional series |
   | F18 | `backend/ptk/sim/reputation/models.py:17-18` | `REGIONS = ("new_york",)` | how a new region's reputation is keyed |
   | F19 | `backend/ptk/sim/partnership/flight.py:656` | `None if region == "us" else region` | (generic already; noted for F1) |
   | F20 | `backend/ptk/sim/matters/setup.py:74`, `:104`, `:144`; `backend/ptk/sim/staff.py:28`; `backend/ptk/sim/data_models.py:1799`; `backend/ptk/sim/recruitment/phases.py:978` | the home market and new hires use the `us` name pool and US schools | local hires in Paris, Frankfurt and Brussels need local names and schools |
   | F21 | `backend/ptk/sim/geo/admissions.py:56-59` (time) | an admission never lapses; `Person.admissions` is a set with no dates | Brexit needs a dated right (the provider can answer from the date and the person's admissions, so no state change if F9 is fixed) |
   | F22 | `backend/data/bar_rules.yaml` `courts:` and `backend/ptk/sim/geo/data.py:116-119` | courts map to one bar jurisdiction; the EU courts (CJEU) admit any EU/EEA-authorised lawyer | a court open to a group of jurisdictions (EU courts), dated (UK lawyers out from 2021) |

2. **Paused again in sub-task 2 for PT-M19d (the product manager, 2026-12-01, option B).** After `pt-m19c-done`, lane A merged `main` and began sub-task 2 as data only (commit `6ee359f`: the `eu` region and its names pool; the `fr`, `de` and `be` jurisdictions with their bars, the `de_206` and `be_blist` registration bars, the Paris, Frankfurt and Brussels scales, courts and cities). Brexit (sub-task 3) and Brussels's staffing rule cannot be expressed without frame hooks, and those gaps are shared by all three regions, so PT-M19d adds them once, alone. The gaps lane A reported:
   - **G1:** the rules are checked only when an office opens (F13).
   - **G2:** matters have no governing law, so "EU law" cannot be told from local law.
   - **G3:** a city has one jurisdiction, so Brussels cannot be both Belgium and the EU institutions.
   - **G4:** admissions are shaped for England and Wales, with undated registration and no provider hook for who may lead (F9, F10, F21).
   - **G5:** there is no local advocate, for courts that admit a group of jurisdictions (F22).
   - **G6:** there is no regional demand after 2025, and no region-only driver (F17).

   Meanwhile lane A closes the dossier's gaps (unsourced rules, market sizes, rates and local firms' revenue) and does not edit the frame. After `pt-m19d-done` it merges `main`, re-reads this brief and PT-M19d's ADR amendment, and continues from sub-task 2 with its hooks. If a need still has no hook, lane A stops and lists it.

3. **Resumed at `pt-m19d-done` (2026-12-02); sub-tasks 2-3 on the hooks.** Every need had a hook; no frame file was edited. Europe's rules are data plus one provider, `europe` (`ptk/sim/geo/rules/europe.py`), shared by France, Germany, Belgium and the EU institutions:
   - **Who leads local and EU law (`may_staff`).** A matter under local law, or the law of any jurisdiction the provider governs, is led only by a lawyer qualified in the region. That is a full admission in a bar of one of the region's countries (not a registration), or an admission that a registration bar lists in `registration_until` with its date not passed. A US registrant (s206, the B-list, an EU-law registration) leads only work under other law.
   - **EU work needs an EU office (`may_take`).** A matter under another governed jurisdiction's law is taken only by a firm with an open office under that jurisdiction, so EU competition work needs a Brussels office under the EU institutions.
   - **A moving partner's route (`admission_route`).** A partner registers only where the registration takes them now. An EU registration does not take a US lawyer, so a US partner in Paris sits Art. 100. The data's default would try to register and fail.
   - **Brussels is two jurisdictions.** `be` (Belgian law, the Brussels Enterprise Court) and `eu` (the EU institutions, the General Court of the EU with `court_access`: the EU bars, and `ew` to December 2020). Both bill in euros on the Brussels scale.
   - **One registration bar a jurisdiction.** The frame finds one registration bar for each jurisdiction (`registration_for`), so Germany's s206 and EuRAG registrations are one bar, `de_reg`, and Belgium's B- and E-lists one, `be_list`. The provider tells a US registrant from an EU one by their admissions. This replaces `de_206` and `be_blist` from commit `6ee359f`.
   - **Brexit.** Every EU registration lists `ew` with `registration_until: {ew: [2020, 12]}`. After 2020 a UK-only solicitor's German registration lapses with the rest, though in reality s206 would still register them for English law [A]. They could lead nothing local either way.
   - **The Irish roll.** `ie` admits a solicitor of England and Wales on motion (`motion_years: 0`, two months, EUR 560 = $697) [S] europe.md E1 gap 8. The player's SeekAdmission offers exam, motion and register, so the roll is a motion.
   - **France's Art. 100.** An `admission.aptitude` test, per the brief: from the US bars and `ew`, 8 months, pass 6000 bp [A]. The player cannot enter a lawyer for it by SeekAdmission, whose routes do not include `aptitude` (`ptk/sim/geo/actions.py:110`, a frame file). A partner who moves to Paris takes it through the provider. **Frame follow-up for the balance milestone:** add `aptitude` to SeekAdmission's routes.
   - **Governing law (`laws`).** Each jurisdiction's shares of matters under US, English or EU law, in bp [A] europe.md B s1.4. No split by law was found, so the values are design assumptions.
   - **The dossier's gap pass applied (Part E5).** Belgium's and the EU office's tax is 2500 bp (a US LLP's Belgian branch [A] E3 B10); France and Germany stay at 0 (Germany [S] BFH I R 50/14). France's ownership changes from August 2015 and Belgium's from November 2017 [S]. Brussels's associates are 7000 bp of New York from 2016 [D] E3 B4.
   - **Golden snapshots unchanged.** The new courts are appended to `courts.yaml`, so the existing judges keep their streams, and the golden seeds replay identically. No re-record.

4. **Sub-task 4, demand (europe.md part C s8).**
   - **Index multipliers.** Continental Europe's series `macro_history.yaml regions.eu` carries 8a's multipliers on the home indices (`ma`, `lending`, `issuance`, `real_estate`, `cycle`).
   - **Region-only drivers** (`regions.yaml drivers`): `eu_competition` for antitrust, `eu_restructuring` for restructuring and `eu_sovereign` for financial regulation (sovereign, bank-rescue and resolution work).
   - **Why each driver is a ratio [D].** A driver multiplies the home index's demand term, so each point is part C s8b's European level L turned into a multiplier on the home driver: (1 + beta_scale |beta| (L' - 1)) / (1 + beta_scale beta (I - 1)), floored as `demand_factor` floors it. I is the home index at the month. L' = L, except for `eu_sovereign`, where L' = sqrt L because its 2005 base is small (damped as the home volume indices are). Each row's comment gives L and I; the script is in the session's scratchpad, and the arithmetic is reproducible from the comments.
   - **What it gives.** Brussels's restructuring factor goes from 0.014 (July 2007) to 0.018-0.019 (2011-12), and its financial-regulation factor from 0.174 to 0.190 (March 2012). Its antitrust factor peaks in 2007 and 2018.
   - **Seeded after 2025.** `eu` is listed in `balance.yaml macro.seeded.regional.series`, so it reaches the world and is seeded after 2025 (stream `region_seed`, 162).
   - **Real clients.** Continental Europe's real clients (`clients.yaml regional_clients.eu`): 45 of the region's largest companies by sector, with 2005 revenue [A] (general knowledge, the Fortune Global 500 2006 order). Deutsche Bank, BNP Paribas and Unilever are already global clients.

## Follow-ups

1. SeekAdmission's routes lack `aptitude` (decision 3): a frame change for the balance milestone.
2. Germany's s206 for UK solicitors after 2020 (decision 3) needs a second registration bar per jurisdiction, or dated `registration_from`.
