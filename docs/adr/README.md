# Architecture decision records

Partner Track inherits Tech Startup Tycoon's ADRs by reference where they apply. Its own ADRs are numbered `PT-NNNN`. To change a decision, write a new ADR that supersedes the old one.

## Inherited from Tech Startup Tycoon

| TST ADR | Decision | In Partner Track |
| --- | --- | --- |
| 0001 | Stack and fixed dependency list | **Inherited** unchanged (Python 3.12, FastAPI, SQLite, React, Mantine, TanStack) |
| 0002 | Pure core, seeded derived streams | **Inherited** |
| 0003 | Integer cents, double entry | **Inherited**, extended by PT-0003 and PT-0005 |
| 0004 | One SQLite file per save, one transaction per turn, backups, history | **Inherited** (file suffix `.ptk.sqlite`) |
| 0005 | The LLM proposes, the engine disposes | **Inherited** |
| 0006 | Time model, 2010 start | **Superseded** by PT-0002 (2005 start); the 12-phase order is kept with new phase bodies |
| 0007 | Hidden values and revealed ranges | **Inherited**, extended by PT-0006 §5 |
| 0008 | Tunables and seed data in YAML | **Inherited** |
| 0009 | OpenAPI contract, generated client | **Inherited** |
| 0010 | Rivals as full entities | **Inherited**, extended by PT-0008 |
| 0011 | Game-setting decisions | **Superseded** by PT-0013 |
| 0012 | `advance_turn` signature | **Inherited** |
| 0013 | One stream per use, entity keys | **Inherited**; table in PT-0012 |
| 0014 | Immediate actions and pending items | **Inherited** |
| 0015 | Delegates act in phase 2 | **Inherited** |
| 0016 | Offers need an interview | **Inherited** (laterals need a meeting with the MP or a practice leader) |
| 0017 | Static incumbents and product phases | Not applicable |
| 0018 | Shares and game over | **Replaced** by PT-0003 and PT-0007; shares only inside an ABS (PT-0010) |
| 0019 | v2 scope | Not applicable |
| 0020 | Per-company everything | **Inherited** as a principle (every entity has a `firm_id`; member firms of a verein are firms) |
| 0021, 0022 | Platforms, power | Not applicable |

## Partner Track's own

| ADR | Decision | Status |
| --- | --- | --- |
| [PT-0001](PT-0001-code-sharing.md) | Selective transplant now; extract `sim-core` from two working games later | Accepted |
| [PT-0002](PT-0002-time-model.md) | January 2005 start; firm-year cycles; history to 2025 | Accepted |
| [PT-0003](PT-0003-partnership-accounting.md) | Partnership accounting; WIP, bills, collections; client money in its own book | Accepted |
| [PT-0004](PT-0004-matters-two-tiers.md) | Named matters and flow work | Accepted |
| [PT-0005](PT-0005-hours.md) | Hours as integer tenths; rate cards | Accepted |
| [PT-0006](PT-0006-people-for-law.md) | Class years, practice familiarity, strain for everyone | Accepted |
| [PT-0007](PT-0007-partnership-governance.md) | The partnership governs: confidence, votes, elections | Accepted |
| [PT-0008](PT-0008-rivals-real-scale.md) | Rivals at real scale; history pin to 2025 | Accepted |
| [PT-0009](PT-0009-conflicts.md) | Conflicts of interest as an engine rule | Accepted |
| [PT-0010](PT-0010-ownership-by-jurisdiction.md) | Ownership rules by jurisdiction and date (ABS) | Accepted |
| [PT-0011](PT-0011-legal-ai-era.md) | Legal tech and AI act on tasks | Accepted |
| [PT-0012](PT-0012-rng-streams.md) | Stream table; kernel ids reserved | Accepted |
| [PT-0013](PT-0013-game-setting-decisions.md) | Reece's game-setting decisions; real lawyers and judges and their rules | Accepted |
| [PT-0014](PT-0014-macro-history.md) | The macro history to 2015 as dated indices; history's client failures as data | Accepted |
| [PT-0015](PT-0015-seeded-world.md) | The world after 2025 seeded from the save (AR(1) indices, recessions, rate rises, the salary scale); dated shocks; a layoff action | Accepted |
| [PT-0017](PT-0017-risk-and-ethics.md) | Malpractice claims as staged cases with hidden merit and size; a renewing policy with deductible, limit and excess (capital call); discipline and regulators' inquiries; the monthly trust reconciliation; e-billing audits and fee arbitration; real people never subjects | Proposed (PT-M15) |
| [PT-0016](PT-0016-mergers-and-the-verein.md) | Mergers and the verein: books at closing, identity, the pin, the exit | Accepted (PT-M13) |
| [PT-0018](PT-0018-contingency-and-litigation-funding.md) | Contingency cases off the books until recovery; litigation funding as a non-recourse liability (PT-M12) | Accepted |
| [PT-0019](PT-0019-partner-track-on-sim-core-0-1.md) | Partner Track on sim-core 0.1: kernel, llm, db and guards from sim-core; books, phases, sub-states and hidden markers declared with its types; entry type, CoreState and KPI providers cut to 0.2 | Accepted |
| [PT-0020](PT-0020-partner-track-on-sim-core-0-2.md) | Partner Track on sim-core 0.2: people, hiring's and org's models and formulas and the action registry lifted; the digest keeps recorded names; the rest cut to 0.3 | Accepted |
| [PT-0021](PT-0021-currencies-and-consolidation.md) | Currencies in the books: sim-core's entries and currency-keyed balances; offices abroad book locally; local prices; monthly consolidation to US dollars with a translation reserve (PT-M19) | Accepted |
| [PT-0022](PT-0022-jurisdictions-and-local-rules.md) | Jurisdictions as data with a rules provider: currency, bar rules, presence types, scale, rate card, tax, rivals; London on the frame (PT-M19); regions as data (PT-M19c); the hooks the regions need (PT-M19d) | Accepted, amended |
| [PT-0023](PT-0023-partner-track-on-sim-core-0-4.md) | Partner Track on sim-core 0.4: events, org with seats, authority and pitches, and hiring's phases and actions are sim-core's; GameState a state root, sim-core's log item and inbox render; the no-copy guard reads `lifted_through(<pin>)` | Accepted |
| [PT-0026](PT-0026-the-firm-as-a-company.md) | The firm as a company: the ownership hooks (financing, flight, tax by entity type, the founder's book, registered vote kinds and vetoes) with inert defaults; ownership rows with ABS, listing, licence and MSO fields; Arizona and Utah (PT-M24) | Accepted in part |
| [PT-0027](PT-0027-big-four-alsps-and-in-house.md) | The Big Four's legal arms, ALSPs, own centres and in-house teams: competitor hooks in rivals (identical results with none), keep-back as the change from 2005, a matter's provider field and disbursement, panel status only, T23 | Accepted |
| [PT-0028](PT-0028-litigation-finance-as-a-business.md) | Litigation finance as a business: portfolio deals, monetisation facilities and the revolver's borrowing-base hook, England and Wales funding rules (DBAs, ATE, PACCAR's seeded reversal), an owned funding arm, real funders at firm level (PT-M26) | Accepted |
| [PT-0029](PT-0029-conversations.md) | Conversations: six kinds on sim-core 1.1's `simcore.talks` (pitch, lateral, pay talk, merger talks, client crisis, rainmaker); each moves only existing levers within its data's bounds; held records only; hidden scaling off the API and prompts; an optional, checked LLM layer (PT-M28) | Accepted |
| [PT-0030](PT-0030-starts-after-2005.md) | Starts after 2005: the world played unseen with the player's firm dormant; the world's calendar stays January 2005 and a save's first month is its mode's start turn; the firm founded in its month (PT-M29) | Accepted |
| [PT-0031](PT-0031-alumni-and-careers-after-the-firm.md) | Alumni and careers after the firm: every departed lawyer an alum with a destination and regard, referrals and the alumni programme, alumni terms in RFPs and rivals' approaches (0 with none), the revolving door by administration, the bench with recusal and the founder's appointment through succession, secondments (the `fee_earners` hook), no career event for a real person (PT-M30) | Accepted |
| [PT-0032](PT-0032-case-merit-and-trial-weeks.md) | Case merit, evidence, settlement and trial weeks: a hidden merit by kind and side, a revealed range that always holds it, offers priced from both sides' views, funders screening merit, trial weeks whose rulings never read the judge; identical results with `cases` off (PT-M30a) | Accepted |
