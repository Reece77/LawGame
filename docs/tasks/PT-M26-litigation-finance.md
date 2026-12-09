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

## Follow-ups

(The session records follow-ups here.)
