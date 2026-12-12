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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
