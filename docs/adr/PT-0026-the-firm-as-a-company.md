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

## Not done (the product manager's decisions, 2026-12-08)

- **No rivals' capital hook.** The listed firms are capital-market history (price paths, outcomes, comparables for the share price and T22), not rivals. Rivals' event and action lists are not edited, because PT-M25 is changing them. Rivals taking outside capital after 2025 is a PT-M27 follow-up.

## Consequences

- The partnership, flight, tax, founder and vote code each gained one call into the hook. With no conversion, the hook returns its defaults and every result is unchanged: golden snapshots and the state cache are not re-recorded.
- Adding Arizona and Utah as bars and Phoenix and Salt Lake City as cities is data only (regions as data, PT-0022). PT-M25 reads the Arizona row.
