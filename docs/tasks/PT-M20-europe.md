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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
