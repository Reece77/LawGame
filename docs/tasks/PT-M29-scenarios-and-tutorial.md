# PT-M29: Scenarios, challenges and the tutorial

**Goal:** more ways to start and a way in for a new player. Two new starts: a 2010 New York boutique founded after the crash, and a 2010 London firm. Set challenges with goals and a ranking. A guided tutorial for the first months, because a new player's first hour is the experience the playtest scores first ("first-hour clarity").

**Outline:** `docs/v3-outline.md` (phase 3) · **ADRs:** PT-0013, PT-0014 (macro history), PT-0015 (the seeded world), new **PT-0030** (starts after 2005: the world's state at a later start) · **TST to port into Partner Track (not `sim-core`):** `modes/` (scenarios, challenges, custom starts, rankings, the tutorial and its config, continue-until). They stay in `ptk/` for now; lifting them is a follow-up, because PT-M28 is phase 3's only `sim-core` writer · **Depends on:** `pt-m27-done` for building; sub-task 1 may start at once · **Lane:** B.

## Lane

- **Owns:** `ptk/sim/modes/` (new, ported), `scenarios.yaml`'s new starts and challenges, the tutorial's steps and screens, the main menu's mode choice, RNG ids **350-359**.
- **Must not:** write to `sim-core`; retune another system's keys.

## Sub-tasks (commit after each)

1. **Design note and frame check** `docs/research/scenarios.md`: what a start in 2010 needs (rivals, clients, people, macro and FX history already played to that month, and how to build that world: by simulating 2005-2009 unseen, or by seeding it directly; ADR PT-0030 decides), the 2010 London start's rules (England and Wales, sterling books), five to eight challenges with goals and limits, and the tutorial's steps (first hire, first matter, first pitch, the first December). **Frame check:** list missing hooks; stop and report before building if any are missing.
2. **Port TST's `modes/`** into `ptk/sim/modes/`, recorded in `VENDORED.md` as ported.
3. **The two 2010 starts,** each with a balanced founding (capital, book, revolver) and its own T5-style survival reading.
4. **Challenges and rankings:** goals, limits and a score; rankings kept per save directory.
5. **The tutorial:** a guided first six months that points to the screen and the decision, can be skipped, and never changes the game's rules.
6. **Screens and e2e:** mode choice on New Game; e2e: start 2010 London, finish the tutorial's first step, start a challenge.

## Acceptance criteria

- [ ] A 2010 start's world matches what a 2005 game would show in January 2010 for rivals' sizes and macro history (printed against T11's history to 2025).
- [ ] Each new start survives its first three years on standard difficulty on 80-95% of seeds 1-40 (printed and gated).
- [ ] The tutorial changes no result (golden snapshots unchanged with it on or off).
- [ ] T1-T24 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m29-done`.

## Decisions made

1. **Sub-task 1 (2026-12-12): design note and frame check** in `docs/research/scenarios.md`; ADR PT-0030 proposed (play 2005-2009 unseen with the player's firm dormant; the world's calendar stays January 2005; a 2010 start plays 300 months to December 2034). Measured on `main` at `cecdbc5`, seeds 1-3: the turn runs 60 months with the player's firm emptied (about 5 s), and every real rival's revenue in January 2010 equals a 2005 game's.
2. **The frame check found missing hooks** (the note's Part E2: 14 items in game creation, books, the partnership's founding, reputation's seed, the book card, the home region and currency, and the action dispatchers). Building has stopped until they are settled (the brief's sub-task 1). The note's Part F asks three questions.
3. **Reece's answers (2026-12-12, "Yes" to the note's proposed defaults):** (a) ADR PT-0030 accepted as proposed (the world played unseen; the calendar stays January 2005; a 2010 start plays 300 months). (b) This lane builds hooks E2.1 (1-7) and E2.3 (14), each inert at its default so a 2005 game is unchanged (golden snapshots and the state cache unchanged). (c) Option (b) for London: PT-M29 ships the New York 2010 start; the London 2010 start waits for hooks E2.2 (8-13) and a decision on sterling books, as a follow-up. The acceptance criteria are read for the New York start only.
4. **Sub-task 2 (2026-12-13): the port and the hooks.** After `pt-m27-done` (main at `7a5fa1f`).
   - **Hooks 1-6** (`ptk/sim/setup.py`): `new_world` builds the world with the player's firm dormant; `found_firm` founds it on a world in `state.turn`, sharing `new_game`'s helpers. `new_game` keeps its order and draws, so a 2005 game is unchanged. A unit test shows a founding on the world at turn 0 gives `new_game`'s people, books, partnership and reputation exactly. Books after turn 0 (`matters/setup.founders_books(turn=)`) read that month's demand (the base times the macro history's factor, no noise or season), its wallets and the rivals' live appeal on the panels (the 2010 panels hold firms that exist only in the played world); a real client history has failed by then is never in a book. `partnership/setup.founding_firm(turn=)` returns the firm's record. `reputation.phase.seed(only=)` seeds one firm and keeps the rest.
   - **Hook 7** (`matters/rates.client_indexes`): the book is the clients with `since_turn == founded_turn`, and its windows count from `founded_turn`. The card's January rise (`yearly_rise`) still skips only the world's first January, so a firm founded in January 2010 rises with the market that month, as its dormant record did in 2006-2009 (its index starts at the market's, 1.232 on seed 1).
   - **Hook 14** (`ptk/sim/action_checks.py`): `check_action` before `player_actions.apply_action` (which automation's approvals use), `firmorg.actions.apply_org_action` and a delegate's hiring request (`PTDelegation.apply`, by `REQUEST_KINDS`; the test caught `ReferenceCheckRequest`, now mapped). Only the challenges' check is registered, and it returns at once without a challenge.
   - **The founding's people** come from a generator seeded by one draw on stream `scenario_people` (350) in the founding month (ADR PT-0030 3), so no founder shares a draw with the world's `people_gen` keys. The dormant firm is lent no cash (TST lends it 10^15): its insurance premiums run its dormant cash negative, which no rival reads, and the comparison in the design note was measured this way.
   - **Cleared at the founding** (`modes.world.clear_dormant`; measured on seed 1): 19 auto-answered events, five insurance policies, twelve billing months, two press moments, reputation's causes and the list rows and year records. Rivals' statements and every counter are kept.
   - **Not ported:** `rankings.py` (PT-M16 ported its pattern), `serial.py`, `continue_until.py` (PT-M7a's Holiday is Partner Track's continue-until, TST 17.1's pattern) and the custom-scenario editor (`custom.py`, `custom_config.py`; a follow-up). A verdict does not end the game: TST's `scenario_done` would be a new game state, so the campaign plays on with the verdict and score in the mode.
   - **The New York 2010 founders** use existing backgrounds (a trial lawyer, the player's, and an M&A partner aged 49), with restructuring brought by a third-year associate and a paralegal. A new `restructuring_partner` background would be selectable at every start (backgrounds have no per-start flag), which is beyond this brief; it is a follow-up.
   - **Challenges:** six of the note's seven. The City challenger waits for the London start (Decisions made 3).
5. **Sub-task 3 (2026-12-13): the New York 2010 start's founding** (my own keys, `scenarios.yaml` `ny_2010_boutique`). `steady` (with `fill_seats`) from January 2010, standard difficulty, seeds 1-40, the firm not dissolved by its 36th month (`ptk.balance.later_starts survival`):

   | Capital | Revolver | Alive | Dissolved seeds |
   | --- | --- | --- | --- |
   | $500,000 | $750,000 | 30 of 40 (75%) | 3, 5, 7, 14, 17, 22, 27, 28, 34, 37 |
   | $700,000 | $1M | 38 of 40 (95%) | 17, 27 |
   | **$600,000** | **$1M** | **35 of 40 (88%)** | 14, 17, 22, 27, 34 |

   Kept: $600,000 and $1M, the 2005 spin-out's money, in the band's middle (32-38 seeds). The firms that fail run out of cash in 2010 before their first collections, as the 2005 spin-out's do. Staff unchanged.
6. **The world against a 2005 game** (acceptance criterion 1; `later_starts world`): on seeds 1-2, 107 real rivals in January 2010, worst trailing-revenue gap 0.07% (seed 1) and 0.00% (seed 2), no status difference, macro history equal; the gap is the 2005 game's player taking a little work from rivals (`offset_cents`), so the nightly gates it within T11's band (`rivals.pin.band`), with status and macro history equal, and prints T11's measure on the 2010 start played to December 2025.
7. **Sub-task 4: rankings** are `rankings.json` beside the saves (`ptk.db.challenge_rankings`), written after the turn's transaction when a challenge is judged, never inside the save, so they change no result. Each challenge keeps its `challenges.rankings_kept` (10) best: successes by score, then the earlier month; failures after them. A failure is recorded with score 0.
8. **Sub-task 5: the tutorial** is six steps (`data/tutorial.yaml`), each ticked by reading the state or the kinds of the player's actions in the decision log (`ptk.sim.modes.tutorial.step_done`), recorded once ticked in the save's `tutorial` row after a turn's or action's own transaction. It is off unless New Game (or `ptk new-game --tutorial`) turns it on. Checked: a year with it on and off gives the same snapshots, entries, log and state (`tests/integration/test_pt_m29_api.py`), and golden seed 1 with it on matches its snapshot (nightly).
9. **Sub-task 6:** New Game offers Campaign or Challenge (challenges filtered to the chosen start and difficulty) and the tutorial; the header shows the challenge and its verdict; Rankings gains a Challenges tab. The e2e (`e2e/m29.spec.ts`) is read for the New York start (Decisions made 3). New errors: `invalid_mode` 400, `challenge_refused` 409.
10. **Merging main (2026-12-13):** PT-M28 (main at `580c4e8`) took schema v24, so PT-M29's migration is `0025_modes`, chained after `0024_talks`; both lanes' rows sit together, main's first (streams 340-342 then 350, sub-states `talks` then `modes`). PT-M28 pinned sim-core 1.1, whose lifted `simcore.talks` defines `check`, so the challenges' limit check is `check_limits` (renamed, not listed as a homonym; `test_core_adoption.py`). PT-M27a (main at `bff32c3`) deals the nightly by recorded duration, so PT-M29's three nightly tests joined `tests/nightly_durations.json` at their readings on this branch's nightly (golden with the tutorial 733 s, the 2010 world 538 s, survival 365 s; each well under the 1,800 s floor of its limit), and both later-start pools were checked under the fork server (seeds 1-2 survive 36 months; seed 1's world equal).
11. **`m1b` on CI (not settled: recorded, with evidence capture added).** `e2e/m1b.spec.ts` ("hire a first-year class through the campus cycle") timed out at its 120 s limit at `m1b.spec.ts:76`, waiting for the Continue button, on this branch's CI at `01147c7` and `52dd8c9`: 2 of 12 runs, against 0 of 32 runs on `main` and the other lanes' branches over the same week (it passed in 33-52 s on each). It never failed here: 12 of 12 runs alone, 2 of 2 runs of CI's shard 1/3, 8 of 8 with every core busy, and a 60-seed headless sweep of the same 22 months found no game ending and no turn over 3.1 s. Nothing on this branch ends a game or changes New Game's request for a campaign (both identical to `main`). On the head that merged, all four CI runs of `m1b` passed (37.0, 46.8, 35.6 and 37.0 s). The `e2e` shards now upload `frontend/test-results/` (the page snapshot and trace) when they fail, so the next such timeout can be read; it goes to the next fix milestone if it recurs.

## Follow-ups

1. **The London 2010 start** and the City challenger challenge: hooks E2.2 (8-13: a home region apart from the reporting region, sterling books, London's rankings, reputation and intake), then the start's data and its own survival reading (Decisions made 3).
2. **A `restructuring_partner` background**, once backgrounds can be limited to a start (Decisions made 4).
3. **Custom starts** (TST's `custom.py`): a scenario file in the save directory with Partner Track's fields only (design note E3 1).
4. **CLAUDE.md section 9's wording** ("Turn 0 = the scenario's start month") now reads, for a later start, as the world's January 2005 with the firm founded at `modes.start_turn` (ADR PT-0030 2); a docs change for the product manager.
5. **Lifting `modes` into sim-core** once a second game runs it (the rule of two; TST's modes are the first).
