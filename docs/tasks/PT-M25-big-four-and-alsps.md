# PT-M25: The Big Four and ALSPs

**Goal:** law firms stop being the only competitors. The Big Four's legal arms are large in Europe, Asia-Pacific and the Gulf, strong in tax, employment, immigration and routine corporate work, but barred from most US practice. They also may not act for their own audit clients. Alternative legal service providers (ALSPs) and offshore processing centres take the work technology exposed (PT-M14): document review, contracts, compliance and managed services. Clients build their own in-house teams and keep work back. The firm can fight, partner (outsourcing review to an ALSP) or build its own low-cost centre.

**Outline:** `docs/v3-outline.md` (phase 2) · **ADRs:** PT-0008 (rivals pinned to history), PT-0013, PT-0022, PT-M14's tasks and exposure, new **PT-0027** if a rival kind needs one · **Depends on:** `pt-m23a-done` for building; sub-task 1 may start at once · **Lane:** B, beside PT-M24 (A) and PT-M26 (C). Does not write to `Reece77/sim-core`.

## Lane

- **Owns:** `ptk/sim/competitors/` (new rival kinds: Big Four legal arms, ALSPs, offshore centres; clients' in-house teams), their data and history, the audit-independence rule, the outsourcing and own-centre actions, a `centre` strategy in its own balance module, the market screen's new rivals, RNG ids **310-319**.
- **Must not edit:** law-firm rivals' existing keys (PT-M27's), PT-M14's task exposure (read it), another lane's systems.

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/big-four-and-alsps.md`: the Big Four's legal networks by country and year (headcount, revenue where published, what each could practise), the US barrier and Arizona's 2025 licence for a Big Four firm; auditor-independence rules on legal services to audit clients (the SEC's and the EU's); the ALSP market's size and growth to 2025, its leading providers, and which tasks they took; offshore centres and law firms' own centres (Belfast, Manchester, India); in-house teams' growth and their share of legal spend. Firm-level facts only. **Frame check:** list every hook the frame lacks. If any is missing, stop and report before building.
2. **Big Four legal arms:** rival firms of a new kind, pinned to history to 2025 where history is known, with their practices, regions and rates; barred where the rules bar them; never acting for an audit client (the audit relationship is client data).
3. **ALSPs and offshore centres:** they bid for PT-M14's exposed tasks at their cost and win by price and capacity; the firm may outsource a matter's exposed tasks to one (cheaper, slower to start, with a quality risk) or build its own centre (capital cost, a lower cost per hour, and a centre in a cheaper city).
4. **In-house teams:** clients' teams grow by sector and era and keep a share of work back; a firm with secondments (spec ideas) or panel status loses less.
5. **Strategy and readings:** a `centre` strategy (steady building its own low-cost centre in 2011); read T1-T21 on seeds 1-40.
6. **Screens:** the market screen shows the new competitors and their shares; the Matter screen offers outsourcing; e2e: outsource a review to an ALSP and open an own centre.

## Acceptance criteria

- [ ] No Big Four arm practises where the dated rules bar it, nor acts for an audit client (property tests).
- [ ] The Big Four's and ALSPs' shares of the work they compete for stay inside the dossier's band to 2025 (printed; proposed as T23 for the product manager's approval).
- [ ] Outsourcing and an own centre each cut the cost of exposed work, at the dossier's size, and neither is dominant: `centre` is best on no more than 60% of seeds (printed and gated).
- [ ] Law-firm rivals still hold T11 to 2025 (seeds 1-40).
- [ ] T1-T21 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m25-done`.

## Decisions made

1. **Sub-task 1 done; paused at the frame check (2026-12-09).** The dossier is `docs/research/big-four-and-alsps.md` (s1-s4 research, s5 T23's proposed band, s6 the frame check; lines as on `main` at `a01f93b`). The frame lacks four hooks, so lane B builds nothing and does not wait for `pt-m23a-done` until they are settled:
   - **M1, competitors in a client's choice:** `player_share` sums only the client's panel keys with appeals from `RivalsState` (`backend/ptk/sim/matters/market.py:175-200`; intake's fee at `backend/ptk/sim/matters/intake.py:305`); panel reviews and RFPs take bidders only from `state.rivals.active` (`backend/ptk/sim/rivals/rfp.py:101-121`, `:321`); `RivalKind` is closed (`backend/ptk/sim/rivals/models.py:18`).
   - **M2, work kept back or diverted:** a client's wallet has no factor but the macro history's failures (`backend/ptk/sim/matters/market.py:67-125`; `intake.py:305`). Measurement question: the calibrated market (`backend/data/practices.yaml:119`) already contains history's in-house and ALSP growth; proposed default: keep-back measured as the change from 2005.
   - **M3, a matter's exposed tasks done elsewhere:** technology acts only through firm-wide views (`backend/ptk/sim/interfaces.py:1386-1433`; read at `backend/ptk/sim/matters/progress.py:313`, `backend/ptk/sim/matters/staffing.py:145, 417, 634`, `backend/ptk/sim/billing/phase.py:150, 245`); `Matter` has no provider field (`backend/ptk/sim/matters/models.py:150-199`) and nothing posts a matter disbursement.
   - **M4, secondments:** not built (spec §19 idea 6, `docs/spec/game-design-spec.md:616`; PT-M30, `docs/v3-outline.md:46`). Proposed default: panel status only now, secondments' term a PT-M30 follow-up.
2. **T23's band is proposed, not adopted** (dossier s5): ALSPs' share of clients' outside spend 1.5-4% (2015) to 4-9% (2025); the Big Four's share of business-law fees in Europe 3-6% from 2015; the US and the barred markets as tests, not bands. For the product manager's approval before anything is tuned to it.
3. **Proposed defaults needing no frame change** (dossier s6.2): audit relationships kept in lane B's own data and sub-state (not a `Client` field); the Big Four's dated bars in lane B's own table, `bar_rules.yaml` untouched (PT-M24 owns ownership and Arizona); own centres as lane B's own rows, not `cities.yaml` offices.

4. **The frame check's answers (Reece and the product manager, 2026-12-08; ADR PT-0027).** M1: lane B adds the competitor hooks inside its lane (open `RivalKind` or a registry; bids in panel reviews and RFPs; counted in `player_share`), with results identical while no new competitor exists (golden snapshots and the state cache unchanged, tested). M2: keep-back is the change from 2005 and moves work without shrinking history's demand; T11 holds to 2025. M3: a provider field on `Matter`, outsourcing posted as a matter disbursement; additive beside PT-M26's funding fields. M4: panel status only. The s6.2 defaults are approved. Arizona: PT-M24's rows; KPMG Law US's licence recorded as history until they merge. T23 approved as proposed and recorded in `docs/balance-targets.md`. Lane B waits for `pt-m23a-done`, merges `main` and continues from sub-task 2.

## Follow-ups

- Secondments' effect on in-house keep-back (PT-M30).


(The session records follow-ups here.)
