# PT-M30g: The London 2010 start

**Goal:** the second 2010 start that PT-M29 deferred. A firm founded in London in January 2010 keeps sterling books, reports in sterling, is ranked and judged in London's market, and draws its intake there, while the world and rivals stay as a 2005 game would show them in 2010. It needs one frame change PT-M29 named: a firm's home region apart from the game's reporting region.

**Source:** PT-M29's "Follow-ups" item 1 (hooks E2.2, 8-13) and "Decisions made" 3 · **ADRs:** PT-0021 (currencies), PT-0022 (jurisdictions), PT-0030 (starts after 2005; amend it) · **Depends on:** `pt-m30f-done` · **Lane:** runs alone in the simulation; PT-M30h (the second automated playtest, documents only) may run beside it. Does not write to `Reece77/sim-core`. RNG ids 380-389.

## Sub-tasks (commit after each)

1. **Frame check:** confirm PT-M29's hook list (a home region apart from the reporting region; sterling books and reports; London's rankings, reputation and intake for a home firm) against current `main`, and list anything else missing.
2. **A firm's home region:** a firm carries a home region and a reporting currency; with the defaults, a US firm is unchanged (golden snapshots and the US-only fixture unchanged).
3. **The London 2010 start:** founding capital, the founders' book, the bank's facility in sterling, England and Wales's rules (PT-M11), London's rankings and press.
4. **The City challenger challenge:** PT-M29's draft goal and limits.
5. **Screens and e2e:** choose the start on New Game; every money figure in sterling for the London firm; e2e: start London 2010 and reach December 2010.

## Acceptance criteria

- [ ] A US firm's results are unchanged (golden snapshots, the state cache and the US-only fixture unchanged by the hooks alone).
- [ ] The London firm's books and reports are in sterling, and its consolidation is correct (PT-M19's property tests extended to a sterling home).
- [ ] The start survives its first three years on standard difficulty on 80-95% of seeds 1-40 (printed and gated, as PT-M29's starts).
- [ ] T1-T26 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30g-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
