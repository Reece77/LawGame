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

## Decisions made

1. **The nightly's hang (sub-task 1).** The four shard timeouts on 355cb84 (`main`), 144b8d0, fee6676 and d650df0 were all in shard 0. Each log shows nothing after "bringing up nodes...", because pytest's output was buffered and no test failed, so the last test started cannot be read from them.

    The processes alive at cancel answer it instead. Each shard 0 held its four xdist workers and one pool of four children. Those children's PIDs were about 600 above the workers', so the pool started early and was alive for about two hours. That is longer than any nightly test's recorded duration (at most 71 minutes).

    Shard 1's timeout on fee6676 held no pool: it was the unbalanced deal PT-M26 decision 13 found and fixed.

    The common tests of the four shard 0s include PT-M15's group, PT-M23's asia path and `us_only[3]`, all of which run pools. Every pool was forked from an xdist worker, which has threads (execnet's receiver, numpy's BLAS pool), and Python 3.12's "multi-threaded, use of fork() may lead to deadlocks in the child" warning appears in every nightly test shard's log.

    A local reproduction did not hang: 600 pools forked from four xdist workers with numpy busy all returned. The cause is therefore recorded as likely, not proven.

    The fixes remove the hazard and make any future hang visible:
    - pools in test processes start from a fork server;
    - every test has a limit (`tests/timeouts.py`), and a planted pool hang, a sleep and an alarm-blocking hang each fail by name under xdist (`tests/unit/test_timeouts.py`);
    - the nightly's shards print each test as it finishes.

    The per-test timeout is a harness plugin, not `pytest-timeout`, so no dependency is added.
2. **Limits (engineering).** `check`, `check-timing`, `balance-summary` and `properties` allow 900 s a test. The nightly allows five times the recorded duration, at least 1,800 s and at most 5,400 s (75% of the job's limit); a test that needs more must be split. The grace before the backstop ends a process is 120 s.

    The first build allowed three times, at least 900 s. Its first nightly (run 49018135570) then failed `test_golden_seed[2]` at 1,079 s. That test was not hung: the stacks showed the turn loop. Its recorded readings run 218-1,549 s, and per-test times vary up to fourfold between runs, so the factor became 5 and the floor 1,800 s.

3. **pytest-xdist 3.8.0 to 3.9.0 (a version bump within ADR-0001's list, not a new dependency).** Under pytest 9.2, xdist 3.8's `--dist loadgroup` rewrote `item._nodeid`, which pytest no longer reads, so `xdist_group` grouped nothing. PT-M15's two nightly tests (`xdist_group("pt_m15_risk")`, sharing a cached `_runs()`) each played all 80 risk runs: about 2,000-2,560 s each in every recorded nightly, a 40-minute four-process pool twice, on shard 0 every time. 3.9.0 (2026-12-11) sends groups apart from node ids; `tests/unit/test_xdist_groups.py` checks it.
4. **Hypothesis (sub-task 2).** Hypothesis 6.170 already loads a built-in derandomised `ci` profile on GitHub's runners, and CI caches no `.hypothesis/`, so CI never replayed an example across runs. The replays the brief describes were local, in two ways:
    - a session's `make check` ran the default profile, drew an inherited failure at random (PT-M24 decision 11, PT-M25 decision 15, PT-M19e) and replayed it from its own database on every later run;
    - PT-M26's two `check` runs on 3dbdbc0 both failed the merger example because the derandomised draw is fixed, and the merge changed the test's data.

    The policy (`docs/testing.md`):
    - `ci` is now PT's own explicit profile and the default everywhere, `make check` included: derandomised, with no database, no deadline, `print_blob`, and `too_slow` suppressed;
    - `explore` draws fresh examples in a new nightly job, `properties`, which runs on `main`'s scheduled nightly only, or on a branch with `-f explore=true`, and uses the run id as its seed;
    - `dev` keeps the local database.

    Example counts stay each test's own. Strength comes from `main`'s nightly exploring new examples every night on top of the fixed draws.
5. **Pinned examples.** PT-M26's merger example was already pinned. PT-M23's contingency seeds 3424, 3430 and 3470 pass on `main` and are pinned in `tests/unit/test_pinned_examples.py`, as an explicit test rather than `@example`s, so the property's own derandomised examples do not move.

    **Seed 552** (PT-M19d decision 13) still fails on `main` (cecdbc5): the grown firm has no engagement in 96 months, nor by month 240. It is an inherited failure that no `ci` draw reaches. It is recorded in `docs/testing.md` for the next fix milestone, and is not pinned or marked here (CLAUDE.md section 12 rule 3 by analogy). The client-book examples (seeds 265 and 38) are PT-M27 sub-task 0's.
6. **Headroom (sub-task 3); no limit raised.** The readings before this milestone are in `docs/testing.md`. The changes:
    - **e2e** (17.1 of 20 min): three shards by spec file (Playwright's `--shard`), behind a summary job still named `e2e`, plus `workflow_dispatch` so a branch can read its timings;
    - **the nightly:** test shards go from six to eight (110.8 of 120 min), and balance shards from eight to twelve (90.2 of 120 min; with ten, shard 0 still read 86.8 minutes on the first run, 72%, and seeds 1-5 had read 54-90 minutes across runs on eight). Pools now start from the fork server, and PT-M15's runs are no longer played twice;
    - **the balance seeds are dealt by recorded cost**, not by contiguous range (`tests/balance_shards.py`, `tests/balance_seed_costs.json`, from the mean of runs 49018135570 and 49039970346). A seed's runs cost from about 500 to 9,000 seconds, and seeds 1-4 cost 74-87 minutes as a shard while seeds 9-12 cost 24. On the recorded costs, the twelve dealt shards carry 42-46 minutes of expected work, against 21-79 for ranges. The summary job writes each seed's cost (`--costs-out`) as an artifact for the next refresh;
    - **`check` and `determinism`** were already within 75% (50% and 61%) and are unchanged, apart from `PYTHONUNBUFFERED`;
    - **one nightly per branch at a time:** a concurrency group lets a newer nightly on a branch cancel the older one, as sessions did by hand.

    More jobs means more queueing when lanes dispatch nightlies together: the account runs about 20 jobs at once. Queueing does not count against a job's limit.
7. **sim-core v1.0.0 (sub-task 4).** The pin, the lock and `check_vendored.py`'s tag move to `v1.0.0` (`895cf68`). Golden snapshots and the state cache (nine 360-month runs) are unchanged, and the core pin, adoption and cases tests pass (130 passed locally, plus the skipped re-record helper). See VENDORED.md.
8. **The durations file refreshed** (as PT-M26 decision 13 did). `tests/nightly_durations.json` is replaced by run 49018135570's records for all 294 nightly tests: 1,015 minutes in all, against 1,152 before. PT-M15's second grouped test now reads its cached runs. `test_golden_seed[2]` is kept at its highest reading, 1,549 s, because that run cut it at its timeout.
9. **The first nightly on this branch** (run 49018135570, on 375c2e7, 8 test shards and 10 balance shards):
    - test shards 30-70 minutes, at most 58% of the limit;
    - balance shards 19-87 minutes, at most 72%;
    - `properties` (fresh examples, seed = the run id) passed in 8 minutes;
    - its one failure was the golden timeout in decision 2.

    `check` on 6b19460 failed `test_under_dev_a_branch_example_turns_main_red`. On a runner, the `CI` variable makes Hypothesis load its built-in `ci` profile at import, and the `dev` profile inherited it, so `dev` had no database. Each profile now names Hypothesis's `default` as its parent, and a test checks this.
10. **The second nightly** (run 49039970346, on 761751a, after the fixes) passed with every job inside 75%:
    - test shards 28-75 minutes (63% at most);
    - balance shards 24-74 minutes (62%), still by contiguous range;
    - `properties` 5.5 minutes; `balance-summary` 0.7.

    On the same commit, the `check` test shards took 5.3-11.1 minutes (37%), `static` 8.9 (30%), the e2e shards 2.9-8.7 (44%) and the determinism passes 5.2-7.3 (49%). `main` then moved (PT-M27, #61) and was merged in, so the three consecutive nightlies were counted again from the merge's head, with the balance seeds dealt by cost (decision 6).
11. **An e2e flake fixed in its fixture** (CLAUDE.md section 9 rule 5 by analogy). On ff874c8, `m2.spec.ts` found two links named "Whitney Young": a game founded from the UI takes a random seed, and that draw gave two people one name. The spec now takes the leader's profile link from the practice group's card and follows that exact link from the People list. It adds no retry or wait. The row is in `docs/testing.md`'s flake log.
12. **The pin after merging `main` (580c4e8).** PT-M28 (#64) pinned sim-core `v1.1.0` on `main` while this branch was open, passing over 1.0.0; its conversations use 1.1's `simcore.talks`. The merge keeps `main`'s `v1.1.0` (pyproject, lock and `check_vendored.py`), because going back to 1.0.0 would break PT-M28. It keeps this branch's pytest-xdist 3.9.0, the only lock difference from `main`. So the criterion "the pin is v1.0.0" is met as a superset: 1.1.0 contains 1.0.0's freeze. Both checks hold: 1.0.0 left golden snapshots and the state cache unchanged (decision 7, again after merging PT-M27), and PT-M28 recorded the same for 1.1.0. VENDORED.md keeps both sections, with 1.0's marked superseded.
13. **The after-readings: three consecutive nightlies on the branch,** each `success` with no shard timeout, against 120-minute limits:

    | Run | Commit | Test shards | Balance shards | `properties` |
    | --- | --- | --- | --- | --- |
    | 49052878413 | f9d561c | 29-71 min (59%) | 29-62 min (52%) | 5.2 min |
    | 49067995333 | f9d561c | 29-69 min (58%) | 26-58 min (48%) | skipped (not asked) |
    | 49084117264 | d94fe8b (after merging PT-M28) | 33-69 min (57%) | 24-74 min (62%) | 4.0 min |

    On d94fe8b, the other checks were:
    - `check`: test shards 3.9-8.9 minutes (30%), `static` 9.3 (31%);
    - `e2e`: shards 3.0-8.5 minutes (43%);
    - `determinism`: passes 5.4-6.1 minutes (41%).

    Before this milestone, the slowest shares were e2e at 86%, nightly test shards at 92% and balance shards at 75%. The third nightly ran on the merge of `main`, after PT-M28 had merged. `main` merges every few hours, while a nightly takes two to three hours with the account's runner queue, so the count is of consecutive nightlies on the branch, the last on its head. This commit adds these readings and changes no code.
