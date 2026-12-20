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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
