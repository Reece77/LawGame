# PT-M30f: Playtest fixes, screens

**Goal:** fix the screen findings of the automated playtest that PT-M30c merged before seeing: issue #70 ("Playtest findings for PT-M30c") and the report's A-, B-, C- and D- rows (`docs/playtest/2026-12-automated.md`). The report scored first-hour clarity 2, Overview and Inbox 2, mergers 2 and delegation 1. This lane changes screens, help text and read-only API fields only.

**Depends on:** `pt-m30d-done` · **Lane:** F, beside PT-M30e (alone in the simulation). Change nothing in `ptk/sim/`, no balance keys, no golden snapshots; new API fields are read-only and expose no hidden value. Engine findings (P-1 to P-7, the engine side of delegation, capacity levers, crisis news) are PT-M30e's. Does not write to `Reece77/sim-core`.

## The work list, worst first

1. **What needs me (A-1, A-4, C-3):** Overview's "What next" flags cash at zero, a matter on the brink, starved matters and a shrinking office; month 1 shows the founding tasks; Overview shows lawyers, revenue, PEP and the revolver (A-3).
2. **The ending (D-1):** a real end-of-campaign screen in January 2035 with the firm's story and score, not a disabled button.
3. **Mergers (D-2):** the target list and the form agree; terms are shown before a vote; the vote forecast is a believable range.
4. **Partnership (A-11, A-12, B-1, B-2):** a labelled counter with its effect shown; capital calls say a vote follows; a managing-partner election is announced in advance and its result is correct on screen.
5. **Delegation's screens (C-1, D-3):** Automation and Org show what each stage needs and why a pick is refused (PT-M30e fixes the engine side).
6. **Opening an office (C-2):** a confirmation with its cost, people and presence type before it happens.
7. **Inbox (B-3, A-21, A-22):** each item links to where it is answered; items stop showing as new once read; the Holiday doesn't answer major events itself without saying so.
8. **Text (A-15 and the Text score's examples):** no raw keys (corporate_ma, modified_lockstep, "Admission bp 5001"), no broken templates, plural and number agreement.
9. **The rest of issue #70** in severity order; close the issue when every item is fixed or listed as a follow-up.

## Acceptance criteria

- [ ] Every Major screen finding (A-1, A-2, B-1, B-2, B-3, C-1, C-2, C-3, D-1, D-2, D-3) is fixed or handed to PT-M30e with a reason, each with an e2e or component test.
- [ ] A test fails on any raw key or unfilled template placeholder in the text a screen shows.
- [ ] No simulation result moves (golden snapshots and the state cache unchanged); no hidden value reaches the API.
- [ ] Issue #70 is closed with a line per item.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30f-done`.

## Decisions made

1. **Nothing in the simulation changed.** Every new endpoint is read-only: `/summary`, `/ending`, `/energy` and five previews (capital call, counter, office, merger terms, and the vote ranges inside them). A preview applies the action to the state in memory and throws it away; `test_pt_m30f_previews.py` compares the whole save before and after.
2. **Vote forecasts are a four-in-five range** (`ptk/api/forecast.py`), from the partners' *shown* confidence bands and the vote's own noise. The engine's `governance.predicted` counts everyone near indifference as unknown, which is how "1-18 of 18" came about; it is untouched.
3. **An election announces its month, its rule and the likely vote, never the challenger.** Who stands turns on ambition, which the firm may not know.
4. **The Holiday still answers major events with their first choice** (changing that would change results), but now says so beforehand and lists every event and choice afterwards (A-21).
5. **Engine text is corrected where it is shown** (`ptk/api/player_text.py`): labels for raw keys, singular counts, names for ids. Saves already played read correctly too, and no simulated value or stored parameter moves.
6. **Two profits, named and reconciled** (A-13, B-4, D-7). "Allocated profit" is what December divided; the accounts' profit is on Finance, Overview and History. Finance shows the bridge between them: the year's growth in unpaid work and bills.
7. **A lost RFP's reason uses public facts only** (A-10): whether you pitched, incumbency and public reputation. A score or a margin would reveal hidden weights.
8. **A conversation's outcome is worded, not measured** (D-5): the size of what it moves is scaled by hidden traits, so the screen gives the visible reaction, what it counts toward and where the amounts are set.
9. **Practice need** (B-7) is last month's utilisation, as on Practices. The engine's function reads the month being played, so between months it was always 0.00%. The engine's own use of it, inside the turn, is unaffected.
10. **Event words are corrected as they are shown** (B-11, B-12): a quiet month no longer claims the market is quiet, and a trial choice fits a court without a jury. An event's words are stored in the state, so editing `data/events/` moved the state cache; those edits were undone and `player_text.py` does it instead. The year-end letter (B-10) is written on request and now knows a loss.
11. **The market's rate rise is last January's, said as such** (A-24). Next January's is not shown: it would be a forecast the firm cannot have.
12. **Three findings are checked against a stubbed answer in the browser** (cash at nothing, a shrinking office, an election) because reaching them takes years of play; the rules that raise them are tested on real states in the backend.

## Follow-ups

- **For PT-M30e** (posted on issue #70): the engine side of P-1 to P-7, delegation and the missing capacity levers.
- `practice_utilisation` (`ptk/sim/partnership/governance.py`) reads only the month being played; any caller between months gets nothing. Harmless inside the turn, but a trap.
- A person-level "who should lead this" suggestion, now that the Person screen shows load, morale and matters.
- N-4 (a December pay decision), N-5 (work by governing law) and N-7 (a standing settlement policy) need a design brief; P-8 to P-20 need an owner (PT-M30e or PT-M32).
