# PT-M30a: Case merit, settlement and trial weeks

**Goal:** litigation turns on the case, not only on hours. Every contested matter has a hidden merit that the firm learns as a range through early assessment, discovery and expert work. Settlement offers move with what both sides know, and a funder screens merit before it invests. A trial that reaches court becomes a trial week the player can follow and steer: witnesses, rulings, a verdict. PT-M27 found that the player's funded cases lose about 60% of the time where real funded claims succeed 89-94%, because nothing chooses cases on merit. This milestone gives the game that choice.

**Outline:** `docs/v3-outline.md` (phase 3; trial weeks moved here from PT-M30) · **ADRs:** PT-0009 (conflicts), PT-0013 (**real judges** rule procedurally only and never favour a side), PT-0028 (litigation finance), new **PT-0032** (merit, evidence and settlement) · **Depends on:** `pt-m27-done` for building; sub-task 1 may start at once · **Lane:** D. Does not write to `sim-core`.

## Lane

- **Owns:** `ptk/sim/cases/` (new: merit, evidence, settlement, trial weeks), the hooks into matters' progress, staffing (experts, trial teams), litigation funding's offer screen (an added screen with a default that funds as now), and outcomes (added with defaults that leave results identical when merit is off), the Trial screen, RNG ids **370-379**.
- **Must not:** retune another system's existing keys; let a judge's traits favour a side.

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/case-merit.md`: civil case outcomes in US and England and Wales courts (settlement rates by stage, trial win rates by case type, time to trial), what funders screen and their acceptance rates, how merit becomes known (pleadings, discovery, experts, summary judgment), and what a trial week looks like. **Frame check:** list missing hooks; stop and report before building if any are missing.
2. **Merit:** a hidden true merit for each contested matter, drawn at intake by practice and claim type; the firm sees a range that narrows with assessment, discovery and experts (never the true value, in the API or a prompt).
3. **Settlement:** offers and counter-offers at each stage, priced from both sides' beliefs; the client decides with the firm's advice; most cases settle, as the dossier says.
4. **Funders screen merit:** a funder's acceptance, price and budget follow its own estimate of merit; T24's return, loss and duration readings move with it (PT-M30b tunes them).
5. **Trial weeks:** a case that reaches trial plays as a week the player can follow (witnesses, rulings, the verdict) or delegate; real judges rule procedurally only.
6. **Screens and e2e:** a Case view on the Matter screen (merit range, offers) and the Trial screen; e2e: settle one case and take another to a verdict.

## Acceptance criteria

- [ ] Hidden merit never reaches the API or a prompt (test); the visible range always contains the true merit (property test).
- [ ] Settlement and trial win rates by stage sit in the dossier's bands (printed; proposed as T26 for the product manager's approval).
- [ ] Funded cases' win rate rises toward the dossier's 89-94% band with merit screening (printed; T24's rows move to PT-M30b with the new readings).
- [ ] A real judge's rulings show no side bias across 30-year runs (test).
- [ ] With merit off, results are identical (golden snapshots unchanged by the hooks alone).
- [ ] T1-T24 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30a-done`.

## Decisions made

1. **Sub-task 1 (2026-12-12): the frame check found no missing hooks** (`docs/research/case-merit.md` Part F, with file and line for each). Building waits for `pt-m27-done` as the brief says. The dossier's T26 bands (summary table) are a proposal for the product manager, not yet used for tuning. The funded row proposes 75-94% by count rather than 89-94% alone, because firm-level records (Omni Bridgeway above 75%, Burford's single cases about 81% by dollars) sit below the Australian figure (C s3).

## Follow-ups

(The session records follow-ups here.)
