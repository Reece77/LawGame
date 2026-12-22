# PT-M30e: Playtest fixes, engine and economy

**Goal:** fix what the automated playtest (PT-M30d, `docs/playtest/2026-12-automated.md`) found broken in the simulation, before PT-M30b tunes balance on top of it. Its first finding drowned out every other system: partners leave whatever the player does. Several others are plain bugs or missing levers. Balancing on these mechanics would be wasted, so this runs first.

**Source:** the report's "Balance and engine behaviour" (P-1 to P-7), "New design items" (N-1 to N-3) and the engine parts of C-1, D-3 and B-4 · **Rules:** CLAUDE.md §12 · **Depends on:** `pt-m30d-done` · **Lane:** runs alone in the simulation; PT-M30f (screens) may run beside it. PT-M30b waits for `pt-m30e-done`. Owns every system the earlier milestones passed on (it is the balance milestone's predecessor in the queue, so it takes those systems for this work). Does not write to `Reece77/sim-core`.

**Note (product manager, 2026-12-21):** PT-M30b merged before this milestone started (PR #75). It switched on case merit, keep-back and delegated conversations, and retuned partner flight (`partnership.flight.contagion` 3.0 to 2.0, `cap_bp` 1500 to 900). Replay every finding on current `main` first; a finding that no longer reproduces is recorded as fixed by PT-M30b, with the replay. Balance keys are PT-M32's from here (CLAUDE.md §12 rule 6): a fix here is a bug fix or a missing mechanic, not retuning.

## The work list (each replayed from the report's save and month first)

1. **P-1, partner retention.** Rivals' offers of 20-30% of a partner's pay win (Caleb Cook: $268k against $1.35M); every approach reads "likely to go"; counters kept 0 of 8 in 2009 and none in 2023's wave. Find the cause in PT-M4's flight, PT-M5's approaches and the counter's effect, and fix it so that a fair counter usually keeps a partner and a lowball offer usually fails. Departure rates must still hold T25's partner bands and the heeded-exodus guard.
2. **P-3, one Hong Kong lawyer bills $40.2M a year** (realisation 264%). A bug in the region's rates, intake or billing: fix it, with a test that caps realisation and revenue per lawyer at believable levels.
3. **P-4 and P-5, the money in `pt-2008` and the crisis.** 2007 fees of $3.28M for 60 lawyers, an equity partner projected at $9,582, a January 2009 allocation of −$3.95M after a +$4.21M P&L, and 2009 beating 2008. Check whether the practice save is built wrongly or the crisis doesn't reach fees; fix the cause, and make Finance's and Partnership's profit measures agree (B-4).
4. **P-6, default staffing.** On a critical, overdue matter it drops the most familiar lawyers and sets the lead to 1 hour. Fix it so default staffing keeps familiar people on a matter that is behind.
5. **P-7, a lateral accepted and resigned in the same month,** and the $31,000 fee was still charged. Fix it, with a test.
6. **P-2, C-1 and D-3, delegation.** Under delegation the firm withers (New York 57 to 4 lawyers by 2017; 114 to 6 by 2030); "Give" silently reverts in 8 of 12 areas; the executive committee opens at stage 3 with no route there. Fix the engine side: delegated hiring replaces leavers, a delegated area stays delegated, and the route to stage 3 is reachable in normal play.
7. **N-1, capacity levers in a downturn.** The player gets the levers rivals have: lay-offs, cutting hours and deferring the incoming class, with their costs to morale and reputation.
8. **N-2, crisis news.** Lehman, the credit crunch, the euro crisis and the Brexit vote appear as headlines and events, from the macro history already in the game.

## Acceptance criteria

- [ ] Each fixed finding has a test that fails before the fix, including the replay of its save and month where it can be replayed.
- [ ] A fair counter keeps a partner on most seeds, and a lowball rival offer usually fails (printed on seeds 1-40); T25's partner bands and the heeded-exodus guard hold, or the session brings the table.
- [ ] Delegated firms keep their size: steady-automated stays within PT-M9's guard on seeds 1-40.
- [ ] `pt-2008` is rebuilt if it was wrong; Finance and Partnership show one profit with its parts explained.
- [ ] T1-T26 re-read on seeds 1-40; no new miss beyond CLAUDE.md §12's rules; golden snapshots regenerated once with the reasons.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30e-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
