# PT-M23a: T12's CI gate, relative to the runner

**Goal:** stop T12 failing on slow shared runners without loosening it. PT-M23 (decision 20, follow-up) found that CI's shared runners vary about twofold, and every timing case moves together on them: Brussels read 99-226 ms across PT-M23's runs. Cases near 250 ms (four regions, Hong Kong) therefore fail on a slow runner while the engine is unchanged. Each case's limit becomes relative to a reference case timed in the same job, so a slow runner raises every reading and the limit together.

**Decision:** Reece, 2026-12-05, a change to how T12 is measured (CLAUDE.md §12 rule 5) · **Depends on:** `pt-m23-done` · **Lane:** runs alone and is short. Phase 2's lanes write their research dossiers meanwhile, and build only after `pt-m23a-done`.

## The measure

- **The reference** is plain T12 at December 2025, the fastest of five in the same job.
- **The absolute gate stays:** the reference must be at most 250 ms (fastest of five), as now.
- **Each other case's gate becomes a ratio:** its fastest of five over the reference's, at most the case's ratio cap. A cap is the case's ratio on the reference machine (PT-M23 decision 17's local readings: four regions 194/132 is about 1.47) plus 25% headroom, rounded up to 0.05; record each cap in `balance.yaml` with that derivation.
- **The printed readings** show the absolute milliseconds and the ratio for every case, so a real slowdown in one system still shows.

## Acceptance criteria

- [ ] `check-timing` uses the reference and the ratio caps; `docs/balance-targets.md` records T12's new measure with this date.
- [ ] A test proves the gate fails when one case alone is slowed (a planted sleep in that case's path, in a test fixture only), and passes when every case is slowed equally.
- [ ] Three consecutive `check` runs on the branch are green.
- [ ] `make check`, `make e2e` and `determinism` green; `Milestone-Tag: pt-m23a-done`.
