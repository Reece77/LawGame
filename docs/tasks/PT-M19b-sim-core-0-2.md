# PT-M19b: sim-core 0.2, the lift (SC-2b)

**Goal:** the second half of `docs/sim-core-plan.md` step 2. Partner Track's general modules move into `sim-core` behind its 0.1 interfaces and are released as `v0.2.0`. Partner Track then depends on 0.2 and deletes its copies, **with golden snapshots and `tests/fixtures/state_hashes.json` unchanged** (plan decision 8). After this, the world framework (PT-M19) and Plaza start on a shared core, and v3's ports from Tech Startup Tycoon go into `sim-core`, not into a Partner Track copy.

**Plan:** `docs/sim-core-plan.md` §2 (marks), §2.4 (the five asks), §4 (streams), §5 step 2, §6 (guard tests), §9 (Reece's decisions) · **sim-core:** `docs/adoption.md`, ADRs SC-0001 to SC-0011 · **ADR:** PT-0019 (amend it, or add PT-0020 for 0.2) · **Depends on:** `pt-m19a-done` · **Lane:** runs alone, in two repositories: `Reece77/sim-core` (this session is the one Reece names to write it) and `Reece77/LawGame`. Tech Startup Tycoon stays read-only.

## Scope

1. **The lift into `sim-core`,** using Partner Track's versions as the base (plan decision 4): `people/` (generation, attributes and the reveal, morale, familiarity, retirement), `hiring/`, `org/` (seats, authority and pitches), the `actions/` framework, the `events/` framework (director, templates, the LLM's text kinds) and the UI additions `adoption.md` lists (`formatHours`, `formatBpShort`, the strain band, one range shape). Law-specific parts stay in Partner Track behind providers (practices, matters, partnership pay, bar rules). Each lifted module meets the plan's guard tests (§6), and the three fixture consumers (`pt_like`, `tst_like`, `plaza_like`) exercise it.
2. **Case machinery and the governing body from PT:** `CaseKind`'s per-kind draw policy (`adoption.md`), so that PT's claims, discipline cases and inquiries reproduce their draws; the governing body's weights resolved (show PT's points are always whole, or widen `Member.weight` to exact rationals). If PT's draws can't be reproduced, that part waits for 0.3 (the plan's cut line).
3. **The cut line:** `automation/`, `founder/` and `family/` lift only if they reproduce exactly; otherwise they go to 0.3, as the plan allows. The entry type and balances keyed by currency (PT-M19a's cuts 1-2) are **not** in this milestone: they change the state's hashes, so PT-M19 takes them as a feature change with a recorded re-record. PT-M19a's cuts 3-5 (`GameState` as a `CoreState`, `LogItem`, inbox rendering) are in scope only if hashes stay unchanged.
4. **Release `v0.2.0`** in `sim-core` with its changelog and `adoption.md` updated, after its own `make check` and the consumers' snapshot runs pass.
5. **Partner Track on 0.2:** pin the tag (the pin test), delete every lifted copy (`test_core_adoption.py` extended to the new modules), and keep `VENDORED.md` to what is still ported.

## Out of scope

Any change to a result. TST's adoption (SC-3, a TST session after its v6 closes). Plaza. New features of either game.

## Acceptance criteria

- [ ] `sim-core` `v0.2.0` is tagged; its `make check`, guard tests and three consumers pass.
- [ ] Partner Track pins `v0.2.0`. Golden snapshots and `state_hashes.json` are **unchanged and never re-recorded**; every existing test passes unweakened.
- [ ] No lifted module has a copy left in `ptk/` (test); `VENDORED.md` lists only files still ported.
- [ ] Every move that couldn't meet the exit test is listed as a cut for 0.3 in the brief and in `adoption.md`.
- [ ] T12: the median of five at most 200 ms on CI (PT-M18's level: 162 ms).
- [ ] `make check`, `make e2e` and the nightly green; merge with `Milestone-Tag: pt-m19b-done`.

## Decisions made

1. **The state digest keeps recorded names (Reece, 2026-11-28).** PT's `Digester` hashes `dc:{module}.{qualname}` and the fields in order, so moving any class held in the state changed every hash with no value changed. Asked and decided: `ptk.balance.state_cache.LIFTED` maps each lifted sim-core class (and PT's six seat models, whose package `org` became `firmorg`) to the name it was recorded under, one to one, with a test (each side unique, each class exists, no live PT class carries a recorded name, other classes digested by their own names). `state_hashes.json` is not re-recorded. A lifted class keeps its field order and values; only its module and field names change.
2. **What lifted** (ADR PT-0020; sim-core SC-0012): people (all but the founding build), `fastcopy`, hiring's models and offer, morale and resignation formulas, org's models and formulas, the action dispatcher (as sim-core's `ActionRegistry`), the case draw policy, exact vote weights and the UI additions. General names in sim-core (no game nouns): entity, observer, area (PT's practices), tier, admissions, founding member, unit kind, channel; PT's rules behind them in `ptk/sim/staff.py`, `recruitment/channels.py`, `recruitment/costs.py`, `firmorg/kinds.py`, `player_actions.py`.
3. **PT paths renamed so nothing shadows a sim-core package:** `hiring/` → `recruitment/`, `org/` → `firmorg/` (its `org.actions` module-name check in `balance/game.py` and `automation/run.py` still matches, unchanged), `actions/` → `player_actions.py`, `people/founder.py` → `founding.py`.
4. **Cases (brief item 2).** sim-core 0.2 adds `CaseKind.draws`: `IntegerDraws` (0.1's, the default) and `UniformSlots` (PT's vector-a-month draws). `tests/unit/test_core_cases.py` shows it reproduces, from PT's own streams and spans, every stage end and the outcome of a claim, a discipline case and an inquiry (25 seeds each). PT's cases themselves stay PT's (cut 5).
5. **Votes (brief item 2).** PT's points are not always whole (2.5-point lockstep steps; promises of any size), so `Member.weight` widens to exact `Fraction`s (sim-core 0.2). PT's votes stay PT's (cut 5): `Vote.yes_weight` is a float in the digest.
6. **One range shape:** `{lo, hi}` (PT's, and the engines' `Span`), with the strain band and PT's `byStrength`, in sim-core's `ui/`. PT's `lib/format.ts`, `lib/attr.ts`, `components/AttributeRange.tsx` and their tests are deleted; their cases are in the shell's tests (`src/core/lib/*.test.ts`, which PT runs). `formatBpShort`'s comment said 7685 -> "76.9%", which `toFixed` gives as 76.8%: the comment and test say 7690.
7. **Tests changed** (none weakened): imports; the renamed fields (`entity_id`, `observer_id`, `tier`, `admissions`, `founding_member`, `area_tenths`, `tiers`, `area`, `entity_units`/`entity_plans`, `channel == "campus"` for `HiringPlan.campus`); `generate_person` → `new_person` and `initial_strain` → `starting_strain` (PT's bindings of sim-core's functions); `test_core_adoption.py`'s hidden-field table names `simcore.people.models.Person`. New: `test_core_cases.py`, the lifted-module and people tests in `test_core_adoption.py`, the alias-table test in `test_state_cache.py`.
8. **Release order.** sim-core's CI gained a `downstream` job (plan guard 12): Partner Track at a fixed commit, its environment with the candidate installed in place of its pin, its golden snapshots, all nine state-cache runs and the core tests. `release` needs it. The `v0.2.0` release commit names this branch's lifted commit; PT then pins the tag.

9. **T12 readings** (this container, `make check-timing`, median of five / gate minimum): two offices 162 / 150 ms (PT-M18's level, 162), the 2006 merger 194 / 168, the 2025 merger 229 / 227 (a reading; PT-M19a's 225), December 2025 139 / 133, December 2034 155 / 140. Every gate is within 250 ms. CI's readings are in the pull request.
10. **Local exit-test runs on the candidate:** the whole suite with the golden seeds (`-m "not timing and not nightly"`), all nine 132-month state-cache runs (`tests/balance/test_state_cache.py`, nightly marker included) and `make e2e` (26 passed), before the tag; sim-core's `downstream` job repeats the golden and state-cache runs in CI.

11. **The `determinism` workflow (rule 3 evidence, then fixed):** its job ran the golden seeds twice, serially, inside a 15-minute limit, and was cancelled on every recent run, on `main` as on this branch (main: 2026-11-26 23:48, 11-27 00:59, 21:24, 11-28 02:56, 14:30, all `cancelled` at about 15 minutes). The limit is not raised: each pass now runs the seeds in parallel workers (`-n auto`), still two separate runs whose results must both equal the snapshots.

## Cuts to 0.3 (also in sim-core's `docs/adoption.md`)

1. Hiring's phases and actions (searches, campus, payroll, morale and departures, tag reveals, the delegate hook): ten PT domain imports and `GameState`; needs a recruiting-context provider.
2. Org's phases, rules, delegates, reports and actions; seats, authority and pitches: sixteen domain imports, law-shaped seat data.
3. The events framework (director, triggers, effects, templates, render, colleagues, text kinds; `ptk/events/` service and validator): its records carry a client, a matter and a practice in digest order.
4. `automation/`, `founder/`, `family/`: the plan's cut line.
5. PT's risk cases on `Case` and votes on `Body`: richer records in the digest; claimants' drops and offers are events the machinery does not run.
6. PT-M19a's cuts 3-5 (`GameState` as a `CoreState`, `LogItem.entity_id`, the inbox render). Cuts 1-2 stay PT-M19's.

These cuts are for the milestone's size and its no-redesign rule, not because a draw was shown irreproducible: each needs an interface (a provider or a subject model) designed first.

## Follow-ups

- sim-core 0.3: the cuts above, starting with the recruiting-context provider (hiring's phases), which Plaza's recruiting needs first.
- sim-core's `downstream` job pins a PT commit; point it at PT's `main` (or the next lane's branch) in each release.
- Plaza's upgrade to 0.2 (its own sub-task): `ui/lib/attr.ts`'s `{lo, hi}` (no Plaza screen uses it yet).
- The mypy `Literal` channel types now meet sim-core's `str` in two places (`recruitment/hook.py`, `firmorg/delegates.py`) with a `type: ignore`; a PT-side `cast` helper would read better.
