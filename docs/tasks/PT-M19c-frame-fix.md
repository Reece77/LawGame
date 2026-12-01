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

## Follow-ups

(The session records follow-ups here.)
