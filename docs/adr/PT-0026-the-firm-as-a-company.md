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
5. **The founder's book** (`ptk/sim/founder/phase.py`). `personal_month(state, book)` posts a shareholder-employee's salary, dividends and share movements to a player's own book. It runs after the partnership's mirror and returns the book with its entries, so the book stays equal to the sum of its entries.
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

## Not done (the product manager's decisions, 2026-12-08)

- **No rivals' capital hook.** The listed firms are capital-market history (price paths, outcomes, comparables for the share price and T22), not rivals. Rivals' event and action lists are not edited, because PT-M25 is changing them. Rivals taking outside capital after 2025 is a PT-M27 follow-up.

## Consequences

- The partnership, flight, tax, founder and vote code each gained one call into the hook. With no conversion, the hook returns its defaults and every result is unchanged: golden snapshots and the state cache are not re-recorded.
- Adding Arizona and Utah as bars and Phoenix and Salt Lake City as cities is data only (regions as data, PT-0022). PT-M25 reads the Arizona row.
