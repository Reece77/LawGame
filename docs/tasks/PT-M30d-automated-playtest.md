# PT-M30d: Automated playtest

**Goal:** a stand-in for Reece's first playtest until he has time for it. A session plays the four playtest sessions through the real screens (Playwright, headed or headless), as a new player would: it reads each screen, decides, and records what it understood and what it couldn't. It produces a filled score sheet, a bug and friction log, and screenshots, and turns them into fix lists for PT-M30c (screens) and PT-M30b (balance). It changes no game code.

**Source:** the playtest pack, "Partner Track playtest 1" (https://claude.ai/artifact/BPC1XyvQAVLR57cFHstdib): sessions A-D, the score sheet and the bug log. The session asks Reece for an export of it, or follows this brief's summary of it below. · **Depends on:** `pt-m30a-done` · **Lane:** G, beside PT-M30b (alone in the simulation) and PT-M30c (screens). Writes only under `docs/playtest/` and adds no test to CI. Does not write to `Reece77/sim-core`.

## The four sessions (summary of the pack)

- **A, founding (new game, seed 42, BigLaw spin-out, Standard, tutorial on):** first look at Overview and Inbox before acting; hire an associate; staff one matter by hand; pitch a client; advance to June 2008; read Person screens and the December finances; take a partnership decision.
- **B, the crash (practice save pt-2008):** predict the winners and losers, advance through 2008-2009, decide on capacity, hire into restructuring, set pay, reach December 2010.
- **C, abroad (a copy of pt-2008):** open London 2009, Hong Kong 2011 (try PRC-law work), Dubai DIFC or Brussels by 2013; read the FX line through 2016; delegate and reach 2017.
- **D, the modern era (practice save pt-2022):** adopt generative AI, a fixed-fee product, look at outside capital, approach a merger, read Risk, competitors and funding, a conversation and a trial week; delegate to 2034 and read the ending.

## Sub-tasks (commit after each)

1. **Harness:** a Playwright script per session under `docs/playtest/harness/` that drives the screens; screenshots at each decision. It uses the UI wherever a player would, and the API only to load saves.
2. **Play and record each session:** before each decision, write what the screen told you and what you would do; after it, what happened and whether it matched. Score each area of the sheet 1-5 with one line of evidence, as the pack defines.
3. **The report** `docs/playtest/2026-12-automated.md`: the filled score sheet, the bug and friction log (severity: Blocker, Major, Minor, Polish; save and month to replay), the ten worst confusions, and screenshots for each Blocker and Major.
4. **Fix lists:** for each finding, its owner (PT-M30c for screens and help, PT-M30b for balance, or a new design item), written as one line a session can act on. Send PT-M30c's list to that lane by opening an issue titled `Playtest findings for PT-M30c`.

## Acceptance criteria

- [ ] All four sessions are played through the screens to their stopping points, with screenshots.
- [ ] Every area of the score sheet has a score and evidence; every bug has a replay (save and month).
- [ ] Each finding has an owner; the issue for PT-M30c is open.
- [ ] No game code, test, balance key or golden snapshot changes (the diff touches `docs/playtest/` only).
- [ ] Merge the report with `Milestone-Tag: pt-m30d-done` once `check` and `e2e` are green.

## Note for Reece

This doesn't replace a human playtest: an AI player can't say whether it was fun for you. It finds confusion, bugs and dead ends cheaply, so your own playtest later starts from a cleaner game.
