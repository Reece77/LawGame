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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
