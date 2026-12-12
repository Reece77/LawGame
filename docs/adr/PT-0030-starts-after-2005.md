# ADR PT-0030: Starts after 2005: the world played unseen

- Status: **Accepted** (Reece, 2026-12-12; proposed by PT-M29 sub-task 1). The frame check's hooks E2.1 and E2.3 are built by PT-M29; E2.2 (a London home) is a follow-up (`docs/research/scenarios.md` Part E).
- Context: the PT-M29 brief (two 2010 starts), ADR PT-0002 (time model), PT-0014 (macro history), PT-0015 (the seeded world), TST ADR-0024 and TST M15b's `modes/world.py` (later starts there)

## Decision

1. **The world is played, not seeded.** A start after January 2005 plays the world from January 2005 to its founding month with the player's firm dormant: the firm's record exists, but it has no people, no partnership record and no client relationships. The same seed gives the same world a 2005 game shows in that month, rivals, clients, the bench and standing included. Measured on seeds 1-3: every real rival's trailing revenue in January 2010 equals a 2005 game's to the cent; 60 months take about 5 s.
2. **The world's calendar stays January 2005.** `SaveMeta.start_ym` is `(2005, 1)` for every save. A save's first played month is its mode's `start_turn` (60 for January 2010), held in a new `modes` sub-state. The campaign still ends after turn 359 (December 2034), so a 2010 start plays 300 months.
3. **The firm is founded in its month** as a 2005 game founds it: founders and staff are built that month on a stream of this lane's (350-359); books come from that month's clients, wallets and demand; partners are admitted that month; only the player's reputation is seeded. The dormant firm's records (events, press, list rows, the insurance policy) are cleared.
4. **The save's ledger opens with each rival's balances brought forward as one entry** (TST's `opening_entries`), then the founders' capital in the founding month. The dormant years' player entries are dropped, and no per-month history rows are written for 2005-2009: rivals' year records travel in state.
5. **Anything that means "since the firm began" reads `FirmState.founded_turn`**, never turn 0.

## Consequences

- A 2005 game is unchanged: every hook in the frame check is inert at its default (founding turn 0).
- Creating a 2010 save takes about 5 s longer. Balance runs build each seed's January 2010 world once and share it.
- CLAUDE.md §9's "Turn 0 = the scenario's start month" becomes "turn 0 = the world's start month; a save's first month is its mode's start turn" (for Reece or the product manager).
- A London home needs a firm's home region apart from the reporting region, and a decision on what sterling books mean (the design note, E2.2). This ADR does not decide either.
