# PT-M26: Litigation finance as a business

**Goal:** money for litigation becomes a market the firm deals in. PT-M12 lets a funder carry one contingency case's WIP. Now funders also finance **portfolios** of cases, cross-collateralised, at a lower price than single cases. Lenders advance money against WIP and receivables. In England and Wales, after-the-event insurance and damages-based agreements (from April 2013) shape who carries the risk, and the Supreme Court's 2023 *PACCAR* decision upset funders' agreements. Where the rules allow, a firm can own a funding arm. The firm chooses how much risk to keep and whom to share it with.

**Outline:** `docs/v3-outline.md` (phase 2) · **ADRs:** PT-0003, PT-0005, PT-M12's funding decision, PT-0013, PT-0022, new **PT-0028** (portfolios, monetisation and an owned arm: accounts and recourse) · **Depends on:** `pt-m23a-done` for building; sub-task 1 may start at once; sub-task 5 (an owned arm) also needs PT-M24 (`pt-m24-done`), because an owned arm needs a company structure · **Lane:** C, beside PT-M24 (A) and PT-M25 (B). Does not write to `Reece77/sim-core`.

## Lane

- **Owns:** `ptk/sim/finance/` (new: portfolios, monetisation, ATE insurance, DBAs, the owned arm), PT-M12's single-case funding code where this milestone extends it (PT-M12 has merged; its keys are PT-M27's, so extend and don't retune), funders as counterparties (real funders as firm-level history), a `funded` strategy in its own balance module, the Finance screen's funding panel, RNG ids **320-329**.
- **Must not edit:** another lane's systems; existing balance keys.

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/litigation-finance.md`: the funding market 2005-2025 (size by year and region, single-case against portfolio pricing, returns, the leading funders as firm-level facts); law-firm lending and receivables finance; England and Wales's ATE insurance, conditional fees after 2013, DBAs from April 2013, *PACCAR* (July 2023) and the response; the US states' rules on funding and fee sharing; where a law firm may own a funder. **Frame check:** list every hook the frame lacks. If any is missing, stop and report before building.
2. **Portfolios:** a funder finances a set of the firm's cases for a share of their combined recoveries; cross-collateralisation; pricing below single cases by the dossier.
3. **Monetisation:** advances against WIP and receivables, with interest and limits; the books show the liability; default and recourse rules from ADR PT-0028.
4. **England and Wales's rules:** ATE premiums, conditional fees and DBAs by date; *PACCAR* as a dated event that makes some funding agreements unenforceable until the response, by the dossier.
5. **An owned arm** (after `pt-m24-done`): where a company structure allows it, the firm funds others' cases or its own through an arm, with conflict and independence rules; otherwise recorded as a follow-up for PT-M27.
6. **Strategy and readings:** a `funded` strategy (steady with a mass-torts practice that takes a portfolio deal in 2014); read T1-T21 on seeds 1-40.
7. **Screens:** a funding panel (deals, terms, exposure); e2e: take a portfolio deal and draw an advance against receivables.

## Acceptance criteria

- [ ] Every funding deal balances in the books, recourse follows its terms, and client money from recoveries passes through the client book first (property tests).
- [ ] Funding exists only where and when its rules allow; *PACCAR*'s effect is dated (tests).
- [ ] Portfolio prices, funded shares of commercial litigation and returns sit inside the dossier's band (printed; proposed as T24 for the product manager's approval).
- [ ] `funded` is a trade: it smooths cash and takes more cases but gives up a share of recoveries, and it is best on no more than 60% of seeds (printed and gated).
- [ ] T1-T21 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m26-done`.

## Decisions made

1. **Sub-task 1 (2026-12-09): the dossier is `docs/research/litigation-finance.md`; the frame check (its Part D) finds one missing hook.** The bank revolver's borrowing base counts every open bill and all on-book WIP (`backend/ptk/sim/partnership/phase.py:140-144`, `books.py:116-127`, `formulas.py:317-318`), so money advanced against the same receivables or WIP would be borrowed twice. The proposed hook: the base less the collateral PT-M26's facilities hold, zero when none is drawn. It lies in PT-M4's partnership code, outside lane C. Building stopped and the gap was reported before any building, as the brief requires.

2. **The product manager's answers (Reece, 2026-12-09).** (a) The borrowing-base hook is built in lane: `ptk/sim/partnership/phase.py` `financing()` subtracts what a drawn facility pledges (`ptk.sim.finance.facility.pledged_cents`), zero when nothing is drawn, so a game without a facility is unchanged (`tests/unit/test_pt_m26_finance.py::test_the_revolvers_hook_is_inert_without_a_drawn_facility`; ADR PT-0028 3). It adds a hook and retunes no key (CLAUDE.md 12 rule 6). (b) Sub-task 5 is built on PT-M24's entities. (c) T24 is approved and gated on its sourced measures; the funded share of commercial litigation is printed only, a PT-M27 follow-up (`docs/balance-targets.md`, 2026-12-09). (d) PACCAR's reversal is a seeded-world event: a forward-only reversal at a seeded month between January 2027 and December 2029 (stream `paccar`, 321), with a 10% chance (`finance.paccar.never_bp` 1000) that it never passes (ADR PT-0028 6).
3. **A new sub-state, not PT-M12's billing state** (ADR PT-0028 1): `GameState.finance` (`ptk.sim.finance.models.FinanceState`), table `finance`, migration `0022_finance` chained after PT-M24's `0021_capital`. Engagements gain only `portfolio_id`. PT-M25's branch carries its own `0021_competitors`; whichever lane merges second rechains its migration.
4. **Portfolios** (ADR PT-0028 2): a funder offers when the firm holds at least `finance.portfolio.min_cases` 3 unfunded open contingency cases in a jurisdiction whose rules allow portfolios (US from 2010, England and Wales from November 2011); terms are drawn from stream `portfolio` (320): 50-75% of WIP, a 1.5-2.5x multiple (below PT-M12's single-case 2-3x, dossier A s2.2, s6), and in England and Wales "the greater of" the multiple and 15-30% of gross recoveries until PACCAR. New cases join for `window_months` 24. Cross-collateralised: each closing case's fee pays the funder what it is still owed over the whole deal; at the end any unrecovered advances are released (4400). The firm pays only from fees, so a portfolio is non-recourse, as PT-M12's single cases.
5. **Monetisation** (ADR PT-0028 3): one facility a firm; limit 20% of trailing fees (`limit_of_revenue_bp` 2000); base 75% of bills under three months plus 20% of on-book WIP (dossier B s1.1: 70-85%; WIP is assumed, banks usually exclude it); rate the year's prime (`data/finance.yaml`, FRED) plus 4.00 points, floor 5%; recourse: drawn above the base for three months, the facility is called, carries 5 points more and is repaid in six equal months from cash. Account 2810, interest 6810.
6. **England and Wales** (ADR PT-0028 4): contingency becomes a success fee before April 2013 (no DBAs); from then contingency is capped (employment 35%, mass torts 25% (as personal injury), others 50%); ATE premiums (35% of an assumed adverse-costs exposure of 15% of the stake, capped at the recovery's room) are paid from the client account before the client's refund, recoverable from the losing side until March 2013 (LASPO). US cases are unchanged.
7. **An owned arm** (ADR PT-0028 5): held by an active ABS or company where the bar allows one (England and Wales from 2012, Arizona from 2021, Australia); commitment from $1m to half of partners' and share capital; a tranche of 12.5% of the commitment a quarter in others' cases (stream `arm_tranche`, 322), refused when adverse to one of the firm's clients (`conflict_bp` 500) and never in its own cases (independence); 24-54 months to resolve, 15% lost (0-30% back), otherwise 1.4-2.6x; a tranche's proceeds are hidden until it resolves. Accounts 1520, 4500, 6760.
8. **Real funders** (ADR PT-0028 7; ADR PT-0013): ten funders appear by name with firm-level facts only (founding, listing, exits); none is attached to any event, misconduct or person.
9. **The `funded` strategy** (sub-task 6): played against its base `mass-torts` (steady with mass torts entered in 2005 and first among its practices; `steady` never adds mass torts, PT-M12's rule). Both are pseudo-runs in the nightly (`report.play_funded`), to December 2025, on seeds 1-40; registered in `VARIANTS` but not in `VARIANT_RUNS`, so no earlier target reads them. The trade's measures: cash's monthly change, its standard deviation over mean monthly fees, 2014-2025; contingency cases opened 2014-2025; paid to funders beyond their advances over the portfolio cases' gross recoveries; best by the founding partner's earnings 2005-2025.
10. **Funders budget by the claim (the product manager, 2026-12-10, option (c)).** Seeds 1-8 to 2025 first read funders losing 95% of their advances: PT-M12's contingency cases earn about 10-12% of their WIP (seed 2: unfunded fees $4.1M on $41.4M of WIP, 6 of 20 won; portfolio cases $7.0M on $58.4M). The product manager chose both remedies: a per-case budget in this lane (`finance.portfolio.budget_bp` 3000, ADR PT-0028 2, loose), and PT-M27 raising PT-M12's contingency yield and tightening the cap. What still misses is recorded below as known misses owned by PT-M27, bounded at this branch's readings.
11. **Golden snapshots and the state cache:** see CHANGELOG.md (England and Wales cases only).

## Follow-ups

- **PT-M27:** the funded share of commercial litigation (T24, printed, unsourced [A]): a source and a gate.
- Contingency fees where Paris, Frankfurt, Hong Kong and Singapore forbid or limit them: the rules are data now only for the US and England and Wales.
- Funders entering and leaving after 2025 as seeded events (the real ones end with history).
- A lender against contingency inventory (dossier B s1.4, 15-24%), not modelled.
- Client-side funding of hourly cases (a funder paying the client's fees), not modelled.
