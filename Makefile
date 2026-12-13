# Root tasks. Recipes avoid shell-specific syntax so they run under sh and cmd.exe.

.PHONY: check check-fast check-backend check-lint check-shard check-timing check-api check-frontend check-vendored dev gen-api golden e2e e2e-shard balance nightly balance-shard balance-summary nightly-shard nightly-properties

# PT-M27a sub-task 1 (docs/testing.md): every test run has a per-test limit, so a hang fails one
# test by name instead of a whole CI job (tests/timeouts.py). Check's tests take under a minute
# each on CI; 15 minutes is a hang. The nightly's limit is five times a test's recorded
# duration (at least 30 minutes, at most 90: 75% of the job's 120); a test's time varies up to
# fourfold between runs (golden seed 2: 218-1,549 s).
TEST_TIMEOUT = --test-timeout 900
NIGHTLY_TIMEOUT = --test-timeout 1800 --test-timeout-factor 5 --test-timeout-cap 5400

check: check-vendored check-backend check-timing check-api check-frontend

check-vendored:
	python3 tools/check_vendored.py

check-backend:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest -q -n auto -m "not timing and not nightly" $(TEST_TIMEOUT)

# PT-M11: CI's `check` runs the lint half and the tests (in SHARDS shards) as parallel jobs.
check-lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy

SHARDS = 3
SHARD = 0
check-shard:
	python3 tools/test_shard.py $(SHARDS) $(SHARD) --run

# Turn-time budgets run alone, after the parallel suite (TST's check-timing; PT-M5 T12).
check-timing:
	cd backend && uv run pytest -q -n 0 -m timing -s $(TEST_TIMEOUT)

# For local iteration only: the same without the golden seeds.
check-fast:
	cd backend && uv run ruff check . && uv run mypy && uv run pytest -q -n auto -m "not timing and not nightly" --ignore=tests/golden $(TEST_TIMEOUT)

# The generated client must match the API (ADR-0009).
check-api:
	cd frontend && pnpm gen:api && git diff --exit-code -- src/api

check-frontend:
	cd frontend && pnpm lint && pnpm typecheck && pnpm test

# The balance runner (docs/balance-targets.md, PT-M7): five strategies x 10 seeds x 132 turns,
# plus T5's difficulty runs and the T8/T9 variants; prints every target, exits 1 on a gate.
balance:
	uv run --project backend python tools/balance_runner.py --runs --long

# The long balance tests (CI: nightly.yml; dispatch it on a branch for long runs).
nightly:
	cd backend && uv run pytest -q -n auto --dist loadgroup -m nightly -s $(NIGHTLY_TIMEOUT)

# PT-M18 sub-task 2: CI's nightly in parallel jobs. The balance run by seed range (each shard
# saves its runs; the summary reads them all and prints every target, exiting 1 on a gate) and
# the nightly tests dealt by recorded duration (tests/nightly_shards.py).
# PT-M27a sub-task 3: twelve balance shards and eight test shards (from eight and six), so each job
# finishes within 75% of its 120-minute limit (docs/testing.md).
# The balance seeds are dealt by recorded cost (tests/balance_shards.py), not by range; the
# summary writes each seed's cost for the next refresh of tests/balance_seed_costs.json.
BALANCE_SHARDS = 12
BALANCE_SHARD = 0
balance-shard:
	uv run --project backend python tools/balance_runner.py --runs --long --shard $(BALANCE_SHARD)/$(BALANCE_SHARDS) --save balance-results/shard-$(BALANCE_SHARD).pkl

balance-summary:
	uv run --project backend python tools/balance_runner.py --runs --long --summary balance-results --costs-out balance-seed-costs.json
	cd backend && PTK_BALANCE_RESULTS=balance-results uv run pytest -q -n 0 -s -m balance_run $(TEST_TIMEOUT)

NIGHTLY_SHARDS = 8
NIGHTLY_SHARD = 0
# `-o addopts= -v`: one line per test as it finishes (with PYTHONUNBUFFERED, live in CI's log).
nightly-shard:
	cd backend && uv run pytest -o addopts= -v -n auto --dist loadgroup -m "nightly and not balance_run" -rA --nightly-shard $(NIGHTLY_SHARD)/$(NIGHTLY_SHARDS) --nightly-durations-out nightly-durations/shard-$(NIGHTLY_SHARD).json $(NIGHTLY_TIMEOUT)

# PT-M27a sub-task 2 (docs/testing.md): the property tests on fresh examples, `main`'s nightly
# only. HYPOTHESIS_SEED makes a run repeatable (CI passes its run id).
HYPOTHESIS_SEED = 0
nightly-properties:
	cd backend && uv run pytest -q -n auto tests/property --hypothesis-profile explore --hypothesis-seed $(HYPOTHESIS_SEED) $(TEST_TIMEOUT)

golden:
	cd backend && uv run pytest tests/golden -q --update-golden

gen-api:
	cd frontend && pnpm gen:api

e2e:
	cd frontend && pnpm exec playwright test

# PT-M27a sub-task 3: CI's e2e in parallel jobs (Playwright's own --shard).
E2E_SHARDS = 2
E2E_SHARD = 1
e2e-shard:
	cd frontend && pnpm exec playwright test --shard $(E2E_SHARD)/$(E2E_SHARDS)

dev:
	cd backend && uv run python ../tools/dev.py
