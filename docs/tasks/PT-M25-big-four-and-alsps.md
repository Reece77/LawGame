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

5. **Sub-tasks 2-4 committed together (2026-12-09).** The frame (hooks, sub-state, actions, API, schema v21) is one commit with PT-M25 off (`backend/data/competitors.yaml` absent): golden snapshots and the state cache unchanged, checked by `tests/unit/test_pt_m25_off.py` against `tests/fixtures/pt_m25_off_hashes.json` (24 months in `check`, all nine jobs in the nightly). The data that turns it on (the arms, providers, centre cities, ALSP and in-house rows) follows in one commit, because the three systems are tuned against each other.
6. **The registry (M1).** Competitors are keyed `c:<id>` beside rivals rather than widening `RivalKind`: `player_share` gains an `others` weight (0.0 by default, so the sum is unchanged), RFPs and panel reviews take `contenders` (empty with no arm), and no competitor ever enters a client's panel. Streams 310 `competitor_rfp`, 311 `competitor_audit`, 312 `competitor_seat`, 313 `outsourcing` (ADR PT-0012).
7. **Keep-back (M2).** K = (h(now) - h(2005)) / (1 - h(2005)) per sector, normalised **within the client's sector**: factor = (1 - kept) / (1 - K(1 - relief x panel_share)), where kept = K(1 - `panel_relief`) for a firm holding the client's panel status (won in its latest panel review) and K otherwise. `in_house.panel_share` is **0.0**, so a firm without panel status sees exactly its sectors' history and panel status only adds work. Two earlier settings moved a guard: (a) panel_share 0.5 with a mean over sectors: `steady` seed 7 dissolved in 2010 (turn 65), surviving off; (b) panel_share 0.0 with the mean over sectors (work moved from banking and technology clients to the rest): PT-M4's heeded exodus dissolved on 5 of seeds 1-40 (1, 10, 28, 37, 40) against 4 off (1, 10, 28, 40; limit 4), and seed 37 survived with no in-house rows, so keep-back was the cause. Per sector, seed 37 survives. Seed 11's `steady` dissolution happens on `main` too.
8. **ALSPs and outsourcing (M3).** The ALSP take scales clients' outside spend by (1 - L r^eta) / (1 - L), exactly 1 with nothing outsourced. A matter sent out has its exposed tasks' firm hours cut to `min_firm_share` (0.15) of efficiency; the provider's hours bill at its rate as a disbursement: Dr 1300 / Cr 1000 when paid, recovered next month at `recovery_bp` 9000 (Dr 1000, the rest to 6600). An error (bp by provider) costs the client relationship 3.0. The own centre: capex Dr 1500 / Cr 1000 depreciated over 120 months (6050), staff at capacity x the city's pay (5100), its hours billed at `bill_bp` 5500 of the junior rate and recovered in full.
9. **Centre tuning (the brief's 60% gate, PT-M25.centre: `centre` best among steady, outsource and centre on at most 24 of seeds 1-40).** Before the nightly: Belfast pay_bp 4500, bill_bp 6000 and a larger centre (bankrupted `centre` on seed 1); then pay_bp 6500, capacity 8000 tenths, capex $600k, bill_bp 5500 (6 of 10 decisive seeds at pay 6000). The nightly with keep-back off (and PT-M24 merged) read **30 of 40**. Seeds 1-40 with one key moved at a time: pay_bp 8000: 26; pay_bp 9000: 25; capacity 4000 tenths: 29; error_bp 1000: 16; **bill_bp 3500: 22** (steady 8, outsource 7). The centre's gain is the lawyers' freed time and the fees on its hours, not its cost, so pay barely moves it; an error rate of 1000 bp would be two to ten times the ALSPs' (100-500). **Adopted: bill_bp 5500 -> 3500**, about an ALSP's price for the same work (Epiq and Integreon 3000-3500); pay_bp stays 6500.
10. **The Big Four tuning (T23, europe, seeds 1-8).** appeal 0.4-0.45, seat_bp 2500, entry_bp 800, scale_weight 0.4: 3.5% in 2015 but rising past the band; seat 5000, entry 1500: 2.3-3.3% (2015), 4.7-8.4% (2025); appeal 0.1/0.05, seat 6000, entry 400, scale 0.2: below the band. **Adopted:** appeal 0.4 (PwC, EY) / 0.35 (Deloitte, KPMG), seat_bp 8000, entry_bp 100, scale_weight 0.2: medians 3.3% (2015), 4.9% (2020), 5.2% (2025). The ALSP level reads 2.8% (2015), 4.4% (2020), 6.2% (2025). T23's rows are the median of runs by year, as T20 and T21 are.
11. **Arizona.** KPMG Law US's 2025 licence is a history line in `competitors.yaml`; the US stays barred to 2025 for every arm, and PT-M24 owns the ABS rows that would open it.
12. **Golden snapshots regenerated and the state cache re-recorded** once, with the data on: the arms bid from 2005 in Europe and keep-back moves work from 2006, so every seed differs.

13. **Keep-back built but its rows deferred to PT-M27 (Reece, 2026-12-09).** The branch's first nightly (run 48257180309, seeds 1-40) found keep-back to be the only part of PT-M25 that changes a US firm: with no in-house rows, steady's December 2015 PEP matches `main` seed by seed. With them on, three guards that pass on `main` failed. My own keys could not fix all three (steady, seeds 1-40, median PEP December 2015 / dissolved):

    | setting | T4.steady | dissolved |
    |---|---|---|
    | `main` (PT-M25 off) | $1.242M | 2 |
    | on, no in-house rows | $1.242M | 2 |
    | on, panel_relief 0.5, panel_share 0.0 (built) | $1.354M | 2 |
    | panel_relief 0.2 | $1.260M | 4 |
    | panel_share 0.5 | $1.267M | 5 |
    | panel_share 1.0 (zero-sum in each sector) | $1.213M | 5 |

    The other two: PT-M15's cowboy had lower PEP than steady on 20 of 40 seeds (at least 24 needed; it passes on `main`), and PT-M19's US-only fixture differed from month 11 (seed 2, revenue $760,300.36 against $760,283.94). Reece chose to defer: `competitors.yaml` ships `in_house: []` with the dossier's rows commented out beneath it, and the rows and their tuning (and the `in_house` balance keys) pass to PT-M27. The engine, the per-sector normalisation and panel status stay built and tested on the dossier's rows (`tests/unit/test_pt_m25.py`); the US-only guard passes again. Golden snapshots and the state cache re-recorded once more, without keep-back.
14. **The nightly plays PT-M25's runs.** The first nightly read neither the centre gate nor the Big Four's 2020 and 2025 rows (no `centre` or `outsource` run in the field, and Europe's runs end in 2015). `outsource` and `centre` join the variant runs (132 turns) and `europe-2025` (PT-M20's script to December 2025) the long runs; none of the three enters T8's pool, which reads every other standard run, so T8's measure stays `main`'s. The first nightly's readings: T23.alsp 2.8% (2015) and 6.2% (2025), T23.big_four.2015 3.3% (runs 2.2-5.3%, 38 runs); T9.heeded 4/40; T11 7.9%, T11.2025 9.5%.

## Follow-ups

- Secondments' effect on in-house keep-back (PT-M30).
- Panel status is won in panel reviews only; secondments as a second route to it (PT-M30).
- More centre cities (Manila, Johannesburg) and ALSP mergers in history (UnitedLex's, Epiq's acquisitions) once a balance milestone asks for them.
- The Big Four's US entry when PT-M24's Arizona ABS rows merge.
- **PT-M27:** turn on in-house keep-back (the commented rows in `competitors.yaml`) and tune `competitors.in_house` against T4.steady, PT-M15's cowboy guard and T5, with the US-only fixture re-recorded on approval (Decisions made 13).
