# ADR PT-0020: Partner Track on sim-core 0.2

- **Status:** Accepted (PT-M19b, 2026-11-28)
- **Context:** `docs/sim-core-plan.md` step 2 (SC-2's lift half, run as PT-M19b), sim-core's `docs/adoption.md` ("0.2"), sim-core ADR SC-0012. Follows ADR PT-0019.
- **Exit test:** golden snapshots and `tests/fixtures/state_hashes.json` unchanged and never re-recorded; every existing test passes unweakened; `make check`, `make e2e`, the nightly and T12's gate. A move that could not meet it in this milestone is cut to sim-core 0.3, below.

## Decision

1. **Pin `simcore[db,llm] @ git+https://github.com/Reece77/sim-core@v0.2.0`**, locked (`tests/unit/test_core_pin.py`).
2. **The state digest keeps recorded names (Reece, 2026-11-28).** `ptk.balance.state_cache.Digester` names a dataclass `module.qualname`; `LIFTED` maps each class lifted into sim-core, and each of PT's own state classes whose package was renamed (the seat models, `org` → `firmorg`), to the name it was recorded under, one to one, so a moved class (whose field order and values are unchanged) digests as before. `test_lifted_classes_keep_their_recorded_names_one_to_one` checks the table.
3. **Lifted and deleted** (`test_no_lifted_module_has_a_copy_in_ptk`): `ptk/sim/people/` (but the founding-partner build, now `ptk/sim/founding.py`), `ptk/sim/fastcopy.py`, hiring's models and offer, morale and resignation formulas, org's models and formulas, and the action dispatcher. PT's remaining modules are renamed so none shadows a sim-core package: `ptk/sim/recruitment/` (was `hiring/`; PT's channels in `channels.py`, energy, fees, benefits and rent in `costs.py`), `ptk/sim/firmorg/` (was `org/`; unit kinds and plan constants in `kinds.py`; its module name still ends `org.actions`, which `balance/game.py` and `automation/run.py` test), `ptk/sim/player_actions.py` (was `actions/__init__.py`; PT's kinds registered with sim-core's `ActionRegistry`, hiring as the fallback, as the dispatcher's last branch was).
4. **PT's rules for the general people code** are `ptk/sim/staff.py`: `new_person` (a lawyer's school tier drawn first with schools.yaml's shifts, admission in the home jurisdiction past trainee, partners' portability, the `us` name pool), `starting_strain` (stream `strain`), `people_phase` (PT-M6's modifiers as the strain factor). `GameData.area_keys` names the practices as sim-core's areas; `ResignBalance.lateral_market_pull` gives sim-core's name for `lateral_market_heat`.
5. **Renamed fields** (sim-core's general names; values and order unchanged; DB columns and API fields unchanged): see sim-core `docs/adoption.md` 0.2, item 2.
6. **Errors:** `InvalidPersonError`, `UnknownKnowledgeActionError` and `InvalidActionError` are sim-core's, re-exported with the same codes.
7. **Cases and votes:** sim-core's `UniformSlots` draw policy reproduces PT's claims', discipline cases' and inquiries' stage ends and outcomes from PT's own streams (`tests/unit/test_core_cases.py`). PT's points are not whole (2.5-point steps, promises of any size), so sim-core widens `Member.weight` to `Fraction`. PT's cases and votes stay PT's for 0.2 (cut 5).
8. **UI:** `frontend/src/core/` is sim-core 0.2's `ui/` (ranges `{lo, hi}`, the strain band, `formatHours`, `formatBpShort`); PT's `lib/format.ts`, `lib/attr.ts` and `components/AttributeRange.tsx` and their tests are deleted (their cases are in the shell's tests). `tools/check_vendored.py` pins 0.2's manifest.

## Cuts (to sim-core 0.3)

1. Hiring's phases and actions, the campus cycle, payroll and the delegate hook: PT domain imports (pay scales, offices, macro, pro bono, rankings, reputation) and `GameState`; a recruiting-context provider is a redesign.
2. Org's phases, rules, delegates, reports and actions; seats, authority and pitches.
3. The events framework (its records carry a client, a matter and a practice; law triggers and effects).
4. `automation/`, `founder/`, `family/` (the plan's cut line).
5. PT's risk cases on `simcore.cases.Case` and its votes on `simcore.governance.Body`: their records carry more than sim-core's and are in the digest; claimants' drops and offers are monthly events sim-core's machinery does not run.
6. PT-M19a's cuts 3-5 (`GameState` as a `CoreState`: the root's digest structure would change; `LogItem.entity_id`; the inbox's render half). Cuts 1-2 (entry type, currency-keyed balances) are PT-M19's, as its brief says.

## Consequences

- The tests changed only in imports, the renamed fields and functions above, and new parameters (`starting_strain` for `initial_strain`'s stream); none is weakened. Two new test files: `test_core_cases.py` and PT-M19b's half of `test_core_adoption.py`.
- PT-M19's world framework builds on 0.2; v3's ports from TST go to sim-core.
