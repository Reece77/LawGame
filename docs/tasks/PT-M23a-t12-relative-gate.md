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

## Decisions made

1. **The reference is timed once a job** (the session fixture `t12_reference` in `tests/balance/conftest.py`), the first time a case asks for it, and shared by every case in the job; the plain December 2025 test gates that same reading at 250 ms. The gate is `t12_gate` in `tests/balance/test_pt_m5.py`; it prints the case's milliseconds, the reference's and the ratio beside the cap.
2. **Caps** (`balance.yaml` `timing.t12_ratio_caps`, a new tests-only section; the engine never reads it). PT-M23 decision 17 read only plain T12 and four regions, so those three caps come from it: plain December 2034 137/132 = 1.04 -> **1.30**; four regions 194/132 = 1.47 -> **1.85** (2025) and 191/132 = 1.45 -> **1.85** (2034). The other eight cases had no reading on the reference machine, so each is the median of three local `make check-timing` jobs run alone on this branch (references 153, 125 and 120 ms), times 1.25, rounded up to 0.05: two offices 1.29 -> **1.65**; a merger and a verein 1.21 -> **1.55**; Brussels 1.11 -> **1.40** (2025), 1.10 -> **1.40** (2034); Hong Kong 1.31 -> **1.65**, 1.20 -> **1.50**; Dubai 1.16 -> **1.45**, 1.11 -> **1.40**. Every local reading of the three jobs is inside its cap (largest: four regions 2034 at 1.46 of 1.85, Hong Kong 2025 at 1.37 of 1.65).
3. **PT-M13's 2025-merger reading** (`test_t12_reading_a_merger_closed_in_2025`, timing and nightly) stays ungated: it prints its ratio to the reference (236 ms locally, about 1.55).
4. **The planted-sleep test** (`test_t12_gate_fails_when_one_case_alone_is_slowed`, marked `timing`): `t12_ms` takes the turn as a parameter (default `advance_turn`), and the test passes a sleep in its place, so nothing outside the test is slowed. The four-region case at 1.2 times the reference passes; the same case twice as slow with the reference unchanged reads 2.4 and fails its 1.85 cap; both twice as slow read 1.2 and pass.
5. **sim-core v0.4.0 -> v0.6.0** (the instructions, 2026-12-09): no opt-in to exact draws (`ptk/sim/streams.py` builds sim-core's factory with its default, numpy's generator); the UI shell and its manifest are unchanged since 0.4.0, and 0.5 and 0.6 lift nothing, so `tools/check_vendored.py` changes only its tag and the no-copy guard is unchanged. Golden snapshots and the state cache are unchanged on 0.6.0 (VENDORED.md, "sim-core 0.6").
