# PT-M27a: CI reliability and sim-core 1.0

**Goal:** five lanes are about to run at once, and CI's failures that have nothing to do with a lane's work must stop. Three are known. Nightly shards sometimes run past their limit, possibly because balance tests hang while starting process pools (PT-M26). Hypothesis replays a failing example across runs, so an inherited property failure turns every lane red (PT-M25, PT-M26). And `determinism` and the nightly sit close to their time limits. Partner Track also moves its `sim-core` pin from v0.7.0 to v1.0.0, the frozen interface, with no result moving.

**Depends on:** nothing; start now · **Lane:** E (infrastructure), beside phase 3's lanes A-D. It changes no simulated system: tests' harness, workflows, the pin and the docs only. Does not write to `Reece77/sim-core`.

## Sub-tasks (commit after each)

1. **The nightly's hang.** Reproduce the shard timeouts (PT-M26's nightly runs on `3dbdbc0` and before; ask CI's logs for the last test each shard started). Find whether process pools hang (fork-safety, an unjoined pool, a worker that never returns), fix the cause, and add a per-test timeout so a hang fails one test with its name instead of a whole shard.
2. **Hypothesis on CI.** Settle how examples persist: a failing example found on one branch must not fail another lane's CI unless that lane also carries the bug. Pin every example a milestone fixed as an explicit test (as PT-M26 did for merger clearance), and choose a CI profile (database, derandomisation, example counts) that keeps property tests strong. Record the policy in `docs/testing.md`.
3. **Time limits with headroom.** Every workflow (`check`, `e2e`, `determinism`, the nightly) finishes within 75% of its limit on three consecutive runs, by sharding or speed, never by raising a limit.
4. **`sim-core` v1.0.0.** Move the pin from v0.7.0; `sim-core`'s changelog says no consumer's results move. Golden snapshots and the state cache must be unchanged; if either moves, stop and report.
5. **Flake log.** A short table in `docs/testing.md`: every CI failure since PT-M23 that wasn't a lane's own, its cause and its fix.

## Acceptance criteria

- [ ] Three consecutive nightly runs on the branch finish within 75% of their limit with no shard timeout; a planted hang fails only its own test, by name.
- [ ] A planted failing property example on a scratch branch does not fail `main`'s `check` (test of the policy).
- [ ] The pin is v1.0.0, and golden snapshots and the state cache are unchanged.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m27a-done`.
