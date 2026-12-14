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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
