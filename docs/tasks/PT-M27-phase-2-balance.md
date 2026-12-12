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

1. **Item 0, a trust shortfall is money, not a test exception.** `tests/property/test_billing.py` now accepts the client book's shortfall account (`C1900_shortfall`) only when it nets to zero per client within the month, and only with its record: the month's reconciliation with `shortfall_cents == made_good_cents`, the `trust_shortfall_found` inbox items summing to it, and firm-book lines to 6320 (trust shortfalls) summing to it. A shortfall without its event, or one left unmade-good, still fails. Hypothesis's seed 265 (13 lawyers, 14 months) is pinned as its own example (`test_a_trust_shortfall_is_recorded_and_made_good_seed_265`); with the firm's make-good posting removed from `ptk/sim/risk/trust.py`, that test fails.
2. **Item 1, in-house keep-back stays off (Reece, 2026-12-12, option (b)); its rows pass to PT-M32.** On seeds 1-40 (132 months), with the dossier's eleven rows on:

   | `panel_relief` / `panel_share` | steady PEP 2015 | cowboy below steady | steady dissolved |
   | --- | --- | --- | --- |
   | rows off (`main`) | $1.242M | 26/40 | 2 |
   | 0.5 / 0.0 (PT-M25's) | $1.354M | 20 | 2 |
   | 0.5 / 0.5 | $1.267M | 25 | 5 |
   | 0.3 / 0.5 | $1.424M | 28 | 5 |
   | 0.2 / 0.65 | $1.372M | 27 | 4 |
   | 0.25 / 1.0 | $1.243M | 23 | 5 |
   | 0.7 / 0.65 | $1.289M | 25 | 5 |
   | 0.5 / 1.0 | $1.213M | 25 | 5 |

   Only 0.5 / 1.0 held T4.steady and PT-M15's cowboy guard, but its nightly (run 48774167556 on `e19a4de`) moved seven rows against `main`: T9.heeded 5/40 (at most 4), the heeded exodus 5/40 (seed 37 flips at every setting above: B, C, D, E, F and G all read [1, 10, 28, 37, 40]), T3.lawyers 67.0 (row 71.0), asia 28/40 (bound 29), T14 $1.08M (at most $1.00M), PT-M24.growth +214% against +265% (capital faster needed) and T24.duration 1.5 years (row 1.6). T23 passed on every row. Steady's dissolutions rise from 2 to 4-5 of 40 with any rows on. `competitors.yaml` ships `in_house: []` again with the rows commented beneath it; `competitors.in_house` keeps PT-M25's keys (relief 0.5, share 0.0). Because the rows are off, PT-M19's US-only fixture passes unchanged and was not re-recorded (Reece's advance approval of one re-record is unused).
3. **Item 2, rivals take outside capital after 2025** (`ptk/sim/rivals/capital.py`; `balance.yaml capital.rivals`). From January 2026 each partner-owned rival draws once a year (stream `rival_capital` 330, keyed by the rival): `investors` where its home bar allows outside owners of new entities (England and Wales, Australia, Arizona's ABS), `mso` where it allows a management services organisation, else nothing. Chances: `investors_bp` 60 (about 0.6% a year: four UK top-50 firms 2012-2025 and three Australian leaders 2007-2025, [D] the PT-M24 dossier B1-B11) and `mso_bp` 50 [A]. A deal adds `growth_bp` 630 (investors) or `mso_growth_bp` 300 to the rival's demand bias for `growth_years` 3; investors take `investor_share_bp` 3000 of profit, so PEP is profit times the partners' share over equity partners; an MSO adds `mso_cost_bp` 500 to its cost per lawyer. The deal is a dated history move (`outside_capital`). `RivalFirm` gains `ownership` and `capital_turn` (defaults; omitted from the state digest while default, `DEFAULT_OMITTED`). **Printed (nightly 48919153390, long runs 2026-2034): investors 189 of 38,577 open rival-years, 0.49% a year; MSO 541 of 135,505, 0.40%; 3.6 deals a run** (row `PT-M27.rival_capital`).
4. **Item 3, capital's follow-ups are not cheap** and pass to PT-M32 (Follow-ups): a rates series in the share price and a sector index from the listed firms' history each move PT-M24's T22 valuation readings, which pass on `main`.
5. **Item 4, litigation finance (Reece, 2026-12-12): T24.return, T24.loss and T24.duration are known misses owned by PT-M32, bounded at the readings on `831ec12` (nightly 48919153390), which equal PT-M26's bounds:** -28% on 28 concluded deals, 47% and 1.6 years. The player's funded cases lose about 60% of the time where real funded claims succeed 89-94% (dossier A s2.4), so no balance lever reaches the band; it needs a case-win mechanic. Seeds 1-40 on local runs of `funded` to 2025 (return / loss / duration): the script settling every offer on its contingency cases -15% / 46% / 1.2 y; with 10-30x stakes for mass torts and class actions -5% / 42% / 1.2 y; adding a funder's merits screen at 0.0 -67% / 72% / 1.5 y (fewer deals); on seeds 1-8 the per-case budget at 1500 read worse than at 3000. None was kept: the two trial keys were removed. **The funded share of commercial litigation** reads 0.4% in 2010 and 5.9% in 2025 against the unsourced 1% to 5%: close to the assumption, and still printed, not gated (a gate needs a source).
6. **T20 is measured with its dossier's split (Reece, 2026-12-12; commit `831ec12`).** The band came from fiscal 2015 firms split by where most revenue is earned; the game split by headquarters, so Baker McKenzie, DLA Piper and White & Case (global) and the half-and-half firms (Cleary, Mayer Brown, Jones Day, Hogan Lovells, Reed Smith, K&L Gates) sat in the US group. `ptk/balance/global_targets.py` now puts the first three in the global group and leaves the second set out; every other firm and the player stay by headquarters, T21 too. **0.55 on 38 seeds** (0.91 by headquarters); T20.2015's row goes.
7. **January's turn** (item 5): the roster's January step skips generating a rival member who cannot have reached retirement age (`_may_retire`, from the member's level and promotion month) and applies promotions once after the loop; hashes are identical to the old code over 26 turns. January 2006's turn: 4.9 s to 0.47 s locally. `tests/balance/test_pt_m27_january.py` (timing) prints the fastest of five: 237 ms locally (T12's reference 147 ms, ratio 1.61). **PT-M32's target: at most 1,000 ms (Reece, 2026-12-12).**
8. **PT-M9's automated steady sets steady's equity rail** (CLAUDE.md 12's analogue of TST rule 2; confirmed intended): the script gave the development owner the default business case, one equity partner to 4 lawyers, while its docstring and steady use 2.5; it now sets 3 (the guardrail takes whole lawyers). `ptk/balance/automated.py` `PER_EQUITY`.
9. **Carried rows and expected failures, read on `831ec12` (nightly 48919153390, seeds 1-40):** T3.lawyers 71.0, T4.steady $1.24M, T6.partners 0.0%, T13 20.4% (22 merged), PT-M26.cash 0.77 against 0.74 — each at its bound. T12 443 ms (`main` 446 ms; non-gating, inherited). T5.standard 5.0%, T9.heeded 4/40, PT-M24.growth +332% against +199%, T23 and T22 pass. EXPECTED_FAILURES_PLACEHOLDER
10. **Golden snapshots regenerated** (seeds 1-3; see CHANGELOG.md): rivals taking outside capital from 2026 move those rivals' books and, through competition, the player's by a few hundred dollars by 2034; people, matters and relationships are unchanged. The state cache passes unchanged.

## Follow-ups

- **PT-M32: in-house keep-back.** Try lighter in-house shares (the dossier's low end) on 100+ seeds before turning the rows on; watch steady's dissolutions (2 to 4-5 of 40 with any rows on here) and the heeded exodus's seed 37, which flipped at every panel setting.
- **PT-M32: a case-win mechanic for litigation finance** (funders' selection on the firm's case strength, or the strength itself), then T24's return, loss and duration; a source and gate for the funded share.
- **PT-M32: capital's follow-ups:** a rates series for the share price (2022's repricing) and the listed firms' history as a sector index feeding the climate; investors' buy-and-build to v4.
- **PT-M32: January's turn** at most 1,000 ms (Reece, 2026-12-12).
