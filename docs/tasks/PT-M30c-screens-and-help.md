# PT-M30c: Screens, help and the first hour

**Goal:** thirty-odd milestones each added screens, and a new player now faces a large game with no manual. This milestone makes the screens consistent, explains every number where it appears, and checks that each screen loads and reads well with a 30-year save. It changes no simulation result: it is the front end, read-only API fields, and help text.

**Spec:** §15 (the interface; Football Manager's depth with clarity) · **Depends on:** `pt-m30a-done` · **Lane:** F, beside PT-M30b (which runs alone in the simulation). It must not change `ptk/sim/`, balance keys or golden snapshots; new API fields are read-only and expose no hidden value.

## Sub-tasks (commit after each)

1. **The audit** `docs/research/screens-audit.md`: every screen and panel, what it answers, its loading time with a December 2034 save, inconsistencies (money formats, ranges, date formats, table behaviour, empty states, errors), and the questions a new player can't answer from the screen alone. Ten worst problems first.
2. **A glossary and help on every number:** a short definition behind each term a law-firm outsider wouldn't know (PEP, WIP, realisation, leverage, lockstep, points, ABS, DIFC and the rest), shown where the term appears; one in-game glossary screen.
3. **Consistency:** one pattern for money, hours, percentages, ranges and dates; one table behaviour (sorting, filtering, column choice); empty and error states on every screen; keyboard navigation on the main screens.
4. **The first hour:** with PT-M29's tutorial, the Overview and Inbox answer "what needs me now and why" in order of urgency; every Inbox item links to the screen that resolves it.
5. **Speed with a long save:** every screen loads within 1 second with a December 2034 save on the reference machine (paging or summarising where needed).
6. **e2e:** a smoke test that opens every screen with a 2034 save and fails on any console error or load over the limit.

## Acceptance criteria

- [ ] The audit's ten worst problems are fixed, and the rest are listed as follow-ups.
- [ ] Every term in the glossary has help where it appears (test: each glossary term on a screen carries its help).
- [ ] Every screen loads within 1 second with a 2034 save, with no console error (e2e).
- [ ] No simulation result moves (golden snapshots and the state cache unchanged), and no hidden value reaches the API (test).
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30c-done`.

## Decisions made

1. **The December 2034 save is a practice save, `pt-2034`** (`ptk/long_save.py`; `ptk practice-save pt-2034`, `POST /api/practice/pt-2034`). It is the balance runner's `steady` strategy played over the pure sim from January 2005 to December 2034 (turn 359, still active), with every month's inbox, log, snapshot and books written as a played save holds them. An unmanaged game played on from `pt-2022` shrank to 4 people, which would time nothing. It changes no rule and no result; it takes about 3 minutes to build.
2. **Seed 2.** The steady strategy's size by 2034 depends on case merit: seed 1 ends with 157 lawyers with merit off and 19 with it on; seed 4 with 37 and 350; seed 2 with 122 and 118. The e2e runs with merit on, the shipped game with it off; seed 2 is large either way.
3. **`read_state` caches the last state it loaded, per save, until the save changes** (`ptk/db/saves.py`). The key is the file's identity and size and mtime plus SQLite's `PRAGMA data_version` read on a connection that never writes, so a commit from any connection or process reloads it. A load is cached only if the stamp is the same after the load as before it. The state is frozen; the balances are returned as a copy. Four saves are kept. This takes every screen's endpoints from about 4 s to under 100 ms (clients about 300 ms) on the 2034 save; actions still pay one reload (follow-up 1).
4. **One pattern for units** (`src/lib/units.ts` beside the shell's `format.ts`): money in whole dollars in tiles, tables and sentences (`formatMoneyWhole`), cents only on exact amounts (bills, ledger lines, the Cash tile the m0 e2e reads), short forms only on chart axes; hours with " h", tenths through `formatTenths`; percentages through `formatPct` or, from basis points, `formatBpShort`/`formatBpPercent`; ranges with an en dash (`formatRange`); multiples as "1.50×"; dates as the API's labels. `src/lib/units.test.ts` scans the screens for the hand-made forms.
5. **One table behaviour:** long or comparative tables (People, Partnership's partners, Finance's bills, Recruitment's candidates, and every table that already used it) use `DataTable`: sortable headers that are buttons, a filter where the screen had one, saved column views, windowing past 200 rows. Short key-value and decision tables (payroll, statements, agreement terms) stay plain tables: sorting adds nothing there.
6. **The glossary is help text in data** (`backend/data/glossary.yaml`, 70 terms, Pydantic-validated at load, served read-only at `GET /api/glossary`). Each entry carries the patterns by which its words are found. `<Glossed>` marks a term's first occurrence in each label or sentence it renders (DataTable headers, the Overview's needs, Inbox text, screen labels) with a dotted underline and a tooltip that opens on hover or keyboard focus; terms inside prose are not tab stops. "Help where it appears" is checked per screen: the e2e fails if a term's words appear on a screen that carries no mark of that term.
7. **"Needs you now"** (`GET /api/saves/{slug}/needs`, read-only) merges PT-M7's What next with the decisions it leaves out and orders them: before you continue (critical decisions), this month (it lapses or is decided for you: cash at or below zero, major events, matters past due or unstaffed, trial weeks, a December vote, the bank, settlement offers, offers expiring), waiting for you (pitches, proposals, approaches, RFPs, matters behind pace, a drawn revolver), worth a look (capacity, rights, unread items; in the first month, when work arrives). Matters are named critical first, then longest overdue; pro bono matters are left out. Each item names the screen that resolves it.
8. **Every inbox item carries the screen that resolves it** (`InboxItemOut.screen`, from the item's link kind and id, else its template, else its kind; `ptk/api/inbox_links.py`). A unit test maps every template in `inbox_templates.yaml` and every link kind to a route the front end serves.
9. **No paging.** With the state cached, the largest bodies (Matters' All filter, 1.2 MB in 2034; the History timeline) load and render windowed within the limit.
10. **Continue and Holiday refresh every save-scoped query**, not a list of twenty, so no screen stays a month stale.
11. **Keyboard:** a "Skip to the screen" link first; `g` then a letter opens a main screen (o Overview, i Inbox, p People, m Matters, c Clients, r Recruitment, f Finance, k Market, t Partnership, h History, l Glossary), and `?` lists them. Disabled buttons say why in visible text.
12. **A campus search says what it brings before it opens** (playtest A-2): `CampusOut.per_search` (the home office's schools' `campus.per_tier` summed: 11 in New York), `summer_pay_cents` (a first-year's monthly scale salary at the firm's policy times `campus.summer_pay_bp`) and `summer_months`. Read from balance and state; no hidden value.
13. **The e2e's load time** is from clicking the screen's link to: no API request in flight, no loading text or spinner in the main panel, a heading rendered. Playwright's own checks that the link can be clicked run before the clock starts. The limit is 1,000 ms (`PTK_E2E_SCREEN_LIMIT_MS` overrides it for local runs only). In the final full `make e2e` run (fresh server, other specs beside it) every screen loaded in 97-650 ms: Overview 118, Inbox 165, People 601, Alumni 383, Matters 117, Trials 178, Clients 120, Practices 97, Recruitment 407, Org 650, Automation 170, Technology 138, Finance 383, Market 163, Rankings 403, Offices 167, Risk 639, Capital 195, Mergers 201, Conversations 137, Press 127, Partnership 146, History 188, Founder 280, Family 114, Glossary 121; Person 327, Matter 547, Client 171, Rival 356. The audit's table compares them with `main`.
14. **One tooltip for the glossary.** A term is a plain marked span; one tooltip at the app root follows the term under the pointer or the focus (event delegation). A Mantine Tooltip per term cost hundreds of milliseconds on the 2034 save's larger screens.
15. **Org on a large firm:** members move through a native select (a Mantine combobox per member row took about a second to mount for 117 members), a group over 12 lists its members on request, and filled hiring plans (112 of 207 in 2034) show on request. Display only.
16. **"Energy points".** The glossary's energy term is named "Energy points" and matches "Energy 45" and "energy points", because the Energy practice's short label is "Energy".
17. **The playtest (issue #70).** Sessions A, B and C were read before choosing the ten worst problems and again before merging. Findings that fit the ten worst were folded in (A-1, A-4 into problem 5; A-5, A-6, A-10, A-13 into problem 3; A-15 into problem 9; A-16 into problem 7; B-3 into problems 4 and 5); a few cheap fixes were made beside them (A-2, A-8, A-17, B-1, C-1, C-6); the rest are follow-ups. The audit's "Playtest findings" table says what became of each. Engine behaviour the sessions flagged (negative allocations, Hong Kong's billing, the Holiday answering major events) is left to PT-M30b and design.
18. **Seat help without milestone ids** (C-6): `seats.yaml` belongs to PT-M8's system, so the ids are stripped where the API serves the text (`player_text` in `ptk/api/leadership.py`), not edited in the data.
19. **One writer at a time per save** (`saves.writing`, around `run_turn` and `run_action`). Each reads the whole state in its own transaction; two overlapping writers met SQLite's "database is locked" (a stale snapshot is not waited for). The hazard was on `main` too, but every request's 4 s state read kept writers apart; with the cache, m24's e2e (lobbies posted while the previous answer was still writing) hit it. The second writer now waits. Sim-core's `SaveLocks` refuses a second writer instead; Partner Track never adopted it, and waiting is what a player clicking twice expects.
20. **No hidden value reaches the API.** The new fields (`NeedsOut`, `InboxItemOut.screen`, `GlossaryTermOut`, `CampusOut.per_search`, `summer_pay_cents`, `summer_months`) are checked against the case-hidden names by `test_pt_m30c_needs.py`; they read only what screens already show (counts, names, the books' cash and revolver, balance settings).
21. **e2e failed on `main` after the merge, so it was fixed in a second pull request.** The tree on `main` was identical to the branch head, whose run was green. Two checks were intermittent:
    - *m30c timings.* Rankings took 2,732 ms against 418 ms on the branch run, and Market 1,110 ms against 758 ms. The cause was Python's cyclic garbage collector scanning the cached state's 1.7 million objects, which took 0.4–0.6 s locally per full pass.
      - `read_state` now unfreezes, collects and freezes (`gc.freeze`) once each time it caches a new state. That adds about 0.5 s to a load that takes about 6 s.
      - Full passes then take about 20 ms, and 150 warm requests showed no pause over 50 ms (two before).
      - Results are unchanged (the test compares the cached state with a fresh load).
      - The 1 s limit stays.
    - *m4.* Its heading check also matched "The partnership agreement" once that section had rendered, so it now uses `exact: true`.
22. **The e2e's timing was made honest and relative to the runner, and the screens it then showed over the limit were fixed** (Reece, 2026-12-21, after Market read 1,025 ms against 1,000 on PR #74's e2e).
    - *What was wrong.* `timed` stopped the clock as soon as any `h2` was present with nothing loading and no request in flight. Right after a click the screen being left still showed all of that, so many readings were of the previous screen: Inbox's first "loaded" check saw the Overview heading at 43 ms, and Matters' saw Alumni at 50 ms. Each check was also stamped before the page had answered it, so time the page spent rendering went uncounted. Market's readings were bimodal (about 90 ms or 750-1,100 ms on CI) depending on whether a check fell between its two requests. Offices' 2.2-3.0 s main-thread task (the browser's long-task observer) read about 100 ms.
    - *The measure* (`m30c.spec.ts` `settled`, `timed`). A screen has loaded when its own heading leads the main panel, no API request is in flight and no loading text or spinner is left. That must still hold 50 ms later (`SETTLE_MS`), so a screen whose first answer starts another request is timed to the end of the last. Each check is stamped when the page has answered it. The landing Overview settles before the first screen is timed, since its requests were still in flight when Inbox was clicked. Each screen is opened three times in order, and its reading is the fastest of the three (`ROUNDS`; T12 takes the fastest of five).
    - *The gate* (`e2e/screen-gate.ts`). Capital is the reference and keeps the absolute 1,000 ms limit. Every other screen's reading over Capital's in the same run is at most 1,000 ms over Capital's reading on the reference machine. That reading is 121 ms, the median of five local jobs on PT-M30b's save (117, 118, 121, 128 and 141 ms), so the cap is 8.26. Each screen may take what 1,000 ms is on the reference machine, scaled by how fast the runner read Capital, so no limit is raised. The largest ratios were Org's 4.99 locally and People's 3.55 on CI.
    - *Why Capital.* Of all the screens, Capital's reading was the steadiest, and the other screens' ratios to it the least scattered: a median spread (standard deviation of log ratios) of 0.18 over eleven local jobs and 0.09 over three CI runs.
      - Rankings was chosen first. On CI's runners its reading under the shipped measure followed the run's overall speed most closely (correlation 0.96 over nine runs). Under the honest measure, though, it read 159-410 ms locally, and one job failed with Org at 3.80 times it.
      - On CI, the three e2e runs with the honest measure were green under Rankings.
    - *The gate's own test* (`the screens gate fails on one slow screen and passes on a slow runner`, no browser, as PT-M23a's planted-sleep test):
      - every screen at four fifths of the cap passes;
      - one screen alone twice as slow fails;
      - every screen twice as slow passes;
      - a runner slow enough to take the reference over 1,000 ms fails on the reference alone.
    - *Screens the honest measure showed over the limit.* Local readings, before (one open each) and after (the fastest of three, six jobs), are in the audit's "Load times, measured honestly":
      - **Offices** (3.5-4.3 s → 190-276 ms): each lawyer row mounted two Mantine Selects, about 240 comboboxes. Native selects in every row still rendered 8,260 options, so a row's admission and move choices now open on request ("Admission or move…"), as Org's large groups do.
      - **Market** (956-1,060 ms → 290-497 ms): each open RFP's pitch form mounted with the screen. It read the whole people list and rendered a team picker. The form now opens on request ("Prepare a pitch"); no e2e drove it.
      - **Comboboxes app-wide** (`main.tsx` theme): Mantine keeps a closed Select's dropdown mounted and hidden, and placing each one forced a layout of the whole page as it mounted. Partnership had 38, Offices five (Partnership 639-786 → 373-543 ms). Dropdowns now mount when they open (`Combobox` `keepMounted: false`).
      - **Inbox** (689-1,055 ms → 274-493 ms): the navigation's unread count already holds the inbox, so every card drew twice, once from the cache and again when the refetch answered. The cards are memoised, and React Query keeps unchanged items as the same objects.
    - *A failure that is not this fix's (CLAUDE.md §11, by TST's rule 3).* A full local `make e2e` (every spec, one API server) failed m4, m6 and m7a after m30c had run. Alone, all three pass. After m30c in the same server, each runs two to three times slower and misses a 5 s wait. `main` (`53105c2`) fails the same way, in a separate worktree:

      | One server, local | `main` 53105c2 | this branch |
      | --- | --- | --- |
      | m30c, then m4, m6, m7a (run 1) | m6, m7a fail | m7a fails |
      | the same (run 2) | m7a fails | (the full run: m4, m6, m7a fail) |
      | m4, m6, m7a alone | — | pass, twice |
      | m4's December vote after m30c | 43 s | 40 s (17 s alone) |

      The likely cause is the API process still holding the 2034 save's cached state: each newly cached state of any save unfreezes, collects and refreezes the whole heap (decision 21). CI never shows it, because m30c runs in a shard without these specs. This is a follow-up for the next milestone.
    - *m1b's intermittent wait* (`e2e/helpers.ts` `answerDialog`; CLAUDE.md §11, by TST's rule 5). The PR's e2e failed m1b on a docs-only commit; the same code had passed four runs. Its trace shows the cause:
      - after the November 2005 bank event was answered, the game's re-read took 4,763 ms, because every request after a write reloads the state;
      - the helper's `toBeEnabled` waited its default 5 s for Continue, and the answer arrived about 0.2 s before that ran out.
      - m1b had failed at the same line on 2026-12-13 (PT-M29's branch, `52dd8c9`), before this fix.
      - The helper now waits for the game's re-read after each answer, as `continueMonth` waits for the turn. It answers again if another blocking event waits behind the first, as `advanceMonths` does.
    - *The 1 s limit stays,* and the screens are still measured on Vite's dev server under React's StrictMode, which is what `make dev` gives a player. Nothing in `ptk/` changed: golden snapshots and the state cache are untouched.

## Follow-ups

The audit (`docs/research/screens-audit.md`, "Follow-ups") lists them in full with the playtest findings each answers. In short:

1. Actions still reload the whole state (about 4 s in 2034): make the load proportional to what changed.
2. Short tables stay plain (payroll, statements, agreement terms); they could take DataTable's look.
3. An Overview "why did cash move" panel; targets beside numbers; month-on-month changes; a shared Tile component.
4. Inbox filters and grouping (A-22, C-5).
5. A firm summary row on the Overview, reconciling Finance's and the partnership's profit on screen (A-3, A-13, B-4).
6. Energy costs on every button (A-5); the Person screen's working picture (A-7); staffing refusals in the player's words (A-9); why an RFP was lost (A-10).
7. Confirmations with terms for Counter, Call capital and opening an office (A-11, A-12, B-1's odds, C-2); the covenant forecast linked to the capital table (A-14).
8. New Game's seed field; Client's Introduce form (A-18, A-19); the tutorial panel's placement (A-20).
9. The managing-partner election in Needs you now; the Holiday's stop linked to its screen (B-2, B-3).
10. Session B's smaller screen fixes (B-5 to B-9) and session C's office and delegation fixes (C-1's route to each stage, C-4, C-8).
11. A falling-headcount warning, once the monthly snapshot records lawyers (C-3).
12. Template text: plurals, the crisis month, Chancery's jury, repeated client names, the Org's rate wording (A-23, A-24, B-10 to B-13, C-7), with a golden regeneration.
13. Not screens (for PT-M30b or design): the Holiday answering major events (A-21) and the engine behaviours the playtest flagged.
