# PT-M31: Dynasty mode, 2035-2064

**Goal:** the campaign can go on past December 2034 into a second thirty years in a fully seeded world. The founder steps back as senior counsel; the player continues as the managing partner who succeeds them, chosen by the partnership's own succession (PT-M17). Saves stay fast and small over 720 turns.

**Outline:** `docs/v3-outline.md` (phase 4) · **ADRs:** PT-0013 (no real person past their real history: real rivals and people after 2025 follow the seeded world, and no real person receives a negative or private-life event), PT-0015 (the seeded world), new **PT-0033** (dynasty: succession, what carries over, history compaction) · **TST to port into Partner Track:** `dynasty/` (TST v5's dynasty), recorded in `VENDORED.md`; lifting it into `sim-core` is a follow-up · **Depends on:** `pt-m30g-done` · **Lane:** runs alone (it changes the run's length and the save); a documents-only lane may run beside it.

## Sub-tasks (commit after each)

1. **Design note and frame check** `docs/research/dynasty.md`: TST's dynasty (what carries over, how succession works, compaction), what Partner Track carries over (the partnership, clients, reputation, offices, the founder as senior counsel), how the seeded world extends past 2034 (macro, FX, rivals, regions, technology eras), and the end of a 60-year campaign. **Frame check:** list missing hooks; stop and report before building if any are missing.
2. **Continue past 2034:** at January 2035 the player chooses to end (PT-M30f's ending) or continue; the successor managing partner comes from the partnership's election.
3. **The seeded world to 2064:** every seeded series and rival behaviour runs on; no real person gains an event after their real history.
4. **History compaction:** old months' detail rolled into yearly summaries so a 720-turn save stays small and fast; the ledger's balances and audit trail stay exact.
5. **Screens and e2e:** the continue choice, the senior counsel, a dynasty history view; e2e: continue from a December 2034 save and reach December 2035.

## Acceptance criteria

- [ ] A campaign continues to December 2064 on seeds 1-10 without error; the ledger balances throughout (property test across compaction).
- [ ] Over 2035-2064 the market's size, the number of firms and profit levels stay within plausible ranges of their 2005-2034 path (printed; proposed as T27 for the product manager's approval).
- [ ] A December 2064 turn meets PT-M32's turn target (median of five at most 250 ms; January at most 1,000 ms), and a 720-turn save is at most twice a 360-turn save's size.
- [ ] Ending at 2034 is unchanged (golden snapshots unchanged for a 360-turn game).
- [ ] No real person gains any event after their real history (property test).
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m31-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
