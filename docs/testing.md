# Testing and CI

How Partner Track's tests run on CI, and the rules that keep a lane's CI red only for that lane's own work. PT-M27a wrote this page. Update it when a workflow, a shard count or a profile changes.

## The workflows

| Workflow | When | Jobs (limit each) | Passes when |
| --- | --- | --- | --- |
| `check` | every push and pull request | `tests (shard 0-2)` (`make check-shard`, 30 min), `static` (vendoring, lint, types, timing, API sync, front end; 30 min) | the job named `check` |
| `e2e` | pull requests and `main` | `e2e (shard 1-3/3)` (`make e2e-shard`, Playwright's `--shard`; 20 min); a failed shard uploads `frontend/test-results/` (page snapshot and trace) as `e2e-results-N` (PT-M29) | the job named `e2e` |
| `determinism` | `main`, and on demand | `golden (pass 1-2)` (15 min) | both passes |
| `nightly` | 04:17 UTC on `main` if it changed, and on demand (`gh workflow run nightly.yml --ref <branch>`) | `balance (shard 0-11)` (120 min), `balance-summary` (15), `nightly (shard 0-7)` (120), `properties` (60; `main`'s scheduled run, or on demand with `-f explore=true`), `durations` | the job named `nightly` |

**Time limits keep headroom (PT-M27a sub-task 3).** Every job must finish within 75% of its limit. When a job nears that, add a shard or make the tests faster. Never raise a limit.

**Shards are dealt by recorded cost.** The nightly's tests are dealt by `tests/nightly_durations.json` (`tests/nightly_shards.py`), and its balance seeds by `tests/balance_seed_costs.json` (`tests/balance_shards.py`). Each deal goes longest first, to the least loaded shard. A seed's 26 runs cost from about 500 to 9,000 seconds, depending on how large the firms grow on it. Contiguous seed ranges therefore left the twelve balance shards between 21 and 79 minutes of expected work; dealt, they carry 42 to 46. The two files are refreshed from the nightly's `nightly-durations` and `balance-seed-costs` artifacts when the shards drift. Runner speed still varies by up to 1.6 times between jobs of one run, so the dealt shards keep room for it.

## Per-test timeouts (sub-task 1)

`tests/timeouts.py` gives every test a limit, which covers setup, call and teardown. When a test runs past its limit, it fails by name and the rest of the run goes on:

1. The test's process prints `TIMEOUT <node id> after N s` and every thread's stack to the job's log.
2. The process stops the test's process-pool children, so a pool that never returns breaks.
3. `TestTimeout` is raised in the test.

If the test is still running after `--test-timeout-grace` (120 s), `faulthandler` prints the stacks and ends the process. Under xdist, the controller then reports "worker crashed while running <node id>" and starts a fresh worker.

| Where | Limit |
| --- | --- |
| `check` (`make check-shard`, `check-backend`, `check-fast`, `check-timing`), `balance-summary`, `properties` | 900 s (`TEST_TIMEOUT`). Check's tests take well under a minute each on CI. |
| the nightly's test shards | 5 times the test's recorded duration (`tests/nightly_durations.json`), at least 1,800 s and at most 5,400 s, which is 75% of the job's limit (`NIGHTLY_TIMEOUT`) |
| one test | `@pytest.mark.timeout(seconds)` |

`tests/unit/test_timeouts.py` plants three hangs beside a passing test and runs them under xdist: a pool whose workers never return, a sleep, and a hang that blocks the alarm. Each fails by name within seconds of its limit, and the passing test passes.

**Process pools start from a fork server (`tests/conftest.py`).** An xdist worker has threads of its own: execnet's receiver and numpy's BLAS pool. Python 3.12 warns that forking such a process "may lead to deadlocks in the child", and every nightly test shard logged that warning. Test processes therefore set `multiprocessing`'s start method to `forkserver`. The fork server is a single-threaded process that preloads the engine, so a pool's children never inherit the test process's threads or locks.

Results are unchanged: the state cache's runs use a pool, and its check passes.

The balance runner (`tools/balance_runner.py`) is a plain single-threaded process, and it keeps `fork`.

**Grouped tests share a worker again.** pytest-xdist 3.8 tagged an `xdist_group` test by rewriting `item._nodeid`, which pytest 9 no longer reads. `--dist loadgroup` therefore spread each group over the workers. PT-M15's two nightly tests each replayed the same 80 cached risk runs, at about 40 minutes each on CI.

pytest-xdist 3.9.0 fixes this. `tests/unit/test_xdist_groups.py` checks that a group runs in one process.

**The nightly prints as it goes.** Shards run with `-v` and `PYTHONUNBUFFERED=1`, so the log shows each test as it finishes. Before PT-M27a, a cancelled shard's log showed nothing after "bringing up nodes...".

## Hypothesis (sub-task 2)

Profiles are registered in `tests/hypothesis_profiles.py`. Choose one with `--hypothesis-profile NAME`.

| Profile | Used by | Examples | Database |
| --- | --- | --- | --- |
| `ci` (the default) | every CI job, and a session's own `make check` | derandomised: the same examples on every run, from the test's own source | none |
| `explore` | the nightly's `properties` job (scheduled runs on `main`, or on demand with `-f explore=true`) | fresh; `--hypothesis-seed` is the run id, so a failure replays | none |
| `dev` | working on one failure locally | fresh | Hypothesis's local `.hypothesis/` |

`ci` and `explore` set no deadline, because shared runners vary twofold (PT-M23a) and time is the timing tests' job. Both print the `@reproduce_failure` line, and both drop only the `too_slow` health check. A test's own `@settings`, such as its example count, still wins over the profile.

**The policy:**

1. **Each lane fails only on its own code.** A property test fails on a lane only when that lane's code fails one of the test's own fixed examples. Changing a test's source changes its examples, and that is the lane's own change.
2. **An example found anywhere is never saved for anyone else.**
   - Before PT-M27a, Hypothesis 6.170 already loaded its built-in derandomised `ci` profile on GitHub's runners, but sessions ran `make check` under the default profile, which keeps a local database.
   - A session that drew an inherited failure replayed it on every later local run (PT-M24 decision 11, PT-M25 decision 15).
   - Now `make check` matches CI, and `tests/unit/test_hypothesis_policy.py` shows the difference. A planted branch's failing example, saved under `dev`, turns a later run of "main" red. Under `ci` it is saved nowhere, and main stays green.
3. **New examples are explored on `main` only.** That is `main`'s scheduled nightly, under `explore`. A failure found there is a bug on `main`. It is reported for the next fix milestone (CLAUDE.md section 12 rule 3) and never fails a lane's own nightly, which does not run `properties`.
4. **A milestone that fixes a failing example pins it as an explicit test.** PT-M26 did this for merger clearance (`tests/unit/test_mergers.py`). The test must not be only an `@example` on the property, which would change the property's derandomised examples. Pinned so far:

| Example | Fixed by | Pinned in |
| --- | --- | --- |
| merger clearance: seed=3, pick=0, collide=1, u=2014 | PT-M26 decision 12 | `tests/unit/test_mergers.py` |
| contingency funding: seeds 3424, 3430, 3470 (no case funded in 30 months) | PT-M23 decision 18 | `tests/unit/test_pinned_examples.py` |

**Open: not fixed on `main`, so not pinned.** These are reported for the next fix milestone. They are not Hypothesis examples that CI's draws reach.

| Example | Found | State on `main` at `cecdbc5` |
| --- | --- | --- |
| contingency funding, seed 552 | PT-M19d decision 13 | still fails `check_contingency`. The grown firm (61 lawyers) has no engagement in 96 months, and none by month 240, so no case is ever funded (PT-M23's play-on does not reach it). |
| the client book: seed 265, 13 lawyers, 14 months; seed 38, 14 lawyers, 13 months (`C1900_shortfall`) | PT-M24 decision 11, PT-M25 decision 15, PT-M19e | PT-M27 sub-task 0 is settling it, with seed 265 pinned. |


## Flake log (sub-task 5)

Every CI failure since PT-M23 that was not a lane's own work. The research covered all 203 runs from 2026-12-05 to 2026-12-12; the last row is PT-M23's branch before it merged (7f16755).

Excluded:
- runs a newer push cancelled through `check`'s concurrency group (8 since the merge);
- nightlies cancelled by hand (5);
- failures a lane caused and fixed on its own branch, such as golden snapshots before regeneration or a lane's own guards (PT-M24 to PT-M27).

| Date | Workflow / job | Runs (commit; branch) | What failed | Cause | Fix |
| --- | --- | --- | --- | --- | --- |
| 12-05 to 12-09 | `check` / `static` (`check-timing`) | 47540300873 (7f16755, `main`: attempts 1 and 2), 47577712805 (ffa111f, docs), 48226740112 (c1d384e, PT-M25) | T12's absolute 250 ms gate: four regions 256-271 ms, Hong Kong 250.6-253 ms | slow shared runners: every case slows together. Run alone, the same case reads 194 ms. | re-runs, then PT-M23a's relative gate (PT-M23 decision 20; PT-M23a) |
| 12-09 to 12-11 | `nightly` / `nightly (shard 0)` at its 120-minute limit (also shard 1 on fee6676) | 48368310908 (355cb84, `main`, scheduled), 48424700381 (144b8d0, PT-M25), 48468700683 (fee6676, PT-M26), 48710549904 (d650df0, PT-M26) | the shard was cancelled with no test named: the log is buffered, and nothing printed after "bringing up nodes..." | Three causes, each with its fix:<br>(1) an unbalanced deal. `nightly_durations.json` held 113 of 293 tests, so shard 0 got about 227 minutes of work against 172-195 (PT-M26 decision 13).<br>(2) PT-M15's group replayed its runs. pytest-xdist 3.8 under pytest 9 ignored `xdist_group`, so both of PT-M15's tests played the 80 risk runs: about 40 minutes of four-process pool work twice, on shard 0 every time.<br>(3) probably, a pool that never returned. All four timed-out shard 0s held one pool of four children at cancel. Their PIDs were about 600 after the xdist workers', so that pool started early and was alive about two hours. That is longer than any test's recorded duration (at most 71 minutes). The pool was forked from a multi-threaded xdist worker, and Python's warning about exactly that is in every nightly shard's log. **Not reproduced:** 600 pools forked from xdist workers locally all returned, so the cause is likely but unconfirmed. | (1) the durations were refreshed at 9abb109 (PT-M26 decision 13), and again in PT-M27a from CI's records.<br>(2) pytest-xdist 3.9.0, guarded by `test_xdist_groups.py`.<br>(3) pools start from a fork server, and a per-test timeout names any future hang (`tests/timeouts.py`). Test shards are now 8 rather than 6 (PT-M27a). |
| 12-11 | `check` / `tests (shard 0)` | 48703691153, 48703724164 (3dbdbc0, PT-M26) | `test_mergers.py::test_after_clearance_no_matter_is_adverse_to_a_client`: seed=3, pick=0, collide=1, u=2014 | an inherited bug in PT-M13's merger clearance. It failed on clean `main` 7694fdb too, where the derandomised draw did not reach the example: the merge changed the test's data. | fixed in clearance.py and pinned in `test_mergers.py` (PT-M26 decision 12; ADR PT-0016 3) |
| 12-13 | `e2e` / `e2e (shard 2/3)` | 49051408652 (ff874c8, PT-M27a) | `m2.spec.ts` "create a practice group, set a leader, open a plan": strict mode violation, two links named "Whitney Young" (people 2 and 8) | a game founded from the UI gets a random seed (`ptk/db/saves.py`), and this draw gave two people one name. The spec found the leader's profile by name alone. `main`'s run on the same code passed on another draw. | the spec takes the leader's link from the group's own card and follows that exact link from the People list (PT-M27a) |
| (local) | a session's `make check` | PT-M24 (2026-12-09), PT-M25 (2026-12-09), PT-M19e | `test_billing.py::test_every_entry_balances_and_the_client_book_is_whole` (`C1900_shortfall`: seeds 265 and 38). The saved example then replayed on every later local run. | an inherited bug, found by a local random draw and kept in the session's `.hypothesis/` database. CI never drew it. | `make check` now uses the `ci` profile, so local runs match CI and save nothing (PT-M27a). The bug itself is PT-M27 sub-task 0. |
| 12-13 | `e2e` / `e2e` (01147c7), `e2e (shard 1/3)` (52dd8c9) | 49067961848 (01147c7, PT-M29: attempt 1), 49104887551 (52dd8c9, PT-M29) | `m1b.spec.ts` "hire a first-year class": the 120 s test timeout at line 76, waiting for the Continue button | not found: 2 of 12 PT-M29 runs, 0 of 32 elsewhere; never reproduced locally (PT-M29 decision 11) | failed shards now upload their snapshot and trace (PT-M29); next fix milestone if it recurs |
| 12-05, before the merge | `check` / `static`; `e2e` | static: 47466470381, 47477601920, 47480836062, 47520917726. e2e: 47518317169 (9879e13). Also `main` after PT-M21: 47182373467. | static: T12 as above. e2e: `m1b.spec.ts` "hire a first-year class" (`toHaveText`) | a January turn regenerates about 4,950 rival people, which outlasted the assertion's 5 s default on a CI runner | static: as above. e2e: `continueMonth` waits for the advance response (PT-M23 decision 19). |

Before PT-M27a, the slowest job readings were taken against each job's limit. Two sources were used: the last five successful runs, and every run since PT-M23. Readings with no source named are from the last five.

| Job | Slowest reading (limit) | Share of limit |
| --- | --- | --- |
| `check` test shards | 14.9 min, every run since PT-M23 (30) | 50% |
| `check` static | 12.4 min (30) | 41% |
| `e2e` | **17.1 min** (20) | 86% |
| `determinism` passes | 9.2 min (15) | 61% |
| nightly test shards | **110.8 min** (120) | 92% |
| nightly balance shards | **90.2 min** (120) | 75% |

The readings after PT-M27a are in the brief's "Decisions made" (decision 13): every job at most 62% of its limit.
