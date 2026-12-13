# PT-M30a: Case merit, settlement and trial weeks

**Goal:** litigation turns on the case, not only on hours. Every contested matter has a hidden merit that the firm learns as a range through early assessment, discovery and expert work. Settlement offers move with what both sides know, and a funder screens merit before it invests. A trial that reaches court becomes a trial week the player can follow and steer: witnesses, rulings, a verdict. PT-M27 found that the player's funded cases lose about 60% of the time where real funded claims succeed 89-94%, because nothing chooses cases on merit. This milestone gives the game that choice.

**Outline:** `docs/v3-outline.md` (phase 3; trial weeks moved here from PT-M30) · **ADRs:** PT-0009 (conflicts), PT-0013 (**real judges** rule procedurally only and never favour a side), PT-0028 (litigation finance), new **PT-0032** (merit, evidence and settlement) · **Depends on:** `pt-m27-done` for building; sub-task 1 may start at once · **Lane:** D. Does not write to `sim-core`.

## Lane

- **Owns:** `ptk/sim/cases/` (new: merit, evidence, settlement, trial weeks), the hooks into matters' progress, staffing (experts, trial teams), litigation funding's offer screen (an added screen with a default that funds as now), and outcomes (added with defaults that leave results identical when merit is off), the Trial screen, RNG ids **370-379**.
- **Must not:** retune another system's existing keys; let a judge's traits favour a side.

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/case-merit.md`: civil case outcomes in US and England and Wales courts (settlement rates by stage, trial win rates by case type, time to trial), what funders screen and their acceptance rates, how merit becomes known (pleadings, discovery, experts, summary judgment), and what a trial week looks like. **Frame check:** list missing hooks; stop and report before building if any are missing.
2. **Merit:** a hidden true merit for each contested matter, drawn at intake by practice and claim type; the firm sees a range that narrows with assessment, discovery and experts (never the true value, in the API or a prompt).
3. **Settlement:** offers and counter-offers at each stage, priced from both sides' beliefs; the client decides with the firm's advice; most cases settle, as the dossier says.
4. **Funders screen merit:** a funder's acceptance, price and budget follow its own estimate of merit; T24's return, loss and duration readings move with it (PT-M30b tunes them).
5. **Trial weeks:** a case that reaches trial plays as a week the player can follow (witnesses, rulings, the verdict) or delegate; real judges rule procedurally only.
6. **Screens and e2e:** a Case view on the Matter screen (merit range, offers) and the Trial screen; e2e: settle one case and take another to a verdict.

## Acceptance criteria

- [ ] Hidden merit never reaches the API or a prompt (test); the visible range always contains the true merit (property test).
- [ ] Settlement and trial win rates by stage sit in the dossier's bands (printed; proposed as T26 for the product manager's approval).
- [ ] Funded cases' win rate rises toward the dossier's 89-94% band with merit screening (printed; T24's rows move to PT-M30b with the new readings).
- [ ] A real judge's rulings show no side bias across 30-year runs (test).
- [ ] With merit off, results are identical (golden snapshots unchanged by the hooks alone).
- [ ] T1-T24 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30a-done`.

## Decisions made

1. **Sub-task 1 (2026-12-12): the frame check found no missing hooks** (`docs/research/case-merit.md` Part F, with file and line for each). Building waits for `pt-m27-done` as the brief says. The dossier's T26 bands (summary table) are a proposal for the product manager, not yet used for tuning. The funded row proposes 75-94% by count rather than 89-94% alone, because firm-level records (Omni Bridgeway above 75%, Burford's single cases about 81% by dollars) sit below the Australian figure (C s3).

2. **Sub-tasks 2-6 (2026-12-13): the design, in ADR PT-0032.** Choices the brief, the spec and the ADRs left open:
   - **The player's firm only.** Only the player's contested matters get a case file. Rivals' cases keep PT-M3a's model, as the brief's goal is the player's choice of cases and T24 reads the player's funded cases. A rival model is a follow-up.
   - **Merit by kind and side** (`data/cases.yaml`, 22 kinds; dossier A s3 and B s4, tagged). It replaces PT-M3a's single draw when the file opens and enters the outcome through PT-M3a's own `case_merits`, so craft, opposing quality and the judge's procedural traits weigh as before.
   - **The firm's range is PT-M7a's assessment**, opened by discovery (or an expert, or the player's assessment) and narrowed by later evidence. One range, one property test. An assessment made before the file opened moves with the redrawn merit.
   - **The client decides an unanswered offer** on its floor (its own view, or the firm's range once there is one). The player answers with Accept, Reject or a counter. The client takes the firm's advice, as the brief says.
   - **A trial is listed in the month the case reaches it and played that month by the player** (five steps, energy 2 each), or by the lead the next month. So a trial adds at most a month to the case.
   - **Rulings take no judge and no side** (`grant_chance`). Each ruling keeps its chance as a hidden field, so the nightly's 30-year runs can test real judges' rulings for side bias against what craft alone predicts (the gated row `PT-M30a.judges`, `|z| <= 3` by side). The only judge trait read is PT-M5's settlement multiplier, on the timing of offers, for both sides.
   - **Expert fees are disbursements** (1300), paid out the next month and recovered from the client the month after, or absorbed (6600) on a contingency case. No new account.
   - **Streams:** `case_merit` 370, `case_funder` 371, `case_evidence` 372, `case_offer` 373, `trial_week` 374, `trial_step` 375.
   - **`pt-cases` practice save** (the e2e): June 2016 (as pt-funding). Two commercial cases are opened through intake's own calls and a month is played. Then, through the cases engine's own calls with the timing forced, the other side offers to settle the first and the second is listed for trial. The e2e settles one and plays the other to a verdict.
   - **Merit ships on** during the milestone (`cases.enabled: true`), and **off at merge** (decision 8). With it off, the state cache equals `main` (`tests/fixtures/pt_m30a_off_hashes.json`, recorded at 7a5fa1f; `main`'s state cache is unchanged since). Golden snapshots were unchanged by the hooks alone (06abda7, merit off).

3. **T26 approved and tuned (the product manager, 2026-12-13).** The dossier's bands are T26 (funded 75-94% by count). The rows are printed, as this brief's criterion says, and PT-M30b judges them. PT-M30a tuned its own keys (`cases.offers`) toward them on the steady script to December 2015:

   | Key | Before | After |
   |---|---|---|
   | `stage_bp.trial` | 6000 | 10000 |
   | `arbitration_mult` | 0.6 | 0.25 |
   | `client_margin_bp` | 1000 | 3000 |

   | Reading (seeds 1-40) | Band | Before | After |
   |---|---|---|---|
   | T26.trial | 2-6% | 31.9% | **5.4%** (1492 court cases) |
   | T26.award | 40-60% | 47.8% | **42.1%** (406 arbitrations) |
   | T26.settled | 60-80% | 62.3% | 91.4% |
   | T26.dispositive | 5-20% | 5.8% | 3.1% |
   | T26.sj | 3-8% | 5.8% | **3.1%** |
   | T26.win | 50-70% | 51.1% | 48.2% (251 trials) |
   | T26.time | 20-36 months | 21 | **22** |
   | T26.length | 3-10 days | 7 | **7** (96% within ten) |
   | T26.offer_error | 50-70% | 46.1% | 39.2% (51 trials) |
   | T26.funded | 75-94% | - | - (no funded case in steady; see T24.recovered) |
   | T26.accept | 2-10% | 34.6% | 26.7% (15 screened) |

   Rejected variants (seeds 1-10): month_bp 1500 with stage up (trial 23.6%); margin 2000 with arbitration 0.3 (trial 14.3%); halving evidence's narrowing (trial 29.7%); `other_sd` 1.2 on top of the chosen keys (win 47.6% but sj 1.3%). The game has no dismissals, so T26.settled and T26.dispositive cannot reach their bands while T26.trial stays at 2-6%; with trials in band the misses are settled, dispositive, win, offer_error and accept, for PT-M30b (a follow-up below).

4. **T24 with merit** (`python -m ptk.balance.funded --seeds 1-40`, the nightly's own computation). Funders screen merit, so the cases they fund recover: **T24.recovered 99% of 119** concluded funded cases (printed; dossier 89-94%; about 40% before merit, PT-M27's "lose about 60% of the time"). T24.return 83% (was -28%) and PT-M26.cash 0.73 against 0.75 (was 0.77 against 0.74) pass, and their known-miss rows go. T24.loss reads 0% (below its 10-20%) and T24.duration 1.0 years (was 1.6), because funded cases now settle early. Following the brief ("T24's rows move to PT-M30b with the new readings"), both stay PT-M30b's known misses, bounded at these readings at their printed precision (loss gap 0.10, duration gap 1.05). Duration's bound is wider than PT-M27's 0.45: it is the brief's named move, not a retune of PT-M26's keys, and it is flagged for the product manager in the final report. **Superseded at merge by decision 8:** merit ships off, so T24 reads as on `main` and its rows stay `main`'s; the readings above are recorded for PT-M30b.

5. **PT-M19's US-only fixture: re-recorded once with merit on** (the product manager, 2026-12-13), **then restored to `main`'s** when merit shipped off (decision 8). The re-record was not used.

6. **Funders' estimate reads merit only.** A funder's screen is `sigmoid(merit + its error)`, without the firm's craft in the first month (which read about 6 against an opposing mean of 12 and left no case fundable). Where craft weighs nothing, `craft_now` falls back to the opposing mean, a neutral reading. PT-M12's funding property (`tests/property/test_pt_m12_funding.py`) runs with merit off (`cases: None`), since it tests PT-M12's world, where funders take every case; `funding_demo` keeps only cases the funders accept when merit is on.

7. **m13's e2e waits on the approach** (`frontend/e2e/m13.spec.ts`, PT-M13's spec; CLAUDE.md section 11, TST rule 5: wait on state). With merit on, the first firm the spec approaches (Murphy Cook) declines, so the spec takes its second path. There, the first refusal's row satisfied the wait for the second firm, so the spec advanced while the approach was still being written, and the advance met a locked save (500; the trace showed the two requests overlapping). The helper now waits for the approach's response, and the refusal it looks for is the firm's own row. On `main` the first firm talks and the path never runs.

8. **Merit ships off (the product manager, 2026-12-13, CLAUDE.md section 12 rule 4).** The nightly on fbbfe46 (run 49104636986, merit on, seeds 1-40) was worse than `main` (scheduled nightly 49018071677 on cecdbc5) on seven guards. Restoring the pre-T26 keys did not bring them back (local runs, same computation as the nightly's; the harness read the branch's own keys as CI did: T14 1.38, cowboy 20):

   | Guard (seeds 1-40) | `main` | merit on, T26-tuned | merit on, keys before T26 |
   |---|---|---|---|
   | T13: partners lost within 24 months of a merger (10-20%) | 20.4% (22 merged) | 27.8% (23) | 25.0% (24) |
   | PT-M23: London profitable 2014-2015 (at least 28 of 40) | 30 | 25 | 27 |
   | T14: claim notices a 100 lawyer-years (1.5-5.0) | 1.75 | 1.38 | 1.37 |
   | PT-M15: cowboy's PEP lower than steady's (at least 24 of 40) | 26 | 20 | 24 |
   | T4.steady: PEP 2015 (bound $1.242M) | $1.24M | $1.40M | not read |
   | T5.easy: steady dissolves on easy (0-10%) | 2.5% | 12.5% | not read |
   | PT-M24.growth: capital grows faster than london-lift | +332% vs +199% | +210% vs +237% | not read |

   Causes found: a grievance claim follows a lost case (`ptk/sim/risk/claims.py`), and with merit most cases settle, so T14 falls and the cowboy pays for fewer corners. Merit itself, not only the tuning, moves T13 and London. Those systems' keys are PT-M30b's (CLAUDE.md section 12 rule 6). T12 (383 ms; `main` 404 ms) fails on `main` too.

   The product manager chose to ship merit off: `cases.enabled: false`, so every result is `main`'s. Golden snapshots, the state cache, PT-M25's off fixture, the US-only fixture and T24's known-miss rows are `main`'s again. `PTK_CASE_MERIT=1` (`ptk.loader.case_merit_env`, read in the loader because `ptk/config.py` is vendored AS IS; `ptk.loader.with_case_merit`) turns merit on over the file: the e2e server sets it so the Case view and Trial screens are exercised, merit's unit and API tests turn it on, and `python -m ptk.balance.cases` turns it on for T26's readings. The `pt-cases` practice save refuses with merit off (`InvalidActionError`). PT-M30b turns merit on and retunes T26, T24 and these guards together.

   Timing: CI's `static` read every T12 case under its cap on fbbfe46 (Hong Kong 2034 1.39 against 1.50; Dubai 1.29 and 1.25; plain 2034 1.09). This machine's solo runs swung by up to 0.4 on the same code (Hong Kong 2034 1.24-1.58, Dubai 2025 1.25-1.62), so the local failures were noise.

## Follow-ups

- **PT-M30b: turn merit on** (`cases.enabled: true`) and retune T26, T24 and the seven guards of decision 8 together; the table there is the starting point.
- **Dismissals (PT-M30b).** A motion to dismiss at pleadings would let T26.settled fall to 60-80% and T26.dispositive rise to 5-20% while T26.trial stays at 2-6%.
- **Funders' screen (PT-M30b).** Funders accept too many of the cases put to them (T26.accept 26.7% against 2-10%), and nearly all they fund recover (T24.recovered 99% against 89-94%). A noisier estimate with a higher `min_p_bp` would move both toward their bands, and T24.loss and T24.duration with them.
- **A turn sent while an action is still writing fails with a 500** (SQLite's lock), not a 409 or a wait. Nothing in the UI sends both at once; an API-level write lock (sim-core's turn lock) would make it a clean refusal. PT-M27a's CI-reliability lane may own it.
- **Rivals' case files.** Rivals keep PT-M3a's settlement model (decision 2).
- **T26 in the nightly's 30-year runs** reads every long strategy's case files; PT-M30b may prefer the steady script to 2015, as here.
