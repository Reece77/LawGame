# PT-M20: Europe

**Goal:** the firm can open in Paris, Frankfurt and Brussels under each country's rules, in euros, and compete there with Europe's own champions and the Magic Circle. Brussels is where EU competition work is done; Paris is a centre for arbitration; Frankfurt is Germany's finance market. The euro crisis, EU merger control and Brexit each show in European demand and in who may practise where.

**Outline:** `docs/v3-outline.md` (phase 1) · **Spec:** §10.4 (offices), §18 · **ADRs:** PT-0008 (rivals pinned to history), PT-0010, PT-0013 (real people), PT-0014, PT-0015, PT-0021 (currencies), PT-0022 (jurisdictions and local rules) · **Depends on:** PT-M19 (`pt-m19-done`) · **Lane:** A, beside PT-M21 (B) and PT-M22 (C)

## Lane

- **Owns:** Europe's rows in `jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml` and `currencies.yaml` (the euro is already there: add nothing PT-M19 has); a rules provider for France, Germany or Belgium only where data cannot say it (`ptk/sim/geo/rules/europe.py`); Europe's real rivals in `firms.yaml` and their history; Europe's notables; Europe's demand series in `macro_history.yaml` and their seeded paths, added as new series only; a `europe` strategy in its own balance module (one line in `ptk/balance/strategies.py`); RNG ids **170-179**; ADR **PT-0023** if needed.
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

1. **Paused after sub-task 1 for a frame patch (Reece, 2026-12-01).** Europe cannot be added as data and a provider alone: PT-M19's frame names the US and the UK in code. Reece chose to stop lane A after the research dossier, have the frame generalised first by its owner (the balance milestone, CLAUDE.md §12 rule 6), then resume sub-tasks 2-7 on it. Lanes B and C meet the same limits. What the frame lacks, with where it is:
   - **Regions and countries are closed lists.** `ptk/sim/geo/data.py`: `Region = Literal["us", "uk"]` (a city's macro and reputation region; Europe needs `eu`) and `JurisdictionRules.country: Literal["us", "gb"]` (Europe needs `fr`, `de`, `be` and `ie` for the Irish roll). Also `ptk/sim/data_models.py` `SchoolTier.country: Literal["us", "uk"]`, and `ptk/sim/mergers/actions.py` (a verein member's region must be `us` or `uk`).
   - **A city's real clients and names are London's only.** `ptk/sim/geo/markets.py` `make_city_clients` takes real clients from `clients.yaml uk_clients` (a fixed `ClientsData` field) and the `uk` name pool only when `region == "uk"`, and sets `Client.country` to `uk` or `us`. Europe needs real clients and a name pool per region or city, which the brief's sub-task 4 asks for.
   - **There is no rule for who may lead in an office abroad.** `ptk/sim/geo/admissions.py` `admitted_for` knows one exception, the registered foreign lawyer in England and Wales (`ew_rfl`). Brexit (sub-task 3) needs a dated rule: before 2021 a UK solicitor registered under Directive 98/5/EC may lead EU-law work in an EU office; from January 2021 that right ends unless the lawyer is also admitted in an EU state (the Irish roll), and an EU office's lead must be EU-admitted. Proposed: a `may_lead` (or `admitted_for`) method on `RulesProvider` (`ptk/sim/geo/jurisdictions.py`) whose `DataRules` default is today's rule, and `_admit_where` in `ptk/sim/geo/actions.py` asking the provider which admission route a moving partner takes. It is currently London-only through `is_england_and_wales`.
   - **The provider's practice and local-law answers are read only when an office opens.** `practice_open` is consulted in `geo/actions.py` alone, and `local_law_allowed` nowhere. Nothing in intake or staffing asks them, so a presence type cannot limit the work an office takes. Brussels's EU competition work ("only firms with a Brussels presence can staff fully", sub-task 2) needs a staffing or intake hook. So do lane B's representative offices in the PRC.
   - **A case's forum abroad is London's only.** `ptk/sim/matters/intake.py` moves a case's court to London's when `region == "uk"` (`LONDON_COURT`, `LONDON_ARBITRATION`). Paris (the ICC, the Paris commercial court), Frankfurt and Brussels need their own forums from data.
   - **Reputation's regions.** `ptk/sim/reputation/models.py` `REGIONS = ("new_york",)`; the frame should confirm how a new region's reputation is keyed before regions arrive.
   - Regional demand series are data (`macro_history.yaml regions`, keyed by region), so `eu` series need no frame change once `eu` is a region. New practice indices (EU competition, sovereign work) need the practice-to-index mapping to allow a region-only series. The frame patch should confirm that.

## Follow-ups

(The session records follow-ups here.)
