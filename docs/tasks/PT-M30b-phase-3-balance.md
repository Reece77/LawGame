# PT-M30b: Phase 3 balance, switch on and pay down

**Goal:** the game's systems all switched on together, and the balance debt paid down. Phase 3 built three systems whose effect is still off or untuned (case merit, in-house keep-back, delegated conversations), and 17 known-miss rows now name PT-M30b as their owner, some carried since v2. This milestone switches the systems on, tunes the game with everything in place, and closes each row or brings it to Reece with the evidence. A row that has survived three balance passes is either a bug, a missing mechanic or a wrong band, and the session must say which.

**Outline:** `docs/v3-outline.md` (phase 3b) · **Rules:** CLAUDE.md §12 · **Depends on:** `pt-m30e-done` (the playtest's engine fixes; balance is tuned on the fixed mechanics) · **Lane:** runs alone in the simulation; PT-M30c (screens and help, no simulation changes) may run beside it. Owns every system and key passed on under §12 rule 6. Writes to `Reece77/sim-core` only if unavoidable, and then stops and asks first.

## The work list

Sources: PT-M27 to PT-M30a's "Decisions made" and "Follow-ups", and `known_misses.py`.

1. **Switch on case merit** (`cases.enabled: true`; PT-M30a decision 8's table is the starting point): retune T26, T24 and the seven guards together. Funders accept too many cases (T26.accept 26.7% against 2-10%) and nearly all they fund recover (99% against 89-94%); a noisier merit estimate and a higher acceptance floor are PT-M30a's suggested levers. Dismissals at the pleading stage are optional if T26.settled needs them.
2. **In-house keep-back:** try the dossier's low-end rows on 100 or more seeds first; watch steady's dissolutions (2 of 40 now, 4-5 with any rows on in PT-M27) and the heeded exodus's seed 37. Switch it on if it holds; otherwise bring the table. Switching it on re-records PT-M19's US-only fixture once (Reece's approval from PT-M27 carries over).
3. **Delegated conversations:** decide whether they are on by default in new games (PT-M28's follow-up); propose it to the product manager with readings.
4. **Growth with alumni work in place** (PT-M30): T3.lawyers, T4.steady, T17.
5. **People flows:** T6.partners, T13, and T25's partner departures (retirement 7.9% against 15-30%, another firm 79.8% against 55-75%: PT-M4's retirement age and flight, PT-M5's approaches).
6. **Phase 2's trades:** PT-M24.growth and .leavers, PT-M26.cash and .cases, T22.five_year, PT-M14.fixed_fees; capital's two follow-ups (a rates series in the share price; the listed firms' history as a sector index) if cheap.
7. **Every row's verdict.** For each of the 17 rows: closed (passes on seeds 1-40), or one of three named causes with evidence: **a bug** (fix it), **a missing mechanic** (name it; it becomes a design item), or **a band that doesn't fit the game's world** (bring the dossier evidence and the readings; changing a band is Reece's decision). No row is re-owned without a verdict.
8. **Speed:** T12 by PT-M23a's gate; January's turn printed against PT-M32's 1,000 ms target.

## Acceptance criteria

- [ ] Case merit is on, and T26 and T24 pass on seeds 1-40, or have rows Reece approved after the session brought the table.
- [ ] Keep-back is on, or its table is brought back; delegated conversations' default is decided by the product manager.
- [ ] Every one of the 17 rows has a verdict in "Decisions made". At most six rows remain, each approved by Reece with its cause.
- [ ] T1-T26 pass on seeds 1-40 apart from Reece-approved rows; no expected failure owned by PT-M30b remains.
- [ ] T12 by PT-M23a's gate; every CI workflow within 75% of its limit (PT-M27a's standard).
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30b-done`.

## Decisions made

Readings are over seeds 1-40 on the balance nightly unless named otherwise. `main` is nightly 50474382775 (b05c0f6). The branch's nightlies: #4 50585037702 (67045be), #5 50598832681 (61ee9f5), #6 50609006593 (50f96a4), #7 50683862795 (935ac71), #8 50711778471 (d8e4aed: the final keys; the head after it changes no result).

The product manager's answers (2026-12-20, "default answers"): (1) the six rows below marked approved are Reece's approved rows; (2) lowering rates for T3/T4 is tried here, and is otherwise a design item for Reece; (3) the noise-limited comparisons go to Reece as measure questions; (4) T5.standard and T9.heeded are accepted as merit-on regressions for Reece; (5) delegated conversations are on by default.

### Switched on

1. **Case merit is on** (`cases.enabled: true`), with a motion to dismiss as pleadings end (ADR PT-0032 decision 13: court cases, no judge and no side, at `cases.dismissal.bp` x 2 (1 - the claimant's true chance)). Retuned on the keys PT-M30a passed on: `cases.offers.stage_bp` pleadings 4000 → 800 and discovery 5500 → 3000; `cases.offers.client_margin_bp` 3000 → 3100; `judges.summary_judgment_bp` 1500 → 2100; `cases.dismissal.bp` 800. T26's bands hold the dispositive share at about 14% or more (settled at most 80%, trial at most 6%), and dispositive endings cut steady's litigation fees: at `dismissal.bp` 1100 pyramid was best on 26 of 40 seeds on #7 (T2's gate is 24; 18 with dismissals off, steady and pyramid to 2015, local); at 800 with SJ 2100 and client margin 3100 it reads 24 on #8. The claim rate and the flight cap did not move it (from_error 1550 and 1750: 25; cap 750: 26).
2. **In-house keep-back is on** at the dossier's low end: its rows at half their drift from 2005, `competitors.in_house` panel relief 0.5 and panel share 0.0 (ADR PT-0027 2). Seeds 1-100, steady to 2015: 6 dissolved against 5 with the rows off; seeds 1-40: 2 against 2. PT-M19's US-only fixture re-recorded (Reece's approval from PT-M27).
3. **Delegated conversations are on by default** (answer 5): `automation.areas.conversations.opt_in: false`. A 100-lawyer automated firm over 36 months, seeds 1-20: 112 conversations held, every median unchanged. ADR PT-0029 amended.

### Keys retuned with everything on (before → after)

4. `risk.claims.from_error_bp` 1070 → 1550 and the insurance market's rates x 0.84 (`insurance.yaml`): T14 1.58 on #8 (1.30 at 1070 with merit and keep-back on; 1.487 at 1450 on #7), the December 2015 premium a lawyer $8,231 (band $5k-$10k; the same keys, local).
5. `partnership.flight.contagion` 3.0 → 2.0 and `cap_bp` 1500 → 900. With merit on a merger's partners sat at the cap, so base, contagion, stay and integration keys left T13 at 23-26%. Cap 600 read 18.3% but failed PT-M12.specialist_2009 (-45.8% against -45.7%); 900 reads T13 18.7% (24 merged) and the specialist -37.3% against -47.7% on #8.
6. `capital.listing.min_margin_bp` 1000 → 1200: on #6 seed 32's capital firm listed in 2021 at an 11.4% margin and 20.6x earnings (T22.earnings, a gate, 7-18x); on #8 every listing reads 8.0-13.6x.
7. **A balance-script fix** (CLAUDE.md 9 rule 2): steady and automated steady add only practices whose market has demand (`ptk.balance.moves.has_market`). With merit on, steady grew past 60 lawyers on seed 1 and added tax by a lateral, which v1's data lacks, so PT-M12's dormant-practices test diverged at month 129. No change with the shipped data.

### The 17 rows

Six close, six remain as Reece-approved rows, and five remain awaiting Reece's decision as the product manager's answers send them. Every remaining row is owned by PT-M32 (v3's balance) and bounded at its reading on #8, at its printed precision (`ptk/balance/known_misses.py`).

| Row | Band | `main` | #8 | Verdict |
|---|---|---|---|---|
| T13 | 10-20% | 17.7% | 18.7% (24 merged) | **closed**. Merit on made it a regression (23-26%); fixed by the flight keys (decision 5) |
| T22.five_year | 30-70% | 71% | 66% (19 of 29) | **closed** |
| T24.return | 50-100% | -10% | 92% (7 deals) | **closed**. The funders' screen funds strong cases once merit is on |
| PT-M26.cash | funded smoother | 0.75 v 0.71 | 0.72 v 0.72 | **closed**, at the margin (the comparison is below the seeds' spread) |
| PT-M24.growth | capital faster | +422% v +504% | +225% v +182% | **closed**. It flipped between nightlies (#7: +246% v +284%) |
| PT-M14.fixed_fees | at least 70% | 22-23 of 40 | 29 of 40, 72.5% | **closed** (`tools/tech_readings.py --criterion3` on the final keys, local) |
| T6.partners | 8-15% | 1.9% | 0.0% | **missing mechanic, approved.** The class is 0-2 people a seed; attrition and layoffs take almost all before year 8; no partner track keeps a class together |
| T24.loss | 10-20% | 36% | 0% | **band, approved.** A portfolio is cross-collateralised, so one recovery repays its lost cases' advances; the dossier's 10-20% is for single-case funding |
| T24.duration | 2-4.5 years | 1.6 | 0.6 (49 cases) | **missing mechanic, approved.** A funded case ends at its verdict or settlement; real funding runs on through appeals and enforcement |
| T25.partner.firm | 55-75% | 79.8% | 78.2% | **missing mechanic, approved:** voluntary retirement by age. Partners leave only through flight and approaches, whose destinations are firms |
| T25.partner.retired | 15-30% | 7.9% | 8.7% | **missing mechanic, approved** (the same) |
| T25.partner.out | 3-8% | 2.2% | 2.3% | **missing mechanic, approved** (the same) |
| T3.lawyers | 100-250 | 75.5 | 78.0 | **for Reece: a design item (answer 2).** Steady earns about $890k a lawyer against the dossier's ~$650k, so its utilisation rule stops hiring early. A new firm's card at 7600 bp (`rates.card.start_bp` 8000) moved steady's PEP only to $1.39M and revenue to $66.8M (local) |
| T4.steady | $0.5-1.2M | $1.33M | $1.41M | **for Reece: a design item (answer 2)**, the same calibration |
| T17 | at most 24 of 40 | steady 25 | steady 25 | **for Reece: a measure question (answer 3).** 23, 27 and 25 across the branch's nightlies on keys that barely touch it |
| PT-M24.leavers | capital more | 57.6% v 67.0% | 56.3% v 58.4% | **for Reece: a measure question (answer 3).** It flipped between nightlies (#4 51.3% v 46.5%) |
| PT-M26.cases | funded more | 7 v 7 | 8 v 8 | **for Reece: a measure question (answer 3).** The medians of small counts tie or flip (4 v 8, 4 v 10, 8 v 9) |

The acceptance criterion's "at most six rows remain, each approved by Reece" is not met: eleven remain, six approved and five awaiting Reece's decision as answers 2 and 3 direct.

### Guards and expected failures

8. **T2** reads pyramid 24, steady 14 (at its limit of 24; `main` steady 24, pyramid 14). T2.europe (pyramid 19) and T2.specialist (pyramid 21) pass.
9. **T5.standard** passes (5.0%; 2.5% on #7). **T9.heeded** reads 6 of 40 (at most 4; `main` 4): a merit-on regression for Reece (answer 4; seeds 1-80: 10 with merit on, 7 off), a known-miss row bounded at 6 of 40 and owned by PT-M32.
10. **PT-M23's regions:** europe alive 37 of 40, first office profitable in its fifth year 24 of 40 (needs 24; `main` 29; 23 on #7, 28 with merit off locally); asia 34 and 35; gulf 36 and 32. PT-M23's asia expected failure goes (it passes since #4).
11. **PT-M8's leader** passes (morale 7.3, utilisation 3.0 points) and its expected failure goes. **PT-M9** passes (automated steady's PEP -11.9%). **PT-M12.specialist_2009** passes (-37.3% against -47.7%).
12. **PT-M15's cowboy** (PEP below steady's on 21 of 40, needs 24; passes on `main`): a non-strict expected failure re-owned by PT-M32 as a measure question for Reece (answer 3); 21-23 across the branch's nightlies, the mean PEP gap $0.06M-$0.14M against a per-seed spread of about $0.7M.
13. **T26** on #8 (every court case of the 30-year runs): trial 5.2%, award 47.8%, settled 79.3%, dispositive 15.5%, win 51.7%, time 21 months and length 7 days in band; **sj 8.3% (band 3-8%), offer error 31.5% (50-70%) and acceptance 29.9% (2-10%) miss**. T26 stays printed, not judged: judging it would add three rows not approved. For Reece: acceptance reads the player's firm's screened cases against a band for every firm's pitches (a measure question); offer error is low because the client's view of its own case is close to its merit (a noisier view, PT-M30a's lever, would raise it); sj sits 0.3 points over (7.5% on steady to 2015).
14. **T12**: `make check-timing` passes on 82d9e92 (every case's ratio to the reference under its cap; the reference 115 ms, four regions 1.43-1.45 against 1.85). The runner's non-gated T12 row prints 377 ms (`main` 418 ms).

### Speed

15. A matter replaced in the market's id-sorted tuple goes in by bisection and keeps `MarketState.matter`'s index (`ptk/sim/matters/models.py with_matter_by_id`), and `matter_month` reads people and appearances through per-tuple indexes (`progress.py`). Month hashes are identical over 180 months on three runs; an asia run to December 2025 takes 40% less time (seed 7: 729 s to 441 s), which brought PT-M23's region test back under its 5,400 s limit.
16. January 2006's turn: median 221 ms (fastest 216 ms) against PT-M32's proposed 1,000 ms (static job on 82d9e92).
17. CI within 75% of its limits: the nightly's longest job 51 of 120 minutes on #8 and 81 on c042c24's (50726755274); `check`'s longest 11.8 of 30 minutes on 82d9e92; e2e's longest shard 11.5 of 20 minutes (run 50723193804) and determinism's longer pass 8.7 of 15 minutes (50723196568), both on 82d9e92. Shard costs (`tests/nightly_durations.json`, `tests/balance_seed_costs.json`) refreshed from #6.

### Fixtures

18. Golden snapshots (seeds 1-3, then seed 3 again), the state cache, PT-M25's, PT-M30's and PT-M30a's off fixtures and PT-M19's US-only fixture re-recorded (CHANGELOG.md): every switched-on system and retuned key changes runs from their first months.

### Glossary on PT-M30c's screens

19. With merit on, the December 2034 save (`pt-2034`) has a public malpractice claim and a conflicted matter, and `m30c.spec.ts`'s term check found them unglossed: the Client screen's matter status, the Practices screen's reputation causes (it failed the pull request's e2e run; the branch's own run had read the screen before that section rendered) and, as a precaution, the Press screen's feud causes now go through `Glossed` (CLAUDE.md 9 rule 8: PT-M30c has merged).

## Follow-ups

- **For Reece (design items):** voluntary retirement by age (T25's partner rows); appeals and enforcement after judgment (T24.duration); a partner track that keeps an associate class together (T6.partners); the rate card's calibration, revenue a lawyer about $890k against the dossier's ~$650k (T3.lawyers, T4.steady).
- **For Reece (measure questions):** T17, PT-M24.leavers, PT-M26.cases and PT-M15's cowboy are comparisons whose medians flip between nightlies on keys that do not touch them; PT-M24.growth and PT-M26.cash pass but flip in the same way. T26.accept reads the player's firm's cases against a band for every firm's pitches.
- **For Reece (merit-on regression):** T9.heeded (6 of 40, at most 4).
- **T26 judged:** sj (8.3%), offer error (31.5%) and acceptance (29.9%) miss; T26 stays printed until Reece decides. A noisier client view of its own case (PT-M30a's lever) would raise offer error.
- **T2 sits at its limit** (pyramid 24 of 40): any change to the case keys moves it; PT-M32 should read T2 first.
- **e2e:** `m7a.spec.ts` fails when run after `m30c.spec.ts` in one server (the same on `main`, clean worktree); CI's shards keep them apart.
- **e2e, inherited timing (the product manager, 2026-12-21: merge with it recorded):** `m30c.spec.ts`'s one-second load check failed once on d61c4ca (a dispatched run, 50740228365: Market 1,124 ms) while the pull request's run on the same head passed (640 ms). `main` failed it the same way (50557073913: Market 1,110 ms). The branch's Market costs what `main`'s does on the 2034 save (220 KB against 221 KB, 24 ms against 29 ms warm on the server). The trace shows about 0.7 s of browser rendering of the rival table between the market response and the next request. For PT-M32 or a screens follow-up: render the Market rival table in pages or virtualised so it loads well under the limit on a CI runner.
- **Capital's follow-ups** (a rates series in the share price; the listed firms' history as a sector index) were not cheap and are not done.
- **Pyramid's script** adds practices without `has_market` (no effect with the shipped data).
