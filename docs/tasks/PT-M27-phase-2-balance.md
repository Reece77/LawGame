# PT-M27: Phase 2 balance

**Goal:** close v3's phase 2 with outside capital, the new competitors and litigation finance all switched on and balanced together, and with the misses carried since v2 settled. Phase 2's lanes built hooks whose defaults left the game unchanged (in-house keep-back with empty rows, rivals without capital) and deferred their tuning here.

**Outline:** `docs/v3-outline.md` (phase 2b) · **Rules:** CLAUDE.md §12 · **Depends on:** PT-M25 (`pt-m25-done`) and PT-M26 (`pt-m26-done`); PT-M24 has merged · **Lane:** runs alone and owns every system and key passed on under §12 rule 6. It writes to `Reece77/sim-core` only if a fix is unavoidable, and then stops and asks first.

## The work list

Sources: the phase 2 briefs' and PT-M23's "Decisions made" and "Follow-ups".

0. **The client book and trust shortfalls, first** (PT-M25 decision 15). PT-M6's property test `test_every_entry_balances_and_the_client_book_is_whole` rejects PT-M15's `C1900_shortfall`, on `main` too, on a rare Hypothesis example (seed 265: 13 lawyers, 14 months), so it can fail any lane's CI at random. Decide it as money, not as a test change: a shortfall may appear in the client book only together with its recorded shortfall event, and the firm must make it good from its own funds within the period PT-M15's rules set. Change the test to assert exactly that (it does not get weaker: a shortfall without its event, or one left unmade-good, still fails), and add an example-pinned test for seed 265.
1. **In-house keep-back on** (PT-M25): fill the `in_house` rows and tune them with T4.steady, PT-M15's cowboy guard and T23. With keep-back on, PT-M25 read T4.steady at $1.354M against main's $1.242M, the cowboy below steady on 20 of 40 seeds (24 needed), and dissolutions at 4-5 of 40 against main's 2. Re-record PT-M19's US-only fixture **once**, with the reason in `CHANGELOG.md` (Reece approves this re-record in advance).
2. **Rivals taking outside capital after 2025** (PT-M24): rivals' ownership state and capital events, by the seeded world's rules.
3. **Capital's follow-ups** (PT-M24), if cheap: a rates series for the share price (2022's repricing), the listed firms' history as a sector index feeding the climate. Investors' buy-and-build goes to v4's list unless it is small.
4. **Litigation finance's follow-ups** (PT-M26): whatever PT-M26 records, including the funded share of commercial litigation, which no source gave (an assumption to check against the game's spread).
5. **PT-M23's carried items:** US rivals' PEP about 25% low in 2015; `asia` surviving 29 of 40 (75% needed); T3's seed noise; January's turn at about 5 seconds (rivals generate about 4,950 people); v2's remaining misses (T3.lawyers, T4.steady, T6.partners, T13, T14, PT-M14.fixed_fees) and every non-strict expected failure owned by PT-M27.
6. **Phase 2's targets together:** T22 (listings), T23 (Big Four and ALSPs), T24 (litigation finance) and the three "no option dominant" gates (`capital`, `centre`, `funded` best on at most 60% of seeds), read together with every strategy in the field.

## Acceptance criteria

- [ ] Keep-back is on with cited `in_house` rows; T4.steady, the cowboy guard and T23 hold, or each has a known-miss row Reece approved after the session brought the table.
- [ ] The US-only fixture is re-recorded once (the reason in `CHANGELOG.md`) and passes.
- [ ] Rivals can take outside capital after 2025 at a rate the PT-M24 dossier supports (printed).
- [ ] T1-T24 pass on seeds 1-40, or carry a known-miss row Reece approved after the session brought the table; no expected failure owned by PT-M27 remains.
- [ ] January's turn time is printed, with a target proposed for v3's close (PT-M32).
- [ ] T12 by PT-M23a's gate; every CI workflow inside its limit.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m27-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
