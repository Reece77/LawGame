# ADR PT-0026: The firm as a company: share capital, dividends, partners as employees and shareholders

- Status: **Accepted in part** (PT-M24, 2026-12-09): decisions 1-7 (the ownership hooks, the product manager's decisions of 2026-12-08). Decisions on conversion, investors and the market are added as PT-M24 builds them (sub-tasks 2-4).
- Date: 2026-12-09
- Builds on: ADR PT-0003 (partnership accounting; 4: an ABS company pays corporation tax), PT-0010 (ownership by jurisdiction), PT-0022 (jurisdictions; 3: ownership is the home bar's), PT-0013 (real people: firm-level facts only)
- Research: `docs/research/outside-capital.md` (Parts A-D; the frame check is Part E)

## Context

The partnership, partner flight, local tax, the founder's own book and the partners' votes were built for a firm its partners own. PT-M24's frame check (dossier Part E) found that outside capital needs to change each of them, and that none of them offered an extension point. The product manager decided (2026-12-08) that PT-M24 adds those points in its own lane, as hooks whose defaults leave every result identical. Golden snapshots and the state cache must be unchanged while no firm converts, and a test checks it. Existing balance keys are not retuned (CLAUDE.md section 12 rule 6).

## Decision

1. **One ownership hook** (`ptk/sim/ownership.py`). `OwnershipHook` carries every extension point with an inert default. `hook()` returns the installed one, `set_hook` installs one, and `ptk.sim.capital` installs its own. A hook draws no randomness and reads only its arguments. The bare default and `ptk.sim.capital`'s hook post the same entries for a firm that has not converted (`tests/unit/test_pt_m24_hooks.py`).
2. **Financing** (phase 7, `ptk/sim/partnership/books.py`). `financing_skips(state, firm)` names the steps a company no longer runs (`FINANCING_STEPS`): `capital` instalments, `draws`, the `true_up` and the December `allocation`. Capital returns to partners who left before the conversion, the revolver and its covenants still run. `year_end_entries(state, firm, balances)` are posted in December before the year's profit is read, so an outside holder's share comes out of the partners' pool. The share is posted to an expense-type account because the pool reads only 4xxx income and 5xxx-6xxx costs (`partnership/common.py cumulative_pnl`).
3. **Flight** (`ptk/sim/partnership/flight.py`).
   - `leave_multiplier(state, person)` scales a partner's monthly chance to leave. 0 means locked in. The result is capped at the flight cap and applied before a merger's integration multiplier.
   - `retention_cents(state, person)` adds what leaving forfeits (unvested shares, an unearned earn-out) to the firm's side of a stay decision.
   - `on_departure(state, firm, person, reason)` settles a leaver's shares under good-leaver and bad-leaver terms. It runs after the partnership's own settlement of capital and current account, and its entries join the departure's.
4. **Tax by entity type** (`ptk/sim/geo/consolidation.py local_tax_entries`). `tax_bp(state, office, jurisdiction, ym, default_bp)` may replace the jurisdiction's rate for an office, so a company pays corporation tax and a partnership stays transparent (PT-0003 4, PT-0022 5).
5. **The founder's book** (`ptk/sim/founder/phase.py`). `mirror_account(state, firm, person, view)` may hide a player's partnership account from the mirror: a shareholder-employee has no draws, capital or allocation, but the capital loan still runs. `personal_month(state, book)` posts a shareholder-employee's salary, dividends and share movements to a player's own book. It runs after the partnership's mirror and returns the book with its entries, so the book stays equal to the sum of its entries.
6. **Votes** (`ptk/sim/partnership/governance.py`, `effects.py`).
   - A kind other than the partnership's six is registered with `register_vote_kind(kind, VoteKindSpec(threshold, utility, title, effect))`. PT-M24's kinds `conversion` and `investment` are named in `VoteKind`.
   - The threshold, a voter's utility, the inbox title and a passed vote's effect are read from the registered spec.
   - `veto(state, vote)` returns a reason a passed vote fails (an investor's seat with a veto), or None. Only equity partners vote, as before.
7. **Ownership data** (`bar_rules.yaml ownership`, `ptk/sim/geo/data.py OwnershipRule`). A dated row may also say:
   - `outside_max_bp`: the cap on outside holders' share (default 10,000, no cap);
   - `listing`: whether a converted entity may list;
   - `new_entities`: False closes the route to new conversions, while earlier ones continue;
   - `licence_months` and `licence_cents`: the licence's time and cost;
   - `mso`: outside capital through a management-services company that owns no legal practice.

   The defaults leave every earlier row's meaning unchanged.
   - **England and Wales:** an ABS from October 2011, licence six months, listing allowed.
   - **Australia (`au_nsw`):** an ABS from the start, listing allowed.
   - **Arizona (`us_az`):** an ABS from January 2021, listing allowed.
   - **Utah (`us_ut`):** the sandbox from August 2020, no listing, closed to new entities from January 2025, and authorised to August 2027. Entities admitted earlier continue after August 2027 (a decision: what follows is not known).
   - **The US:** every US bar allows an MSO from January 2024 [A].
   - **Phoenix and Salt Lake City** are added as cities (`cities.yaml`), and Arizona and Utah as bars of the US jurisdiction. An Arizona ABS needs a Phoenix office (the product manager): no entity exists without an office.

8. **Conversion** (`ptk/sim/capital/conversion.py`; sub-task 2). The managing partner proposes a route and a bar (energy `capital_convert`). `rules.refusal` allows:
   - an `abs` in a bar other than the home city's, holding the firm's open offices admitted there, where the bar's rule on the date is `abs` or `any_owner` with `new_entities`;
   - a `company` (the whole firm) where the home city's bar allows the same, and only if the firm has no other entity;
   - an `mso` where the home bar's rule has `mso`.

   The proposal opens a partners' vote of the registered kind `conversion`. Its terms are carried on the vote, because a vote kind's spec sees neither balance nor data: two thirds of votes cast (`capital.conversion.vote_bp`, as a merger), a wary base utility, extra weight on confidence in the managing partner, and a bonus for partners within five years of the retirement age. If it passes, the licence's cost is a professional fee (6600) and the entity is licensed after the bar's `licence_months`. A company starts the following January, so a firm year is never split.
9. **An entity's shares.** Each entity issues `shares_issued` shares. An ABS's and an MSO's shares are the partnership's own (holding `firm`): the partners stay partners of the parent, and outside holders buy from that block in sub-task 3. A company's shares go to its equity partners in proportion to their capital (equally if none has paid any), and:
   - capital becomes share capital (3000 to 3300, new);
   - a positive current account is paid out in cash;
   - an overdraft is set against that partner's share capital, up to their capital; any excess stays owed on the current account;
   - instalments stop, and each equity partner becomes a shareholder-employee on `company_salary_bp` of their last comp (5030, new), paid in phase 6.

   An equity partner admitted later is put on salary without shares (share grants are sub-task 4).
10. **A company's year** (`ptk/sim/capital/phase.py`).
    - Corporation tax (`capital.corporation_tax`, dated by jurisdiction) is paid monthly on the home office's profit (6980). An ABS's offices pay the higher of the local rate and corporation tax, through the hook's `tax_bp`.
    - Each month's fees and profit after tax are kept for two years.
    - In December, dividends of `payout_bp` of the year's profit after tax, no more than cash, are paid by shares (from 3100). Each partner's comp then becomes the year's salary plus dividend, which is what flight compares with an offer.
11. **Leavers** (the hook's `on_departure`). A company buys back a leaver's shares and cancels them, at `good_leaver_bp` of their nominal (paid-in) value if they retire, or `bad_leaver_bp` if they leave for a rival. The difference from nominal goes to 3100.
12. **The founder's book under a company.** Salary (9450, new) and dividends (9460, new) are posted as paid, taxed at the founder's income-tax rate. The conversion's cash-out and set-off are posted. `FIRM_CAPITAL` keeps the stake at what was paid in, until a buy-back realises it against a gain or loss.
13. **Persistence.** One `capital` row holds the `CapitalState` as JSON (schema v21, `ptk/db/capital_io.py`). `GameState.capital` is omitted from the state-cache digest while empty (`DEFAULT_OMITTED`), so the cache stands while no firm converts.

14. **Private equity** (`ptk/sim/capital/market.py`, `deals.py`; sub-task 3). An active, unlisted entity with a year of results gets an offer for a stake in a bar whose rule still allows outside owners and below the bar's cap and `max_outside_bp`. The chance is a month's `offer_chance_bp` times the `pe` macro index (stream `capital_offer`).
    - The stake is drawn from `private_equity.stake`, and the price is fair value per share less `discount_bp`.
    - The terms are board seats, a veto from a quarter's stake (over mergers and further conversions, through the hook's `veto`), a margin target (the entity's margin plus `margin_uplift_bp`) and an exit horizon of four to seven years.
    - The managing partner accepts or declines (`capital_answer`). Accepting opens a partners' vote of the registered kind `investment`.
    - A passed vote queues the deal, and phase 1 carries it out, because a vote kind's effect sees no stream, balance or data. New shares are issued to the investor, and its cash comes in against outside equity (1000 / 3400).
    - Investor names are generated (`data/capital.yaml`); no real private-equity house appears.
15. **Listing and placings.** An ABS or a company in a bar whose rule has `listing` may float 20-40% (`capital_list`, then a partners' vote). The offering is priced by `simcore.markets.offering` (stream `capital_listing`): new shares go to the public, the gross is booked against 3400, and the sponsor's fee and the prospectus go to 6600. A listed entity's price steps monthly by `simcore.markets.quote.month_step` (stream `capital_market`), with the `issuance` macro index as the climate. The revenue multiple is tuned to T22 (a 5%-growth, 20%-margin firm lists near 2.0x revenue and 10x earnings). A placing of up to 10% new shares at `placing_discount_bp` under the price is the managing partner's call.
16. **Outside holders' returns.**
    - An ABS's outside holders take their share of its twelve months' profit in December, through the hook's `year_end_entries` (6990), before the partners' allocation, so it comes out of the pool.
    - An MSO's outside holders take their share of a management fee of `mso_fee_bp` of the firm's fees, monthly (6985).
    - A company's dividends go to every holder by shares (`simcore.markets.register.split_by_shares`, which hands out every cent).
17. **Take-private and exits.** A listed entity whose price has been under `bid_below_bp` of fair value per share for `bid_months` gets a bid with `bid_chance_bp` a month (stream `capital_bid`), at a 20-50% premium (`take_private_premium`). If accepted and voted, the bidder buys every public share, the entity delists, and nothing posts in the firm's books. At its exit turn an investor sells into the market if the entity is listed, else to a secondary buyer on its terms.
18. **Lock-ins** (`ptk/sim/capital/people.py`; sub-task 4). A stake or a listing binds the firm's equity partners for `people.lock_months`. While bound, their monthly chance to leave is `lock_leave_bp` of the usual, through the hook's `leave_multiplier`. Each firm's multiplier is cached monthly (`CapitalState.leave_bp`), because the hook reads no balance.
19. **Earn-outs.** `earn_out_bp` of the cash a stake or a listing raises is split equally among the equity partners of the day and vests monthly over `earn_out_months`:
    - in a partnership, to their current accounts (3100 to 2700, sub-ledger kept);
    - in a company, in cash, counted with their dividends.

    The unvested rest counts on the firm's side of a stay decision (`retention_cents`), and a leaver forfeits it (`on_departure`).
20. **Shareholder pressure.** While any investor's margin target has been missed for `pressure_months`, partners are `pressure_leave_bp` as likely to leave, and a company cuts its salaries by `pressure_cut_bp` at the next January. Lower comp feeds PT-M4's flight comparison with offers.
21. **Recruiting with shares.** An equity partner admitted to a company after conversion is put on salary and granted `grant_bp` of the register in new shares.

22. **History, not rivals** (`ptk/sim/capital/history.py`, `data/capital.yaml`; sub-task 5). The ten real listed law firms of the dossier (Slater and Gordon, Shine, IPH, Gateley, Keystone, Gordon Dadds / Ince, Knights, RBG, Anexo, DWF) and the 2021-2024 private-equity deals are data: firm-level facts only, with no person and no rival record.
    - Prices are an index of the offer price in bp, so no money is a float. Each firm carries its listing, its multiples at the offer, its path to December 2025, its outcome and the dossier's five-year reading (T22).
    - Nothing enters `GameState`. The history is computed on read (the Capital screen, T22's measure): to 2025 from the data; after it, for a firm still listed, by a seeded draw for each year (stream `capital_history`, keyed by the firm's index and the year at turn 0, so it does not depend on the scenario's start). The draw sets a log-normal price change (`capital.history.drift`, `volatility`) and a take-private chance (`take_private_bp`, at a premium in `premium`); a price under `delist_below_bp` of the offer ends in delisting.
    - So an unconverted game is unchanged (golden snapshots and the state cache stay as they are). The history's dated news is shown on the Capital screen rather than posted to the inbox, because an inbox item would enter every save.
    - "Comparables for the share price": the Capital screen shows the listed comparables' multiples beside the firm's. The game's share price keeps its own formula (decision 15), which is tuned to the same T22 band the comparables come from.
23. **The `capital` strategies** (`ptk/balance/capital.py`; sub-task 6). `capital` is PT-M11's `london-lift` that converts London to an England and Wales ABS from January 2014 (a failed vote is retried each January), lists a quarter of the entity from January 2017, and declines private equity. `capital-pe` converts the same way, never lists, and accepts the first stake offered from January 2026. The brief's trade and T22 are read against `london-lift`, the same script without outside capital, to December 2034 on seeds 1-40. The founder canvasses every other equity partner (PT-M4's lobbying) when a conversion or deal vote opens, as a player would and as the e2e does. The trade (growth and leavers) is read on the seeds where `capital` converted, paired with `london-lift` on the same seeds: where the partners never let it convert, no outside capital is in play, and the two scripts differ only through the failed votes. The all-seeds growth is printed beside it. Leavers are pooled (all leavers over all partner-years of those seeds), so a small firm whose few partners all go cannot outweigh the large ones. They run as pseudo-runs in the nightly's balance shards (`ptk.balance.report.play_capital`, as T18's AI-era readings do), and the balance summary judges their rows as gates (`capital_rows`). One test holding all 120 runs would not fit a nightly shard: a run to 2034 takes about five minutes. `tests/balance/test_pt_m24.py` checks the rows' arithmetic on made-up runs in `check`. The founding partner's earnings are T17's score (allocations, or salary and dividends in a company). For five years after a stake or a listing, `capital` hires a lateral partner with a book each spring and autumn while the bank is quiet (`_deploy`): the brief's strategy takes investors' money to grow and hire, and `london-lift` hires only on its own cash.

24. **Partners weigh a deal's cash.** A deal vote (a stake or a listing) carries the cash the deal would bring the firm, divided among the equity partners of the day (`cash_per_partner`, fixed when the vote opens). A partner's utility gains `people.vote_cash_weight` per year of their own last pay that this share represents, up to `people.vote_cash_cap`. Without it, partners voted against every stake on the conversion's wary base: in the e2e save the stake was refused 1-3 although it brought about $3.9M a partner. A take-private brings the firm no cash and adds nothing.

25. **An ABS reports earnings after notional salaries.** An ABS's partners keep their partnership allocation. But the profit it records each month (`Entity.profit`) is after their notional salaries at the company's share of comp (`conversion.company_salary_bp`, 60%), because that is how listed firms report earnings (dossier C2). The market's margin, the outside holders' year-end share and T22's earnings all read this figure. Before, an ABS showed a 40-50% margin, so it listed at 2.3-3.8x revenue but only 4.6-8.7x earnings (local preview, seeds 1-8).

26. **The listing price reads like the dossier's listings** (T22, tuned under CLAUDE.md section 12 rule 1 with this lane's own keys).
    - The multiple's bounds bind the quoted multiple, the issuance climate included. sim-core clamps before the climate, so `capital.market` divides the bounds by the climate it passes (`_quoted`). Before, a 0.8 climate took a floor-bound listing to 1.04x revenue.
    - Margin carries the weight (`listing.multiple`: base 0.3, growth 1.5, margin 8.0, bounds [1.4, 2.8]; were 1.0, 4.0, 4.0 and [0.5, 4.0]), so the earnings multiple stays near the dossier's 7-14x whatever the margin.
    - The growth the multiple reads needs two full years of an entity's results, and it is held to `listing.growth_cap` (30%) either way. A new ABS's first year read against its part-year before had shown 40-90% growth.
    - A listing needs a year of results with a profit: no sponsor takes a loss-making firm to market. Two seeds had listed at a loss.
    - A sponsor lists only while the `issuance` index is at least `listing.min_issuance` (0.85), and only on a track record (`deals.sponsor_refuses`): two years of the entity's results, with fees no lower than the year before's and up no more than `listing.max_list_growth` (50%) on it. A listing in a shut window priced under 7x earnings, and a small branch listed on a one-off year fell back to a third of its fees.
    - **Partners leave when their locks end** (the brief: "partners locked in by earn-outs leave when they end"; dossier D3). For `people.release_months` (24) after a lock ends, a partner's chance to leave is `people.release_leave_bp` (2.5 times) of the usual. Before, a lock only held partners, so outside capital lost fewer of them than the partnership did.

## Not done (the product manager's decisions, 2026-12-08)

- **No rivals' capital hook.** The listed firms are capital-market history (price paths, outcomes, comparables for the share price and T22), not rivals. Rivals' event and action lists are not edited, because PT-M25 is changing them. Rivals taking outside capital after 2025 is a PT-M27 follow-up.

## Consequences

- The partnership, flight, tax, founder and vote code each gained one call into the hook. With no conversion, the hook returns its defaults and every result is unchanged: golden snapshots and the state cache are not re-recorded.
- Adding Arizona and Utah as bars and Phoenix and Salt Lake City as cities is data only (regions as data, PT-0022). PT-M25 reads the Arizona row.
