# PT-M30f: Playtest fixes, screens

**Goal:** fix the screen findings of the automated playtest that PT-M30c merged before seeing: issue #70 ("Playtest findings for PT-M30c") and the report's A-, B-, C- and D- rows (`docs/playtest/2026-12-automated.md`). The report scored first-hour clarity 2, Overview and Inbox 2, mergers 2 and delegation 1. This lane changes screens, help text and read-only API fields only.

**Depends on:** `pt-m30d-done` · **Lane:** F, beside PT-M30e (alone in the simulation). Change nothing in `ptk/sim/`, no balance keys, no golden snapshots; new API fields are read-only and expose no hidden value. Engine findings (P-1 to P-7, the engine side of delegation, capacity levers, crisis news) are PT-M30e's. Does not write to `Reece77/sim-core`.

## The work list, worst first

1. **What needs me (A-1, A-4, C-3):** Overview's "What next" flags cash at zero, a matter on the brink, starved matters and a shrinking office; month 1 shows the founding tasks; Overview shows lawyers, revenue, PEP and the revolver (A-3).
2. **The ending (D-1):** a real end-of-campaign screen in January 2035 with the firm's story and score, not a disabled button.
3. **Mergers (D-2):** the target list and the form agree; terms are shown before a vote; the vote forecast is a believable range.
4. **Partnership (A-11, A-12, B-1, B-2):** a labelled counter with its effect shown; capital calls say a vote follows; a managing-partner election is announced in advance and its result is correct on screen.
5. **Delegation's screens (C-1, D-3):** Automation and Org show what each stage needs and why a pick is refused (PT-M30e fixes the engine side).
6. **Opening an office (C-2):** a confirmation with its cost, people and presence type before it happens.
7. **Inbox (B-3, A-21, A-22):** each item links to where it is answered; items stop showing as new once read; the Holiday doesn't answer major events itself without saying so.
8. **Text (A-15 and the Text score's examples):** no raw keys (corporate_ma, modified_lockstep, "Admission bp 5001"), no broken templates, plural and number agreement.
9. **The rest of issue #70** in severity order; close the issue when every item is fixed or listed as a follow-up.

## Acceptance criteria

- [ ] Every Major screen finding (A-1, A-2, B-1, B-2, B-3, C-1, C-2, C-3, D-1, D-2, D-3) is fixed or handed to PT-M30e with a reason, each with an e2e or component test.
- [ ] A test fails on any raw key or unfilled template placeholder in the text a screen shows.
- [ ] No simulation result moves (golden snapshots and the state cache unchanged); no hidden value reaches the API.
- [ ] Issue #70 is closed with a line per item.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30f-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
