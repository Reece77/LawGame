# Screens audit (PT-M30c sub-task 1)

**Status:** 2026-12-19, for PT-M30c (screens, help and the first hour). **Read at:** Partner Track `main` `b05c0f6`. Line numbers are as on that commit. Read-only, apart from the timings, which were taken with a December 2034 save.

**The 2034 save.** `pt-2034` is a new practice save, added for this audit and for the e2e (`ptk/long_save.py`):
- It is the balance runner's `steady` strategy (PT-M7) played from January 2005 to December 2034 over the pure sim.
- It keeps every month's inbox items, turn log, snapshot and books, so the save holds thirty years of history as a played save does.
- It plays the same rules as any game and changes no rule or result.
- It takes about 3 minutes to build. `uv run ptk practice-save pt-2034`, or `POST /api/practice/pt-2034`.
- It plays seed 2, which ends with about 120 lawyers with case merit off (the shipped default) and with it on (as the e2e runs); seed 1 ends with 157 lawyers with merit off but 19 with it on (decision 2 in the brief). The world holds about 10,000 people.

**The reference machine.** This audit used a 4-core cloud container (Linux, Chromium 1243, Vite dev server, uvicorn). CI's `ubuntu-latest` runners are about the same.

**How load time is measured.** It is the time from clicking the screen's navigation link to the screen being loaded. Loaded means no API request is in flight, no loading text is left in the main panel, and the heading has rendered. This is what `frontend/e2e/m30c.spec.ts` measures.

**Corrected 2026-12-21 (the brief's decision 22).** The first version of the e2e stopped the clock while the screen being left was still shown, and it did not count time the page spent rendering. The "After" column below therefore understates several screens, Offices most of all. The section "Load times, measured honestly" at the end has the corrected readings and the fixes they led to.

**Playtest findings.** PT-M30d's issue "Playtest findings for PT-M30c" (#70) opened after the first draft of this audit. Its session A findings are folded into the ten worst problems below (marked A-n) and listed under "Playtest findings" with what became of each.

## The ten worst problems

These are in order of harm to a player. Each is fixed in this milestone; the fix is named after the arrow.

1. **Every request re-reads the whole save: 3.8-4.5 s on a December 2034 save.**
   - What happens: every endpoint calls `saves.read_state`, which loads the entire game state. The 2034 save has 10,053 people with their reveal records, and loading them is 75% of the time.
   - Effect: every screen of a long save takes at least 4 s, and most take several times that, because each screen sends 2-6 requests.
   - Fix → read-only callers share the last state read until anything is committed to the save. This is checked with SQLite's `data_version` and the file's identity (`ptk/db/saves.py`). Every screen now loads in under 1 s; see the table.
2. **Errors look like loading or like empty lists.**
   - These eight screens show "Loading…" forever when a request fails: Overview, Recruitment, Finance, Mergers, Partnership, Founder, Family, and the firm policies panel.
   - These nine show a misleading empty state instead: People, Matters, Clients, Practices, History, Inbox, Saves, Settings, and the new-game options.
   - A failed Continue is silent (`GameLayout.tsx` never shows `advance.error`).
   - With the 2034 save, the Founder screen hangs on "Loading..." forever once the founding partner has left the firm, because the API answers 404 "the firm has no player partner".
   - Fix → every screen shows sim-core's `LoadError` with the API's message. Its loading state is `Loading`. The Founder and Family screens say plainly that the founder has left. An error boundary wraps every screen, and Continue's error shows under the header.
3. **No term is explained.**
   - About sixty specialist terms appear with no definition. Examples: PEP, RPL, WIP, realisation, utilisation, lockup, leverage, lockstep, points, true-up, draws, revolver, covenant, verein, ABS, MSO, ALSP, DIFC, panel, wallet, waiver, contingency, earn-out.
   - The only help is four Explain buttons (matter margin, realisation, outlook, utilisation) and Finance's formula notes. `DataTable.tsx` notes "Partner Track has no glossary yet".
   - The playtest adds energy (A-5), the ability, morale and strain scales (A-6), the pitch claims (A-10) and the two profits (A-13).
   - Fix → `backend/data/glossary.yaml` (70 terms) served read-only at `/api/glossary`. A `<Term>` shows each term's definition on hover or keyboard focus wherever it appears. There is a Glossary screen. The e2e fails if a glossary term on any screen lacks its help.
4. **Inbox items link nowhere.** Items with link kinds `finance`, `client`, `mergers`, `offices`, `partnership`, `rfp` and `rival` have no route in `InboxScreen.tsx` `linkTo`. Neither do items with no link (family news, elections, lateral candidates, bar office). Together that is 39 of the 111 call sites with a literal link kind in the engine (plus capital's and finance's `FINANCE` constants), and the 16 with none.
   - Fix → the API adds a read-only `screen` field to every inbox item: the route of the screen that resolves it. It is derived from the link kind and, for unlinked items, from the template. Every item links. A backend test fails on any template or link kind without a screen.
5. **The Overview does not answer "what needs me now".**
   - "What next" covers nine sources: critical events, the bank, settlement offers, risk, offices, the partnership, RFPs and utilisation.
   - It omits these: press moments awaiting an answer, automation proposals, seat holders' pitches, trial weeks to play, the bench offer, capital and funding offers, merger approaches and candidates' offers.
   - It does not order by urgency. The critical event links to the Inbox, not to the decision.
   - The playtest (A-1) saw it list only "N RFPs to pitch for" while cash read $0.00 with the revolver drawn, while a critical deal was overdue and "on the brink", and while two matters were starved of hours. In the first month it says "Nothing needs you this month" though the tutorial lists six tasks (A-4).
   - Fix → a read-only "Needs you now" list on the Overview (`/api/saves/{slug}/needs`). It merges What next with those sources and orders them by urgency: blocking, then due this month, then this month's choices, then advice. Cash at or below zero (with the revolver's balance), major events by name, and matters past due, unstaffed or behind the planned pace (critical first) come ahead of RFPs; the first month says when work arrives. Each item links to the screen that resolves it.
6. **Screens stay a month stale after Continue.** `useAdvance` invalidates 20 query keys. These screens keep showing last month's data until reloaded: market, offices, mergers, capital, risk, technology, careers (Alumni), automation, leadership, talks (Conversations), trials, competitors, funding and run-by.
   - Fix → Continue and Holiday invalidate every save-scoped query.
7. **The largest tables cannot be sorted.**
   - People, the biggest table in the game at 155 rows in 2034, is a raw Mantine table with no sorting and no row windowing.
   - Partnership's partners and Finance's open bills are also raw tables. Finance silently shows only the first 50 bills under a title that counts them all.
   - There are 40 raw tables in total (see "Tables").
   - Recruitment's candidates have no role or practice column: 22 summer associates from two practices in one list (A-16).
   - Fix → People, Partnership's partners, Finance's open bills and Recruitment's candidates (with role and practice) use the shared `DataTable`: sortable headers, saved column views where the screen has them, and windowing past 200 rows. The 50-bill truncation is gone. One table behaviour applies (decision 5).
8. **Hours are wrong by a factor of ten.** `components/Competitors.tsx:65,135` passes integer tenths of an hour (`capacity_tenths`, `used_tenths`, `tenths`) to `formatHours`, which expects hours. The "Our own centre" and Big Four lines show ten times the real hours.
   - Fix → `formatTenths` (`src/lib/units.ts`) for every tenths field.
9. **Money, percentages, ranges and multiples each have several formats.**
   - Money: cents (`formatMoney`, "$1,234.56") appear on the Overview, Recruitment's offers, Automation, Mergers and Offices, beside whole dollars everywhere else. Capital's `minor()` divides by 100 whatever the currency (wrong for yen).
   - Ranges: some use a hyphen ("14-17": Matter, Risk, Family, Leadership, Founder), others an en dash ("14–17").
   - Multiples: "1.5×", "1.50×" and "1.50x" all occur.
   - Percentages: built by hand in about thirty places (`${v}%`, `(bp / 100).toFixed(…)`), with 0, 1 or 2 decimals.
   - Founder shows "-$0" for a zero loan.
   - Raw keys reach the screen (A-15): "corporate_ma", "modified_lockstep", "false", "Admission bp 5001".
   - Fix → one pattern (decision 4) in `src/lib/units.ts`, used on every screen. The rule is enforced by a unit test that scans the sources.
10. **Information only on hover, and no way to the main panel by keyboard.**
    - The reason a button is disabled sits only in `title` on the disabled button, which browsers do not show (Continue during a critical event, Recruitment's offer, Press's tones).
    - Risk notes are a hover-only tooltip on a non-focusable badge.
    - There is no skip link. Every screen starts with 25 navigation links to tab through.
    - Fix → disabled reasons are shown as text beside the button. Term and risk tooltips open on focus. A "Skip to the screen" link comes first. Keyboard shortcuts: `g` then a letter goes to the main screens, and `?` lists them. Every table's sort header is a button.

## Load times with the December 2034 save

The cells read as follows:
- **Before:** `main`. Every request includes `read_state` (3.8-4.5 s), so no screen loads in under about 4 s. The figure is the screen's slowest request with a cold cache, run alone.
- **After:** this branch, from `m30c.spec.ts`'s log in the final full `make e2e` run on the reference machine (a fresh server, other specs running beside it).
- The limit is 1,000 ms.

| Screen | Requests | Before (main) | After |
| --- | --- | --- | --- |
| Overview | game, guidance, needs, payroll, texts, mergers, mode, tutorial, inbox | ≥ 4.4 s | 118 ms |
| Inbox | inbox, events, leadership | ≥ 4.4 s | 165 ms |
| People | people | ≥ 4.4 s | 601 ms |
| Alumni | careers | ≥ 4.4 s | 383 ms |
| Matters | matters, finance/matters, practices | ≥ 4.4 s | 117 ms |
| Trials | trials | ≥ 4.4 s | 178 ms |
| Clients | clients, practices | ≥ 4.4 s | 120 ms |
| Practices | practices/screen, people | ≥ 4.4 s | 97 ms |
| Recruitment | recruitment, offices | ≥ 4.4 s | 407 ms |
| Org | org, leadership, policies, automation | ≥ 4.4 s | 650 ms |
| Automation | automation | ≥ 4.4 s | 170 ms |
| Technology | tech | ≥ 4.4 s | 138 ms |
| Finance | finance, finance/bills, partnership, funding, automation | ≥ 4.4 s | 383 ms |
| Market | market, competitors, automation | ≥ 4.4 s | 163 ms |
| Rankings | rankings, mode, challenge rankings | ≥ 4.4 s | 403 ms |
| Offices | offices, practices | ≥ 4.4 s | 167 ms |
| Risk | risk | ≥ 4.4 s | 639 ms |
| Capital | capital | ≥ 4.4 s | 195 ms |
| Mergers | mergers | ≥ 4.4 s | 201 ms |
| Conversations | talks | ≥ 4.4 s | 137 ms |
| Press | press, practices/screen, practices | ≥ 4.4 s | 127 ms |
| Partnership | partnership | ≥ 4.4 s | 146 ms |
| History | history | ≥ 4.4 s | 188 ms |
| Founder | founder | ≥ 4.4 s; never (404 shown as Loading) once the founder has left | 280 ms (the founder has left: said so, problem 2) |

Also in that run: Family 114 ms, Glossary 121 ms, and the detail screens Person 327 ms, Matter 547 ms, Client 171 ms and Rival 356 ms. The slowest, Org (650 ms), lists its large groups' members and its filled hiring plans on request (decision 15 in the brief).

**Endpoint times, after the fix, with a warm cache:** every endpoint is under 100 ms except three:
- `clients` (240-320 ms);
- `automation` (6 ms itself, but 1.1-1.6 s on the first request after a load, while the state's lazy indexes build; the first screen after Continue pays it once);
- the first request after any change to the save, which reloads the state (about 4 s).

**What still pays the 4 s:**
- The first read after a turn. Continue's own response reads the new state, so the screens after it are fast.
- The first read after each player action, because the action endpoints reread the state to answer.

This is now each action's cost, not each screen's; see follow-up 1.

## Every screen

Cells name the panels, the question each answers, and the problems found. "Raw table" means a Mantine `<Table>` without sorting. "Hover only" means the information is in `title` or a non-focusable tooltip.

### The frame

- **Header and navigation (`GameLayout.tsx`).**
  - It answers "where am I, what month is it, can I go on".
  - The header shows the firm, the challenge badge, the date (the API's label), Holiday and Continue. The navigation has 25 links, and the critical-decision dialog and the tutorial coach sit alongside.
  - Problems:
    - `advance.error` is never shown.
    - The only reason Continue is disabled is the `title` of the disabled button.
    - The unread count fetches the whole inbox (200 items) on every screen.
    - There is no skip link.
    - Rankings' "points" and the badge's "met (N points)" are not explained.
- **Main menu, Saves, Settings, New game.**
  - The practice button navigates even when creating the save failed.
  - Saves and Settings have no loading or error state.
  - Settings shows the LLM budget as `cents / 100` by hand.
  - New game hides a failed `meta` request (its selects are empty).

### Overview, Inbox, People

- **Overview.**
  - It answers "how is the firm, what needs me".
  - Panels: Cash (cents), "Month N of M", the exit and verein cards, What next, Getting started, the latest legal news, and "Payroll and costs this month" (a raw table, cents).
  - It shows "Loading…" forever on error.
  - What next misses most sources (problem 5).
  - A new player can't tell from the screen what the month's priorities are, why cash moved, or what a verein is.
- **Inbox.**
  - It answers "what happened and what must I answer".
  - It is a list of up to 200 cards, newest first. Events and pitches are answered inline.
  - It shows "Nothing yet." while loading and on error.
  - Items of seven link kinds and all unlinked items have no link (problem 4).
  - There is no filter (unread, needs an answer).
  - An item whose event has left the 60-event window loses its link.
- **People.**
  - It answers "who works here, how good, how stretched".
  - It is one raw table (problem 7) with ability and potential ranges, strain, morale, pro bono (hours with no unit) and per-practice familiarity under abbreviations shown only on hover.
  - An error shows an empty table.
  - A new player can't tell what potential, strain or familiarity mean.
- **Person.**
  - Panels: summary, familiarity (raw table), personality, org, skills.
  - Capacity and target hours use the browser's locale (`toLocaleString`).
  - "Book of business" is not explained.

### Work

- **Matters.**
  - It answers "what are we working on and is it profitable".
  - It has Open, Conflicted, Closed and All filters, and a sortable table with saved views (WIP, Billed, Realisation, Risk, Due).
  - It fetches every engagement ever (`/finance/matters`, unbounded) even on Open. 19 KB in 2034, so not a speed problem yet.
  - An error reads "No named matters in this view."
- **Matter.**
  - It answers "how is this matter going, who is on it, what do I decide".
  - Panels: stats (with Explain), contingency, conflict, settlement offer, case, forum, early case assessment, AI, outsourcing, phases, the staffing board (drag or Add), bills (a raw `<table>`) and events.
  - Hand-built formats: `progress_pct%`, `ai_hours_pct%`, `(bp/100).toFixed(1)%`, `(bp/10000).toFixed(1)×`, `chance_lo-chance_hi%` with a hyphen.
  - BillsPanel says "No billing terms yet" while still loading.
- **Trials.**
  - It answers "what is listed and how did trials go".
  - It is a list (DataTable) and the trial week (steps in a raw table).
  - It is the slowest list in 2034 (402 ms). That is within the limit.
- **Clients.**
  - It answers "who pays us, how much of their spend do we get".
  - It is a sortable table with views: wallet range, fees, our share, relationship, panel.
  - An error reads "The firm has no clients yet."
  - It doesn't say what a wallet, a panel or our share is.
- **Client.**
  - Shows a raw panel status key and "relationship n / 100".
  - "Advance waiver" and "Cross-sell map" are not explained.
- **Practices.**
  - It answers "where is demand, where are we strong".
  - It is a sortable table with views (card, band, utilisation, leverage, AI cut), Enter a practice, reputation changes and rates.
  - It fetches the full people list only to fill a partner select.
  - An error shows "No practices."
- **Trials and Conversations** (`ConversationScreen.tsx`) handle loading and errors.

### People and the firm

- **Recruitment.**
  - It answers "who can I hire and at what pay".
  - Panels: campus season, searches, candidates, pending offers and pay against the scale (four raw tables).
  - Offers are in cents beside whole dollars elsewhere.
  - The reason an offer can't be made is hover only.
  - It shows "Loading…" forever on error.
- **Org.**
  - It answers "how is the firm organised, who leads".
  - Panels: Leadership (seats, authority), groups and teams, supervising partners (raw table, "over span"), units (raw tables), hiring plans (raw table) and firm policies.
  - The policies panel shows "Loading…" forever on error.
  - Leadership ranges use a hyphen.
- **Automation.**
  - It answers "what have I delegated and what did they do".
  - Panels: areas, proposals, the month's digest and owners' records.
  - It mixes cents and whole dollars.
- **Partnership.**
  - It answers "how do the partners share profit, what votes are due".
  - Panels: tiles (PEP, profit, capital, true-up, MP, whip count), election, partners (raw table: points, comp, projected, drawn, contribution, market band, confidence, guarantee), "PEP = RPL × margin × leverage", votes, the December vote, approaches, revolver and covenants, lateral partners, and the agreement (`String(value)` shows `true` and `false`).
  - It is jargon-dense.
  - It shows "Loading…" forever on error.
- **Alumni.**
  - It answers "where did our people go, what do they send back".
  - The former-lawyers list is unbounded (all ever) and windowed by DataTable past 200 rows. It was 193 ms in 2034.
- **Founder and Family.**
  - They answer "the founding partner's own life".
  - Founder and Family both show "Loading…" forever on error. In late games the founder has often left the firm, and then the API answers 404 (problem 2).
  - Founder shows "-$0" and "- tax" with hyphens, and hand-divides cents.
  - Family hand-joins ability ranges with a hyphen.

### Money

- **Finance.**
  - It answers "are we making money, where is the cash".
  - Panels: KPI tiles with formula notes (utilisation, realisation, collection, lockup, WIP, receivables, client money), currencies, P&L (accrual or cash), balance sheet, WIP and receivables ageing, open bills (truncated to 50), capital accounts, revolver and litigation funding.
  - All eight tables are raw.
  - It shows "Loading…" forever on error.
  - Funding multiples use "x".
- **Capital.**
  - It answers "can outsiders own part of the firm".
  - The routes are glossed (ABS, company, MSO).
  - `minor()` ignores the currency's minor units.
  - Placing and free float are entered as basis points.
- **Mergers.**
  - It answers "whom could we merge with, how are talks going".
  - Shows mixed cents. Verein, complement, clash and fair share are partly glossed in a note.
  - It shows "Loading…" forever on error.

### The market and standing

- **Market and Rival.**
  - They answer "who competes for our clients and people".
  - Panels: approaches, RFPs and panel reviews, rivals (sortable, views), other competitors (ALSPs, Big Four, our centre: hours ten times too high, problem 8), free agents and news. Rival has a year table (raw) and key people (raw).
- **Rankings.**
  - It answers "how do we compare".
  - Tabs: tables, league tables, directory bands, individuals, best places to work, submission and challenges, all sortable.
  - The Tables tab's panel is "Profit per partner" but its column says "PEP".
- **Offices.**
  - It answers "where do we practise, under what rules".
  - Panels: offices (sortable: presence, jurisdiction, rent, lease left), decisions, open an office, cities, jurisdictions and rules, admissions in progress, and lawyers and admissions (windowed).
  - Uses `${v}%` and "mo" by hand.
- **Risk.**
  - It answers "what could go wrong".
  - Panels: insurance, claims, disciplinary cases, inquiries, reconciliation, audits and fee arbitration.
  - Claims, cases and inquiries are unbounded but small (39 KB in 2034).
  - Merit ranges use a hyphen.
- **Technology.**
  - It answers "how far have we adopted the new tools".
  - Panels: eras, hours by task, training, client expectations and fixed-fee products.
  - Uses `${v}%` six times. A price is entered as basis points.
- **Press.**
  - It answers "what do the papers say, how do we answer".
  - Panels: credibility, open moments, recent moments, claims, rivals' statements and feuds.
  - The reason a tone is disabled is hover only.
- **History.**
  - It answers "how did we get here".
  - Panels: years and rankings, and a timeline (unbounded: every milestone item and rival event).
  - It was 55 ms in 2034 and 38 KB.
  - An error reads "No month has been played yet."

## Cross-cutting

### Formats found

| What | Forms found | One pattern (decision 4) |
| --- | --- | --- |
| Money | `formatMoney` (cents), `formatMoneyWhole`, `formatMoneyShort`, `cents / 100` by hand, `minor()` | whole dollars in tables and tiles (`formatMoneyWhole`), short forms in dense columns (`formatMoneyShort`), cents only where a bill or a ledger line is exact (Finance's statements) |
| Hours | `formatHours` on hours, on tenths (wrong), `toLocaleString() h`, bare numbers | `formatHours` for hours, `formatTenths` for tenths; always " h" |
| Percent | `formatBpShort`, `formatBpPercent`, `${v}%`, `(bp/100).toFixed(1|2)%` | `formatPct(v)` for whole percents, `formatBpShort` for basis points: one decimal |
| Ranges | en dash (`rangeText`), hyphen | en dash, `formatRange` |
| Multiples | `toFixed(1)×`, `toFixed(2)x`, `formatRatio` | `formatRatio` ("1.50×") |
| Dates | the API's `date_label` ("Dec 2034") and year numbers; Overview computes "Month N of M" | unchanged: the API's labels |

### Tables

These 40 are raw Mantine tables:
- Overview: payroll.
- People.
- Person: familiarity.
- Matter: bills, case offers.
- Finance ×6.
- Market: approaches.
- Rival ×2.
- Recruitment ×4.
- Org ×3.
- Partnership ×5.
- Mergers ×4.
- Founder ×4.
- Family.
- Trial: steps.
- Saves.
- FundingPanel ×2.
- Competitors.

Most are short (under 20 rows) key-value or decision tables, where sorting adds nothing. Those stay raw by decision 5. The long or comparative ones move to `DataTable` (problem 7).

### Lists that grow with the game

- **Unbounded:** the History timeline, `/finance/matters`, Matters' Closed and All filters (1.2 MB in 2034, windowed), a client's matters, the alumni list, Risk's claims, cases and inquiries, and Rankings' own history.
- **Capped:** inbox 200, events (open plus 60), texts 12, market news (12 months), press 20, referrals 20, talks 24, reconciliations 12.

None is over the time limit in 2034 once the state is cached. The 1.2 MB of Matters' All filter is the largest body; it renders windowed in 37 ms. No paging was needed (decision 9).

### Questions a new player can't answer from the screen alone

1. What do I do first, and why? Answered by "Needs you now" and the tutorial.
2. What do PEP, WIP, realisation, leverage and lockstep mean? Answered by the glossary.
3. Why is this button disabled? Answered by the reasons shown as text.
4. Where do I act on this inbox item? Answered by every item's link.
5. Why did my cash fall this month? The Overview's payroll panel shows costs, but not fees and collections against them (follow-up 3).
6. Is this number good? Bands and targets show only for utilisation and the Explain metrics (follow-up 4).
7. What changed since last month? Screens show levels, not changes, apart from Practices' sparkline and the month's digest (follow-up 5).

## Playtest findings

PT-M30d's issue #70, "Playtest findings for PT-M30c": session A (founding, January 2005 to June 2008) in the issue, sessions B (pt-2008 to December 2010) and C (abroad, to December 2017) in its comments, as read before this milestone merged. Comments that arrive after the merge are for the next screens milestone.

| Finding | What became of it |
| --- | --- |
| A-1 What next ranks RFPs above cash at $0, a critical deal on the brink and starved matters | Fixed with problem 5: cash and the revolver, major events, matters past due, unstaffed or behind pace come first, each linked |
| A-2 A campus search's size and cost are not shown | Fixed: the search form says how many summer associates one search brings and their summer pay (decision 12) |
| A-3 No firm summary row on the Overview | Follow-up 10 |
| A-4 Month 1 is empty | Fixed with problem 5: the first month says when the first RFPs arrive |
| A-5 Energy unexplained; buttons don't show their cost | Glossary entry (problem 3); costs on buttons: follow-up 11 |
| A-6 Ability, morale and strain have no scale | Glossary entries with their scales (problem 3) |
| A-7 The Person screen lacks morale, pay, matters and hours | Follow-up 12 |
| A-8 Matter header "WIP" is work done, not unbilled WIP | Fixed: the header reads "Work done", with its glossary entry |
| A-9 Staffing refusals name ids and "the engine" | Follow-up 13 (the words are the engine's; this lane changes nothing in `ptk/sim`) |
| A-10 Pitch claims unexplained; lost RFPs give no reason | Claims: glossary entry (problem 3); the reason for a loss: follow-up 14 |
| A-11 Partnership's Counter acts at once | Follow-up 15 |
| A-12 Call capital gives no feedback about the vote | Follow-up 15 |
| A-13 Two profits disagree without a word | Glossary entries for allocated and undistributed profit (problem 3) |
| A-14 The covenant forecast doesn't say what the covenant is | Covenant glossary entry; linking the forecast to the capital table: follow-up 16 |
| A-15 Raw keys reach the screen | Fixed with problem 9 |
| A-16 Candidates have no role or practice column | Fixed with problem 7 |
| A-17 Saves can't be told apart | Fixed: the Saves list shows each save's name |
| A-18 New Game has no seed field | Follow-up 17 |
| A-19 Introduce's select is unlabelled; its cost unstated | Follow-up 17 |
| A-20 The tutorial panel covers content | Follow-up 18 |
| A-21 Holiday answers major events | Not a screen: for PT-M30b or a design decision (follow-up 19) |
| A-22 Inbox items stay NEW; no filter | Follow-up 6 |
| A-23 Grammar in templates ("1 lawyers") | Follow-up 20 (template text is engine output; changing it would move golden snapshots) |
| A-24 Org's "3.00% a year" reads as a promise | Follow-up 20 |
| B-1 Counter offers are opaque; a refused counter says nothing | Fixed: the field is labelled ($ a year more, 1 year guaranteed) and a refusal shows beside it; odds before and after: follow-up 15 |
| B-2 The managing-partner election comes without warning | Follow-up 21 |
| B-3 Settlement offers don't say where to answer | Fixed with problems 4 and 5: the inbox item links to the matter, and open offers are in Needs you now; the Holiday stop's link: follow-up 22 |
| B-4 Two profits disagree; a negative allocation after a profitable year | The glossary names allocated and undistributed profit (problem 3); reconciling the figures on screen: follow-up 10; the negative allocation is engine behaviour, for PT-M30b |
| B-5 Associates' and partners' approaches on two screens | Follow-up 23 |
| B-6 Risk's money formats; an insurance renewal at +643% without warning | Formats fixed with problem 9; the renewal warning: follow-up 23 |
| B-7 "Practice need 0.00%"; a tally with more votes than partners | Follow-up 23 (engine figures) |
| B-8 Practices' badge clipped; the table cut at the right | Follow-up 23 |
| B-9 Finance labels last year "to date" in January | Follow-up 23 |
| B-10, B-11, B-12, B-13 text (year-end letter, crisis month, jury at Chancery, plurals) | Follow-up 20 (template text); the Clients table's raw key is fixed with problem 9 |
| C-1 Delegating is a maze; pick-then-Give and pick-then-Appoint unexplained | The steps and the one-seat rule are shown as text, and an area nobody can own says so; the route to each stage: follow-up 24 |
| C-2 Opening an office is one unconfirmed click | Follow-up 25 |
| C-3 Nothing warns that the firm is shrinking | Follow-up 26 (the snapshots hold no headcount yet) |
| C-4 PRC-law refusals are hidden | Follow-up 25 |
| C-5 The Inbox keeps 200 items | Follow-up 6 |
| C-6 Seat help shows milestone ids | Fixed: stripped where the API serves the text (a test checks every seat) |
| C-7 Titles repeat the client's name | Follow-up 20 |
| C-8 Offices' MP column and seat candidates' offices | Follow-up 25 |

## Follow-ups (not fixed here)

1. **Actions still reload the state (about 4 s in 2034).** Make `load_state` proportional to what changes, or have actions answer from their own state. The cost is in reading 10,000 people's reveal records (`state_io._reveal`).
2. **Short tables stay raw** (decision 5): payroll, P&L, balance sheet, ageing, capital accounts, agreement terms, founder's accounts. They could take `DataTable`'s look without sorting.
3. **An Overview "why did cash move" panel:** fees, collections and costs side by side.
4. **Targets beside numbers** (good, watch, bad), as Finance's notes do in words.
5. **Month-on-month changes** on the main tiles.
6. **Inbox filters** (unread, needs an answer, by area) and grouping by month.
7. **A shared Tile component** for the KPI tiles that Overview, Finance and Partnership each build.
8. **Practices fetches the full people list** to fill one select; a slim endpoint would do.
9. **History's timeline and Matters' All filter are unbounded.** Page them if a 60-year mode ever arrives.
10. **A firm summary row on the Overview** (playtest A-3): lawyers, revenue, PEP, the revolver and lockup together.
11. **Energy costs on every button** (A-5), from the balance's costs.
12. **The Person screen's working picture** (A-7): morale, pay, current matters and hours.
13. **Staffing refusals in the player's words** (A-9): names, and each person's hours left on the card before the player tries.
14. **Why an RFP was lost** (A-10): one line from what the client saw.
15. **Confirm Partnership's Counter and Call capital** (A-11, A-12) with their terms and the vote to come.
16. **Link the covenant forecast to the capital table** (A-14).
17. **New Game's seed field and Client's Introduce form** (A-18, A-19).
18. **The tutorial panel's placement** (A-20).
19. **Holiday and major events** (A-21): which events Holiday answers, a design decision.
20. **Template grammar** (A-23, A-24): plurals and the Org's rate wording, with a golden regeneration.
21. **The managing-partner election in Needs you now** a month ahead, with the whip and the motion (B-2).
22. **The Holiday's stop links to the screen that resolves it** (B-3), as inbox items now do.
23. **Smaller screen fixes from session B** (B-5 to B-9): one screen for approaches, an insurance renewal warning, the vote's practice need and tally, Practices' clipped badge, Finance's January label.
24. **The route to each organisation stage** on Org and Automation (C-1).
25. **Offices: a preview and confirmation before signing a lease**, the chosen presence and licence time, refused instructions per office, the office of each seat candidate (C-2, C-4, C-8).
26. **A falling-headcount warning** (C-3): add lawyers to the monthly snapshot, then compare with a year ago.

## Load times, measured honestly (2026-12-21)

The brief's decision 22 has the details. Loaded now means the screen's own heading leads the main panel, no API request is in flight and no loading text or spinner is left, and that still holds 50 ms later. Each check is stamped when the page has answered it.

The readings below are from this reference machine, on Vite's dev server, with `m30c.spec.ts` run alone:
- **Shipped measure:** the first version of the e2e, three runs, one open each.
- **Honest, before:** the corrected measure on `main`'s screens, three runs, one open each. Inbox here still includes the landing Overview's last requests.
- **Honest, after:** this fix's screens, six jobs, each reading the fastest of three opens.

The gate is relative to Capital. With Capital at 121 ms on this machine (the median of five jobs on PT-M30b's save), each screen may take 8.26 times Capital's reading in the same run, which is 1,000 ms here. The table's readings are from before PT-M30b's merge; the jobs after it read within the same ranges (largest: Org 653 ms).

| Screen | Shipped measure (ms) | Honest, before (ms) | Honest, after (ms) |
| --- | --- | --- | --- |
| Inbox | 77-147 | 689-1,055 | 274-493 (median 347) |
| People | 95-526 | 667-774 | 345-568 (median 402) |
| Alumni | 118-319 | 423-569 | 160-307 (median 252) |
| Matters | 86-95 | 412-1,028 | 330-571 (median 356) |
| Trials | 83-161 | 130-183 | 106-147 (median 130) |
| Clients | 75-97 | 252-348 | 148-217 (median 178) |
| Practices | 149-372 | 324-373 | 175-243 (median 212) |
| Recruitment | 88-435 | 502-620 | 283-419 (median 348) |
| Org | 104-537 | 665-699 | 386-544 (median 512) |
| Automation | 89-95 | 339-596 | 170-259 (median 186) |
| Technology | 85-142 | 168-178 | 105-157 (median 136) |
| Finance | 76-84 | 533-563 | 251-377 (median 322) |
| Market | 90-748 | 956-1,060 | 290-497 (median 323) |
| Rankings | 103-247 | 239-366 | 175-302 (median 252) |
| Offices | 85-92 | 3,525-4,251 | 190-276 (median 216) |
| Risk | 146-177 | 437-550 | 176-247 (median 209) |
| Capital (reference) | 76-118 | 129-178 | 107-141 (median 128) |
| Mergers | 81-83 | 314-336 | 207-292 (median 242) |
| Conversations | 78-137 | 147-201 | 102-144 (median 124) |
| Press | 71-136 | 169-236 | 93-140 (median 104) |
| Partnership | 79-86 | 639-786 | 373-543 (median 406) |
| History | 86-98 | 176-227 | 143-186 (median 150) |
| Founder | 58-197 | 300-371 | 158-305 (median 206) |
| Family | 82-106 | 103-165 | 70-106 (median 87) |
| Glossary | 81-99 | 115-159 | 85-155 (median 98) |
| Overview | 70-84 | 195-231 | 154-193 (median 178) |
| Person | 154-176 | 152-223 | 111-175 (median 130) |
| Matter | 99-404 | 349-763 | 274-401 (median 368) |
| Client | 67-84 | 225-279 | 122-204 (median 196) |
| Rival | 109-196 | 300-391 | 134-228 (median 161) |

The fixes:
- **Offices:** a lawyer row's admission and move choices open on request. Before, each row mounted two comboboxes, and then 8,260 native options.
- **Market:** the pitch form opens on request, so opening the screen no longer reads the people list.
- **Comboboxes app-wide:** a dropdown mounts when it opens.
- **Inbox:** cards are memoised, so the refetch redraws only cards that changed.

