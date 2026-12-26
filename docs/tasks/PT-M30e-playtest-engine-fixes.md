# PT-M30e: Playtest fixes, engine and economy

**Goal:** fix what the automated playtest (PT-M30d, `docs/playtest/2026-12-automated.md`) found broken in the simulation, before PT-M30b tunes balance on top of it. Its first finding drowned out every other system: partners leave whatever the player does. Several others are plain bugs or missing levers. Balancing on these mechanics would be wasted, so this runs first.

**Source:** the report's "Balance and engine behaviour" (P-1 to P-7), "New design items" (N-1 to N-3) and the engine parts of C-1, D-3 and B-4 · **Rules:** CLAUDE.md §12 · **Depends on:** `pt-m30d-done` · **Lane:** runs alone in the simulation; PT-M30f (screens) may run beside it. Bug fixes and missing mechanics only; balance keys stay PT-M32's. Does not write to `Reece77/sim-core`.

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

- [x] Each fixed finding has a test that fails before the fix, including the replay of its save and month where it can be replayed.
- [x] A fair counter keeps a partner on most seeds, and a lowball rival offer usually fails (printed on seeds 1-40); T25's partner bands and the heeded-exodus guard hold, or the session brings the table.
- [x] Delegated firms keep their size: steady-automated stays within PT-M9's guard on seeds 1-40.
- [x] `pt-2008` is rebuilt if it was wrong; Finance and Partnership show one profit with its parts explained.
- [x] T1-T26 re-read on seeds 1-40; no new miss beyond CLAUDE.md §12's rules; golden snapshots regenerated once with the reasons.
- [x] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30e-done`.

The last box is checked on the head commit of PR #78, which merges only once all of those runs are green on it.

## Decisions made

1. **Replays on `main` at `00813d9` (PT-M30b merged).** Every finding still reproduced; none was fixed by PT-M30b.

   | Finding | On `main` | After |
   |---|---|---|
   | P-1 a lowball (25% of a $1.35M lateral's pay), seeds 1-40 | likelier to stay on 0/40, mean chance 0.02 | 40/40, 1.00 |
   | P-1 130% of pay, countered at a match with a two-year guarantee | 0/40, 0.10 | 40/40, 0.80 |
   | P-1 the same offer, not countered | 0/40, 0.02 | 6/40, 0.38 |
   | P-4 `pt-2008`'s last twelve months of fees, June 2008 | $5.7M for 60 lawyers | $52.8M for 59 lawyers |
   | P-5 the twelve months to December 2009 against June 2008 | five times higher | about 29% lower |

2. **P-1's cause was what the firm was seen to pay, not flight's keys.** A partner's comparison pay was last December's allocation alone. A lateral who joined in November had two months' share, and in a year whose profit was still in unpaid bills every partner had almost nothing, so any offer beat it. The pay is now the best of a full year's rate of the last allocation, the budget, the guarantee and the firm's expected share (`Partner.expected_cents`, `partnership.flight.firm_comp_cents`). No flight key changed.
3. **P-3's cause was intake.** Every matter a client awarded was opened, however few people the office had: in the `asia` strategy four Hong Kong lawyers held 155 open matters, most with an hour a month on them, and billed their agreed fees. An office abroad now turns new matters away once its open ones need 1.5 times its people's hours (`capacity.office_load`, a new key; the refusals reach the inbox). A first fix paid agreed fees only as work was done; it hid the cause and cost the heeded-exodus guard (9 of 40 dissolved against 2) and the asia strategy (alive in December 2025 on 16 of 40), so it was removed.
4. **P-4 and P-5: the save was built wrongly.** Practice saves placed a grown firm in June 2008 with no history of matters or bills, so "2009 beating 2008" was the books filling up. Practice saves now play 24 months before they are handed over (`ptk.practice.SETTLED_MONTHS`). The crisis itself did reach fees.
5. **B-4: one profit.** Finance and Partnership both show the profit and loss account's profit and the same split of it (`FirmPartnership.last_split`): growth in unpaid work, the agreement's retention, leavers' shares, and what the partners shared. The basis of the allocation (cash) is unchanged.
6. **P-6.** On a matter that is critical or behind its plan, default staffing keeps the lead and the people already on it and gives them their hours first.
7. **P-7.** Nobody resigns in the month they join.
8. **P-2, C-1 and D-3, delegation.**
   - The cause of the withering: a hiring plan's owner had to lead a unit, so every plan by a chief human resources officer was refused without a word. The owner of the hiring area may now own plans, refusals are noted in the owner's record, and people who left other than by lay-off are replaced once utilisation is above the guardrail `replace_bp`.
   - A delegated area passes to the best eligible successor on the same terms when its owner leaves. With nobody eligible it waits and is given to the seat's next holder; the player is told either way.
   - From stage 2 an equity partner may run **pricing**, whose seat opens at stage 3 (`acting: true` on the area). Lateral partners stay the player's until the executive committee opens: delegated from stage 2 they cut steady-automated's 2015 revenue from $78.3M to $45.9M (seeds 1-40), since the delegate hires for fewer practices and waits for more cash than a small firm holds. Stage 3 is reachable without it: 15 of 40 automated firms reach it by January 2016.
   - Two crashes found on the way: a delegated write-down, and the knowledge area's technology actions, each ended the month with an error.
9. **N-1, the levers.** Lay-offs (which now also cost reputation), short time (hours and pay below partner, down to 60%) and one deferral of a signed class, up to 12 months with a stipend of 40% of salary. Costs are in the new `capacity:` section of `balance.yaml`; energy costs are under `energy`. Rivals are unchanged. The delegates do not use these levers: they stay the player's.
10. **N-2, news.** Four dated items in `macro_history.yaml` (`news:`): August 2007, September 2008, May 2010, June 2016. Each is a headline and one event, queued by the engine. They move no index: the macro history already carries the effect.
11. **An expectation changed on purpose.** `test_an_owner_who_leaves_hands_the_area_back` asserted the behaviour D-3 reports as the defect; two tests of the successor and the waiting area replace it.

12. **Guards on seeds 1-40, this branch (`8fe9b2b`) against `main` (nightly 50711778471):**

   | Guard | `main` | Branch | Limit |
   |---|---|---|---|
   | Exodus with the warnings heeded (`test_the_exodus_spiral`), dissolved | passes | 2/40 | 4/40 |
   | Steady-automated against steady, 2015 revenue / PEP | within 20% | +6.8% / -8.8% | 20% either way |
   | London profitable 2014-2015 | 29/40 | 36/40 | 28/40 |
   | Asia alive in December 2025 / first office profitable in its fifth year | 34 / 35 | 36 / 28 | 30 / 24 |
   | Europe, the same two | 37 / 24 | 40 / 28 | 30 / 24 |
   | Gulf, the same two | 36 / 32 | 39 / 34 | 30 / 24 |
   | T13, partners lost after a merger | 18.7% | 19.4% | 10-20% |

   Asia's fifth-year profit falls because `main`'s came from billing work nobody did (decision 3).
13. **Target rows, seeds 1-40 (nightly 51900374388 against 50711778471).** T3.lawyers 85.5 (78.0), T5.standard 5.0% (5.0%), T9.heeded 5/40 (6/40), T25's partner rows 78.2% / 2.3% / 9.0% (78.2% / 2.3% / 8.7%): no worse than `main`. **Six rows read worse than `main` and past their band or bound. Reece approved recording them (2026-12-26; CLAUDE.md §12 rule 4) as known misses owned by PT-M32, each bounded at this reading; no band or measure has changed:**

   | Row | Band or bound | `main` | Branch |
   |---|---|---|---|
   | T4.steady, 2015 PEP | bound $1.415M | $1.41M | $1.44M |
   | T8.corporate, 2009 against 2008 | -30% to -10% | -12.0% | -9.9% |
   | T17, steady best at year 30 | bound 25/40 | 25/40 | 26/40 |
   | PT-M26.cash, funded against mass-torts (lower is smoother) | funded lower | 0.72 / 0.72 | 0.81 / 0.74 |
   | PT-M26.cases, funded against mass-torts | bound: a tie | 8 / 8 | 8 / 8 as printed; behind by half a case (medians print rounded) |
   | T24.return, funders' return | 50-100% | 92% (7 deals) | 107% (6 deals) |

   **What was tried.** Each change switched off in turn, T4 on steady to 2015 and T8 on steady, pyramid, lateral-rocket and full-service to 2009, seeds 1-40 (medians of firms still alive, so T4 differs a little from the nightly's):

   | Engine | T4 | T8 |
   |---|---|---|
   | `main` | $1.41M | -10.7% |
   | this branch | $1.46M | -7.8% |
   | without the retention fix (P-1) | $1.47M | -8.5% |
   | without the staffing fix (P-6) | $1.43M | -4.2% |
   | without the lay-off reputation cost (N-1) | $1.43M | -7.6% |
   | without the joining-month rule (P-7) | $1.34M | -7.6% |
   | without the news events (N-2) | $1.56M | -7.4% |

   No one change accounts for either row. T4 moves by up to $0.1M whichever change is removed, the news items included, though they carry no effect on demand; its $0.03M gap is inside that. T8 is shallower than `main` in every variant, so it may be a real shift; no key of this milestone brings it back. T17, PT-M26 and T24 were not split by change.
14. **The practice saves' staged content.** `pt-risk` stages two new claims on clients with none, since a settled firm has claims of its own. Two e2e specs follow the settled `pt-2008` and `pt-brussels`: Eversheds now opens talks, and the first New York partner has no free hours.
15. **B-4 beside PT-M30f.** Both milestones built a reconciliation of the two profits. Finance shows this one, as Partnership does; PT-M30f's shows only on saves from before it.

16. **The Org screen's plans, 50 at a time.** Seed 2's 2034 firm is about three times larger with retention fixed and has 319 paused hiring plans (89 on `main`). Rendering them all took Org past PT-M30c's speed gate (ratio 8.74 against 8.26). Active plans come first, then the newest; the gate is unchanged.

17. **A click's cost, in the database layer.** Larger firms and settled practice saves took single clicks past the e2e's 5-second waits (`m14` and two `m30f` tests on CI; `m6`, `m7a`, `m8` and `m9` behind the 2034 saves locally, on `main` too). Two causes, fixed with no change to any result or wait:
   - each new state made the garbage collector rescan every cached save; it now scans only what is new, with a full pass once the frozen objects have grown by half (0.7 s a write to 0.12 s beside a 2034 save);
   - `write_billing` and `write_people` looked their rows up one at a time; `core.preload` reads them together (a click on `pt-2022`, 2.9 s to 1.7 s).

## Follow-ups

- **Home offices still take every matter they are awarded**, and agreed fees are billed in full on matters nobody works. The intake limit covers offices abroad, where the playtest found it; for PT-M32, since a home limit moves every strategy.
- **A wave of associate resignations under delegation:** in the 2008 replay 31 associates resigned in 2013 at steady morale (57 to 78 lawyers by late 2011, 41 by May 2014). Not explained; for PT-M32.
- **Reopening a long save after a restart is slow** (inherited): a screen's requests each load the uncached save, and together they queue. Eight at once on the 2034 save take 166 s here and 103 s on `main`; one load alone takes 9 s and 6 s. One load per save at a time in `db.saves.read_state` would fix it.
- **A delegate interviews for one hiring plan at a time**, so a large firm replaces a wave of leavers slowly.
- **A lost malpractice claim can take a year's profit** ($21.3M in the 2008 replay). By design; PT-M32 may want the insurance cover looked at.
- **The bots don't use short time or deferral**, so the balance runs say nothing about their prices.

