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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
