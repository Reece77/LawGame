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

## Follow-ups

(The session records follow-ups here.)
