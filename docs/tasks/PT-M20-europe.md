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
   - **Golden snapshots unchanged at this step.** The new courts are appended to `courts.yaml`; the golden seeds replayed identically then. (Re-recorded later: decisions 5 and 7.)

4. **Sub-task 4, demand (europe.md part C s8).**
   - **Index multipliers.** Continental Europe's series `macro_history.yaml regions.eu` carries 8a's multipliers on the home indices (`ma`, `lending`, `issuance`, `real_estate`, `cycle`).
   - **Region-only drivers** (`regions.yaml drivers`): `eu_competition` for antitrust, `eu_restructuring` for restructuring and `eu_sovereign` for financial regulation (sovereign, bank-rescue and resolution work).
   - **Why each driver is a ratio [D].** A driver multiplies the home index's demand term, so each point is part C s8b's European level L turned into a multiplier on the home driver: (1 + beta_scale |beta| (L' - 1)) / (1 + beta_scale beta (I - 1)), floored as `demand_factor` floors it. I is the home index at the month. L' = L, except for `eu_sovereign`, where L' = sqrt L because its 2005 base is small (damped as the home volume indices are). Each row's comment gives L and I; the script is in the session's scratchpad, and the arithmetic is reproducible from the comments.
   - **What it gives.** Brussels's restructuring factor goes from 0.014 (July 2007) to 0.018-0.019 (2011-12), and its financial-regulation factor from 0.174 to 0.190 (March 2012). Its antitrust factor peaks in 2007 and 2018.
   - **Seeded after 2025.** `eu` is listed in `balance.yaml macro.seeded.regional.series`, so it reaches the world and is seeded after 2025 (stream `region_seed`, 162).
   - **Real clients.** Continental Europe's real clients (`clients.yaml regional_clients.eu`): 45 of the region's largest companies by sector, with 2005 revenue [A] (general knowledge, the Fortune Global 500 2006 order). Deutsche Bank, BNP Paribas and Unilever are already global clients.

5. **Sub-task 5, rivals (europe.md part D, E4).**
   - **Who.** Fourteen real firms, the national champions with published or estimated revenue: in Paris, Bredin Prat, Darrois Villey, Gide, De Pardieu Brocas Maffei, August Debouzy and CMS Francis Lefebvre; in Germany, Hengeler Mueller (Frankfurt), Gleiss Lutz (Stuttgart), Noerr (Munich) and CMS Hasche Sigle (Stuttgart); in the Benelux, De Brauw, Loyens & Loeff, NautaDutilh and Stibbe. The Magic Circle's and US firms' European offices are not new rivals: they are already modelled as global firms.
   - **Region by alias.** Munich and Stuttgart are aliases of Frankfurt, and Amsterdam and Rotterdam are aliases of Brussels (`cities.yaml aliases`), so the German and Benelux firms are rivals in their country's region (decision 7) without new cities. The player cannot open an office in those four cities.
   - **Revenue in dollars [D].** Each EUR figure from the dossier (part D and E4) is converted at that year's average EUR/USD in `macro_history.yaml fx_history`, rounded to $10k. A point is `S` only where its EUR source is `S`, so T11 pins only those points. Profit per equity partner is a 40% margin over equity partners [A] where none is published.
   - **History.** None of the fourteen merged with another modelled firm from 2005 to 2025. Noerr's 2010 change of name (from Nörr Stiefenhofer Lutz) is a `rename` event [S F14; month A]. Office openings and closures (the dossier's table in part D) are not modelled: the rivals model has no office events, so each firm keeps its 2005 office count.
   - **T11 for Europe** (`tests/balance/test_pt_m20.py`, nightly): seed 1 checks 23 sourced points with a worst gap of 5.1% (band 15%) and no misses. Seeds 1-40 are read in sub-task 6.
   - **Golden snapshots and the state cache re-recorded.** The new rivals join the world at setup and draw on the rival streams, so every seed's world changes from turn 0. The reason is in `CHANGELOG.md`.
   - **The v1 practice strip** (`tests/pt_m12_support.py`) also drops the v2 practices from `regions.yaml drivers` and `jurisdictions.yaml laws`, the first data to name practices there. `test_pt_m19d`'s defaults check now covers the US and UK regions only: Europe's rows use the hooks by design.


6. **Sub-task 6, the `europe` strategy (`ptk/balance/europe.py`).** Steady, opening Brussels under the EU institutions (a competition lateral group of one partner and two associates, ten seats) from January 2008 and Paris (M&A, the same size) from January 2012, each in a month the bank is quiet (`moves.bank_quiet`, the gate PT-M12's specialist puts on a lateral). Without the gate, seed 1 dissolved in December 2008 (CLAUDE.md 12; TST 9 rule 2: a script lacked a sensible player's behaviour). Played on every seed with the variants (`report.VARIANT_RUNS`); T2 with `europe` in the field is a gate, `europe` against steady is printed.
   - **The merger strategy keeps to the home region** (`ptk/balance/mergers.py`, a script fix by rule 2). With Europe's rivals in the world, PT-M13's script approached De Pardieu (Paris) for a full merger on seed 4, and T13 read 26% (band 10-20%) on the branch's first nightly. T13 reads a domestic merger.
   - **Brussels's work.** Under `europe`, the Brussels office opened no named matter on seeds 1, 2, 4 and 5 to 2015 (2 on seed 3, none in competition). Panel reviews cover a client's sector's top three practices, not the city's mix, so competition work reaches a foreign office only through a lifted partner's clients and cross-selling (frame, shared by every region; reported to the product manager, follow-up 3).

7. **One region a country market (the product manager, 2026-12-01, from PT-M22's findings).** A region's real clients are made in every city of the region (`make_city_clients` has no home city), so one `eu` region would have put all 45 champions in each of Paris, Frankfurt and Brussels. Europe is three regions, as PT-M22 split the Gulf: `france` (Paris), `germany` (Frankfurt) and `benelux` (Brussels), each reading Continental Europe's series and drivers (`macro: eu`), with the real clients by home country (18, 16 and 11; EADS with France) and the rivals by headquarters (6, 4 and 4). Ireland is listed in each region for the Irish roll. The `europe` provider's lawyers qualify across the three (its area: the countries of every region with a city it governs), as the Establishment Directive lets an EU lawyer practise in any member state.
   - **The US-only guard** (`test_us_only`) failed on the branch from 2026: free rival mergers draw buyers from every region. The product manager's ruling: PT-M22 makes it compare the fixture's firms through December 2025; this branch takes it by merging `main`.
   - **The state cache re-recorded again** after the split (reason in `CHANGELOG.md`); the golden snapshots, already re-recorded with the new courts and rivals (decision 5), replayed unchanged.

8. **Sub-task 7's e2e tests the path, not the market (the product manager, 2026-12-01).** The steps are the brief's (`frontend/e2e/m20.spec.ts`): open Brussels under the EU institutions on the Offices screen (from `pt-2008`, a competition team lifted from Stibbe), then staff an EU merger filing with EU-qualified lawyers. No seed reaches a Brussels competition matter by normal play (decision 6; follow-up 3), so the second step starts from a new practice save, `pt-brussels` (`ptk/practice.py`): `pt-2008` with that office opened through the engine's own `OpenOffice` action, Brussels's largest competition client (ING Group) given to the lifted lead partner as every practice save's clients are, and an EU merger clearance opened through intake's own calls (`new_matter`, then `open_checked`, which runs the conflicts check and the default staffing). Nothing in the matter is written by hand. In the e2e the second Brussels partner joins the team, every member is admitted at the EU-law bar, and a New York partner may join but is refused the lead ("not admitted where this matter is led").

9. **Merged with PT-M22 (2026-12-02).** Both regions' data are kept, the Gulf's rows first, so its courts and judges keep `main`'s ids. `macro.seeded.regional.series` is `[gulf, gulf_riyadh, gulf_doha, eu]`. The Offices screen and API take PT-M22's jurisdiction and presence choice, which replaces this branch's `jurisdiction_labels`. Golden snapshots and the state cache were re-recorded for the combined world (`CHANGELOG.md`). One integration fix in PT-M22's file, by CLAUDE.md 9 rule 8 (its lane has merged): `test_gulf.py` asserted the whole seeded-series list; it now asserts that the Gulf's three lead it, in order.

10. **Stopped at the nightly (rule 4, 2026-12-02): T13 is worse than `main`.** Every other check run on `e1118b9` passed, the nightly's other shards included (Europe's T11 on seeds 1-40: 23 sourced points a seed, worst gap 4.6-6.5%, no misses). T13 (`test_pt_m13.py`, band 10-20%):

    | Build | Seeds merged (of 40) | Median partners lost in 24 months |
    |---|---|---|
    | `main` (PT-M22's last nightly, `080bae9`) | 31 | 19.2% |
    | this branch before the merger script kept to the home region (`d491a89`) | not read | 26% |
    | this branch, merged with `main` (`e1118b9`) | 23 | 25.0% |

    Europe's fourteen rivals change who the `merger` script approaches and when. With them in the world it approached a Paris firm for a full merger (seed 4). Keeping it to the home region (decision 6) did not bring T13 back: 8 fewer seeds merge, and those that do lose more partners. `main`'s reading is itself 0.8 points inside the band. The keys that would move T13 (`balance.mergers`, PT-M13's) belong to the next balance milestone, not to lane A (CLAUDE.md 12.6). Brought to the product manager.

11. **T13: decomposition and known miss (the product manager, 2026-12-02: option (b) after a decomposition).** The `merger` strategy on seeds 1-40 to December 2015, on this branch (`32c6630`) and on `main` (`7ef6269`). For each departure within 24 months the record gives how the employment ended, the poacher's region, and the integration multipliers in force the month before (`mergers.integration`: the other side's clash, a PEP fall, a subordinated practice). The scripts are in the session's scratchpad.

    | | `main` | branch |
    |---|---|---|
    | Seeds merged (of 40) | 31 | 23 |
    | Median partners lost in 24 months | 19.2% | 25.0% |
    | Merged firms | 9 generated US firms; 22 Gulf firms (UAE 17, Saudi Arabia 3, Qatar 2) | 23 generated US firms |
    | Merging with a European rival or office | none | none |
    | Median combined equity partners at closing | 26 | 53 |
    | Partners gone in 24 months | 216 (148 the other side's, 68 the firm's own) | 283 (213 the other side's, 70 the firm's own) |
    | ...multiplier in force: the other side's clash only | 140 | 208 |
    | ...a subordinated practice | 8 | 7 |
    | ...a PEP fall | 0 | 0 |
    | ...none (ordinary flight) | 68 | 68 |
    | How they left | poached 157 (US firms 138, UAE firms 18, unrecorded 1); retired 59 | poached 213 (all to US firms); retired 69; fired 1 |

    **Reading.** No partner on the branch left for a reason that should not apply. No European rival or office takes part: no merger involves one, and every poacher is a US firm. The difference from `main` is in which firms merge. On `main`, PT-M13's script approaches any integrable firm. Since PT-M22 that includes the Gulf's real firms, so 22 of `main`'s 31 T13 merges are cross-border mergers with smaller Gulf firms (26 equity partners at closing against 53). Its 19.2% reading reads those, not T13's domestic merger. The branch keeps the script to the home region (decision 6), so its 23 merges are the domestic merges T13 measured at PT-M18 (23 merged, 23.1%). The other side's partners leave by ordinary poaching under the clash multiplier, as PT-M18 found (21.7% with every integration effect at 0). **No defect found on the branch.** Follow-up for PT-M23: whether T13's script should approach foreign firms at all, which is the gap between `main`'s reading and the branch's.

    **Known miss.** The existing T13 row (`ptk/balance/known_misses.py`, owner PT-M23) is re-bounded at 25.0% (`worse_than=0.250`), with `main`'s 19.2% and this summary in its reason. The product manager authorised it.

12. **T12 with a Brussels office** (`tests/balance/test_pt_m20.py`, run alone; `make check-timing`). A firm of steady's size (150 lawyers) has 12 lawyers in an EU-institutions office lifted from Stibbe in competition. Median of five runs: 129 ms in December 2025 (budget 200) and 119 ms in December 2034 (budget 250); T12's gate (the minimum of five) is 125 ms and 114 ms (budget 250).

## Follow-ups

1. SeekAdmission's routes lack `aptitude` (decision 3): a frame change for the balance milestone.
2. Germany's s206 for UK solicitors after 2020 (decision 3) needs a second registration bar per jurisdiction, or dated `registration_from`.
3. **Frame defect, owned by PT-M23 (shared with PT-M22; the product manager, 2026-12-01).** Panel reviews offer a client's sector's top three practices, not the city's mix (`ptk/sim/rivals/rfp.py` `sector_practices`), so a new office abroad gets specialist work only through lifted partners' clients: Brussels drew no competition matter to 2015 on seeds 1-5 (decision 6); Dubai none in 72 months before PT-M22's client split. PT-M23's criterion: a new office in a specialist practice draws work in proportion to its city's mix.
4. **T13's script and foreign firms (PT-M23).** On `main`, 22 of the `merger` strategy's 31 merges were with Gulf firms; this branch keeps the script to the home region (decisions 6 and 11). PT-M23 decides whether T13 reads domestic merges only.
