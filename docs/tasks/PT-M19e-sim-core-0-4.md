# PT-M19e: Partner Track on sim-core 0.4

**Goal (Reece, 2026-12-01):** adopt sim-core v0.4.0 per sim-core's `docs/adoption.md` (0.4, Partner Track). Replace PT's hiring and org phases and actions, its seats, authority and pitches, and its events framework with sim-core's, through `RecruitingContext` and the events subject/target design; PT's law content registers through the interfaces. Close PT-M19a's cuts 3 and 5 (`RootState`, `simcore_db.inbox`). Delete the copies so that `test_no_lifted_module_has_a_copy_in_ptk` passes, and make that guard version-aware with `simcore._lifted.lifted_through(<PT's pinned version>)`. Do not change sim-core.

Reece named this milestone PT-M19d. A brief for different work (`PT-M19d-frame-rules.md`) took that id on `main` while it ran, so Reece renamed this one PT-M19e (2026-12-01). It went first for anything in hiring, org or events; the region lanes (PT-M20 to PT-M22) were told.

**ADR:** PT-0023 (Reece asked for PT-0021, which PT-M19 had already used; he chose PT-0023).

## Acceptance criteria

- [x] Golden snapshots and `state_hashes.json` byte-identical, never re-recorded.
- [x] Every existing test passes unweakened.
- [x] `make check` and `make e2e` pass.
- [x] T12's timing gate is within budget.
- [x] Recorded in an ADR (PT-0023).
- [x] Merged with `Milestone-Tag: pt-m19e-done`.

## Decisions made

ADR PT-0023 records each decision. In short:
- the guard reads the tag pinned in `pyproject.toml`;
- `events` is renamed `firmevents`;
- PT's laterals are renamed `resolve_lateral_offers` and `open_lateral`;
- `Outcome` is a parameterised alias of sim-core's;
- PT's hiring, org, seat and event errors are sim-core's, re-exported with the same codes;
- PT-M7's critical-gap gate is the `crisis_slot_free` predicate;
- `seat_models.py` leaves the TST port table, because none of its ported code remains;
- the UI shell is 0.4's.

## Follow-ups

- `tests/property/test_billing.py::test_every_entry_balances_and_the_client_book_is_whole` fails on the Hypothesis example seed=38, lawyers=14, months=13, on `main` too (PT-M15's client-money misuse leaves a `C1900_shortfall` line). Hypothesis's search is unseeded, so it can turn CI red at random. It is for Reece to assign.
- sim-core 0.5's cuts: automation, founder and family; risk cases and votes on sim-core's types; core action dataclasses; `TurnContext` generic over the root.
