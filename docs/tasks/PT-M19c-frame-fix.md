# PT-M19c: Frame fix, regions as data

**Goal:** PT-M19's promise holds: a new region is **data plus, where needed, a rules provider**, with no change anywhere else in the code. PT-M19 rebuilt London on the frame, but about 25 places outside `ptk/sim/geo/jurisdictions.py` still assume the world is the US and the UK. PT-M20 to PT-M22 are forbidden to edit the frame, so as things stand they can't add Europe, Asia-Pacific or the Gulf. This milestone removes those assumptions **without changing a single result**.

**ADRs:** PT-0021 (currencies), PT-0022 (jurisdictions and local rules: amend it with this milestone's model) · **Depends on:** `pt-m19-done` · **Lane:** runs alone. PT-M20 to PT-M22 may continue only their research dossiers (sub-task 1) until `pt-m19c-done`. Does not write to `Reece77/sim-core`: a Tech Startup Tycoon session is adopting it, and Partner Track stays pinned at v0.3.0.

## The hard-coded sites (on `main` at 3a12483; the session confirms and completes the list)

| Where | Assumption | Make it |
| --- | --- | --- |
| `geo/data.py` `Region = Literal["us", "uk"]`; `JurisdictionRules.country: Literal["us", "gb"]`; `data_models.py` `SchoolTier.country: Literal["us", "uk"]` | two regions, two countries | a `regions` table (validated keys) and ISO country codes, each checked against data at load |
| `geo/jurisdictions.py` `Scale = Literal["new_york", "london"]`; `is_england_and_wales` (scale == "london", or region == "uk") | two pay scales; the UK path detected by its scale | pay scales as keyed data (`new_york`, `london`, more by region); the trainee path as a jurisdiction field (`career_path: us_associate`, or `uk_training_contract`, or others later) |
| `geo/markets.py` (`city.region == "us"`, `UK_NAMES`, `uk_clients`, `country="uk" if ...`) | the US has no regional multiplier; London's names and clients are special | each region names its macro multiplier (the home region's is 1), its names pool, its real clients and its country |
| `data_models.py` `uk_clients` | one foreign client list | real clients keyed by region |
| `matters/intake.py` (`region == "uk"` → London's court and arbitration) | only London has local forums | each jurisdiction names its local court and arbitral seat |
| `mergers/actions.py` (`not in ("us", "uk")`); `rivals/boutiques.py` (`== "us"`); `rivals/setup.py` (`hq="new_york"`) | targets and boutiques only in the US and UK | regions the data defines; the reporting region for "home" |
| `partnership/flight.py` (`region == "us"`) | the US is home | the reporting region is home |
| `recruitment/phases.py` (`country == "us"` school tiers) | US law schools only | each region's school tiers and route |
| `reputation/models.py` `REGIONS = ("new_york",)`; rankings by region | one reputation region | regions from data |
| `api/offices.py` (`c.region == "us"`, `new_york` special case) | the API's office view assumes the US | generic, by region and jurisdiction |

## Sub-tasks (commit after each)

1. **The full list:** search `ptk/sim`, `ptk/api`, `ptk/loader.py` and the frontend for every literal region, country, city, scale or currency used as logic (not as data). Record it in "Decisions made".
2. **The model** (amend ADR PT-0022): a `RegionDef` (key, label, country codes, reporting-home flag, macro multiplier series, names pool, real clients, school tiers and route, reputation and ranking region); pay scales as keyed tables; the jurisdiction's `career_path`, local court and arbitral seat. Today's data restated in it, US and UK.
3. **Replace every site** with a lookup on that data; nothing in `ptk/sim` names `us`, `uk`, `gb`, `london`, `new_york` or `GBP` as logic.
4. **The fixture region:** a test adds a third region **only as data**: its own currency, jurisdiction, pay scale, names, real clients, school tiers, court and arbitral seat, macro multiplier and a rival. A firm opens an office there and runs 36 months through hiring, intake (a local court case), billing in the local currency, consolidation, flight, rankings and a merger approach, with no code change.
5. **A guard test:** fails if a region, country, city, scale or currency literal appears as logic in `ptk/sim` or `ptk/api` (an allowlist for data defaults and docstrings), so the frame stays generic.

## Acceptance criteria

- [ ] Golden snapshots and the state cache are **unchanged and never re-recorded**; every existing test passes unweakened. This is a pure refactor.
- [ ] The fixture region runs its 36 months as data only (sub-task 4's test).
- [ ] The guard test passes and fails on a planted literal (sub-task 5).
- [ ] ADR PT-0022 is amended, `docs/data-dictionary.md` is updated, and the briefs for PT-M20 to PT-M22 still hold (their "Owns" lists name the new data: the session adds a line to each brief if a file name changed).
- [ ] T12: median of five at most 200 ms in December 2025.
- [ ] `make check`, `make e2e` and the nightly green; `Milestone-Tag: pt-m19c-done`.

## Decisions made

### 1. The full list of hard-coded sites (sub-task 1, on `main` at 1a19fd7)

Searched `ptk/sim`, `ptk/api`, `ptk/loader.py`, `ptk/practice.py` and `frontend/src` for every region, country, city, scale, currency, jurisdiction, bar and court literal used as logic. The brief's table, confirmed, plus the rows marked **new**:

| Where | Assumption | Made |
| --- | --- | --- |
| `geo/data.py` `Region = Literal["us", "uk"]`, `CityDef.region` | two regions | a region key checked against `regions.yaml` |
| `geo/data.py` `JurisdictionRules.country: Literal["us", "gb"]` | two countries | an ISO 3166-1 alpha-2 code (lower case, as the data had it) that some region lists |
| `data_models.py` `SchoolTier.country: Literal["us", "uk"]` | two school countries | `SchoolTier.region`, a region key |
| `geo/jurisdictions.py` `Scale = Literal["new_york", "london"]` | two pay scales | a scale key: the home scale (`salary_scale.yaml key`) or a `bar_rules.yaml scales` table |
| `geo/jurisdictions.py` `is_england_and_wales` (scale == "london", or region == "uk") | the UK path found by its scale | the jurisdiction's `career_path` (`trains_by_contract`) |
| `geo/data.py` `london_scale`, `london_row`; `recruitment/pay.py` `london_pay_cents` (**new**: the function names) | one local scale | `scales` keyed by scale; `scale_row(scale, ym)`; `local_pay_cents` |
| `geo/markets.py` `local_factor` (`city.region == "us"`) | the US has no regional multiplier | the region's `macro` series (none for the home region) |
| `geo/markets.py` `UK_NAMES`, `data.names["us"]`, `uk_clients`, `country="uk" if ... else "us"` | London's names and clients are special | the region's `names` pool, `clients.yaml regional_clients[region]`, the client's country is its region |
| `data_models.py` `ClientsData.uk_clients` | one foreign client list | `regional_clients` keyed by region |
| `data_models.py` `RealClientDef.country = "us"`; `matters/setup.py` `country = "us"`, `data.names["us"]` (clients and judges) (**new**) | home clients are American | the home region's key and names pool |
| `matters/setup.py` `HOME_CITY_LABEL = "New York"` (**new**) | the home city's label | the home region's hub city's label |
| `data_models.py` `"us" not in self.names` (**new**) | the `us` pool must exist | every region's names pool must exist |
| `matters/intake.py` `region == "uk"`, `LONDON_COURT`, `LONDON_ARBITRATION`, `region: str = "us"` | only London has local forums | the jurisdiction's `court` and `arbitration` seat |
| `geo/cities.py` `US: Region = "us"` (**new**: the fallback region for an unmodelled city, e.g. a rival's hq "elsewhere") | the US is the default | the home region |
| `mergers/actions.py` `not in ("us", "uk")` | targets only in the US and UK | regions the data defines |
| `mergers/closing.py` `"us_ny"` fallback (**new**) | New York's bar | the scenario's home bar |
| `rivals/boutiques.py` `== "us"` | spin-offs leave US firms | spin-offs leave home-region firms |
| `rivals/setup.py` `hq="new_york"` | generated rivals sit in New York | the home region's hub city |
| `rivals/people.py` `JURISDICTION = "us_ny"` (**new**) | rival lawyers are admitted in New York | the scenario's home bar |
| `partnership/flight.py` `region == "us"` | the US is home | the home region |
| `partnership/laterals.py` `"us_ny"` fallback (**new**) | New York's bar | the home bar |
| `risk/arbitration.py` `"us_ny"` fallback (**new**) | New York's bar | the home bar |
| `family/setup.py` `"ny"` fallback (**new**; not even a bar key) | New York | the home bar |
| `recruitment/phases.py` `t.country == "us"` | US law schools only | the search city's region's `schools` (the campus route) |
| `recruitment/phases.py` `apply_scale` London comment and call (**new**) | one local scale | `local_pay_cents` |
| `staff.py` `NAME_POOL = "us"` (people, founders, rivals) (**new**) | one names pool | the person's city's region's pool (the home region's where the city is not modelled) |
| `reputation/models.py` `REGIONS = ("new_york",)`, `REGION_NEW_YORK`; `rankings/lists.py`; `reputation/formulas.py`, `phase.py`; `matters/market.py` `REGION_NEW_YORK` | one reputation region | `HOME_REGION = 0`, the home region's index (it is listed first in `regions.yaml`); the unused `REGIONS` goes |
| `interfaces.py` `_rival_standing` (`!= "us"`) (**new**) | the tables are the US's | the home region's |
| `geo/admissions.py` `SOLICITOR = "ew"`, `FOREIGN = "ew_rfl"`, `startswith("us_")` (**new**) | London's registration of US lawyers | a bar's `registration_of` and `registration_from` (`bar_rules.yaml`) |
| `geo/actions.py` organic move: `is_england_and_wales` then register as `FOREIGN` (**new**) | London registers foreign lawyers | the city's bar's registration bar, if any |
| `geo/uk.py` `SOLICITOR` for trainees, `london_row`, `is_england_and_wales` (**new**) | the trainee is admitted in England and Wales | the office's city's bar; the jurisdiction's scale and career path |
| `ledger.py` `REPORTING = "USD"`; `geo/fx.py` `reporting = "USD"` (**new**) | the reporting currency | stays: the ledger's constant is the reporting currency of ADR PT-0021 (one, by decision), and `currencies.yaml reporting` is checked equal to it at load; listed in the guard's allowlist |
| `api/offices.py` `c.region == "us"`, `c.key == "new_york"` | the API's office view assumes the US | the home region and its hub |
| `api/partnership.py` `pay_currency = "USD"` (**new**) | a response default | stays as a data default (allowlisted), the reporting currency |
| `ptk/practice.py` `jurisdiction="us_ny"` (**new**) | New York's bar | the home bar |
| `frontend/src/screens/OfficesScreen.tsx` `c.region === 'uk'` (**new**) | training contracts in UK cities | the API's `training_contracts` flag on each city |
| `frontend/src/lib/currency.ts` `MINOR_UNITS = { JPY: 0 }` (**new**) | the yen alone has no decimals | left: a display table, not game logic (follow-up: send `minor_units` with each amount) |
| `matters/models.py` `PRO_BONO_CLIENT.country = "us"` (**new**) | a sentinel's country | left and allowlisted: the sentinel's country is never read |

### 2. The model (sub-task 2; ADR PT-0022 7-11)

- **`regions.yaml`** (new) and `ptk/sim/geo/regions.py`: `RegionDef` = key, label, `countries` (ISO 3166-1 alpha-2, lower case as `bar_rules.yaml` had them), `home` (exactly one, listed first, so its reputation index is 0: `HOME_REGION`), `hub` (its main city: the home hub is where generated rivals sit, what a rival's `ny_office` means, and whose label names the home market's pooled clients), `macro` (its `macro_history.yaml regions` series; none for the home region, whose multiplier stays exactly 1), `names` (its `names.yaml` pool) and `schools` (whose school tiers its campus visits). Real clients are `clients.yaml regional_clients` under the region key (a separate table rather than inline rows, so the FTSE list stays in clients.yaml with the other clients). Everything a region names is checked at load.
- **Today's data restated, unchanged in effect:** the UK region's `names` is `us` (there is no UK pool; London's generated names have always come from the US pool) and its `schools` is `us` (London's campus searches visited US schools); its `macro` is `uk`. Every result is the same.
- **Pay scales:** `salary_scale.yaml` gains `key: new_york` (the home scale); `bar_rules.yaml london_scale` becomes `scales: {london: ...}`; a jurisdiction's `scale` must be one of the two kinds (checked at load). `local_scale(city)` replaces the scale test inside `london_pay_cents` (now `local_pay_cents`).
- **Career path:** `career_path: us_associate | uk_training_contract` (the brief's names) on the jurisdiction; `trains_by_contract(city)` replaces `is_england_and_wales`. Its old fallback for data without `jurisdictions.yaml` (`region == "uk"`) goes: no data set lacks that file now, and without it nothing trains by contract.
- **Local forums:** `court` and `arbitration` on the jurisdiction (`ew`: `ew_commercial`, `lcia`); intake's local terms carry the city's forums instead of its region. Checked at load: known courts, and the seat is an arbitration.
- **Registration bars (beyond the brief):** London's registered foreign lawyer was three literals (`"ew"`, `"ew_rfl"`, `startswith("us_")`). `bar_rules.yaml` now says it: `ew_rfl` has `registration_of: ew` and `registration_from` the seven US bars (exactly the bars the prefix matched; `uspto` is not one).
- **The reporting currency** stays the ledger's constant `REPORTING = "USD"` (ADR PT-0021: one reporting currency, by decision); GameData now checks `currencies.yaml reporting` equals it.

### 3. Replacing the sites (sub-task 3)

- **Equivalence, site by site:** each replacement returns what the literal did for the US and the UK (for example `trains_by_contract` is true exactly for cities in `ew`, which is exactly where `scale == "london"` was). A trainee qualifies into their training-contract office's city's bar (`ew` for London), not their current city's, so a trainee moved before qualifying still qualifies as a solicitor, as before.
- **Fallbacks:** a missing scenario's bar is the first listed bar (`us_ny`), through one helper (`home_bar`). family/setup.py's fallback was `"ny"`, not even a bar key; no game runs without a scenario.
- **Rival lawyers** are all admitted in the home hub's bar (`hub_bar`), v1's rule kept: admitting a London rival's lawyers in `ew` would change results (merger and lift people). Follow-up below.
- **Campus:** a campus search hires into the home office (PT-M1b's rule; `campus searches hire into the home office`), so the search city is always home and a region's `schools` is read only for the home region in play. The fixture test checks the lookup directly; the rule is unchanged (a follow-up).
- **API and front end:** `CityOut.training_contracts` (new, from the jurisdiction); the Offices screen reads it instead of `region === 'uk'`; the API's US special case reads the home region and its hub. The client is regenerated.
- **Kept, allowlisted with reasons:** `REPORTING`, `FxData.reporting` and a response default (`"USD"`), the two scale defaults (`"new_york"` in pydantic defaults), and `PRO_BONO_CLIENT.country = "us"` (a sentinel whose country is never read; changing it would change saved client rows). `frontend/src/lib/currency.ts`'s `{ JPY: 0 }` is a display table (a follow-up).
- **Tests changed:** imports only. `test_geo.py`, `test_world_framework.py` and `test_core_adoption.py` call the renamed functions (`local_pay_cents`, `trains_by_contract`, `names_pool`); their assertions are unchanged.

### 4. The fixture region (sub-task 4)

- `tests/integration/test_fixture_region.py` copies `backend/data` to a temporary folder, edits only YAML (a pegged currency `XFX` appended to currencies.yaml, a jurisdiction, bar, local scale, court and seat, a region with names, real clients, school tiers and a macro series, a city, a rival copied from Clifford Chance's history with its hq there, and campus `per_tier` entries for its schools) and loads it with the game's loader, so every load check runs. The firm plays under `solvent()` (the insolvency switch off: the test reads the books, not survival).
- It plays 36 months from January 2005: a team lift from the local rival opens a 15-seat office (hiring: three partners and six associates), a lateral search draws local candidates named from the region's pool, the region's real clients and generated clients join with the region as their country, cases for them are heard only in the local court or seat, the office's books are in florins and balance, consolidation sums to zero with the currency's net assets and translation history, flight reads the office's lawyers as abroad, the rankings run without the local rival in the home tables, and a verein approach to the local rival is made.

### 5. The guard (sub-task 5)

- `tests/unit/test_frame_literals.py` parses every module in `ptk/sim` and `ptk/api` and fails on any string constant (docstrings excepted) that equals a region, country, macro series, city or alias, bar, jurisdiction, scale, currency or court key **read from the data**, so a region milestone's keys are guarded as soon as it adds them. On `main` before this milestone it finds 45 literals; on the branch none outside its six-entry allowlist, each with a reason. A planted literal is found; an allowlist entry whose literal has gone fails (the list only shrinks).

### 6. A flaky smoke test (decision rule 5, by analogy)

- The PR's first `e2e` run failed in `e2e/m1b.spec.ts` (the campus cycle): after the last month played, a critical event's modal covered the menu and the click on People waited until the 120 s limit. A game founded in the UI has a random seed (`saves.py`: `secrets.randbelow`), so any month may bring a blocking event; `continueMonth` answers one only before it clicks Continue. The same test passed locally on the branch (44.5 s; `main`'s CI runs take 34-45 s), and the engine's results are unchanged (the A/B digests below), so this was the flake, not the refactor. The fix waits on state, not time: `answerDialog` (e2e/helpers.ts, which `continueMonth` now calls) answers a waiting event with choice A, and the test calls it once more before using the menu. No retry, no longer timeout.

### 7. Verification beyond the suite

- **A/B of London and merger play:** `ptk.balance.state_cache.run_hashes` for london-lift, london-organic, merger and verein, seeds 1 and 2, 96 months: every month's full-state digest is identical on `main` (1a19fd7) and the branch (the golden seeds and the state cache cover the US-only firm; this covers London's offices, trainees, registration, local forums, regional clients and the verein).
- **T12 alone:** December 2025, 150 lawyers: median of five 162 ms, gate (minimum) 154 ms on the branch; `main` 166 and 150 ms on the same machine. The other cases are as fast or faster than `main`.

## Follow-ups

- **Rival lawyers abroad:** every modelled rival lawyer is admitted in the home hub's bar (v1's rule, kept here to keep results). A balance milestone could admit them in their headquarters' bar (merger and lift people in London would then be solicitors).
- **Campus abroad:** campus searches hire into the home office only, so a region's `schools` is read only for the home region. A region milestone that wants local campus classes changes that rule (its results change).
- **A UK names pool:** London's generated people and clients use the US pool (`regions.yaml uk.names: us`); a pool of UK names is a data change that moves results (a balance milestone's).
- **Names that still say New York:** the state field `RivalFirm.ny_office` and balance key `rivals.generated.ny_share` mean "an office in the home hub"; renaming them changes the state digest's field names (a re-record), so they stay.
- **Currencies in the front end:** `frontend/src/lib/currency.ts` keeps `{ JPY: 0 }` minor units for display; the API could send each currency's `minor_units` from `currencies.yaml`.
- **Module name:** `ptk/sim/geo/uk.py` is the training-contract path for any jurisdiction with that career path; a rename (say `training.py`) is cosmetic and was left to keep the diff small.
- **Balance scripts** (`ptk/balance/offices.py`, `mergers.py`, `fx_target.py`, `us_only.py`) name London and sterling by design: they are scripts for London, not the frame.
