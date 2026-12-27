# Task briefs

Each brief is a self-contained prompt for a coding agent, in Tech Startup Tycoon's format. Hand one brief to one Claude Code session in its own clone or worktree.

## How to run a brief

1. Start a fresh session in the `partner-track` repository root (it reads `CLAUDE.md`).
2. Paste: `Read docs/tasks/<brief>.md and implement it. Follow CLAUDE.md. Work through the sub-tasks in order, committing after each. Stop and ask if anything in the brief conflicts with the spec or ADRs.`
3. The session merges through a pull request when `make check`, `make e2e` and CI are green, with the trailer `Milestone-Tag: pt-mX-done`.
4. **Tech Startup Tycoon is read-only** for every Partner Track session: clone it to read and copy; never commit, push, open pull requests or run workflows there (Reece, 2026-11-17).

## Order (v1)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M0-foundation.md](PT-M0-foundation.md) | Repository, vendored kernel, guards, schema v1, turn runner, API and shell | — |
| [PT-M1a-lawyers.md](PT-M1a-lawyers.md) | Lawyers: skills, levels, familiarity, generation, growth, reveal, strain | PT-M0 |
| [PT-M1b-hiring-and-pay.md](PT-M1b-hiring-and-pay.md) | Campus, laterals, salary scale, payroll, morale, resignations, screens | PT-M1a |
| [PT-M2-org-and-practice-groups.md](PT-M2-org-and-practice-groups.md) | Practice groups, supervision, delegated hiring | PT-M1a |
| [PT-M3a-clients-and-matters.md](PT-M3a-clients-and-matters.md) | Practices, demand, clients, conflicts, matters, staffing, outcomes | PT-M1b, PT-M2 |
| [PT-M3b-billing-and-collections.md](PT-M3b-billing-and-collections.md) | Billing models, WIP, bills, collections, write-downs | PT-M3a sub-task 4 |
| [PT-M3c-screens.md](PT-M3c-screens.md) | Matters, Clients and Practices screens | PT-M3a |
| [PT-M4-the-partnership.md](PT-M4-the-partnership.md) | Capital, comp, PEP, votes, elections, laterals, flight | PT-M3b |
| [PT-M5-rival-firms.md](PT-M5-rival-firms.md) | Real rivals, utility AI, RFPs, poaching, history pin | PT-M3a |
| [PT-M6-events.md](PT-M6-events.md) | Events and the LLM | PT-M3a |
| [PT-M7a-v1-gaps.md](PT-M7a-v1-gaps.md) | Scenario fix, staffing for expected output, pro bono, early case assessment, rate rises, Holiday stops | PT-M3a–PT-M6 |
| [PT-M7-balance-and-v1-close.md](PT-M7-balance-and-v1-close.md) | Strategies, macro history, balance, Holiday, History | all |
| [PT-M7b-pressure-and-balance.md](PT-M7b-pressure-and-balance.md) | A new firm's card, difficulty teeth, crisis discounts, an earlier CFO warning, an hours policy; T2 re-read | PT-M7 |

## v2, first wave (2026-11-21)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M7b-pressure-and-balance.md](PT-M7b-pressure-and-balance.md) | Pressure and balance (v1's known misses) | PT-M7 |
| [PT-M8-seats-authority-pitches.md](PT-M8-seats-authority-pitches.md) | Seats, authority, pitches, reports | PT-M7 (wires CFO, pricing and COO effects after PT-M7b) |
| [PT-M17-founder-life-and-succession.md](PT-M17-founder-life-and-succession.md) | The founding partner's life, family and succession | PT-M7 |

RNG ids by lane: PT-M7b 42-44, PT-M8 45-49, PT-M17 50-59.

## v2, second wave (2026-11-22)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M10-history-to-2025.md](PT-M10-history-to-2025.md) | History to 2025, seeded to 2034; Reece's decisions on PT-M7b's targets | PT-M7b |
| [PT-M9-automation.md](PT-M9-automation.md) | Automation everywhere | PT-M8 |
| [PT-M16-reputation-press-rankings.md](PT-M16-reputation-press-rankings.md) | Reputation, press and rankings | PT-M7b |

RNG ids by lane: PT-M9 60-64, PT-M10 65-69, PT-M16 70-79.

## v2, third wave (2026-11-22)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M7c-firm-economics.md](PT-M7c-firm-economics.md) | Firm economics audit (T3, T4) | PT-M16 |
| [PT-M11-offices-and-london.md](PT-M11-offices-and-london.md) | Offices, cities and London | PT-M10 |
| [PT-M14-legal-tech-and-ai.md](PT-M14-legal-tech-and-ai.md) | Legal technology and AI | PT-M10 |

RNG ids by lane: PT-M7c 80-84, PT-M11 100-109, PT-M14 110-119 (99 stays tests-only).

## v2, fourth wave (2026-11-24)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M12-all-twenty-practices.md](PT-M12-all-twenty-practices.md) | All twenty practices, contingency and litigation funding | PT-M7c |
| [PT-M13-mergers-and-the-verein.md](PT-M13-mergers-and-the-verein.md) | Mergers and the verein | PT-M7c (uses PT-M11's offices) |
| [PT-M15-risk-and-ethics.md](PT-M15-risk-and-ethics.md) | Malpractice, insurance, discipline, trust accounts, billing audits | PT-M7c |

Lanes: PT-M12 A (owns `ptk/balance/` and re-reads for every lane), PT-M13 B, PT-M15 C. RNG ids by lane: PT-M12 120-129, PT-M13 130-139, PT-M15 140-149. ADRs reserved: PT-0016 (PT-M13), PT-0017 (PT-M15). PT-M18 (v2 balance) follows all three.

## v2, closing (2026-11-25)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M18-v2-balance.md](PT-M18-v2-balance.md) | v2 balance: seeds 1-40, every known miss, 30-year targets, turn time, a sharded nightly | PT-M12 (runs alone) |

From 2026-11-25, sessions settle seed variance and inherited misses themselves under CLAUDE.md §12, and stop only on real regressions.

## v3, phase 0 (2026-11-28)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M19a-adopt-sim-core.md](PT-M19a-adopt-sim-core.md) | sim-core 0.1 adopted (done) | PT-M18 |
| [PT-M19b-sim-core-0-2.md](PT-M19b-sim-core-0-2.md) | sim-core 0.2: the lift (SC-2b), in sim-core and Partner Track | PT-M19a (runs alone) |
| [PT-M19-world-framework.md](PT-M19-world-framework.md) | The world framework: jurisdictions, currencies and FX; sim-core 0.3 | PT-M19b (runs alone) |

RNG ids: PT-M19 160-169. ADRs reserved: PT-0020 (currencies), PT-0021 (jurisdictions).

## v3, phase 1 (2026-11-29)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M19c-frame-fix.md](PT-M19c-frame-fix.md) | Frame fix: regions as data (pure refactor; runs alone) | PT-M19 |
| [PT-M19d-frame-rules.md](PT-M19d-frame-rules.md) | Frame rules: running-office checks, governing law, two-jurisdiction cities, local advocates, regional demand (runs alone) | PT-M19c |
| [PT-M19e-sim-core-0-4.md](PT-M19e-sim-core-0-4.md) | sim-core 0.4: events, org with seats, authority and pitches, and hiring's phases and actions are sim-core's (ADR PT-0023) | PT-M19c |
| [PT-M20-europe.md](PT-M20-europe.md) | Europe: Paris, Frankfurt, Brussels | PT-M19d (research may start after PT-M19) |
| [PT-M21-asia-pacific.md](PT-M21-asia-pacific.md) | Asia-Pacific: Hong Kong, Singapore, Tokyo, Beijing and Shanghai, Sydney | PT-M19d (research may start after PT-M19) |
| [PT-M22-the-gulf.md](PT-M22-the-gulf.md) | The Gulf: Dubai (DIFC), Abu Dhabi (ADGM), Riyadh, Doha (QFC) | PT-M19d (research may start after PT-M19) |

Lanes: PT-M20 A, PT-M21 B, PT-M22 C; each owns only its own region's rows, providers, rivals and new demand series. RNG ids: 170-179, 180-189, 190-199. ADRs reserved: PT-0023, PT-0024, PT-0025. PT-M23 (world balance) follows all three and runs alone.

## v3, phase 1b (2026-12-03)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M23-world-balance.md](PT-M23-world-balance.md) | World balance: foreign offices' work, clients' home cities, cross-region mergers, London, region strategies, v2's misses, T20-T21 | PT-M20, PT-M21 (runs alone) |

## v3, phase 2 (2026-12-05)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M23a-t12-relative-gate.md](PT-M23a-t12-relative-gate.md) | T12's CI gate relative to the runner (short; runs alone) | PT-M23 |
| [PT-M24-outside-capital.md](PT-M24-outside-capital.md) | Outside capital, ABS and listing; ports TST's markets into sim-core | PT-M23a (research may start at once) |
| [PT-M25-big-four-and-alsps.md](PT-M25-big-four-and-alsps.md) | The Big Four's legal arms, ALSPs, offshore centres, in-house teams | PT-M23a (research may start at once) |
| [PT-M26-litigation-finance.md](PT-M26-litigation-finance.md) | Portfolio funding, monetisation, ATE and DBAs, an owned arm | PT-M23a; sub-task 5 also PT-M24 |

Lanes: PT-M24 A (the only phase 2 writer of sim-core), PT-M25 B, PT-M26 C. Each lane's sub-task 1 ends with a frame check: missing hooks are reported before anyone builds. RNG ids: 300-309, 310-319, 320-329. ADRs: PT-0026, PT-0027, PT-0028. PT-M27 (phase 2 balance) follows and runs alone.

## v3, phase 2b (2026-12-09)

| Brief | Milestone | Depends on |
| --- | --- | --- |
| [PT-M27-phase-2-balance.md](PT-M27-phase-2-balance.md) | Phase 2 balance: keep-back on, rivals' capital, phase 2's targets, carried misses | PT-M25, PT-M26 (runs alone) |

## v3, phase 3: the big run (2026-12-12)

| Brief | Milestone | Lane | Depends on |
| --- | --- | --- | --- |
| [PT-M27a-ci-reliability.md](PT-M27a-ci-reliability.md) | CI reliability and sim-core 1.0 | E | none (start now) |
| [PT-M28-conversations.md](PT-M28-conversations.md) | Conversations (TST talks into sim-core 1.1; phase 3's only sim-core writer) | A | PT-M27 for building |
| [PT-M29-scenarios-and-tutorial.md](PT-M29-scenarios-and-tutorial.md) | 2010 starts, challenges, the tutorial | B | PT-M27 for building |
| [PT-M30-people-pack.md](PT-M30-people-pack.md) | Alumni, the revolving door, the bench, secondments | C | PT-M27 for building |
| [PT-M30a-case-merit-and-trials.md](PT-M30a-case-merit-and-trials.md) | Case merit, settlement, funders' screening, trial weeks | D | PT-M27 for building |

Each lane's research and frame check may start at once. RNG ids: 340-349 (A), 350-359 (B), 360-369 (C), 370-379 (D). ADRs: PT-0029 (A), PT-0030 (B), PT-0031 (C), PT-0032 (D). PT-M30b (phase 3 balance) follows all five and runs alone; it owns PT-M27's carried rows.

## v3, phase 3b (2026-12-13)

| Brief | Milestone | Lane | Depends on |
| --- | --- | --- | --- |
| [PT-M30b-phase-3-balance.md](PT-M30b-phase-3-balance.md) | Phase 3 balance: switch on merit, keep-back and conversations; a verdict for each of 17 rows | alone in the simulation | PT-M30a |
| [PT-M30c-screens-and-help.md](PT-M30c-screens-and-help.md) | Screens, help and the first hour (no simulation changes) | F | PT-M30a |

PT-M31 (dynasty) follows PT-M30b and runs alone.
| [PT-M30d-automated-playtest.md](PT-M30d-automated-playtest.md) | Automated playtest of the four sessions; report and fix lists (docs only) | G | PT-M30a |

## v3, playtest fixes (2026-12-20)

| Brief | Milestone | Lane | Depends on |
| --- | --- | --- | --- |
| [PT-M30e-playtest-engine-fixes.md](PT-M30e-playtest-engine-fixes.md) | Engine and economy fixes from the automated playtest (partner retention first) | alone in the simulation | PT-M30d |
| [PT-M30f-playtest-screen-fixes.md](PT-M30f-playtest-screen-fixes.md) | Screen fixes from the automated playtest (issue #70) | F | PT-M30d |



## v3, closing (2026-12-26)

| Brief | Milestone | Lane | Depends on |
| --- | --- | --- | --- |
| [PT-M30g-london-2010-start.md](PT-M30g-london-2010-start.md) | The London 2010 start (a firm's home region) | alone in the simulation | PT-M30f |
| [PT-M30h-automated-playtest-2.md](PT-M30h-automated-playtest-2.md) | Automated playtest 2: re-score after the fixes (docs only) | G | PT-M30f |
| [PT-M31-dynasty.md](PT-M31-dynasty.md) | Dynasty mode, 2035-2064 | alone | PT-M30g |
| [PT-M32-v3-balance.md](PT-M32-v3-balance.md) | v3 balance and performance; closes v3 | alone | PT-M31 |

RNG ids: PT-M30g 380-389, PT-M31 390-399. ADR PT-0033 reserved for dynasty.
