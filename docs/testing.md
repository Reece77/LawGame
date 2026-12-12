# Testing and CI

How Partner Track's tests run on CI, and the rules that keep a lane's CI red only for that lane's own work. PT-M27a wrote this page. Update it when a workflow, a shard count or a profile changes.

## The workflows

| Workflow | When | Jobs (limit each) | Passes when |
| --- | --- | --- | --- |
| `check` | every push and pull request | `tests (shard 0-2)` (`make check-shard`, 30 min), `static` (vendoring, lint, types, timing, API sync, front end; 30 min) | the job named `check` |
| `e2e` | pull requests and `main` | `e2e (shard 1-3/3)` (`make e2e-shard`, Playwright's `--shard`; 20 min) | the job named `e2e` |
| `determinism` | `main`, and on demand | `golden (pass 1-2)` (15 min) | both passes |
| `nightly` | 04:17 UTC on `main` if it changed, and on demand (`gh workflow run nightly.yml --ref <branch>`) | `balance (shard 0-9)` (120 min), `balance-summary` (15), `nightly (shard 0-7)` (120), `properties` (60; `main`'s scheduled run, or on demand with `-f explore=true`), `durations` | the job named `nightly` |

**Time limits keep headroom (PT-M27a sub-task 3).** Every job must finish within 75% of its limit. When a job nears that, add a shard or make the tests faster. Never raise a limit.

## Per-test timeouts (sub-task 1)

`tests/timeouts.py` gives every test a limit, which covers setup, call and teardown. When a test runs past its limit, it fails by name and the rest of the run goes on:

1. The test's process prints `TIMEOUT <node id> after N s` and every thread's stack to the job's log.
2. The process stops the test's process-pool children, so a pool that never returns breaks.
3. `TestTimeout` is raised in the test.

If the test is still running after `--test-timeout-grace` (120 s), `faulthandler` prints the stacks and ends the process. Under xdist, the controller then reports "worker crashed while running <node id>" and starts a fresh worker.

| Where | Limit |
| --- | --- |
| `check` (`make check-shard`, `check-backend`, `check-fast`, `check-timing`), `balance-summary`, `properties` | 900 s (`TEST_TIMEOUT`). Check's tests take well under a minute each on CI. |
| the nightly's test shards | 3 times the test's recorded duration (`tests/nightly_durations.json`), at least 900 s and at most 5,400 s, which is 75% of the job's limit (`NIGHTLY_TIMEOUT`) |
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

