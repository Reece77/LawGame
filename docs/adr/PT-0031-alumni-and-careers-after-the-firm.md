# ADR PT-0031: Alumni and careers after the firm (the alumni engine, the revolving door, the bench, secondments)

- Status: **Accepted** (PT-M30, 2026-12-13; Reece's decisions of 2026-12-12)
- Date: 2026-12-13
- Builds on: ADR PT-0006 (class years, familiarity), PT-0013 (real people), PT-0012 (RNG streams), PT-0025 (the founder's life and succession), PT-0027 (competitor hooks with identical results when absent)
- Research: `docs/research/people-pack.md` (Parts A and B; the frame check is Part C)

## Context

Spec section 19 asks for an alumni engine, a revolving door and secondments. Until PT-M30 a lawyer who left the firm went nowhere, and nobody did anything after leaving. PT-M30 gives everyone the firm loses a career after it: at a client, another firm, a rival, a government agency, the bench, public work, out of the law, or retired. Some of these people send work back. The frame check found two missing hooks: the hours of the firm's lawyers who are seconded out, and the founder's legacy from the bench. Reece approved both on 2026-12-12, together with the rule that the founder may accept an appointment only with a successor named.

## Decision

1. **One sub-state, one row, off by default.** `GameState.careers` (`ptk/sim/careers/models.py`, `CareersState`) holds alumni, referrals, government posts, appointments, bench offers, secondments and alumni programmes. One `careers` row holds it as JSON (schema v25, `ptk/db/careers_io.py`). Nothing runs while `balance.careers` is absent. In that case every result matches PT-M27's: `tests/unit/test_pt_m30_off.py` replays the state cache's games with the section removed against `tests/fixtures/pt_m30_off_hashes.json`, a copy of `main`'s. The empty sub-state and a judge's new `firm_id` and `person_id` (None) are left out of the state-cache digest. The milestone uses RNG ids 360-368 (PT-0012): `career_move`, `alumni`, `revolving`, `election`, `bench`, `secondment`, `post_return`, `bench_offer`, `bench_seat`.

2. **Alumni** (`alumni.py`).
   - **Who becomes an alum.** Every generated lawyer whose employment with the player's firm ends (phase 1, after notices end) becomes an alum. Founders and people flagged `real` never do (PT-0013).
   - **Where they go.** Some departures already say where the person went:
     - a rival's accepted approach, or a flight to a rival suitor: that rival;
     - a static suitor: another firm;
     - a retirement, a government post, the bench, or a secondee joining the client: those places.
   - **The draw for the rest.** The others draw from the dossier's destination table (`data/careers.yaml destinations`) by group (associates; counsel and partners) and country, other countries using the `fallback` row (stream `career_move`):
     - moves to another firm are `rival_share` to a rival on the books;
     - in-house moves are `client_share` to one of the firm's clients, by its fees;
     - `in_house_drift` a year moves weight from firms to in-house after 2005;
     - retirement is drawn only at `retire_min_age` or older.
   - **Affinity.** It starts by end reason, decays to a floor, and rises while a programme runs.
   - **Referrals** (stream `alumni`). An active alum in a legal team, at a firm or at a rival sends work each month with chance `referral_bp[destination]` × affinity / 50 (× `referral_mult` with a programme). The work comes from their company, or from a company drawn by size. Each referral opens a relationship, or introduces a practice the firm does not yet hold.
   - **Terms on other systems.**
     - Alumni at a client add `rfp_term` (`rfp_points` an alum, at most `rfp_cap`) to the firm's RFP and panel score.
     - Alumni at a rival add `poach_term` (`poach_points` an alum, at most `poach_cap`) to the odds that the rival's approach to a former colleague succeeds.
     - Both terms are exactly 0 with no alumni, so PT-M25's and PT-M27's results are unchanged.
   - **The alumni programme** (`StartProgramme` and `StopProgramme`). It costs its tier's yearly cost, set by the firm's lawyer count and paid monthly (6400 marketing).

3. **The revolving door** (`revolving.py`).
   - **Windows.** US windows follow administrations (`data/careers.yaml governments`, real inauguration dates to 2025). A change of party opens a full window; a second term opens `second_term` of one. Changes from 2029 are drawn once per inauguration year (stream `election`). Only `turnover_country` (the US) has windows: UK posts do not turn over with governments (dossier B s3.7), so elsewhere partners leave at the steady rate only. Countries are the data's (bar_rules.yaml's ISO codes, `us` and `gb`): the destination table, agencies, courts and governments are keyed by them, and the code names none (PT-M19c's frame guard).
   - **Who goes.** In a window, generated partners aged `min_age`-`max_age` (never the founder or a real person) take posts at `steady_bp_year` a year for every `reference_partners` partners, scaled by the window and weighted `regulatory_weight` for the regulatory practices (`data/careers.yaml regulatory`) against `other_weight` for the rest (stream `revolving`). Each goes to an agency of their country that suits their practice. They leave through the partnership's flight hook with reason "government" (capital repaid as any departure), and become an alum at the agency.
   - **The return.** After `years` the post ends. With chance `return_bp` they come back to the firm as a lateral (`arrive`), with market comp, familiarity raised by `familiarity_gain`, book raised by `book_gain`, and `contacts` new relationships at `contact_score` (stream `post_return`). Otherwise `to_firm_bp` of them join a rival and the rest leave practice. Whether they will return is a hidden field (SC-0008).

4. **The bench** (`bench.py`).
   - **Appointments** (stream `bench`). A generated partner aged `min_age`-`max_age`, in a country with a court in `bench_courts`, may be appointed at `partner_bp_year` a year, weighted `litigator_weight` for the bench practices (`bench_practices`) against `other_weight`. They leave through the flight hook (reason "bench") and become a generated judge of that court, with id from 200,001. Their traits are drawn as any generated judge's, and they sit until `retire_age`. The judge carries `firm_id` and `person_id`.
   - **Recusal.** `matters.progress.assign_judge` never gives a matter to a judge whose `firm_id` is the matter's firm. A judge's traits are procedural only, as for every judge, so a former partner is never shown favouring the firm. The firm's later relationship with them is no different from any other judge's.
   - **The founder.** The founder, aged `founder_min_age`-`founder_max_age`, may be offered a seat (`founder_bp_year` a year, one open offer at a time, open for `offer_months`). Following Reece's decision of 2026-12-12, accepting (`AcceptBench`) needs a successor plan that names one of the firm's equity partners. Phase 8 carries out an accepted offer by handing over (`family/succession.hand_over`, reason "bench"); the founder's life status becomes retired and the founder becomes a judge. No new way for the game to end is added. `DeclineBench` refuses the offer.
   - **Legacy.** `Legacy.bench` is `legacy_points` for an appointed founder, and 0 otherwise. The Founder screen shows it.
   - **Real judges.** Real judges stay as history has them. No real person is offered, appointed or moved.

5. **Secondments** (`secondments.py`).
   - **The action.** `SecondAssociate` sends a generated associate at one of `levels` to a client the firm has a relationship with, for `min_months`-`max_months` months. At most `max_share_bp` of the firm's associates may be out at once (at least one). Real people and founders are refused.
   - **While out.** The associate's id joins PT-M15's suspension set in `matters.staffing.fee_earners`, so they do no billable work for the firm. This is the approved hook, and the set is empty with no secondment. Each month the firm's relationship with the client gains `score_a_month`, and the associate gains `skill_a_month` in each of `skills`. The client pays nothing.
   - **The end.** With chance `join_bp` the associate joins the client (stream `secondment`): they give a month's notice with end reason "client", do no billable work in it, and then become an in-house alum at the client. Otherwise they return, and the relationship gains `return_score`. `RecallSecondee` brings them back early.

6. **Hidden values.** These are a post's `returns` and a judge's traits. Neither reaches the API or a prompt.

7. **T25** (`docs/balance-targets.md`). Alumni's share of new work, and departures' destinations by group, are read by `ptk.balance.careers` over seeds 1-40. Their bands were brought to the product manager before any tuning (brief, Decisions made).

## Consequences

- Departures now have a lasting effect. Losing many associates to clients brings work back over time. Losing partners to rivals strengthens those rivals' approaches to the firm's people.
- Two new departure reasons ("government", "bench") and one new end reason ("client") appear in the partnership's and the people system's records.
- The judge table gains rows during play (`write_new_judges`).
