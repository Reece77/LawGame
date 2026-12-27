# PT-M32: v3 balance and performance, closing v3

**Goal:** close v3 with every system on, 60-year runs believable, and the balance debt settled. Fifteen known-miss rows name PT-M32. Six are Reece-approved missing mechanics or bands; the rest are rows whose verdict PT-M30b and PT-M30e left open. This milestone builds the missing mechanics that are small, re-reads everything on seeds 1-40 with dynasty in place, and leaves only rows Reece approves for v4.

**Outline:** `docs/v3-outline.md` (phase 4b) · **Rules:** CLAUDE.md §12 · **Depends on:** `pt-m31-done` · **Lane:** runs alone. Writes to `Reece77/sim-core` only if unavoidable, and then stops and asks first.

## The work list

1. **The missing mechanics PT-M30b named,** if each is small: voluntary retirement by age (T25's three partner rows); a partner track that keeps a class together (T6.partners); funding that runs through appeals and enforcement (T24.duration).
2. **Firm economics** (T3.lawyers, T4.steady): steady earns about $890k a lawyer against the dossier's ~$650k. This milestone may change how pricing works (Reece, 2026-12-21: licence beyond keys), not only its keys.
3. **The rest of the rows** (T8.corporate, T9.heeded, T17, T24.loss, .return, PT-M24.leavers, PT-M26.cases, .cash): a verdict each, as PT-M30b gave.
4. **Dynasty's targets:** T27 (PT-M31) and the 30-year targets re-read at year 60.
5. **Performance:** a December 2064 turn at most 250 ms (median of five; T12 by PT-M23a's gate), January at most 1,000 ms; every CI workflow within 75% of its limit.
6. **The last playtest's findings** (PT-M30h) owned by PT-M32.

## Acceptance criteria

- [ ] Every row has a verdict; the remaining rows are each approved by Reece with a cause and handed to v4's list.
- [ ] T1-T27 pass on seeds 1-40 apart from approved rows; no expected failure owned by PT-M32 remains.
- [ ] The performance targets above hold.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m32-done`. This closes v3.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here, for v4.)
