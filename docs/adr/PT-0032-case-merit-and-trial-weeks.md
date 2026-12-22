# ADR PT-0032: Case merit, evidence, settlement and trial weeks

- Status: **Accepted** (PT-M30a, 2026-12-13); T26's bands approved by the product manager (2026-12-13). **Merit ships off** (`cases.enabled: false`; the product manager, 2026-12-13): with it on, seven earlier guards were worse than `main` (the brief's decision 8). `PTK_CASE_MERIT=1` turns it on; PT-M30b turns it on in the file
- Date: 2026-12-13
- Builds on: ADR PT-0009 (conflicts), PT-0013 (real judges rule procedurally only and never favour a side), PT-0018 (contingency and single-case funding), PT-0028 (portfolio funding), SC-0008 (hidden values)
- Research: `docs/research/case-merit.md` (Parts A-E; the frame check is Part F)

## Context

Before PT-M30a a contested matter's merit was a hidden number drawn at intake from one distribution for every kind (PT-M3a), opposing counsel's offers came from a flat monthly chance, and a funder took any contingency case the rules allowed. PT-M27 found that the player's funded cases lost about 60% of the time, where real funded claims succeed 75-94% (dossier C s3), because nothing chose cases on merit. PT-M30a gives merit a source (the kind and the side), a way to become known (evidence), a price (both sides' views) and a screen (funders). It also turns the last stage of a case that does not settle into a trial week the player can follow or steer.

## Decision

1. **A switch, and identity when off.** `balance.yaml cases` holds every key; `cases.enabled: false` (or no section) makes every hook an exact no-op, so a game plays as on `main` before PT-M30a (`tests/unit/test_pt_m30a_off.py` against `tests/fixtures/pt_m30a_off_hashes.json`, the state cache recorded on `main` at 7a5fa1f: two years in `check`, all nine jobs in the nightly). PT-M30a ships with it on.

2. **The case file** (`ptk/sim/cases/models.py`). `GameState.cases` holds one `CaseFile` per contested matter of the player's firm. It records the side the client takes, the hidden errors in the other side's, the client's and a funder's views, how far evidence has narrowed them, the offers made and answered, an outside expert, and the trial week. One `cases` row holds it as JSON (schema v26, `ptk/db/cases_io.py`). The sub-state is registered with sim-core (SC-0003) and omitted from the state-cache digest (it is empty with merit off). Rivals' matters have no file: their outcomes stay PT-M3a's.

3. **Merit** (`ptk/sim/cases/merit.py`; sub-task 2). In its first month of work (`cases.before_work`, before the month's hours), each open contested matter of the player's firm, pro bono excepted, gets a file:
   - The side: the kind's (`data/cases.yaml`), or an even draw for a kind on `either`.
   - The merit replaces `Matter.merits`: `claimant_mean` for a claimant (its negative for a defendant) plus `sd` times a normal draw.
   - Each view's error is drawn as a normal times `views.other_sd`, `client_sd` or `funder_sd`.

   The draws come from streams `case_merit` (370) and `case_funder` (371), keyed by matter at its opening turn. The merit enters the outcome exactly as PT-M3a's did (`progress.case_merits`), so craft, opposing quality and the judge's procedural traits still weigh as before. A range the player made before the file opened (PT-M7a's assessment) moves with the redrawn merit, so it still holds it.

4. **Evidence** (sub-task 2). Each stage the matter finishes (pleadings, discovery, motions) and an expert's report is a step (stream `case_evidence`, 372, keyed (matter, step)). Every view's error shrinks by the step's `evidence.narrow` factor. The firm's revealed range (`Matter.assessment`, PT-M7a's) opens at discovery with half-width `first_half`, then narrows: each step is an interval around the truth, of the old half-width times the factor, its centre within `centre_share` of that half-width, intersected with the old range. **The range always holds the true merit** (Hypothesis property, `tests/unit/test_cases.py`). The API shows it only as a chance at trial for the firm's client, assuming opposing counsel of the usual quality. Wherever a view reads the firm's craft (`merit.craft_now`), a case with no hours yet is taken to have a team of the usual quality (`outcomes.opposing_mean`), not PT-M3a's resolve default of 10.

5. **Settlement** (`ptk/sim/cases/settlement.py`; sub-task 3).
   - **The other side's offer.** It comes at a stage's end, with that stage's chance (`offers.stage_bp`), or in a month of discovery or motions (`month_bp`). Each chance is scaled by PT-M5's judge settlement multiplier (a procedural trait: a judge who pushes settlement, for both sides alike), and by `arbitration_mult` in an arbitral forum. The offer prices the other side's view of the client's chance at trial, less `discount`, as a share of the stakes. Draws come from stream `case_offer` (373), keyed by matter: six numbers each month, used or not.
   - **The firm's answer.** It accepts (the client takes the firm's advice), rejects, or counters (`CounterOffer`, at most `counter_max` to one offer). A counter settles at once at or under the other side's ceiling: its view plus the costs it would save from this stage (`costs_bp`). Otherwise the offer stands until it lapses.
   - **The client alone.** Unanswered past `window_turns`, an offer is decided by the client. It takes the offer if it is at or above its floor: its own view, or the firm's range once there is one, less the stage's costs and `client_margin_bp`.
   - Accepting settles as PT-M3a's `settle` (the relationship moves by the price against the client's true chance). The closed matter keeps the agreed terms, so billing reads the recovery from them. PT-M3a's flat monthly offer is off while merit is on.

6. **Funders screen merit** (`ptk/sim/cases/funders.py`; sub-task 4). A funder estimates the client's chance at trial from its own diligence on the merit: the merit with its error, the firm and opposing counsel assumed of the usual quality (the brief: "its own estimate of merit"). The team's work does not move it: a first build read the hours-weighted craft so far, which is about 6 in a case's first months against an opposing mean of 12, and screened out nearly every case on the team rather than the claim.
   - Below `funders.min_p_bp` it declines: no single-case offer (PT-0018), and the case is left out of a portfolio (PT-0028).
   - From there to `full_p_bp` its terms improve with its strength: a single case's multiple falls from the top of its range to the bottom, and the share it funds (and a portfolio case's budget) rises from `budget_floor_bp` of the full amount to all of it.
   - With merit off, or for a case without a file, every screen returns None and funders fund as PT-M12 and PT-M26 made them. The screen adds an argument to the offer functions with a default of None; it retunes no PT-M12 or PT-M26 key.

7. **Trial weeks** (`ptk/sim/cases/trial.py`; sub-task 5).
   - **Listing.** A court case that reaches its trial (the work finished, or its due month passed) is listed instead of resolving at once (`hooks.defers_trial`). The listing sets its length in court days (the kind's `trial_days`; stream `trial_week`, 374, keyed (matter, 0)) and its preparation (the share of the work done). An expert is instructed if the firm has none, and the other side may make one more offer.
   - **Five steps:** openings, the claimant's witnesses, the defence's witnesses, the experts, closings. The player plays each with an approach (`TrialStepAction`: steady or press, from the action's draws), or leaves the rest to the lead (`DelegateTrial`). A trial not finished in its listing month is played out by the lead the next month (stream `trial_step`, 375, keyed (matter, step)); the lead presses with advocacy of `press_at` or more.
   - **How a step moves the case.** Each step moves the logit by a normal swing (`trial.swing` by approach; pressing adds the lead's advocacy above 10 times `press_skill`). Without an expert, the experts' step costs `expert.trial`.
   - **Rulings.** A step may bring one contested ruling (`ruling_bp`). The movant's side is an even draw. It is granted with `sigmoid(ruling_k x (Q_movant - Q_other))` and moves the logit `ruling_swing` toward the movant.
   - **Judgment as a matter of law.** After the claimant's witnesses the defence may win it, with `jmol_bp x 2 x sigmoid(-claimant's logit)`.
   - **The verdict** is a draw against `sigmoid(base + swings)`, where the base is PT-M3a's resolve with the lead's big moments. It closes the matter through PT-M3a's `close_matter`.

8. **Judges rule procedurally only** (ADR PT-0013). No step, ruling or verdict reads the judge. A ruling's chance (`grant_chance`) takes the parties' craft alone, and no side or judge argument. A trial played before every real judge gives the same steps, rulings and verdict for either side (`tests/unit/test_cases.py`). Across the nightly's 30-year runs, real judges' rulings, by the movant's side, show no excess over the chance they were granted with beyond `MAX_Z` standard errors (the balance summary's gated row `PT-M30a.judges`). Each ruling records its chance for that check as a hidden field. The only judge trait PT-M30a reads is PT-M5's settlement multiplier, on the timing of offers, for both sides alike.

9. **An outside expert** (`InstructExpert`, or at listing). The fee is `expert.fee_bp` of the stakes, between `min_cents` and `max_cents`, and is a disbursement:
   - the month after instruction it is paid out (Dr 1300 disbursements, Cr cash);
   - the month after that it is recovered from the client (Dr cash), or absorbed on a contingency case (Dr 6600).

   The report is an evidence step at once (the action's draw).

10. **Hidden values never leave the engine** (CLAUDE.md section 10; SC-0008). The merit, each view's error, a ruling's chance and a step's swing are hidden or engine-only.
    - The Case view (`ptk/api/case_view.py`) shows the side, the stage, the firm's revealed range as a percentage chance at trial, offers in money (never as a share of the stakes), whether an expert is instructed and the fee.
    - The Trial screen (`ptk/api/cases.py`) shows each step's approach, whether the lead chose it, how it went in words (well, evenly, badly), the rulings' subjects and outcomes, and the result.
    - Tests check the schemas, live bodies (keys and values) and every event prompt (`tests/integration/test_cases_api.py`, `tests/unit/test_cases.py`).

11. **Streams 370-375** are lane D's (370-379); ADR PT-0012's table lists them. Each has one call site.

12. **T26** (docs/research/case-merit.md, summary) is printed by `ptk.balance.cases` and in the balance summary's rows. The product manager approved the dossier's bands on 2026-12-13 (funded 75-94% by count). PT-M30a tuned its own settlement keys toward them (`cases.offers`: the trial stage's offer 6000 to 10000 bp, `arbitration_mult` 0.6 to 0.25, `client_margin_bp` 1000 to 3000) and prints the rows; PT-M30b judges and tunes them. The readings are in the brief's "Decisions made". The game has no dismissals, so T26.settled and T26.dispositive cannot both reach their bands while T26.trial stays at 2-6%: a dismissal mechanic is a PT-M30b question.

13. **Dismissals (PT-M30b).** As pleadings end in a court case (not an arbitration), the defendant's motion to dismiss succeeds with chance `cases.dismissal.bp` at an even claim, times 2 (1 - the claimant's true chance at trial), at most 1: weak claims are dismissed and strong ones almost never. Like every ruling (decision 8) it reads no judge and no side. The draw is the sixth number of the month's `case_offer` draws (373), which was drawn and unused, so no stream is added. A dismissed case closes as won or lost with no trial (`close_matter`, as summary judgment), and its file records `dismissed`. T26.dispositive counts summary judgments and dismissals; T26.sj counts summary judgments only.

## Consequences

- Contested matters of the player's firm now resolve on a merit the player can learn and price. Funded cases are screened on merit, so T24's return, loss and duration readings move. PT-M30b owns T24's rows and their tuning.
- Rivals' contested matters keep PT-M3a's model: PT-M30a gives no rival a case file.
- A trial adds at most a month to a case's life (listed, then played).
- Golden snapshots, the state cache and PT-M25's identity fixture were re-recorded with merit on (CHANGELOG.md). With merit off, the state cache equals PT-M30a's off fixture.
