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

10. **The first nightly's misses, and what changed (rule 1, own keys; 2026-12-09).** The nightly on the tuning head (run 48264926382, seeds 1-40) read:
    - PT-M24.growth +280% against `london-lift`'s +300% (all seeds);
    - PT-M24.leavers at a 34.0% against 30.7% median rate, but means of 81.6% against 87.2%;
    - T22.revenue at 1.04-2.82x over 13 listings;
    - T22.earnings at 5.2-12.6x over 11 listings;
    - PT-M24.best at 7/40 and T22.five_year at 10/24 (both passed).

    Its pickled runs showed four causes:
    - Only 16 of 40 `capital` seeds converted: the partners refused every January. On the other 24 seeds no outside capital was in play, but the two scripts still drifted apart. On the 16 that converted, `capital` grew faster on 10 of 15.
    - The climate scaled the multiple after its clamp, so a 2016-17 listing (issuance 0.80-0.88) took the 1.3 floor to 1.04-1.14x.
    - Two listings came at a loss.
    - Locks only held partners in; nothing let them go when the locks ended.

    The changes (ADR PT-0026 23 and 26):
    - The script canvasses the partners at every capital vote (rule 2: a sensible player's behaviour).
    - The trade is read on the seeds where `capital` converted, paired with `london-lift` on the same seeds. Leavers are pooled over partner-years, and the all-seeds growth is printed beside it.
    - The bounds bind the quoted multiple. `listing.multiple` went from base 1.0, growth 4.0, margin 4.0, bounds [1.3, 3.0] to 0.3, 1.5, 8.0, [1.4, 2.8].
    - New keys: `listing.growth_cap` 0.3 (with growth read only on two full years), `listing.min_margin_bp` 1000, `people.release_months` 24 and `people.release_leave_bp` 25000.
    - T22's listing reading takes the twelve months before the offer, not the listing month with its fees.

    A local check on seeds 1, 4, 5, 8, 9, 12, 25 and 33 to 2020 read 1.37-2.54x revenue and 7.8-13.2x earnings.

11. **An inherited property failure (CLAUDE.md section 9 rule 3, 2026-12-09).** A local `make check` drew an example on which `tests/property/test_billing.py::test_every_entry_balances_and_the_client_book_is_whole` fails: seed 265, 13 lawyers, 14 months, Hypothesis seed 265952948629150242493706705883037977005. Risk's discipline (`ptk/sim/risk/discipline.py`) posts a `C1900_shortfall` line to the client book, and the property allows only `C1000_client_bank` and `C2000_owed_to_clients`. The same example fails the same way on a clean `main` (355cb84, run in a separate worktree). This lane touches neither file. It is reported for the next fix milestone and not added to any known-miss list. CI's `check` draws other examples and passes.

12. **A regression of this lane's own, found and fixed (CLAUDE.md section 12 rule 4, 2026-12-09).** Two PT-M23 guards failed on both of this branch's nightlies: London profitable in 2014-2015 on 26 of 40 seeds (at least 70%), and `asia` alive in December 2025 on 26 of 40 (bounded at 29).
    - Main reads London at 30 of 40 (`355cb84`, run locally in a separate worktree with sim-core v0.6.0).
    - Cause: Phoenix and Salt Lake City had been inserted in `cities.yaml` before London. A city's position keys its demand and client streams (`ptk.sim.geo.markets.city_index`), so every city after them drew differently. `london-lift` on seed 1 matched main to March 2007 and diverged from April. With main's `cities.yaml` the branch matched main exactly.
    - The two cities now come last, and `tests/unit/test_pt_m24_hooks.py` checks it. Golden snapshots and the state cache never saw the shift because their games have no office outside New York.
    - The capital readings in decision 10 were taken in the shifted world; the next nightly re-reads them.
    - A test leak was fixed on the way: `test_registered_vote_kinds_and_vetoes` replaced the real `conversion` vote kind and then removed it, so conversion tests dealt to the same worker afterwards failed. It now restores the real kind.

13. **The second nightly, after the cities fix, and the last changes (rule 1, own keys; 2026-12-09).** Run 48309207114 on `0b446e8`, seeds 1-40:
    - Every PT-M23 guard passed: the nightly test shards were green.
    - PT-M24.growth +285% against `london-lift`'s +234% over the 28 converted seeds (+251% against +223% on all 40); leavers 66.3% against 63.1% a year, pooled; best on 19/40. All three passed.
    - T22.revenue 1.40-2.80x over 21 listings (median 2.31x): passed.
    - T22.earnings 6.1-13.7x: a miss. Seed 39 listed in January 2023 at a 32% margin with the issuance index near 0.70, so the climate took 9x earnings to 6.1x.
    - T22.five_year 22/31 = 71%: a miss by one listing (history 6/10, game 16/21). Seed 22's replay shows why: it listed in January 2017 on fees that had fallen from $93M in 2015 to $78M in 2016, then lost 40% of its staff over two years, and the price followed its value down.
    - Capital-pe took a stake on 13/40 seeds, with growth of +265% (printed).
    - T12 read 399 ms, which is non-gating and reads over its budget on `main` too.

    The last change (ADR PT-0026 26) is a sponsor's two conditions, in `deals.sponsor_refuses`:
    - The issuance index must be at least `listing.min_issuance` (new, 0.85): the window shuts in a downturn.
    - The last year's fees must be no lower than the year before's.

    The `capital` script's January retry lists in the next open year. The multiple's keys are unchanged.

    The third nightly (run 48331887274 on `4803bee`) read:
    - T22.earnings 7.8-13.7x (passed) and T22.revenue 1.40-2.80x (passed).
    - T22.five_year 22/30 = 73% (game 16/20): still a miss.
    - Growth +235% against +234%, leavers 66.3% against 63.1%, best 19/40 (all passed).

    The listings showed why five_year missed. The firms' revenue grew 1.5-2.9 times in the five years after their listings, yet their prices ended at 0.1-0.6 of the offer. The listed ABS holds the London offices only, and the script had listed small, lumpy branches at a peak. Seed 6's London (ten lawyers, one equity partner) listed on a year of 3.9 times its fees, then fell back to a third. Seed 22's entity was too young for its growth to read.

    So a sponsor now needs a track record:
    - two full years of the entity's results;
    - fees up no more than `listing.max_list_growth` (new, 0.5) on the year before.

15. **The final readings (nightly run 48352429112 on `dc079c4`, seeds 1-40; every gate passed).**

    | Row | Reading | Band |
    |---|---|---|
    | PT-M24.growth | +348% against `london-lift`'s +234% (28 converted seeds); all 40: +265% | capital faster |
    | PT-M24.leavers | 63.2% against 63.1% of equity partners a year, pooled | capital more |
    | PT-M24.best | capital best on 17 of 40 seeds | at most 24 of 40 |
    | T22.revenue | 16 listings at 1.40-2.80x (median 2.28x) | 1.3-3.0x each |
    | T22.earnings | 9.0-11.9x (median 10.0x) | 7-18x each |
    | T22.five_year | 17/25 = 68% below the offer or gone (history 6/10, game 11/15) | 30-70% |
    | PT-M24.pe | capital-pe took a stake on 13 of 40 seeds; growth +265% | printed |

    - T1-T21, PT-M12 and PT-M20 read as on `main`.
    - The PT-M23 guards passed in the nightly's test shards.
    - T12 (timing, non-gating) read 466 ms; it is over its 250 ms budget on `main` too.
    - The leavers row passes by a tenth of a point. The next balance milestone should watch it.

14. **`capital` spends what it raises (rule 2, the script; 2026-12-09).** The brief's `capital` "takes investors' money to grow, hire and buy". The script now does that: for five years after a stake or a listing, it hires a lateral partner with a book of $1M or more each spring and autumn, while the bank is quiet (`_deploy`). Without this step, the money sat in the bank and `capital` grew no faster than `london-lift`.

## Follow-ups

- **Rivals taking outside capital after 2025** (the product manager's decision): PT-M27.
- **The automation, founder and family lift into sim-core** was moved to the next minor (SC-0021 decision 6).
- **Rates.** The share price's base rate is held at its pivot; a rates series would let listings feel 2022's repricing.
- **Comparables in the price.** The listed firms' history is shown beside the firm's price but does not move it. A sector index from the history could feed the climate.
- **PE-backed buy-and-build.** An investor's add-on acquisitions (Lawfront, Beyond) would use PT-M13's mergers with the investor's cash.
- **sim-core's release job** fails on a malformed `Release-Tag` value. It could skip text that is not a trailer instead: #8's merge message quoted the trailer in prose, and #9 put a clean head on main.
