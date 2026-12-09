# ADR PT-0027: The Big Four's legal arms, ALSPs, own centres and in-house teams

- Status: **Accepted** (Reece and the product manager, 2026-12-08, on PT-M25's frame check)
- Date: 2026-12-09
- Milestone: PT-M25 (v3 phase 2, lane B). Research: `docs/research/big-four-and-alsps.md` (s6 is the frame check this ADR answers).
- Builds on: ADR PT-0008 (rivals pinned to history), PT-0010 (ownership by jurisdiction), PT-0011 (the legal AI era and PT-M14's exposed tasks), PT-0013 (real firms: firm-level facts only), PT-0022 (jurisdictions and local rules)

## Context

PT-M25 adds competitors that are not law firms: the Big Four's legal arms, ALSPs and offshore centres, and clients' in-house teams. It also lets the firm outsource a matter's exposed tasks or build its own low-cost centre. The frame check (dossier s6.1) found four missing hooks: M1, competitors in a client's choice; M2, work kept back or diverted; M3, a matter's exposed tasks done elsewhere; M4, secondments.

## Decision

1. **Competitors in a client's choice (M1).** Lane B adds the hook itself, inside its lane: rival kinds are opened (or a competitor registry is added), and the new competitors bid in panel reviews and matter RFPs and count in `player_share`'s denominator. The hook's defaults leave every result identical while no new competitor exists: golden snapshots and the state cache are unchanged, and a test proves it. It adds hooks and retunes no existing key, so CLAUDE.md §12 rule 6 holds. PT-M24 does not touch rivals' lists, and nobody else does.
2. **Work kept back (M2).** Keep-back is measured as the **change from 2005**. The calibrated market (`practices.yaml demand_cents`, grown by the macro history) already holds history's in-house and ALSP growth. Keep-back and diversion move work between law firms, ALSPs and in-house teams without shrinking history's total demand, and T11 (law-firm rivals) still holds to 2025.
3. **A matter's exposed tasks done elsewhere (M3).** `Matter` gains a provider field (additive, defaulting to none). Outsourcing is posted as a matter disbursement. PT-M26 may add funding fields to `Matter`; both changes stay additive, and a merge keeps both.
4. **Secondments (M4).** In-house keep-back is reduced by panel status only (the firm's `Relationship` with the client). Secondments' effect is a PT-M30 follow-up.
5. **Lane B's own data** (dossier s6.2): audit relationships live in lane B's data and sub-state, not as a `Client` field; the Big Four's dated bars are lane B's own table, and `bar_rules.yaml` is untouched; own centres are lane B's own rows, not `cities.yaml` offices.
6. **Arizona.** PT-M24 owns the Arizona and Utah data rows (an Arizona ABS needs a Phoenix office). If lane B reaches KPMG Law US's Arizona licence (27 February 2025) before PT-M24 merges, it records it as history and uses PT-M24's Arizona row once that merges.
7. **T23 (approved 2026-12-08):** ALSPs' share of clients' outside spend (law firms plus ALSPs) is 1.5-4% in 2015 and 4-9% in 2025; the Big Four's share of business-law fees in Europe is 3-6% from 2015; the US and the markets that bar them are tests (no Big Four practice there), not bands. Recorded in `docs/balance-targets.md`.
8. **RNG ids 310-319** are lane B's (ADR PT-0012's table gains its rows as they are used).

## Consequences

- Rivals' code gains extension points owned by lane B for this milestone; their existing balance keys stay PT-M27's.
- Matter carries one more optional field and billing one more posting path (disbursements), shared additively with PT-M26.
- In-house teams and ALSPs redistribute history's demand rather than remove it, so the market's calibration to 2025 is kept.

## Implementation notes (PT-M25, 2026-12-09)

- **Registry, not a new `RivalKind`:** competitors live in `ptk/sim/competitors/` with their own sub-state (`CompetitorsState`: audits, seats, panel status, outsourced matters, centres, pending recoveries) and keys `c:<id>`. `player_share(..., others=0.0)`, `fee_factor` (1.0) and `contenders` ([] without drawing) are the hooks; with `competitors.yaml` absent every result is identical (`tests/unit/test_pt_m25_off.py`).
- **Bars and presence** are dated rows in `competitors.yaml` (the US always to 2025, mainland China from July 2022); an arm auditing a client never bids for it.
- **Matter.provider** (default `None`, omitted from the state cache when unset) names an ALSP or `centre`; the exposed tasks' hours move there and bill as a disbursement (accounts 1300, 6600; the centre's own costs 1500, 6050, 5100).
- **Keep-back** is normalised within the client's sector, so each sector keeps history's demand; with no panel status a firm sees it exactly (`in_house.panel_share` 0.0), and panel status lessens its keep-back. Its data rows ship empty in PT-M27's keeping (Reece, 2026-12-09; brief, Decisions made 13).
- **API:** `GET /api/saves/{slug}/competitors`; `POST .../matters/{id}/outsource`, `.../matters/{id}/recall`, `.../centre`, `.../centre/close`. Schema v21 (`0021_competitors`).
