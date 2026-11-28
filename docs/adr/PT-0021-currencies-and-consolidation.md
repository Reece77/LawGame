# ADR PT-0021: Currencies, translation and the consolidated books

- Status: **Accepted** (PT-M19, 2026-11-28)
- Date: 2026-11-28
- Builds on: ADR PT-0003 (partnership accounting), PT-0019 and PT-0020 (sim-core), sim-core SC-0004 and SC-0013 (`simcore.kernel.currency`, release 0.3.0)
- Numbering: the brief named this ADR PT-0020; PT-M19b had already taken PT-0020 (Partner Track on sim-core 0.2), so currencies are PT-0021 and jurisdictions PT-0022.

## Context

v3 takes the firm abroad. Until PT-M19 every amount was in US dollars, London included: London's rate card, rent and salaries were dollar amounts, with sterling's moves only in the London pay scale's yearly rows and in the UK rivals' history. A firm's dollar profit therefore never felt a fall in sterling, and its books could not show what its London office holds in pounds.

## Decision

1. **Money has a currency.** Partner Track takes sim-core's ledger types (PT-M19a's cuts 1-2): an entry names its `entity_id` (the firm) and each line its `currency` and its `dims` (practice, office). Balances are keyed `(firm, account, currency)`. Every entry balances in each currency (sim-core checks it); client money stays its own book and is never translated into a firm entry.
2. **Currencies are data** (`currencies.yaml`): the ISO code, minor units, whether the currency is pegged to the dollar (rate and band) or floats (volatility and its reaction to a seeded recession), the source. US dollars are the reporting currency.
3. **Rates.** History to December 2025 is `fx_history.yaml` (the Federal Reserve's H.10 monthly averages; dossier s1). From January 2026 each save draws its own paths (stream `fx_seed`, id 160, keyed by the currency's position in `currencies.yaml`): an AR(1) in log US dollars per unit around the December 2025 level with the currency's volatility; pegs hold (exactly, or reflected inside their band); a seeded recession (PT-0015) moves each floating currency by its 2008 move scaled by the recession's depth (dossier s2.2). A month's average is the month's rate; its closing rate is the next month's average (dossier s2.3).
4. **Each office has a functional currency**, its jurisdiction's (ADR PT-0022). The home office is in US dollars.
5. **What is local.** An office abroad keeps its income and expenses in its own currency, and its lease (the right-of-use asset, the lease liability, the fit-out) is signed in it. The firm's treasury is central and in US dollars: cash, receivables, WIP, the revolver and the partners' accounts stay dollars. When an entry mixes the two, a **head office account** (`3800_head_office`, equity: the firm's position with its own offices) balances each currency: the office's local lines and their local head-office line on one side, the dollar lines and their dollar head-office line on the other. The engine computes an office's income and expenses in dollars at the month's average rate and the posting step converts them to the local currency once (half to even); the lease is computed in the local currency from the start.
6. **Local prices are set in local currency.** A city's rate card (`rate_bp`) and rent (`rent_per_seat_cents`) were calibrated in 2005 dollars; on the frame they are local-currency prices at 2005's average rate (dossier s1), so their dollar value moves with the month's rate (the **FX index**, the month's average over 2005's). London's pay scale already follows sterling (`bar_rules.yaml london_scale`: each row is the year's sterling salaries at that year's rate), so pay set from it is unchanged; the office's books carry it in sterling at the month's rate.
7. **Each month the firm consolidates to US dollars** (`simcore.kernel.currency`): income and expenses at the month's average rate; the balance sheet at the closing rate; the difference between the closing value of each office's net assets and their historical value is the **translation reserve** (`3900_translation_reserve`, partners' equity). The historical values are state (`GameState.fx`, a `TranslationHistory`). The Finance screen's FX line shows the reserve's movement and the month's translation effect on profit; PEP and every dollar KPI are the translated figures.
8. **Partners abroad.** Profit shares are set in US dollars; a partner who sits in an office abroad is paid in its currency at the month's rate (the amount is shown in both); capital accounts stay in dollars.
9. **No hedging** (a later milestone), **no local cash** (the treasury is central; a later region may add it), **no tax on translation** (partners' tax is outside the books, ADR PT-0022 §5).

## Consequences

- A US-only firm's results do not move: every line is in dollars and the FX index is 1 for dollar offices (tested on seeds 1-3, by value, against the pre-PT-M19 build).
- A London office's dollar revenue and costs move with sterling, so a London-heavy firm's dollar PEP falls with sterling's falls in 2008 and 2016 (target T19).
- The golden snapshots and the state cache change once (balances keyed by currency; the `fx` sub-state; offices' presence types and currencies), recorded in CHANGELOG.md.
- Rivals keep their dollar economy (their London exposure is already in their history pin, PT-M11).
