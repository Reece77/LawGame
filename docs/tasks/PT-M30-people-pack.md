# PT-M30: The people pack

**Goal:** people's careers run beyond the firm. Former lawyers become alumni at clients, rivals, government and the bench, and send work back or take it away. Partners pass through the revolving door into government and return. The firm's own lawyers, the founder included, can be appointed judges. Associates go on secondment to clients and come back with relationships.

**Outline:** `docs/v3-outline.md` (phase 3) · **Spec:** §19's ideas (the alumni engine, the revolving door, secondments) · **ADRs:** PT-0006 (class years, familiarity), PT-0013 (**real people:** no real person is ever moved, appointed, disgraced or given a career event; the bench's real judges stay as history says), new **PT-0031** (alumni and careers after the firm) · **Depends on:** `pt-m27-done` for building; sub-task 1 may start at once · **Lane:** C. Does not write to `sim-core`. Trial weeks moved to PT-M30a (lane D), because they need case merit.

## Lane

- **Owns:** `ptk/sim/careers/` (new: alumni, government and bench appointments, returns, secondments), the alumni and appointment data, the hooks into departures, client relations and intake (added with defaults that leave results identical without alumni), the Alumni screen, RNG ids **360-369**.
- **Must not:** retune another system's keys; give a real person any career event.

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/people-pack.md`: where large-firm lawyers go (in-house, government, the bench, other firms) and when, alumni programmes' effect on work, the revolving door's timing (administrations, agencies), judicial appointment routes for partners in the US and England and Wales, secondment norms. Aggregate statistics only. **Frame check:** list missing hooks; stop and report before building if any are missing.
2. **Alumni:** every departed lawyer keeps a record and a relationship with the firm; alumni at clients tilt panel reviews and referrals; alumni at rivals poach or refer; the firm can invest in an alumni programme.
3. **The revolving door:** generated partners leave for government posts tied to administrations and return later with contacts and a raised profile; regulatory practices gain.
4. **The bench:** the firm's generated lawyers, and the founder, can be appointed judges; an appointed judge recuses from the firm's cases (and is never shown favouring it).
5. **Secondments:** an associate seconded to a client for months, with the client's loyalty and the associate's knowledge rising and the firm's hours falling.
6. **Screens and e2e:** an Alumni screen, appointments in the Inbox; e2e: second an associate to a client, and see an alum refer work.

## Acceptance criteria

- [ ] No person flagged `real` ever gets a career event from this milestone (property test over 30-year runs).
- [ ] A judge from the firm never sits on the firm's case (test).
- [ ] With no alumni and no secondment, results are identical (golden snapshots unchanged by the hooks alone).
- [ ] Alumni's share of referrals and departures' destinations sit in the dossier's bands (printed; proposed as T25 for the product manager's approval).
- [ ] T1-T24 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m30-done`.

## Decisions made

1. **Sub-task 1 (2026-12-12): the dossier is `docs/research/people-pack.md`; the frame check (its Part C) finds two missing hooks.** (a) **Secondees' hours:** fee earners' capacity is set in matters' staffing (`backend/ptk/sim/matters/staffing.py:140-180`), whose only "no billable work" switch is PT-M15's suspension (`:148`, applied at `:163-164`); the proposed hook adds the careers sub-state's seconded ids to that set (empty with no secondment). (b) **The founder's legacy from the bench:** `Legacy` has fixed parts (`backend/ptk/sim/founder/legacy.py:28-39`, summed at `:95`); the proposed hook is a `bench` part read from the careers sub-state (0 unless the founder was appointed), shown in the Founder screen's legacy view (`backend/ptk/api/founder.py:373`). Both lie outside the brief's hook areas (departures, client relations, intake). One design question goes with them: the founder may accept an appointment only with a successor named, so the game never ends by appointment (proposed default). T25's candidate bands are in the dossier's summary, for the product manager's approval before any tuning. Building stopped and the gaps were reported before any building, as the brief requires.
2. **Approved (Reece, 2026-12-12):** both hooks are added by this milestone, each with a default that changes no result without a secondment or an appointed founder: the seconded ids join the suspension set in `fee_earners`, and `Legacy` gains a `bench` part (also in the Founder screen's legacy view). The founder may accept an appointment only with a successor named; the appointment hands over (`family/succession.hand_over`), so no new game outcome is added.

3. **Build (2026-12-13; ADR PT-0031).** One `careers` sub-state (schema v24, `0024_careers`), off while `balance.careers` is absent: with it off every month hashes as `main`'s before PT-M30 (`tests/unit/test_pt_m30_off.py` against `tests/fixtures/pt_m30_off_hashes.json`, a copy of `main`'s state cache). RNG ids 360-366. Sub-tasks 2-5 share the phase, model and action modules, so they are one commit (`0251ffe`); sub-task 6 is `9661231`.
4. **Placement before the draw.** A departure that already says where the person went (a rival's accepted approach, a flight to a rival or a static suitor, retirement, a post, the bench, a secondee joining the client) places the alum there; only the rest draw from the dossier's table. So the destinations T25 reads are partly other systems' outcomes: partners' moves to rivals are PT-M4's flight and PT-M5's approaches, and partners' retirements are the partnership's retirement age. Their keys stay theirs (CLAUDE.md section 12 rule 6).
5. **Hooks with exact no-op defaults.** Alumni's RFP and panel term (`rivals.rfp.player_score`) and poaching term (`rivals.poaching.answer_odds`) are added only when non-zero, so with no alumni each sum is unchanged; recusal filters judges by `firm_id`, None for every judge made at creation; `Legacy.bench` is 0 unless the founder was appointed; the secondees' set joins `fee_earners`' suspension set only when a secondment exists.
6. **The revolving door's mechanics.** A partner leaves through the flight hook with reason "government" (capital repaid as any departure) and an alum's record at the agency; whether they return is a hidden field drawn at the start (`return_bp`); a returner arrives as a lateral through `arrive`, at the market's comp, with familiarity and book raised and contacts opened as relationships. US elections after 2028 are drawn once per inauguration year (stream `election`).
7. **The bench's mechanics.** An appointed partner becomes a generated judge (ids from 200,001, written to the `judge` table as appointed) of a court in `bench_courts`; real judges and their courts' history are untouched. The founder's appointment is offered, never imposed, and needs a successor named (decision 2); phase 8 carries out an accepted offer by `hand_over` with reason "bench".
8. **Secondments.** The client pays nothing (dossier B bands g4: free to key clients); a secondee joining the client gives a month's notice with end reason "client" and does no billable work in it, then becomes an in-house alum at that client. The cap rounds down with at least one place.
9. **The e2e's referral.** An alum's referral at the engine's monthly odds can take years, so the e2e calls a test-only route (`PTK_DEBUG_ROUTES`, as PT-M4's and PT-M17's) that runs the engine's own referral for the first alum who can send work (`alumni.refer_now`, the same code as the month's, without the draw to send).
10. **No real person moves.** Every careers path checks `eligible` (not real, not the founder) or `person.real` for the founder's offer; `ptk.balance.careers.real_events` is empty in a property with real flags on the firm's own people and every rate raised (`tests/unit/test_pt_m30_real.py`) and, nightly, on 30-year runs.

## Follow-ups

(The session records follow-ups here.)
