# PT-M28: Conversations

**Goal:** the moments that matter in a law firm become conversations the player takes part in: pitching a client, interviewing a lateral partner, a partner's pay talk, merger talks, a client in crisis, a rainmaker threatening to leave. The engine decides what can happen (the outcomes, their odds and their limits). The player's choices, and an LLM's words where one is configured, move the odds only within those limits. Every conversation also works without an LLM, from templates.

**Outline:** `docs/v3-outline.md` (phase 3) · **ADRs:** PT-0005 (the LLM proposes, the engine disposes; inherited TST ADR-0005), PT-0013 (real people), new **PT-0029** (conversations: what they may change, and how) · **TST to port into `sim-core`:** `talks/` (engine, opening, actions, models, config; TST v6's conversations) and the meeting pattern, as `sim-core` **1.1** (an additive minor release under SC-0022's freeze) · **Depends on:** `pt-m27-done` for building; sub-task 1 may start at once · **Lane:** A, beside PT-M29 (B), PT-M30 (C), PT-M30a (D) and PT-M27a (E). **Phase 3's only writer of `Reece77/sim-core`.**

## Lane

- **Owns:** `sim-core`'s new conversation package and its release; `ptk/sim/talks/` (Partner Track's conversation kinds and their providers); the hooks each conversation uses in pitches, hiring, partnership pay, mergers and client relations (added with defaults that leave results identical when no conversation is held); the Conversation screen; RNG ids **340-349**.
- **Must not:** retune another system's keys (CLAUDE.md §12 rule 6); give an LLM a hidden value or let its text change state except through the engine's validated, clamped choice.

## Sub-tasks (commit after each)

1. **Design note and frame check** `docs/research/conversations.md`: TST's talks (what it models, its config, how the LLM is bounded), the six Partner Track conversations and what each may change (a pitch's win chance and fee, a lateral's terms, a partner's points and whether they stay, merger terms, a client's loyalty, a departure), the information each side sees (no hidden values), and how a delegated firm (PT-M9) handles each without the player. **Frame check:** list missing hooks; stop and report before building if any are missing.
2. **The lift:** TST's talks engine into `sim-core` 1.1, generic (no law-firm words), with its tests and the three fixture consumers; Tech Startup Tycoon's pin unbroken. Check that no other session has a `sim-core` pull request open before releasing.
3. **The six conversations** on the lifted engine, each with template text, odds and limits from data, and an optional LLM layer that may only choose among the engine's offered moves and phrase them.
4. **Delegation:** the executive committee holds conversations by rule when the player delegates.
5. **Screens and e2e:** a Conversation screen (who, what is at stake, moves, the visible reaction); e2e: pitch a client and hold a partner's pay talk, both without an LLM.

## Acceptance criteria

- [ ] No conversation changes state except through the engine's validated move; LLM output is clamped and never sees a hidden value (tests with `MockLLMAdapter`, including a hostile output).
- [ ] With no conversation held, results are identical (golden snapshots unchanged by the hooks alone).
- [ ] A conversation moves an outcome only within its data's limits (property test).
- [ ] `sim-core` 1.1 released with its surface test updated; Tech Startup Tycoon's pin and Plaza's are unaffected.
- [ ] No real person is attached to misconduct or blame in any conversation text (test).
- [ ] T1-T24 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m28-done`.

## Decisions made

1. **Sub-task 1 (2026-12-12): the design note is `docs/research/conversations.md`. Its frame check (Part F) finds no missing hooks.** Each lever exists or is a hook inside an area this lane owns, and every new hook's default is zero:
   - a pitch's score term (`rivals/rfp.py` `player_score`) and its big-matter fee concession (`_open_matter`);
   - a lateral's acceptance term (`partnership/laterals.py` `accept_probability`);
   - the other partnership's goodwill in merger answers (`mergers/terms.py` `their_answer`).

   The three new fields are listed in `DEFAULT_OMITTED`. Building waits for `pt-m27-done`.
2. **Departures are lane C's (PT-M30 owns their hooks), so lane A adds none.** The rainmaker talk and the pay talk act only through levers that exist: the counter-offer (`partnership/flight.py` `counter`), `CompRound`, `PromisePoints`, and a confidence nudge of at most +-3 points (`Partner.nudge`). Client relations are named in both briefs. Lane A moves a relationship only through the existing `interfaces.bump_relationship`, at most +-5 points in a client crisis.
3. **A pitch's fee move applies to big-matter RFPs only:** 0-10% off the opened matter's rate index. A panel review's concession would need a per-client price term in PT-M7c's rate cards (`matters/rates.py` `ClientCards`), which is outside pitches. It is a follow-up.
4. **Delegation:**
   - The executive committee holds conversations through a new automation area, "Conversations", which is **off by default**. With it off, a delegated firm and every balance script play as today.
   - When on, it holds pitches, lateral interviews and December pay talks by rule.
   - Merger talks, client crises and rainmaker talks stay the player's, because PT-M9 never delegates one-offs and critical events.
5. **The lift:**
   - `simcore.talks` (config, models, engine, opening, bounds, meetings) is generic.
   - Its draws use a generator the caller passes, so `sim-core` adds no core stream row.
   - Partner Track's streams are `talk_open` 340, `talk_delegate` 341 and `talk_meeting` 342; 343-349 are reserved.
   - TST's reply checks are ported into Partner Track's conversation service. Lifting them into `simcore_llm` is a follow-up.
6. **Starting bounds,** tuned in sub-task 3 and owned by this lane in `talks:`:
   - pitch: +-0.4 award-score points;
   - lateral: ask +-5%, guarantee ask +-1 year, acceptance +-0.5 logit points;
   - merger goodwill: +-0.15 utility points;
   - confidence: +-3 points;
   - relationship: +-5 points.

   Each is set below the system's existing lever of the same kind.

7. **Sub-task 4 (2026-12-13): delegation as decision 4 and ADR PT-0029 decision 6.**
   - "Off by default" is a new `AreaDef.opt_in` flag. `default_area_keys` replaces `area_keys` in the two "every area" loops (`ptk/balance/automated.py`, `tests/automation_support.py`), and PT-M9's area test reads it. With the area off, `steady_automated` and every PT-M9 test play as before.
   - Part E's pay-talk test ("shown comp below their shown book's share") is read as each partner's share of last December's allocation against their share of this year's own work (both shown on the partnership screen).
   - Its guardrails, with their defaults: `pitches` 1, `fee_move` 0, `laterals` 1, `pay_talks` 5.
   - A mistake (the area's quality draw) holds the talk with its first move only.

8. **Sub-task 5 (2026-12-13): the Conversation screen.**
   - The endpoints are `GET /talks`, `POST /talks/preview`, `POST /talks/hold` (one player action) and `POST /talks/classify` (`ptk/api/talks.py`).
   - A preview is `check_public`ed before it is mapped. No schema names a receptiveness, skill, trait, priority, factor, outcome or value (`tests/integration/test_pt_m28_talks_api.py`).
   - The overall reaction, in the inbox's `talk_held` item too, is worded from the answers' mean **public** strength. Sub-task 3 worded the inbox item from the outcome's values, which carry the hidden scaling; that is corrected here.
   - The classifier runs only within the save's LLM settings: template mode, or a month at the monthly budget or the conversations' own cap, makes no call. Each call is added to the month's conversation spend. This is the cap TST ADR-0023 gives conversations, already in `simcore_llm.settings`.
   - e2e `m28.spec.ts`: on a copy of `pt-2008`, the player pitches an RFP and holds its pitch meeting, then in December 2008 holds a pay talk, both with moves picked from the buttons (the mock adapter, no LLM).

## Follow-ups

- A panel review's fee concession, through a per-client price term in the rate cards (PT-M7c's `ClientCards`).
- Lift TST's reply checks (`tst/conversations/classifier.py`) into `simcore_llm` once two games run the ported copy.
- Tech Startup Tycoon adopting `simcore.talks` (a TST session's work).
- Whether delegated conversations should be on by default in new games (PT-M30b).
