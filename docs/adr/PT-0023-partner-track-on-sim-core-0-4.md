# ADR PT-0023: Partner Track on sim-core 0.4

- **Status:** Accepted (PT-M19e, 2026-12-01)
- **Context:** sim-core's `docs/adoption.md` ("0.4", Partner Track), sim-core ADRs SC-0014 (events: subjects and targets), SC-0015 (the recruiting context), SC-0016 (state roots, the log item and the inbox), SC-0017 (org, seats, authority and pitches) and SC-0018 (a release gates on results; each consumer enforces its own no-copy guard). Follows ADRs PT-0019 (0.1) and PT-0020 (0.2). Reece asked for this record as PT-0021; that number was taken by PT-M19's currencies ADR, and he chose PT-0023 (2026-12-01). Reece named the milestone PT-M19d; PT-M19d's brief on `main` (frame rules) took that id while it ran, and he renamed this one PT-M19e (2026-12-01).
- **Exit test:** golden snapshots and `tests/fixtures/state_hashes.json` byte-identical and never re-recorded; every existing test passes unweakened; `make check`, `make e2e` and T12's timing gate within budget.

## Decision

1. **Pin `simcore[db,llm] @ git+https://github.com/Reece77/sim-core@v0.4.0`**, locked. `frontend/src/core/` is 0.4's UI shell (its only change is `toSaveSlug`'s parameter name); `tools/check_vendored.py` pins 0.4's manifest.
2. **The no-copy guard is version-aware** (SC-0018). `test_no_lifted_module_has_a_copy_in_ptk` reads the tag `backend/pyproject.toml` pins, checks that the installed sim-core is that version, and compares every public function and class that a `ptk.sim` module defines with those defined by `simcore._lifted.lifted_through(<pin>)`'s modules, instead of scanning whole packages. A later sim-core release that lifts more code therefore does not break PT until PT pins it. `events` joins `people`, `hiring`, `org` and `actions` as package names no `ptk/sim/` path may take. Two new tests guard the guard. `test_the_guard_reads_the_lifted_modules_of_pts_pin` checks that the lifted list covers every package. `test_every_homonym_is_live` checks that each `HOMONYMS` entry still names a PT definition shadowed by a core name. The two stale entries, the event director's and the pitches' `Candidate`, are gone, because both copies are deleted. On the base commit the guard reported 118 names; it now reports none.
3. **PT-M19a's cuts 3-5** (SC-0016):
   - `GameState(RootState)` declares `__substates__ = SUB_STATES`, and `check_root(GameState)` runs at import. Its class, fields and order are unchanged, so the digest does not move.
   - `ptk.sim.log` keeps `LinkKind` (and `LINK_KINDS`) and re-exports sim-core's `LogItem`, `ParamValue` and `inbox_item` (`firm_id` becomes `entity_id`).
   - `ptk.db.inbox` renders through `simcore_db.inbox.render_items`. It refuses a link kind outside PT's literal where it writes rows, because mypy no longer checks it at the call.
   - `TurnLogRow.firm_id` is written from `entity_id`.
4. **Events (SC-0014).**
   - `ptk/sim/events/` is renamed `ptk/sim/firmevents/`. The records, director, resolution, modifiers, colleagues, render, describe, formulas and template schema are `simcore.events`'s; PT's copies are deleted.
   - PT keeps its vocabulary as an `EventCatalog` and a `TargetScheme("firm", "client", "matter", ("partnership",))` (`firmevents/data.py`; `LawTemplate` binds the catalog), and its world (`LawWorld`: founder, triggers, crises, matter draws, fills, names). It also keeps its 15 effect handlers, registered in `EffectHandlers`, and its text requests.
   - The new `firmevents/content.py` holds ADR PT-0013's rules as `ContentRules`. Subject rule: a restricted template is never about a person flagged `real`. Effect rule: `resign` and `reveal_tag` never land on one.
   - Drafts are validated by `simcore.events.validate` against PT's catalog (`ptk.events.service.draft_rules`), and PT's `validator.py` and `drafts.py` are deleted.
   - The renamed fields are `entity_id`, `party_id`, `project_id` and `area`. `ptk/db/events_io.py` writes them to the same columns and JSON keys (`firm_id`, `client_id`, `matter_id`, `practice`), so no migration is needed.
   - The three event errors are sim-core's, with the same codes.
   - PT-M7's player-only critical-gap gate around engine-queued events is the predicate `crisis_slot_free`. Its call sites queue with sim-core's `queue_event` directly.
5. **Org, seats, authority and pitches (SC-0017).**
   - The seat models are `simcore.org.seat_models`'s, and `FirmLeadership` is an alias of `EntityLeadership` (`committee_*`, `entities`, `.entity()`). `SeatDef` and `SeatsData` subclass `SeatSchema` and `SeatsSchema`.
   - Scores, fit bands, effects, guardrails, `run_holders` (stream `seat_act`), the pitch cycle, reports' voice and term, `build_org_view`, `supervisor_terms`, the org actions' general operations and `work_plans` (stream `delegate`) are the core's.
   - PT keeps eligibility, slots, the managing partner's and group leaders' seats, each seat's rule bodies (registered in `AuthorityKinds`), pitch kinds, candidates, execution and measurement, reports' facts, the action dataclasses and dispatchers. It also keeps `PTDelegation`, which runs plans through PT-M1b's delegate hiring hook.
   - `OrgView.founder_id` is `root_leader_id`.
   - `ptk/db/leadership_io.py` maps the renamed fields back to the stored keys `firm_id`, `exco_elected`, `exco_proposed` and `firms` (no migration).
   - The org and seat errors are sim-core's, with the same codes. A refused one-off now carries sim-core's message, without PT's "(spec 9.4)"; no test or snapshot reads it.
6. **Hiring's phases and actions (SC-0015).**
   - `recruitment/phases.py` is `PTRecruiting`, PT's `RecruitingContext[GameState, LedgerEntry, LogItem]`. It holds the scales and local scales, offices, overheads, summer pay, the COO's rent and the campus calendar as intake rules: groups keyed (year, tier index, search id), the CHRO's lift as the adjuster, summer months as trial months. It also holds PT's morale extras (manager term, then pro bono), event modifiers, the lateral market's pull, the founder's terms, prestige as standing, PT's checks, its accounts and its words (`HiringText`, every template key and memo unchanged).
   - `turn.py`, `setup.py`, the API and every caller call `simcore.hiring.phases`, `actions`, `rules` and `records` directly, with PT's stream names (`hiring`, `morale`, `resign`, `tags`, `campus`, `people_gen`).
   - `recruitment/actions.py` keeps the action dataclasses and `apply_hiring`. Its `Outcome` is sim-core's generic `Outcome` parameterised on PT's types (an alias, not a class).
   - The `with_*` upserts for people and hiring records are `simcore.hiring.records`'s. The delegate hook's views are `simcore.hiring.hook`'s.
   - The hiring errors are sim-core's, with the same codes.
   - PT's own laterals are renamed so they no longer share the core's names: `partnership.laterals.resolve_lateral_offers` and `open_lateral`. No class in the digest moves.
7. **The state digest keeps recorded names** (PT-0020 decision 2).
   - `state_cache.LIFTED` gains `simcore.events.models.{ColleaguePair, Effect, EventChoice, EventRequest, EventsState, GameEvent, Modifier, QueuedEvent, Storyline, TextRequest}`, mapped to `ptk.sim.events.models.*`.
   - The six seat-model keys move to `simcore.org.seat_models.*`, with the same recorded values (`EntityLeadership` maps to `ptk.sim.org.seat_models.FirmLeadership`).
8. **Fixes taken from 0.4.** Hidden fields without a default use `hidden_field()`, in `matters/models.py` and `risk/models.py`. `simcore.kernel.hidden.hidden_field` is in ruff's `extend-immutable-calls`. `ptk/sim/dates.py` keeps PT's January 2005 default.

## Not taken (sim-core 0.5)

`automation/`, `founder/` and `family/`; PT's risk cases on `Case` and votes on `Body`; core action dataclasses for hiring and org; `TurnContext` generic over the root. These are sim-core's own cut-to-0.5 list. PT's phases keep their `cast` to `GameState`.

## Consequences

- The work ran as three parallel lanes (events, org, hiring) from one base commit and was merged on the adoption branch. Each lane, and the merge, passed golden and all nine state-cache runs with the fixture files byte-identical to the base.
- Tests changed only in imports, renamed fields and new call shapes (for example `critical_open(state.events, firm)`, `template_problems(templates, CATALOG)`). No assertion was loosened, no expected value changed, and no test was removed or skipped. New tests: the guard's two checks (decision 2) and `test_firmevents_content.py` (ADR PT-0013's rules through `ContentRules`).
- The API schema and the generated client are unchanged; there is no migration.
- PT's own code now holds only law. A sim-core release that lifts more code is checked against PT only once PT pins it.
- T12 (`make check-timing`, alone), gate minimum of five, branch against `main` `a4e6be6` on the same machine: two offices 141 / 142 ms, the 2006 merger and verein 172 / 161 ms, the 2025 merger 229 / 229 ms, 150 lawyers in 2025 121 / 128 ms, and in 2034 127 / 126 ms. All are within the 250 ms budget.
- Found during the adoption and not caused by it: `tests/property/test_billing.py::test_every_entry_balances_and_the_client_book_is_whole` fails on the Hypothesis example seed=38, lawyers=14, months=13 (a `C1900_shortfall` client-book line from PT-M15's client-money misuse). It fails identically on `main` `a4e6be6` with sim-core 0.3, and Hypothesis's unseeded search reaches it only sometimes (one of the four full runs made during this milestone), so it can turn CI red at random. It is reported to Reece and not fixed here.
