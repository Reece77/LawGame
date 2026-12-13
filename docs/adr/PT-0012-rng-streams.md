# ADR PT-0012: Partner Track's stream table, with kernel ids reserved

- Status: **Accepted** (Reece, 2026-11-17)
- Date: 2026-11-17
- Inherits: TST ADR-0002 and ADR-0013 in full

## Decision

`STREAM_IDS` is a new append-only table in `ptk/kernel/rng.py`. Ids **1–19** keep TST's names and meanings for kernel and people systems that are ported (people_gen 1, hiring 2, morale 3, events 6, founder 7, growth 8, reveal 9, tags 10, resign 11, retire 12, actions 13, delegate 14, board → `partnership` 17, poach 19), so that a future shared `sim-core` can adopt either game's numbering without renumbering. Ids **20–99** are Partner Track's (v1 below); 99 stays `misc` for tests.

| Name | Id | Key | Used for | Milestone |
| --- | --- | --- | --- | --- |
| `people_gen` | 1 | `(search_id, n)` | Generated people; search 0 is a scenario's starting staff; for a lateral search n = 0 draws the batch size and n ≥ 1 the n-th candidate (PT-M1b) | PT-M1a |
| `hiring` | 2 | `(offer_id,)` | An offer's acceptance draw | PT-M1b |
| `morale` | 3 | `(person_id,)` | Monthly morale noise | PT-M1b |
| `events` | 6 | `()` | The event director's month: the count, the matter draws (per open case matter by id), one draw per pick, one tone draw per queued event | PT-M6 |
| `founder` | 7 | `(founder_index,)` | A founding partner's build; index 0 is the player's | PT-M1a |
| `growth` | 8 | `(person_id,)` | Monthly growth noise | PT-M1a |
| `reveal` | 9 | `(observer_firm_id, person_id)` | Reveal record offsets | PT-M1a |
| `tags` | 10 | `(person_id,)` | Monthly tag reveals of employees | PT-M1b |
| `resign` | 11 | `(person_id,)` | The monthly resignation roll | PT-M1b |
| `actions` | 13 | `(seq,)` | Randomness inside a player action (tag rolls at an interview or reference check; ADR-0014) | PT-M1b |
| `delegate` | 14 | `(person_id, n)` | A delegate's nth hiring request in a turn, through PT-M1b's hook (TST ADR-0015) | PT-M2 |
| `partnership` | 17 | `(purpose, id)`: `(1, person_id)` a de-equitised partner's leaving (the clients' draws), `(2, person_id)` up or out (when they leave, whether for a client's in-house team) | The partnership's own draws (TST's `board` id; one call site, `ptk.sim.partnership.effects.partnership_stream`) | PT-M4 |
| `poach` | 19 | `(person_id,)` | A partner's month of flight: the approach roll, the suitor, offer and guarantee, the decision on an approach due that month, then which clients follow if they leave (one call site, `ptk.sim.partnership.flight.poach_stream`); PT-M5's rivals call the same hook | PT-M4 |
| `demand` | 20 | `(region, practice_index)` | Monthly legal demand noise | PT-M3 |
| `intake` | 21 | `(client_id,)` | New instructions from a client | PT-M3 |
| `matter` | 22 | `(matter_id,)` | Progress noise, events and the outcome | PT-M3 |
| `billing` | 23 | `(purpose, id)`: `(0, matter_id)` terms, `(1, bill_id)` a bill, `(2, client_id)` a client's month, `(3, bill_id)` a dispute's default answer | A matter's billing terms and money on account; a bill's guideline rejection, dispute, days to pay and short payment; bankruptcy; the default answer to a dispute (one call site, `ptk.sim.billing.formulas.billing_draws`) | PT-M3b |
| `conflict` | 24 | `(matter_id,)` | A hidden conflict surfacing | PT-M3 |
| `rfp` | 25 | `(0, client_id)` a client's monthly RFP roll; `(1, rfp_id)` an award | A panel review's or big-matter RFP's opening (bidders, practice, size) and award (PT-M5: the opening needed a key before the RFP has an id) | PT-M5 |
| `rival_firm` | 26 | `(*rival_key,)` | A rival firm's month: its demand shock, then one N(0, 0.1) per action, then the drawn actions' draws | PT-M5 |
| `lateral` | 27 | `(person_id,)` | A lateral partner's answer to an offer, then their realised portability, the arrival window and each book client's month (one call site, `ptk.sim.partnership.laterals.lateral_stream`) | PT-M4 |
| `vote` | 28 | `(vote_id, person_id)` | Each partner's vote noise, in partnership votes and the MP election (one call site, `ptk.sim.partnership.governance.vote_noise`) | PT-M4 |
| `strain` | 29 | `(person_id,)` | A generated person's starting strain (PT-M1a); burnout events (PT-M6) | PT-M1a |
| `campus` | 30 | `(year, school_index, search_id)` | Campus candidate pools: one generator per school tier visited by each campus search (PT-M1b added `search_id`, so two practices' searches do not draw the same people) | PT-M1b |
| `client_gen` | 31 | `(client_index,)` | Generated clients and their GCs | PT-M3 |
| `macro_law` | 32 | `(indicator_index,)` | Seeded legal indices after 2025 (unused: PT-M10 took ids 65-66 by its brief's lane, ADR PT-0015) | PT-M10 |
| `judge_gen` | 33 | `(court_index, n)` | The n-th generated judge of a court (courts.yaml order) at game creation; real judges arrive with PT-M5 | PT-M3a |
| `book` | 34 | `(founder_index,)` | The clients a founding partner's book of business came from, at game creation | PT-M3a |
| `rival_gen` | 35 | `(1, n)` a generated firm; `(2, n)` a boutique | A generated firm's making at turn 0; a month's boutique roll and founding (n: boutiques founded so far) | PT-M5 |
| `rival_people` | 36 | `(*rival_key, n)` | A rival's n-th key person, generated on demand from their member record (a pure function of the seed) | PT-M5 |
| `real_swap` | 37 | `(1, judge_index)`; `(2, judge_index)` | A real judge's generated name (used when `world.real_people` is off) and traits' spread; the generated judge who succeeds them | PT-M5 |
| `opposing` | 38 | `(matter_id,)` | A new case's opposing counsel (a named rival or a pool) | PT-M5 |
| `rival_fate` | 39 | `(*rival_key,)` | A rival's collapse hazard roll (drawn only when the hazard is above zero), then its people's scatter | PT-M5 |
| `rival_poach` | 40 | `(*rival_key, 0, made_turn)` | The answer to a rival's approach to one of the player's people (TST 15.6's key; PT-M4's flight keeps `poach`) | PT-M5 |
| `pro_bono` | 41 | `(firm_id,)` | A month's named pro bono matter: arrival, kind, hours, months, merits, opposing counsel, forum (spec 7.8) | PT-M7a |
| `seat_act` | 45 | `(seat_index, firm_id, slot)` | A seat holder's month under authority: the first uniform decides whether they take the right rule (TST 24.2); the actions' own draws follow on the same generator. seat_index: the seat's position in seats.yaml; slot: 0, or a practice group's unit id | PT-M8 |
| `pitch` | 46 | `(firm_id, person_id)` | A holder's quarterly pitch: whether (by true ambition), then which candidate (by true seat score and the committee's effect) (TST 27.1) | PT-M8 |
| `crisis` | 42 | `(kind, id)` | A bill's crisis write-down request: whether the client asks, then its size; kind 0 a matter's bill (id: the matter), kind 1 + the practice's index a client's flow bill (id: the client) (spec 14) | PT-M7b |
| `deal_collapse` | 43 | `(matter_id,)` | A deal's monthly chance to collapse in progress while its practice's driver index is below 1 (spec 14) | PT-M7b |
| `founder_life` | 50 | `(purpose, *key)`: `(1, person_id)` a retiring partner's departure (PT-M4's `depart` draws with it); `(2, person_id)` a bar election | The founder's life (one call site, `ptk.sim.founder.streams.life_stream`; lane C's range 50-59) | PT-M17 |
| `family` | 51 | `(head_id, index)` a member's making (index from 1); `(head_id, 0, k)` a month's life event of kind k (0 a partner met, 1 a child born); `(person_id, 1)` a child's month of development; `(head_id, 2, 0)` the January health step-back | The player's family and the health trigger of succession (one call site, `ptk.sim.family.people.family_stream`) | PT-M17 |
| `macro_seed` | 65 | `(index_number,)` an index's path (its position in `macro_data.SERIES`; PT-M12: an index appended after v1's twelve takes its position + 1); `(12,)` the recession regime (v1's `len(SERIES)`, fixed by PT-M12) | The seeded indices from January 2026 to December 2034, drawn once at turn 0 (ADR PT-0015) | PT-M10 |
| `scale_seed` | 66 | `(0,)` the rate rises; `(1,)` the salary scale's steps | The seeded January rate rises and the associate salary scale's steps from 2026 (ADR PT-0015) | PT-M10 |
| `investments` | 52 | `(person_id,)` | A player's month of investment and family-office returns (one call site, `ptk.sim.founder.personal.investment_stream`) | PT-M17 |
| `press` | 70 | `(firm_id,)` | The month's claim checks: a broken public claim's reminder wait (one generator a month, drawn per broken claim in id order; lane C's range 70-79) | PT-M16 |
| `press_rival` | 71 | `(*rival_key, n)` | A real rival's managing partner at their firm's move (a lateral hire, a team lift, a new office, a merger): whether they speak, then whether it is a jab at the player; n counts the firm's spoken moves that month | PT-M16 |
| `auto_quality` | 60 | `(area_index, firm_id, slot)` | An automated area's month (spec 9.4): the first uniform decides whether the owner takes the default rule's answer (q from the true seat score, less overload); a mistake's noise and the actions' own draws follow on the same generator. area_index: the area's position in `automation.areas`; slot: 0, or a practice group's unit id (lane B's range 60-64) | PT-M9 |
| `auto_events` | 61 | `(event_id,)` | An area owner's answer to a routine event (TST 40.5): the best displayed choice with probability q, else the second best | PT-M9 |
| `tech_seed` | 110 | `(era_index, 0)` an era's strength target; `(era_index, 1)` the market's adoption target | A legal-tech era's path after December 2025: a target U(lo, hi) at its `by` month, drawn once at turn 0 (`ptk.sim.tech.eras`; lane C's range 110-119) | PT-M14 |
| `tech_vote` | 111 | `(era_index,)` | A firm-wide rollout vote on an era's tools (at most one an era a month): each equity partner's support noise, in partner id order | PT-M14 |
| `funding` | 120 | `(matter_id,)` at the case's opening month | A litigation funder's terms for a contingency case: the funded share of its WIP and the funder's return (two uniforms; ADR PT-0018) | PT-M12 |
| `practice_team` | 121 | `(practice_index, n)` | A lateral team entering a practice: its n-th person and (for a partner) their book and clients (PT-M11's team builder) | PT-M12 |
| `fx_seed` | 160 | `(currency_index,)` the currency's position in `currencies.yaml` | A currency's monthly path from January 2026 to the campaign's end (and one month more, for the last closing rate): AR(1) shocks, a peg's moves inside its band; drawn once at turn 0 (`ptk.sim.geo.fx.seeded_paths`; ADR PT-0021; PT-M19's range 160-169) | PT-M19 |
| `governing_law` | 161 | `(client_id, n)` the client's n-th named matter drawn this month | A matter's governing law at intake, where its office's jurisdiction gives other-law shares for the practice (`ptk.sim.geo.law.draw_law`; ADR PT-0022 13); no draw otherwise | PT-M19d |
| `region_seed` | 162 | `(series_n, value_n)` the series' position in `macro.seeded.regional.series` and the value's in its sorted value keys | A regional multiplier's (or a city's series') monthly path from January 2026: AR(1) in logs fitted to its July history, reverting to its `mean_years` mean; drawn once at turn 0, only for series listed (`ptk.sim.macro_seed.seeded_regions`; ADR PT-0022 18) | PT-M19d |
| `city_clients` | 100 | `(city_index, n)` | A city's clients, made when a firm first opens an office there (London's real clients first, then `cities.yaml` `clients` generated ones: sector, revenue, name, panel, traits, general counsel; one call site, `ptk.sim.geo.markets.make_city_clients`; lane B's range 100-109) | PT-M11 |
| `bar_exam` | 101 | `(exam_id,)` | A bar exam's pass draw (`ptk.sim.geo.admissions.exams_month`) | PT-M11 |
| `office_team` | 102 | `(office_id, n)` | An opened office's n-th lifted or lateral person (their making, book, portability and clients' follow draws); n = 0 an organic start's introductions (one call site, `ptk.sim.geo.actions.team_stream`) | PT-M11 |
| `city_demand` | 103 | `(city_index, practice_index)` | An office city's monthly demand noise (`ptk.sim.geo.markets.city_demand`) | PT-M11 |
| `trainees` | 104 | `(contract_id, n)` | A training contract's n-th trainee: their seats, then their making (`ptk.sim.geo.uk.trainees_join`) | PT-M11 |
| `risk_claim` | 140 | `(1, matter_id, n)` the n-th escaped error of a matter; `(2, matter_id, 0)` a lost case's grievance | Whether it becomes a latent claim, then its size, delay and demand draws and its merit (Beta) (`ptk.sim.risk.draws.claim_draws`; lane C's range 140-149) | PT-M15 |
| `risk_case` | 141 | `(claim_id,)` | A claim's month: the drop or offer draw, a stage's length, the offer's share, the trial, the merit range's place at notice | PT-M15 |
| `discipline` | 142 | `(firm_id,)` | The month's disciplinary draws: the GC's billing review first, then the trust misuse case's culpability, the triggered chances, then each lawyer's roll by id | PT-M15 |
| `discipline_case` | 143 | `(case_id,)` | A case's month: the next stage's length, the finding, the contest draw; a disbarred partner's departure | PT-M15 |
| `regulator` | 144 | `(1, firm_id)` the month's inquiries opened; `(2, inquiry_id)` a contested inquiry's finding | Regulators' inquiries (`ptk.sim.risk.inquiries`) | PT-M15 |
| `trust` | 145 | `(firm_id,)` | The month's reconciliation: a posting error, the shortfall's share, then each partner's misuse roll by id | PT-M15 |
| `audit` | 146 | `(bill_id,)` | A large client's e-billing audit of a new bill and its cut (`ptk.sim.billing.audits`) | PT-M15 |
| `arbitration` | 147 | `(2, arbitration_id)` | A fee arbitration's award (the filing is the held dispute's action draw) | PT-M15 |
| `merger_target` | 130 | `(*rival_key,)` at turn 0 | A firm's fixed hidden values for mergers: annuity share, lease years left, the diligence ranges' offsets (`ptk.sim.mergers.streams`; lane B's range 130-139, ADR PT-0016) | PT-M13 |
| `merger_book` | 131 | `(deal_id,)` | A deal's client book, drawn when talks open | PT-M13 |
| `merger_answer` | 132 | `(deal_id, round)` | The other firm's answer: round 0 whether it talks, then each partner's noise on the terms | PT-M13 |
| `merger_clear` | 133 | `(deal_id,)` | Conflicts clearance's waiver draws, one per conflict in order | PT-M13 |
| `merger_people` | 134 | `(deal_id, n)` | The n-th lawyer of the other firm's pools made at closing | PT-M13 |
| `integration` | 135 | `(deal_id, client_id)` | A book client's monthly balk at the merged rate card | PT-M13 |
| `rival_merger` | 136 | `(0,)` a rival's approach to the player; `(1,)` a quarter's free-play merger from 2026 | Rivals' merger decisions | PT-M13 |
| `verein` | 137 | `(verein_id, member_firm_id)` | A member's quarterly referral | PT-M13 |
| `capital_offer` | 300 | `(entity_id,)` | A month's private-equity offer: whether one comes, its stake, investor and horizon (`ptk.sim.capital.market`; lane A's range 300-309, ADR PT-0026) | PT-M24 |
| `capital_listing` | 301 | `(entity_id,)` | A listing's book demand (`simcore.markets.offering`) | PT-M24 |
| `capital_market` | 302 | `(entity_id,)` | A listed entity's monthly sentiment shock (`simcore.markets.quote.month_step`) | PT-M24 |
| `capital_bid` | 303 | `(entity_id,)` | A take-private bid: whether one comes, its premium, investor and horizon | PT-M24 |
| `capital_history` | 304 | `(firm_index, year)` at turn 0 | A real listed firm's year after the history ends: its price change and any take-private (stateless; ADR PT-0026 22) | PT-M24 |
| `competitor_rfp` | 310 | `(rfp_id,)` | The Big Four arms' bids and noise in an RFP award, in data order | PT-M25 |
| `competitor_audit` | 311 | `(client_id,)` at turn 0 | A client's auditor (a Big Four network or none), drawn once | PT-M25 |
| `competitor_seat` | 312 | `(client_id, 0 \| year)` at turn 0 | An arm's first seat on a new client's panel (0); January entries (the year) | PT-M25 |
| `outsourcing` | 313 | `(matter_id,)` | A provider's month on a matter: its quality failure | PT-M25 |
| `portfolio` | 320 | `(firm_id, rule_index)` | A portfolio offer's funder, funded share, multiple and share of recoveries (`ptk.sim.finance.portfolio`; lane C's range 320-329, ADR PT-0028) | PT-M26 |
| `paccar` | 321 | `()` at turn 0 | The seeded date of PACCAR's forward-only reversal, or never (ADR PT-0028 6) | PT-M26 |
| `arm_tranche` | 322 | `(arm_id, tranche_no)` | An owned arm's quarterly tranche: conflict, months to resolve, loss and value (`ptk.sim.finance.arm`) | PT-M26 |
| `rival_capital` | 330 | `rival_key` in January | A rival's outside-capital draw from 2026, by its home bar's ownership rule (`ptk.sim.rivals.capital`; PT-M27's range 330-339) | PT-M27 |
| `talk_open` | 340 | `(kind_index, subject_id)` | A conversation's prompts and the other side's receptiveness at each, drawn when the conversation is held (`ptk.sim.talks`; lane A's range 340-349, ADR PT-0029) | PT-M28 |
| `talk_delegate` | 341 | `(kind_index, subject_id)` | A delegate's factor when the executive committee holds a conversation (ADR PT-0029) | PT-M28 |
| `talk_meeting` | 342 | `(deal_id, round)` | Merger talks: the number of items, each party's priority noise and receptiveness (ADR PT-0029) | PT-M28 |
| `scenario_people` | 350 | `(0,)` in a later start's founding month | One draw seeding the generator that builds the founding partners and starting staff of a firm founded after turn 0 (`ptk.sim.modes.world.founding_rng`; ADR PT-0030 3; PT-M29's range 350-359) | PT-M29 |
| `career_move` | 360 | `person_id` | A leaver's destination and where in it: another firm (a rival or one off the books), a company's legal team, government, public work, out of the law or retirement (`ptk.sim.careers.alumni`; lane C's range 360-369) | PT-M30 |
| `alumni` | 361 | `person_id` | An alum's month: whether they send work, the client and the practice | PT-M30 |
| `revolving` | 362 | `person_id` | A partner's month in the revolving door: a government post, its agency, years in it and whether they return | PT-M30 |
| `election` | 363 | `year` at turn 0 | A drawn US election (from 2029): whether the governing party changes | PT-M30 |
| `bench` | 364 | `person_id` | A partner's appointment to the bench, its court and the judge's procedural traits | PT-M30 |
| `secondment` | 365 | `secondment_id` | A returning secondee joins the client instead | PT-M30 |
| `post_return` | 366 | `person_id` | A partner back from government: the clients they bring | PT-M30 |
| `bench_offer` | 367 | `person_id` | The founder is offered a seat on the bench this month | PT-M30 |
| `bench_seat` | 368 | `person_id` | The founder's seat on accepting: the court and the judge's traits | PT-M30 |
| `case_merit` | 370 | `(matter_id,)` at its opening turn | A contested matter's side (an `either` kind's) and its merit, and the other side's and the client's errors (`ptk.sim.cases.merit.open_file`; lane D's range 370-379, ADR PT-0032) | PT-M30a |
| `case_funder` | 371 | `(matter_id,)` at its opening turn | A funder's error in its estimate of the case (ADR PT-0032 6) | PT-M30a |
| `case_evidence` | 372 | `(matter_id, step)` | A step of evidence: where the narrowed range centres (ADR PT-0032 4) | PT-M30a |
| `case_offer` | 373 | `(matter_id,)` | A case's month of offers: six numbers, used or not (ADR PT-0032 5) | PT-M30a |
| `trial_week` | 374 | `(matter_id, 0)` | A listed trial's length in court days (ADR PT-0032 7) | PT-M30a |
| `trial_step` | 375 | `(matter_id, step)` | A trial step the lead plays: six numbers (ADR PT-0032 7) | PT-M30a |

## Consequences

- A test enumerates every `stream(` call site, as in TST.
