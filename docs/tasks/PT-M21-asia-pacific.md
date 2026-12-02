# PT-M21: Asia-Pacific

**Goal:** the firm can open in Hong Kong, Singapore, Tokyo, Beijing and Shanghai, and Sydney, each under rules that differ more than anywhere else in the game. China never lets a foreign firm practise PRC law: it may hold representative offices, and from 2014 an association with a Chinese firm in Shanghai's free-trade zone. Singapore licenses qualifying foreign firms to practise some Singapore law. Japan admits foreign lawyers as gaikokuho-jimu-bengoshi, who may employ Japanese lawyers. Hong Kong is open, with its dollar pegged to the US dollar. Australia is open, and its large firms combined with international firms in 2010-2012. The capital-markets cycle in Hong Kong and China drives much of the region's demand.

**Outline:** `docs/v3-outline.md` (phase 1) · **Spec:** §10.4, §18 · **ADRs:** PT-0008, PT-0010, PT-0013, PT-0014, PT-0015, PT-0021, PT-0022 · **Depends on:** PT-M19 (`pt-m19-done`) for the research dossier (sub-task 1); PT-M19c and PT-M19d (`pt-m19d-done`: regions as data, then the frame's rule hooks) for everything after it · **Lane:** B, beside PT-M20 (A) and PT-M22 (C)

## Lane

- **Owns:** Asia-Pacific's rows in `jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml` and `currencies.yaml` (HKD, SGD, JPY, CNY and AUD are PT-M19's: add nothing it has); rules providers for the PRC, Singapore and Japan (`ptk/sim/geo/rules/asia_pacific.py`); the region's real rivals in `firms.yaml` and their history (including Australia's 2010-2012 combinations); the region's notables; its demand series in `macro_history.yaml` and their seeded paths, added as new series only; an `asia` strategy in its own balance module; RNG ids **180-189**; ADR **PT-0024** if needed.
- **Owns (added by PT-M19c, ADR PT-0022 7-11):** Asia-Pacific's rows in `regions.yaml` (one region or more: countries, hub, macro series, names pool, schools); their names pools in `names.yaml`, real clients under their region key in `clients.yaml regional_clients`, school tiers in `schools.yaml` (`region`), local courts and arbitral seats in `courts.yaml` (named by the jurisdiction's `court` and `arbitration`), local pay scales in `bar_rules.yaml scales` (named by the jurisdiction's `scale`), any registration bars (`registration_of`, `registration_from`) and each jurisdiction's `career_path`. `bar_rules.yaml london_scale` is now `scales.london`, and `clients.yaml uk_clients` is now `regional_clients.uk`. The frame-literal guard (`tests/unit/test_frame_literals.py`) must stay green: no region, city, country, scale, currency or court key as logic.
- **Hooks to use (added by PT-M19d, ADR PT-0022 12-18):** governing law (`jurisdictions.yaml laws`: the foreign-law share of each office's work) with `asia_pacific.py`'s `may_take` (no PRC-law work by a foreign firm; Singapore's permitted areas, or `practices` where a presence row can say it) and `may_staff` (Japanese-law work only by a bengoshi the office employs); `licence` (Singapore's QFLP: cost and months), `foreign_cap` and `local_partner_bp` (enforced on hires, transfers and intake; Hong Kong's 1:1 ratio in the provider if a cap cannot say it); dated rows with `notice_months` for changes to an open office (the provider's `orders` for anything the data's conversion cannot say); the registration bars' own `registration_cost_cents`; city series (`cities.yaml macro`: Hong Kong's listings against Sydney's resources) and their seeded paths in `balance.yaml macro.seeded.regional.series`; providers registered by an import line in `ptk/sim/geo/rules/__init__.py`.
- **Must not edit:** the frame, another region's rows, existing practices' keys or existing macro series (as PT-M20's brief).
- **Shared files:** as PT-M20's brief.

## Out of scope

India (closed to foreign firms until its 2023 rules; a v4 candidate), Korea, and listing in Australia (PT-M24).

## Sub-tasks (commit after each)

1. **Research dossier** `docs/research/asia-pacific.md` (sources, S/D/A): the rules for foreign firms, 2005-2034 (PRC representative offices under the 2001-2002 regulations, the limits on foreign lawyers, the Shanghai free-trade-zone joint operations and associations from 2014; Singapore's qualifying foreign law practice licences from 2009 and joint law ventures; Japan's gaiben rules and the 2005 change allowing them to employ bengoshi; Hong Kong's registered foreign firms and associations with local firms; Australia's open market); market size by practice and city in 2005; rates, salaries and leverage against New York; the capital-markets cycle (Hong Kong listings, the 2015 China market fall, the 2021 restrictions on tech listings), Japan's outbound M&A, Singapore's arbitration (SIAC); the real rivals by city with Chambers bands and revenue where published, and Australia's combinations (King & Wood Mallesons, Herbert Smith Freehills, Ashurst, Norton Rose Fulbright, the Allens-Linklaters alliance). **ADR PT-0013:** firm-level facts only.
2. **Data and providers:** the five jurisdictions on the frame; the PRC's provider refuses PRC-law work by a foreign firm always, and its association only from the dossier's date and in Shanghai's zone; Singapore's licences open the permitted areas of Singapore law; Japan's gaiben may employ bengoshi, who do the Japanese-law work.
3. **Demand:** new driver series for the region (Hong Kong and China capital markets, Japan outbound M&A, Singapore arbitration and funds, Australian resources) from the dossier to 2025, seeded after; the region's clients' wallets.
4. **Rivals:** the region's real rivals at real scale, pinned to history to 2025, with Australia's combinations as history events; T11 holds for them.
5. **Strategy and readings:** an `asia` strategy (steady opening Hong Kong in 2007 and Singapore in 2010); read T1-T19 on seeds 1-40 with it in the field.
6. **Screens:** the five cities with presence types and their limits shown ("no PRC-law work"); e2e: open a Beijing representative office and see PRC-law matters refused; open Singapore with a licence.

## Acceptance criteria

- [ ] No foreign firm ever does PRC-law work, in any month to 2034 (property test over 30-year runs); the Shanghai association exists only from its dated start (test).
- [ ] Singapore licences open only their permitted areas; Japan's gaiben rules hold (tests).
- [ ] The HKD peg holds within its band to 2034 (PT-M19's test, extended to the region's offices' books).
- [ ] The region's capital-markets cycle shows in Hong Kong's demand (2007's peak, 2008, 2015, 2021) against the dossier (printed on seeds 1-40).
- [ ] The region's real rivals hold T11's ±15% to 2025 (seeds 1-40).
- [ ] T1-T19 hold on seeds 1-40 under CLAUDE.md §12; no hidden value reaches the API or a prompt; no real person is attached to misconduct (tests).
- [ ] T12: median of five at most 200 ms in December 2025 and at most 250 ms in December 2034, including a case with a Hong Kong office.
- [ ] `make check`, `make e2e` and the nightly green; `Milestone-Tag: pt-m21-done`.

## Manual check (Reece)

From `pt-2008`, open Hong Kong in 2009 and Beijing in 2011, and win capital-markets work through 2015.

## Decisions made

1. **Paused for PT-M19c** (Reece, 2026-11-30). PT-M19's frame is not region-generic, so Asia-Pacific cannot be added as data and providers alone. The session wrote the dossier (sub-task 1), changed nothing else, and waits for `pt-m19c-done` before sub-task 2. It does not edit the frame or work around it.
2. **Frame errors and limits found** (for PT-M19c; lines as on `main` at `3a12483`, `pt-m19-done`):

   *Closed type lists (an Asian row cannot load):*
   - `backend/ptk/sim/geo/data.py:23`: `Region = Literal["us", "uk"]`. A city's region can't be `hk`, `cn`, `sg`, `jp` or `au` (or any region key).
   - `backend/ptk/sim/geo/data.py:83`: bar rules' `country: Literal["us", "gb"]`.
   - `backend/ptk/sim/geo/jurisdictions.py:30`: `Scale = Literal["new_york", "london"]`. Only London can have a local pay scale; Tokyo, Singapore, Hong Kong, the PRC and Sydney can only take New York's scale times a city `pay_bp`.
   - `backend/ptk/sim/data_models.py:1534`: `SchoolTier.country: Literal["us", "uk"]`.

   *Rules the providers cannot enforce:*
   - `backend/ptk/sim/geo/actions.py:358-362`: a provider is consulted only when an office opens (`may_open`, and `practice_open` for a team's practice). Nothing consults it when work comes in (`backend/ptk/sim/matters/intake.py:278-290` loops over `rel.practices` with no check), so a PRC office cannot refuse PRC-law work, and a Singapore licence cannot confine work to its permitted areas.
   - `backend/ptk/sim/geo/jurisdictions.py:122-151`: `RulesProvider.practice_open` and `local_law_allowed` take no state, firm or office, so Japan's rule cannot be written through them. That rule is that Japanese-law work needs a bengoshi employed in the gaiben's office (from April 2005).
   - `local_law_allowed` is never called anywhere in `backend/ptk/`. Neither is there any notion of a matter's governing law (local or foreign) in `backend/ptk/sim/matters/models.py`.
   - `backend/ptk/sim/geo/jurisdictions.py:52-63`: `PresenceRule.licence`, `local_partner_bp` and `foreign_cap` are data only. No code charges the licence, waits its months, or checks the local-partner share or the cap on foreign lawyers. Singapore's licences, the PRC's rules for representatives and Hong Kong's 1:1 ratio rest on these.
   - `backend/ptk/sim/geo/data.py:35`: a city has one bar `jurisdiction`, the one a lead must be admitted in. A city where foreign lawyers register for foreign-law work (gaiben, Hong Kong's registered foreign lawyers, the PRC's representatives) while local lawyers do local-law work needs two.

   *London hard-coded outside the jurisdiction model:*
   - `backend/ptk/sim/geo/admissions.py:35-36, 57-58`: `SOLICITOR = "ew"` and `FOREIGN = "ew_rfl"`. The rule that a registered foreign lawyer may lead non-contentious work exists only for England and Wales; it cannot be data for Hong Kong, Singapore or Japan.
   - `backend/ptk/sim/geo/actions.py:452-453`: `_admit_where` registers a moving partner as a foreign lawyer only in England and Wales. Anywhere else it tries a motion, then the bar exam (a US partner would sit the bengoshi exam to open Tokyo).
   - `backend/ptk/sim/geo/markets.py:41, 149-152, 210`: real local clients (`clients.yaml uk_clients`) and a local names pool exist only for `region == "uk"`, and every other city's clients get `country="us"`. `backend/ptk/sim/data_models.py:1489` has only `uk_clients`.
   - `backend/ptk/sim/matters/intake.py:127`: only a London case's forum is local (`LONDON_COURT`, `LONDON_ARBITRATION`). A Hong Kong or Singapore case would be heard in a US court, and SIAC and HKIAC cannot be the forum.
   - `backend/ptk/sim/matters/intake.py:112, 283`: the home market's region defaults to `"us"`.
   - `backend/ptk/sim/geo/jurisdictions.py:229-233` and `backend/ptk/sim/recruitment/pay.py:63-75`: the local scale is keyed by `is_england_and_wales`. `backend/ptk/sim/geo/uk.py` (training contracts, `london_row`) is London's alone, and `backend/ptk/sim/geo/data.py:113, 165` has only `london_scale`.
   - `backend/ptk/sim/mergers/actions.py:125`: a verein member must sit in `("us", "uk")`.
   - `backend/ptk/sim/interfaces.py:1199`: only US rivals appear in the rival tables, reputation and press.
   - `backend/ptk/sim/rivals/boutiques.py:56`: spin-offs leave only US firms.
   - `backend/ptk/sim/recruitment/phases.py:978`: campus pools draw only US school tiers.
   - `backend/ptk/sim/matters/setup.py:74, 104, 144` and `backend/ptk/sim/staff.py:28`: name pools and client countries are `"us"`.
   - `backend/ptk/sim/partnership/flight.py:656`: `region == "us"` is the v1 rule (works for any key, but reads a fixed literal).

   *Demand:*
   - `backend/ptk/sim/macro_seed.py`: regional multipliers (`macro_history.yaml regions`) are not seeded after 2025. `backend/ptk/sim/geo/markets.py:52-69` holds a region's last point flat to 2034, so a new region's demand series cannot have seeded paths without a frame change.
   - `backend/ptk/sim/geo/markets.py:72-79`: a city's regional multiplier is looked up by its `region` alone, so two cities in one region cannot follow different series (for example Hong Kong's listings and Sydney's resources) unless each is its own region.

   *Not a limit (checked):* `may_open` receives the city, so a provider can confine the PRC's association to Shanghai's free-trade zone from its date; jurisdictions, cities and currencies (HKD, SGD, JPY, CNY and AUD are in `currencies.yaml` and `fx_history.yaml`) are otherwise data.

3. **What PT-M19c left open** (on `main` at `a4e6be6`, `pt-m19c-done`; Reece, 2026-12-01: build the data now, and a frame fix closes these for all three lanes). PT-M19c made regions data (ADR PT-0022 7-11) and closed every item of the list above except these four:
   1. **No rules provider is asked when work comes in.** `practice_open` runs only when an office opens (`backend/ptk/sim/geo/actions.py:361`). `backend/ptk/sim/matters/intake.py` loops over a relationship's practices with no check, and `local_law_allowed` is still never called. So the PRC cannot refuse PRC-law work, and a Singapore licence cannot confine work to its permitted areas (acceptance criteria 1 and 2).
   2. **Provider methods get no state, firm or office** (`backend/ptk/sim/geo/jurisdictions.py:129-158`). So Japan's rule cannot be written: Japanese-law work only with a bengoshi employed in the office.
   3. **No provider can be registered.** `PROVIDERS` (`backend/ptk/sim/geo/jurisdictions.py:200`) holds only `data`, and nothing imports a region's provider module (`ptk/sim/geo/rules/`). A jurisdiction naming `prc`, `singapore` or `japan` raises KeyError when an office opens there.
   4. **Regional demand series are not seeded after 2025.** `backend/ptk/sim/macro_seed.py` seeds only the home indices. `backend/ptk/sim/geo/markets.py` holds a region's last point flat to 2034, so sub-task 3's series cannot have their seeded paths.

   Two further limits do not block this milestone's criteria, but shape it:
   - A rival is present only in its headquarters' region (`backend/ptk/sim/geo/cities.py` `rival_region`), so the Magic Circle's and US firms' Asian offices never sit on an Asian client's panel (dossier s6.6).
   - `PresenceRule.licence`, `local_partner_bp` and `foreign_cap` are still data only: no code charges a licence, waits its months, or checks a local share or cap. Singapore's licences, the PRC's three-year rule and Hong Kong's 1:1 rest on these.
4. **Sub-task 2, the data** (built on `pt-m19c-done`, providers and courts excepted; every value from `docs/research/asia-pacific.md`, tagged in the YAML):
   - **One region a country** (`regions.yaml`): `hk`, `cn`, `sg`, `jp` and `au`, so each can carry its own demand series (Hong Kong's listings, Sydney's resources) and its own real clients. Hubs: Hong Kong, Beijing, Singapore, Tokyo, Sydney. No macro series yet (sub-task 3). Campus searches visit US schools, as London's do.
   - **Six cities** (`cities.yaml`). Size, mix, rate card, pay and rent are [A] on the dossier's s2.3, s2.4 and s3. A city's bar is its local bar (`hk`, `cn`, `sg`, `jp`, `au_nsw`).
   - **Ten bars** (`bar_rules.yaml`, listed in `scenarios.yaml jurisdictions` as the loader requires): five local bars, each with `foreign_lead: true`, and five registration bars (`hk_rfl`, `cn_rep`, `sg_fl`, `jp_gaiben`, `au_rfl`, open to the US bars and England and Wales). A US partner who moves there registers and leads foreign-law (non-contentious) work, as in London. The PRC's bar offers no exam: its exam is not open to a foreign lawyer.
   - **Five jurisdictions** (`jurisdictions.yaml`), all `provider: data` until item 3's fix, scale `new_york` (pay by each city's `pay_bp`) and the `us_associate` career path. Presence:

     | Jurisdiction | Presence types (dated) |
     | --- | --- |
     | Hong Kong | association, licensed firm (foreign law only) or full practice |
     | PRC | representative office (foreign-law practices only, no local law); association from December 2014, no local law (Shanghai only once a provider can say it) |
     | Singapore | representative office for the foreign law practice (the frame's foreign-law-only tier); joint venture (the JLV); licensed firm from December 2008 (the QFLP: permitted areas, local law) |
     | Japan | licensed firm (gaiben), local law closed to March 2005 and open from April 2005 (the provider will require bengoshi in the office) |
     | Australia | full practice |

     Tax: Hong Kong 15%, the PRC 25%, the others 0 (dossier s4).
   - **Names pools and real clients:** a names pool for each region (common given and family names, drawn independently: no real person). Real clients under `clients.yaml regional_clients` for each region: 12-15 large companies of 2005 each, revenue [A].
   - **Local courts and seats are deferred** to the providers' stage. Judges are generated at set-up for every court in `courts.yaml` (`ptk/sim/matters/setup.py`, stream `judge_gen`), so adding a court changes every game's state and re-records the goldens and the state cache. The data above changes no result (golden snapshots and the state cache unchanged, checked); the courts and their re-record come once, with the providers.
   - **Not yet built:** the providers (`ptk/sim/geo/rules/asia_pacific.py`), demand (sub-task 3), rivals (sub-task 4), the strategy and readings (5) and screens (6). The PRC-law refusal, the licences and Japan's rule need item 3's fix; rivals and screens could proceed, but they wait with the rest (Reece, 2026-12-01: data now, stop before providers and demand).

5. **Sub-task 2, providers and courts** (on `pt-m19d-done`, ADR PT-0022 12-18). Every need of sub-task 2 has a hook; nothing in the frame was edited.
   - **Providers** (`ptk/sim/geo/rules/asia_pacific.py`, registered by one import line in `rules/__init__.py`): `prc_rules`, `singapore_rules`, `japan_rules`, `hong_kong_rules` (`_rules` because `singapore` and `hong_kong` are city keys, which the frame-literal guard forbids as literals). Australia stays `data`.
     - `prc_rules`: refuses every PRC-law matter (local law, or a law whose jurisdiction's provider is the PRC's) under any presence type; `local_law_allowed` always false; `may_staff` refuses a PRC-law lead; the association opens only for a firm with a PRC representative office open 36 months [S, the 2014 Shanghai measures]; tax 33% before January 2008, then the data's 25% [S].
     - `singapore_rules`: a presence row's `practices` are its permitted areas of *Singapore* law; foreign-law work is open in every practice (the data's reading would close the whole practice).
     - `japan_rules` and `hong_kong_rules`, and Singapore: local-law work needs a local lawyer in the office (admitted in a non-registration bar) and only a local lawyer leads it; a registered foreign lawyer advises on foreign law only. Hong Kong adds 1:1: a `full_practice` with more foreign lawyers than Hong Kong solicitors takes no Hong Kong-law work (refused at intake, not at hire: the brief's "in the provider if a cap cannot say it").
     - The provider's statute numbers (36 months, 33%, January 2008) are named constants with sources in the module, not `balance.yaml` keys: they are rules, not tuning.
   - **Shanghai's free-trade zone is a jurisdiction** (`cn_ftz`, its own bar `cn_ftz`, listed by Shanghai's `jurisdictions`), the PT-M19d hook for a zone in a city (as the DIFC). The association row moved there from `cn`; `cn` keeps the representative office. With one office a city, a firm reaches the association from a Beijing representative office (or by closing a Shanghai one); the dossier's "Shanghai or other PRC RO" is met either way.
   - **Governing law** (`laws`, [A]; the dossier has no shares): Hong Kong US 10-40%, English 15-40% by practice; the PRC (both jurisdictions) US 20-50%, English 10-35%, Hong Kong 15-30%; Singapore English 30-45%, US 15-35%; Japan US 25-50%, English 10-25%; Australia US and English 10% each (25% US in capital markets). The rest is local law. No jurisdiction lists a PRC law as a share (test), so PRC-law work can only arise in a PRC office, where it is refused.
   - **Section 9's changes applied:** Sydney's `rate_bp` 6500 → 7000; `hk_rfl` registration 1 month (its `results_months`; registration is immediate in the frame); Hong Kong's licensed-firm licence cost $20,000 → $4,500 (HK$35,000 [S]), its months kept at 3 [A].
   - **Not expressible, so not built (follow-ups, not workarounds):** the PRC representative office's tax on deemed profit (about 4.4-4.7% of its costs; `tax_bp` takes no costs), so the PRC keeps 25% of profit; Singapore's licence scarcity (rounds in 2008 and 2012 only) and the 2025 review's caps; the SICC's offshore cases from 2015.
   - **Local courts and seats** (`courts.yaml`, `bar_rules.yaml courts`, each jurisdiction's `court` and `arbitration`): Hong Kong CFI and HKIAC, the PRC's intermediate people's court and CIETAC (both PRC jurisdictions), Singapore High Court and SIAC, Tokyo District Court and JCAA, NSW Supreme Court and ACICA; paces and appetites [A].
   - **State cache re-recorded (CHANGELOG).** The ten courts add 35 generated judges at set-up, and real judges are numbered after the generated ones, so their ids shift by 35; assignment picks by position within a court, so every case draws the same judge. Checked: 120 months on seeds 1 and 2, old data against new, the states are equal once judge ids are mapped back and the new courts' judges set aside. Golden snapshots are unchanged (not regenerated); only `tests/fixtures/state_hashes.json` was re-recorded.
   - **PT-M19d's real-data test** (`test_the_real_data_leaves_every_hook_at_its_default`) asserted no jurisdiction uses a hook; its docstring scopes it to the US and England and Wales, so it now checks exactly those (their jurisdictions, bars, cities and regions). Not weakened: every v1 row is still checked.

6. **Sub-task 3, demand** (dossier s5; ADR PT-0022 18). One series a region (`macro_history.yaml regions`: `hk`, `cn`, `sg`, `jp`, `au`, named by each region's `macro`), each with one or two region-only drivers (`regions.yaml drivers`): Hong Kong's capital markets follow its `listings`; the PRC's capital markets follow `listings` (Hong Kong's, x 0.95 in 2015-2016 for the A-share halt, as the dossier says) and its M&A China's `outbound`; Tokyo's M&A Japan's `outbound`; Singapore's arbitration SIAC's `arbitration`; Sydney's energy the mining capex `resources`. Every other practice keeps the home index (multiplier 1).
   - **The values are multipliers on the home index** (the frame multiplies a practice's home driver term by the regional value): for each July, (1 + beta_scale x beta x (D - 1)) / (1 + beta_scale x beta x (I - 1)), with D the region's driver and I the home index, both through the demand floor, so a practice there follows its region's driver. D is damped by its square root as the home volume indices are (Sydney's is already compressed in the dossier). The script's inputs are the dossier's s5 tables; where a year is missing: China outbound 2005-2007 held at 2008's level and 2025 at 2024's, SIAC 2005-2007 0.85-0.95 of 2008 and 2020 the mean of 2019 and 2021 (the dossier's [A]s).
   - **No lead on Hong Kong's listings.** The dossier proposed leading the blend half a year (y and y + 1); that hides 2008's fall (2007 1.33, 2008 1.28), which the acceptance criterion reads, so each year's blend sits at its own July.
   - **Seeded after 2025:** the five series are listed in `balance.yaml macro.seeded.regional.series` (stream `region_seed`, PT-M19d's); no new stream. Recession moves after 2025 are not added (the hook fits an AR(1) without recessions).
   - **Clients' wallets:** the region's real clients (sub-task 2's `regional_clients`, revenue [A]) set their wallets through the frame's existing rule; nothing new.
   - **Reading** (`tests/unit/test_pt_m21_demand.py`, printed): Hong Kong's capital-markets demand, mean of seeds 1-40, 2005 = 1.00: 2006 1.47, **2007 1.49, 2008 0.80**, 2009 1.32, 2010 1.94, 2014 1.70, **2015 1.90, 2016 1.40**, 2020 1.80, **2021 2.02, 2022 1.07, 2023 0.43**, 2025 1.60; the dossier's IPO and total-equity indices peak and fall in the same years.
   - **PT-M12's v1 fixture** (`tests/pt_m12_support.py v1_data_dir`) removed the v2 practices from practices and roles only; it now also removes them from `laws`, presence `practices` and `drivers` (CLAUDE.md §9 rule 2: a support script behind the data, not the game). It failed on CI for sub-task 2's commit (`international_arbitration` in Hong Kong's `laws`).

7. **Sub-task 4, rivals** (`firms.yaml`; dossier s6-s8.5; ADR PT-0013: firm-level facts only, no notables).
   - **23 rivals:** Australia (Sydney) Mallesons, Freehills, Minter Ellison, Clayton Utz, Allens, Blake Dawson; the PRC King & Wood, Dacheng, Jun He, Zhong Lun (Beijing), Fangda (Shanghai); Hong Kong JSM, Deacons, Woo Kwan Lee & Lo; Singapore Allen & Gledhill, Rajah & Tann, WongPartnership, Drew & Napier; Japan Nishimura & Partners, Mori Hamada & Matsumoto, Nagashima Ohno & Tsunematsu, Anderson Mori & Tomotsune; and King & Wood Mallesons, King & Wood's and Mallesons' successor from March 2012 (pinned to the verein's US$1.07bn in 2017 and US$1,345m in 2025).
   - **Revenue:** Australia's and the PRC's are sourced (`rev S`): Australian fiscal years to June recorded at their closing year at FRED's fiscal-year average rate (0.7475, 0.7461, 1.0325, 0.9185), PRC RMB at the year's average. Hong Kong, Singapore and Japan publish none: lawyers x the dossier's revenue per lawyer (s8.5: Hong Kong US$450k; Singapore US$300k rising to US$400k; Japan US$330-400k), tagged `rev A`, so T11 does not judge them. 2005 headcounts not found are back-cast [A] from the dossier's later counts; the PRC firms' 2005 revenue is [A] at US$100-250k a lawyer.
   - **History events:** Nishimura & Asahi (rename, July 2007); JSM into Mayer Brown (January 2008); Blake Dawson renamed Ashurst Australia (March 2012) and absorbed into Ashurst (November 2013); King & Wood and Mallesons merge into KWM (March 2012); the Allens-Linklaters alliance (a rename to Allens, May 2012: separate firms); Freehills into Herbert Smith (October 2012). **The three absorptions move no one (share 0):** PT-M11's own events already add Freehills' and Blake Dawson's lawyers to Herbert Smith and Ashurst (`herbert_smith_freehills`, `ashurst_blake_dawson`, lawyers_added 800 each), and Mayer Brown follows its pinned path; moving people too would count them twice, and PT-M11's rows are not this lane's to retune (CLAUDE.md 12.6).
   - **Not modelled:** Middletons into K&L Gates (January 2013) and Deacons Australia into Norton Rose (January 2010): neither firm has a revenue figure, and Deacons Hong Kong is a separate firm. Dacheng's 2015 combination with Dentons is a verein; Dacheng stays a firm (Dentons is not modelled).
   - **Golden snapshots and the state cache regenerated (CHANGELOG).** The rivals' key people are made at set-up, and the new firms' draws change the shared lateral market and rival mergers, so a US game's people, matters and balances move (seed 1's snapshot differs in people, relationships, matters and balances). Whether that is a regression is read on seeds 1-40 (sub-task 5).
   - **Reading (seed 1, 252 months):** every sourced point within 5% of history (T11's band is 15%); a turn 0.126 s on this machine (T12 is read alone in sub-task 5).
   - **The PRC's real clients and its two cities** (the product manager's note of 2026-12-01): each region is one country, so no country's champions swamp another's. The PRC has two cities; a firm with offices in both Beijing and Shanghai gets the PRC's real clients in each (the second named "(Shanghai)"). A Shanghai region of its own would cut the Beijing firms (KWM, Jun He, Zhong Lun, Dacheng) off Shanghai's panels (a rival is present in its headquarters' region only), so the region is kept; a real client's home city is a follow-up for the frame.
8. **The HKD peg, read as PT-M19's test reads it** (2026-2034). History is the Fed's H.10 monthly averages, three of whose months sit just below the band's 7.75 (October and November 2009 at 7.7497, October 2015 at 7.7499); they are kept as sourced, not clamped.

## Follow-ups

(The session records follow-ups here.)
