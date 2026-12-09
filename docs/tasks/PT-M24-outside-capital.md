# PT-M24: Outside capital, ABS and listing

**Goal:** where the rules allow, the firm can take money from outside the partnership, and pay for it. England and Wales has licensed alternative business structures (ABS) since 2012 (the Legal Services Act 2007, licensing from October 2011). Australia let law firms list from 2007. Arizona has licensed ABS since 2021, and Utah has had a sandbox since 2020. In the 2020s, US private equity came in through management-services organisations that own everything but the legal practice. A firm that converts takes investors' money to grow, hire and buy, but it now answers to shareholders: dividends compete with partners' pay, investors want margin, a share price moves with results, and partners locked in by earn-outs leave when they end.

**Outline:** `docs/v3-outline.md` (phase 2) · **ADRs:** PT-0003 (partnership accounting), PT-0010 (ownership by jurisdiction), PT-0013 (real people), PT-0022 (jurisdictions), new **PT-0026** (the firm as a company: share capital, dividends, partners as employees and shareholders) · **TST to port into `sim-core`:** `markets_public/` (valuation, IPO, the public market, capital raising; formulas.md's sections on them), as a `sim-core` minor release · **Depends on:** `pt-m23a-done` for building; sub-task 1 may start at once · **Lane:** A, beside PT-M25 (B) and PT-M26 (C). **The only phase 2 lane that writes to `Reece77/sim-core`** (the session Reece names; Tech Startup Tycoon pins v0.3.0 and must not be broken).

## Lane

- **Owns:** `ptk/sim/capital/` (new), the ownership and conversion rules in each jurisdiction's provider and in `jurisdictions.yaml` (the ABS, listing and MSO fields), the generic market code it lifts into `sim-core`, the listed-firm history in `firms.yaml` (firm-level facts), a `capital` strategy in its own balance module, the Capital screen, RNG ids **300-309**.
- **Must not edit:** another lane's systems; existing balance keys (PT-M27's, CLAUDE.md §12 rule 6).

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/outside-capital.md`: the dated rules (England and Wales's ABS licensing and its limits; Australia's incorporated legal practices and listing from 2007; Arizona and Utah; Washington DC's Rule 5.4; the 2020s US MSO deals; where it stays barred); the real listed and investor-backed firms (Slater and Gordon from 2007, Gateley from 2015, DWF from 2019 to its 2023 take-private, Knights, Keystone and others), with firm-level facts only; valuation multiples, dividend policies, partners' lock-ins and what happened to their share prices. **Frame check:** list every hook the frame lacks for this milestone. If any is missing, stop and report before building.
2. **Conversion:** a firm, or a firm's entity in an allowing jurisdiction, converts from a partnership to a company; capital accounts become share capital; equity partners become shareholder-employees with salaries; ADR PT-0026. A US firm reaches outside capital only through an allowed entity (an England and Wales ABS, an Arizona ABS, or an MSO that owns no legal practice).
3. **Investors and the market** (`sim-core`'s lifted market code): private equity terms (stake, price, governance seats, margin targets, exit horizon), a listing (prospectus costs, free float, lock-ins), the share price from results and sentiment; dividends against partners' pay; raising more capital; being taken private.
4. **People:** lock-ins and earn-outs; partners whose pay falls under shareholder pressure leave through PT-M4's flight machinery; recruiting with shares.
5. **History:** real listed firms' paths to 2025 as firm-level events; seeded behaviour after.
6. **Strategy and readings:** a `capital` strategy (steady converting its London entity to an ABS in 2014 and listing in 2017, or taking private equity in 2026); read T1-T21 on seeds 1-40.
7. **Screens:** Capital (cap table, investors, dividends, share price), the conversion flow; e2e: convert London to an ABS and take a private-equity stake.

## Acceptance criteria

- [ ] Conversion is possible only where and when the dated rules allow (tests); no outside owner ever holds a share of a legal practice where the rules forbid it (property test).
- [ ] Share capital, dividends and partners' pay balance in the ledger; the client book is untouched (property tests).
- [ ] Listed firms' valuation multiples and price paths sit inside the dossier's band (printed; proposed as T22 for the product manager's approval).
- [ ] Outside capital is a trade, not a cheat: `capital` grows faster than steady but loses more partners, and it is best on no more than 60% of seeds (printed and gated).
- [ ] `sim-core`'s new release passes its own checks and its consumers; Tech Startup Tycoon's pin is unaffected.
- [ ] T1-T21 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m24-done`.

## Decisions made

1. **Sub-task 1 done; PT-M24 paused (2026-12-09).** The dossier is `docs/research/outside-capital.md`. Its frame check (Part E) found six missing hooks: a converted firm's financing in phase 7, flight under lock-ins and shareholder pressure, corporation tax on a converted entity, the founder's personal book, rivals' capital events, and partners' votes and investors' seats. It also found one design question: the brief's Arizona ABS route, since the world has no Arizona or Utah bar and no entity without an office. Per the brief, nothing is built until a frame patch adds the hooks and the product manager answers the question.
2. **Five premises corrected by the research** (dossier B): DWF listed at 122p, not 100p; Knights at 145p; Ince's administration was April 2023; Rosenblatt placed at 95p; Allegro's 2023 bid was A$0.55 after a 100:1 consolidation.
3. **T22's band** is only proposed (dossier C5) and goes to the product manager before any tuning.
4. **The product manager's decisions (Reece, 2026-12-08)** on the frame check:
   - Hooks 1-4 and 6 are added by this lane as extension points whose defaults leave every result identical. Golden snapshots and the state cache must be unchanged while no firm converts, and a test checks it. Each hook is recorded in ADR PT-0026. No existing key is retuned (CLAUDE.md section 12 rule 6 holds).
   - Hook 5 is not built. The listed firms are capital-market history (price paths, outcomes, comparables for the share price and T22), not rivals; rivals taking outside capital after 2025 is a PT-M27 follow-up. Rivals' event and action lists are not edited (PT-M25 is changing them).
   - Arizona: an Arizona ABS needs a Phoenix office. Arizona and Utah are added as data rows in the shared YAML files; Utah's sandbox is dated 2020-2027. Entities without an office get no frame change. US private equity also goes through an MSO that owns no legal practice. PT-M25 reads the Arizona row after this merges.
   - T22 approved and recorded in `docs/balance-targets.md`: listing multiples 1.3-3.0x revenue and 7-18x earnings; 30-70% of listed firms (history plus game) below their offer price or insolvent five years after listing.

5. **Sub-task 2: conversion (2026-12-09).** These decisions are recorded in ADR PT-0026 decisions 8-13.
   - An ABS or MSO is owned by the partnership; its partners stay partners of the parent.
   - Only a firm whose home city's bar allows outside owners can convert whole into a `company`. In the shipped data that means none, because every scenario starts in New York; England and Wales, Arizona and Utah firms are reachable only by moving home.
   - A company starts in January, so a firm year is never split.
   - A company pays salaries at 60% of last comp, and dividends of 70% of profit after tax in December (dossier F38-F42).
   - Leavers' shares are bought back at 100% of nominal for retirees and 50% for those who leave for rivals.
   - Corporation tax is dated by jurisdiction (England and Wales 30% to 19% to 25%; the US 39% then 26% from 2018; Australia 30%).
   - These are new keys in the new `capital` section; no existing key changed.
   - One hook was added beyond the frame patch: `mirror_account`, which lets a company hide a partner's account from the founder's mirror.
   - An overdraft larger than a partner's capital stays owed on their current account.

6. **Sub-tasks 3-4: investors, the market and people (2026-12-09).** These are ADR PT-0026 decisions 14-21.
   - sim-core 0.7.0 (SC-0021) lifts TST's market as `simcore.markets`. This lane released it as the only phase-2 session writing sim-core, after checking that no other sim-core pull request was open. TST's v0.3.0 pin is unaffected.
   - Streams 300-303 are `capital_offer`, `capital_listing`, `capital_market` and `capital_bid`.
   - Every value is a new key in `capital.*` (private equity, listing, people); no existing key changed.
   - A passed deal vote is queued and carried out in phase 1, because a vote kind's effect sees no stream, balance or data.
   - The leave multiplier is cached per firm each month, because the hook reads no balance.
   - Rates are not modelled: the multiple's base rate is held at its pivot.
7. **Sub-tasks 5-6: history and the strategies (2026-12-09).** These are ADR PT-0026 decisions 22-23.
   - The listed firms' history is in `data/capital.yaml`, not `firms.yaml`. `firms.yaml` holds the rivals, which PT-M25 is changing, and these firms are not rivals (decision 4).
   - It is computed on read, never stored, so no save or golden snapshot changes. Stream 304 is `capital_history`.
   - Post-2025 behaviour: new keys `capital.history.*`. A failure after 2025 is written as "delisted after a long fall", never as a person's act.
   - Two dossier points were placed by derivation and tagged D in the data: RBG's -39% at the end of 2020, and Knights' March 2022 fall.
   - The gate's base is `london-lift`, so the comparison isolates outside capital from the London office.
8. **Tuning to T22 and the trade (rule 1, own keys; 2026-12-09).** A local preview on seeds 1-8 read listings at 2.34-3.77x revenue and 4.6-8.7x earnings (T22: 1.3-3.0x and 7-18x).
   - An ABS's recorded profit is now after notional salaries (ADR PT-0026 25).
   - `capital.listing.multiple.bounds` went from [0.5, 4.0] to [1.3, 3.0], the dossier's listings (C1).
   - The leaver reading is a rate (equity partners gone a partner-year), not a count. The base firm grows to about 80 equity partners and sheds most of them in the 2020 shock, so raw counts measured size, not the trade.
   - Growth counts every run alive at the end of 2025.
9. **Sub-task 7: the Capital screen (2026-12-09).**
   - The API (`ptk/api/capital.py`, schemas prefixed `Capital` to avoid clashes with Risk's) shows contract terms and prices only. A quote's sentiment and value, fair value and every chance stay in the engine (an integration test checks the schemas and a response).
   - Two practice saves feed the e2e. `pt-london` is pt-2016 plus a London office lifted from Clifford Chance by the engine's `OpenOffice`. `pt-capital` takes that save on to November 2017 with the London ABS active: the conversion vote is made unanimous by hand, and phase 9's offers run once at a 100% chance.
   - The e2e canvasses the partners with PT-M4's lobbying before the investment vote, as m13's does before a merger vote.
   - A deal vote now weighs the cash a deal brings per partner (ADR PT-0026 24; new keys `capital.people.vote_cash_weight` and `vote_cash_cap`).

## Follow-ups

(The session records follow-ups here.)
