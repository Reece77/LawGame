# Conversations: design note and frame check (PT-M28 sub-task 1)

**Status:** sub-task 1 of `docs/tasks/PT-M28-conversations.md` (lane A), 2026-12-12. **Read at:** Partner Track `main` `cecdbc5`; Tech Startup Tycoon `main` `9b79e27` (read-only); `sim-core` `main` `cc1f22d` (v1.0.0). Line numbers are as on those commits.

This note says what Tech Startup Tycoon's talks are, what the lift into `sim-core` 1.1 takes and leaves, what each of Partner Track's six conversations may change and through which lever, what each side sees, how a delegated firm (PT-M9) handles each, and whether the frame has every hook the build needs (Part F). ADR PT-0029 will record the decisions; this note proposes them.

## Part A: Tech Startup Tycoon's talks (TST v6, M49, with M48's meetings)

### A.1 What it models

A **talk** (`backend/tst/sim/talks/`, 1,473 lines; formulas.md 61) is one press interview, crisis conference or one-to-one. It has:

- a **counterpart** with public facts only (`models.py` `Counterpart`: name, role, organisation, a journalist's stance, a person's shown morale);
- **questions** built from displayed facts (`Question`: topic, words, the facts the answer may lean on, the one promise a `promise` move may make, the rival an `attack_rival` may name);
- **hidden draws** drawn once, at opening (`TalkHidden`: the other side's receptiveness at each question, the founder's or delegate's skill factor, a person's personality factor for each move);
- **answers**, each a set of **moves** from the kind's closed set (`config.py` `INTERVIEW_MOVES`, `CRISIS_MOVES`, `ONE_TO_ONE_MOVES`), and finally **effects**.

**The engine** (`engine.py`, pure):

1. `check_moves`: a move outside the kind's set, or one the question does not bear out (a promise with no offer, an attack with no rival named, equity with no pool room), becomes `neutral`. One of each kind, at most `max_moves`.
2. `strength_public`: the sum of the moves' fixed effects from the published table, clamped to [-1, 1]. The other side's **shown reaction** is worded from this, never from a hidden value.
3. The hidden scaling: the personality factor by move, then the skill factor (a gain x f, a loss x (lo + hi - f)), then that question's receptiveness.
4. `effects`: totals are clamped to each kind's **step** (`morale_step`, `brand_step`, `cred_step`, `retain_cap` and so on), so no talk moves anything further than the data allows.
5. `skip`: skipping, or never opening a talk, gives today's game: no draw, no effect (61.3 target 1).
6. `replay`: the stored moves alone rebuild the talk, with no LLM.

**The outcome** (`actions.py` `TalkOutcome`) is an ordinary immediate action (ADR-0014). It is logged in the decision log like any action, so a game replay never reads a conversation. `_check` re-checks every bound, so even a hand-made outcome cannot move more than the data allows.

**Meetings** (`backend/tst/sim/meetings/`, M48) follow the same pattern with several **speakers** and an **agenda**. Each speaker has a hidden relevance weight per topic and a receptiveness draw, so one answer lands differently on each speaker. Commitments made in a meeting are tracked and scored later.

### A.2 Its config (`config.py` `TalksBalance`)

Per kind: an effects table (move to strength in [-1, 1], validated to cover exactly the kind's moves), steps (the most a talk moves each outcome), shares (what a full-strength answer moves) and question counts. Shared: the skill band (0.8-1.2) and skill weights, receptiveness bounds, delegate noise, `max_moves`, `max_message_chars`, `max_reply_words`, `suggestions` and `history_items`. A Pydantic validator rejects tables that miss a move or leave [-1, 1].

### A.3 How the LLM is bounded (`backend/tst/conversations/`, ADR-0023)

- The LLM does only three things: it **scores** the player's typed answer into the kind's closed moves (`classifier.py`), **suggests** answers, and **words** the reaction the engine decided and the next question.
- Prompts are built only from a public view (`talk_view.public`, an allowlist). No hidden reaction, trait, draw or chance can reach a prompt (`talk_prompts.py`).
- The player's text is untrusted: quoted as data inside JSON and never placed where an instruction goes.
- Validation (`classifier.py`):
  - anything outside the closed move set becomes `neutral`;
  - a reply that names a number, an amount, a currency or a percentage the decision did not give is replaced by the template's;
  - so is a reply that states an outcome the engine did not decide ("Done deal.", "I quit."), or one that runs long.
- A monthly spending cap is reserved before each call (`budget.py`).
- **Template mode** applies offline, when the cap is reached, when templates are chosen, and in tests: the player picks moves from labelled buttons, and the engine is identical.

### A.4 What is generic and what is TST's

- **Generic:**
  - the engine (move checks, public strength, hidden scaling, step clamps, play, skip and replay);
  - the record shapes (counterpart, question, move, answer, hidden draws, status);
  - the config shape (a kind's moves, effects table, steps and shares, validated);
  - the skill factor and the receptiveness draw, on a generator the caller passes;
  - the outcome's bound re-check;
  - the meeting pattern (speakers, relevance and receptiveness, agenda items).
- **TST's:**
  - the kinds and their moves (press tones, brand, credibility, recalls, options from the pool);
  - what opens a talk (press moments, recalls, robotaxi incidents);
  - what the outcome action does to TST's state;
  - the inbox words;
  - stream `talks` (72).

## Part B: The lift into `sim-core` 1.1

**Module.** A new package, `simcore.talks`, with no game nouns (`tests/unit/test_no_game_nouns.py`):

| Module | Contents |
| --- | --- |
| `config` | `TalkKindConfig` (moves, effects, topic tables, steps, shares, question range) and `TalksConfig` (skill band and weights, receptiveness, delegate noise, the message limits). Pydantic, with TST's validators made generic: every kind's table covers exactly its moves; every strength in [-1, 1]. |
| `models` | `Counterpart`, `Question`, `Move`, `Answer`, `TalkHidden` (its fields `hidden_field()`, SC-0008), `Talk` (kind a `str`, subject key, opened turn, answers, status) and `Outcome`. `Outcome` is a mapping of named outcome dimensions to values, each clamped to its kind's step. |
| `engine` | `check_moves` (with a game-supplied `MoveCheck` predicate for "the question bears it out"), `strength_public`, `play`, `skip`, `replay`, `outcome` (sum, hidden scaling, clamp to steps), and `delegated_moves(rule)`. |
| `opening` | `skill_factor(skills, config)`, `draw_receptiveness(gen, n, config)`, `draw_question_count(gen, range)`, `delegate_factor(gen, factor, config)`. Each draws on a generator its caller passes (CLAUDE.md §2 rule 3), so `sim-core` adds no stream row. |
| `bounds` | `check_outcome(outcome, kind_config)`: a game's outcome action calls this to re-check every dimension against its step, so a hand-made or replayed outcome cannot exceed the data. |
| `meetings` | Speakers with hidden relevance and receptiveness, agenda items, and the per-speaker effect with clamps. Same engine contract. |

**What stays in the games.**

- Kinds, moves and tables are data: Partner Track's live in `balance.yaml` `talks:`.
- Opening rules, subjects and counterparts.
- The outcome action that changes game state.
- Inbox words and templates.
- The LLM layer: prompts and the service. TST's reply checks (`classifier.py`) are ported into Partner Track's conversation service, with a header naming their source. Lifting them into `simcore_llm` is a follow-up, once a second game runs the ported copy.

**Compatibility (SC-0022).**

- 1.1 only **adds** a module, which decision 3 allows in a minor. No frozen name, record field, default or result changes. `tools/surface.py --write` records `tests/surface/v1.1.0.json`, and the surface test checks it against v1.0.0.
- Tech Startup Tycoon pins v0.6.0 and Plaza v0.5.0. Partner Track pins v0.7.0, moving to v1.0.0 in PT-M27a. Tags are never moved (SC-0011), so neither pin can break, and no 1.0 consumer's result moves. The CHANGELOG says so.
- The new extension points are exercised by all three fixture consumers (`tests/consumers/`). Each gets a toy kind.
- `tests/determinism/` is untouched.

**Before releasing.** Check `gh api repos/Reece77/Sim-core/pulls?state=open` (none was open on 2026-12-12) and that `v1.1.0` does not exist. Release with the `Release-Tag: v1.1.0` trailer after `check` is green, and confirm the tag CI creates.

**Rule of two.** The plan (`docs/sim-core-plan.md` line 106) lists `talks/` and `meetings/` as LATER until a second game runs them. Tech Startup Tycoon runs them, and Partner Track will run them on the lifted engine. The brief names 1.1 as the vehicle. Tech Startup Tycoon adopting the lifted engine is a TST session's work (read-only here); it is a follow-up.

## Part C: Partner Track's six conversations

Common rules for all six:

- **Opt-in, skippable.** Each conversation is offered where the moment already exists in the game. Not holding it (skipping, or never opening it) is today's game, with no draw and no effect. That is how golden snapshots stay unchanged.
- **Engine first.** Questions come from displayed facts. Moves come from a closed set per kind. Effects come from published tables, scaled by hidden factors and clamped to steps in `balance.yaml` `talks.<kind>`.
- **One outcome action.** The outcome is one immediate action, `talk_outcome`, logged like any action. It applies only through the levers listed below, and it re-checks its bounds with `simcore.talks.bounds`.
- **Hidden values stay engine-side.** Each conversation's hidden scaling (receptiveness; personality, confidence, satisfaction and merits where relevant) is drawn or read inside the engine. It never reaches the API or a prompt.
- **Streams.** Opening draws use stream `talk_open` (340), keyed (kind index, subject id). A delegate's factor uses `talk_delegate` (341), keyed (kind index, subject id). Speakers in a meeting use `talk_meeting` (342), keyed (deal id, round). These are new rows in `OWN_ROWS` and PT-0012's table; ids 343-349 are reserved.

The bounds below are starting values in `talks:`, owned by this lane and tuned in sub-task 3. Each is set below an existing lever of the same system, so a conversation helps or hurts at the margin and never dominates.

### C.1 Pitching a client (an RFP the firm is invited to)

- **When:** an open RFP the player pitches (`rivals/rfp.py:256-275` `pitch`), before its award month. The talk is the pitch meeting with the client's general counsel.
- **Moves:** lead with the track record; lean on the relationship; offer a fee concession; promise a named team (continuity); listen to the client's concerns; overclaim (a risk); neutral.
- **What it may change:**
  - **Win chance:** a talk term added to the award score, at most +-0.4 logit points (two substantiated claims' worth, `rfp.w_claim` 0.2). Added in `player_score` (`rivals/rfp.py:287-311`).
  - **Fee:** for a big-matter RFP, a concession of 0-10% off the matter's rate index when the award opens it (`_open_matter`, `rivals/rfp.py:437-453`, the `client_indexes` argument). Each point of concession buys a published share of score, inside the same +-0.4.
  - Panel reviews offer no fee move (Part F, F.3).
- **Hidden scaling:** the GC's receptiveness; the lead's skill factor (business development, communication and client care); the client's personality, which is hidden (`matters/models.py:46`).
- **Shown:** the RFP, the practices, the team, the firm's relationship score, which claims are substantiated (already shown), and the GC's worded reaction.

### C.2 Interviewing a lateral partner

- **When:** a lateral candidate after diligence, before the offer (`partnership/laterals.py:196-235`). This is a new, optional step. Without it, offers work as today.
- **Moves:** sell the platform; discuss the book (test portability); talk comp; offer a guarantee year; probe for conflicts; listen; push for a decision.
- **What it may change:**
  - **The lateral's terms:** the ask, by at most +-5% (`ask_cents`, shown exactly; its draw noise is 4%), and the guarantee asked for, by at most one year within 0-3 (`guarantee_ask_years`).
  - **The acceptance chance:** a term of at most +-0.5 logit points in `accept_probability` (`partnership/laterals.py:238-246`).
- **Hidden scaling:** the candidate's personality and receptiveness. The true book and portability stay hidden: a "discuss the book" move reveals nothing beyond what diligence shows.
- **Shown:** the book range, the clients named by diligence, the ask, the guarantee asked, and the reaction.

### C.3 A partner's pay talk (the comp round, December)

- **When:** December, before the allocation, with an equity partner. This is where `CompRound` is set today (`partnership/actions.py:105-111`, `397-409`).
- **Moves:** explain the round; recognise the contribution; promise points; move them up the gate; hold them on the gate; warn; listen; neutral.
- **What it may change:**
  - **The partner's points:** only through the existing actions and their existing limits: `CompRound`'s gate steps and `adjust_bp` (`modified.gate_min_steps`-`gate_max_steps`; `committee.adjust_max_bp` 3,000) and `PromisePoints` (up to two lockstep steps, `partnership/actions.py:367-375`).
  - **Whether they stay:** a bounded change to the partner's confidence, at most +-3 points on 0-100, through the existing one-off `Partner.nudge` (`partnership/models.py:102`). It is applied at the next monthly update (`partnership/governance.py:101-102`). Confidence already enters the leave chance and stay probability (`partnership/flight.py:125-163`, `226-248`).
- **Hidden scaling:** ego, ambition and loyalty; confidence and satisfaction (`partnership/models.py:95-96`). None is shown: the reaction is worded from the published strength.
- **Shown:** the partner's book, last comp, points, the gate or committee figures the comp round screen shows today, and the reaction.

### C.4 Merger talks (a meeting with the other firm's leadership)

- **When:** a deal in talks or terms (`mergers/models.py:96-118`), once per round of terms. It uses the **meeting pattern**: the other firm's managing partner and two senior partners as speakers, each with hidden relevance on the topics (PEP, name, managing partner, comp system, rates, clients).
- **Moves:** make the case on PEP; concede the name; concede the managing partner; offer their comp system; reassure on rates; press for an answer; listen; neutral. A concession is a change to the deal's terms through the existing terms path (`Terms`, `mergers/models.py:77-82`), validated as today.
- **What it may change:**
  - **Merger terms:** only by the existing terms, which the player sets as today.
  - **The other partnership's answer:** a goodwill term of at most +-0.15 utility points added to their mean in `their_answer` (`mergers/terms.py:152-198`; below `answer.mp_weight` 0.25). It also enters the counter-share computation, through the same `others` term.
- **Hidden scaling:** the speakers' relevance and receptiveness; their partners' votes (stream `merger_answer`, unchanged).
- **Shown:** both sides' displayed figures, the terms, the last count's yes share (shown today), and each speaker's worded reaction.

### C.5 A client in crisis (a key client threatening to move its work)

- **When:** the critical `client_walkout` event (`firmevents/triggers.py:387-396`; `data/events/clients.yaml:186-237`): a key client whose relationship score is below `events.crisis.walkout_below` (25). It can be held as a conversation instead of picking a choice, as TST's interviews answer a press event.
- **Moves:** apologise; take responsibility; offer a fee holiday; offer a senior partner's time; explain; deflect; let them go.
- **What it may change:**
  - **The answer:** the event is answered through one of **its own choices**, the one the moves add up to (the most used, ties to the smaller choice). Its effects apply as today.
  - **The client's loyalty:** in addition, at most +-5 relationship points (0-100), through the existing `interfaces.bump_relationship` (`interfaces.py:440`). The event's own `relationship_delta` uses the same path (`firmevents/effects.py:109-114`).
- **Hidden scaling:** the client's personality and the GC's receptiveness.
- **Shown:** the client, its share of fees, the relationship score, the relationship partner, the event's text and the reaction.

### C.6 A rainmaker threatening to leave (an approach from a rival)

- **When:** an open approach to one of the firm's partners (`partnership/flight.py:165-206` `approach`), before it resolves (`respond_by_turn`).
- **Moves:** listen; recognise; counter on comp; offer points; offer a guarantee; offer a seat; call the bluff; neutral.
- **What it may change:**
  - **The departure:** only through the existing counter-offer (`CounterOffer`, `partnership/flight.py:208-224`: comp, points, a guarantee of 0-3 years, a seat; a guarantee is a one-off, as today).
  - **Confidence:** at most +-3 points through `Partner.nudge`, as in C.3, applied before the approach resolves.
  - No new term is added to `stay_probability`.
- **Hidden scaling:** loyalty, ego and confidence; the rival's offer is shown as today.
- **Shown:** the approach as `approach_view` shows it (`partnership/flight.py:359-380`) and the reaction.

## Part D: What each side sees

- **The player** sees:
  - the counterpart's public facts;
  - the questions, worded from displayed facts;
  - the move buttons with their labels;
  - the other side's reaction, worded from `strength_public` only (strong, warm, cool, cold);
  - after the talk, what it did, in the figures the game already shows (the RFP's result, the ask, the comp round, the terms, the relationship score, whether the partner stayed).
  - The player never sees a receptiveness, a personality factor, confidence, satisfaction, a merit, a true book, a vote's noise or a win probability.
- **The engine** reads the hidden values it already reads today, plus the talk's own draws.
- **The LLM** gets only the public view: the counterpart's facts, the questions, the stored answers' moves, and the decided reaction's band. It never gets a hidden value. Its reply is checked:
  - numbers, amounts, currencies and percentages not in the allowed text are refused;
  - claimed outcomes are refused;
  - over-long replies are refused.
  - In each case the template's text replaces it.
- **Real people (ADR PT-0013):**
  - a counterpart may be a real lawyer (a rival's managing partner in merger talks, a real judge never);
  - templates and the reply check never attach misconduct, blame, scandal or a private-life matter to a person flagged `real`;
  - moves that blame (`deflect` in a crisis, `call the bluff`) are worded to the firm or the situation, never the person.
  - A test scans every template and the mock adapter's hostile output.

## Part E: A delegated firm (PT-M9)

Today:

- a delegated firm pitches RFPs through the CMO's seat rule (`automation/rules.py:183-186`);
- it hires lateral partners at the ask through an executive committee member (`automation/rules.py:376`);
- it does not run the comp round (`comp_round` is an MP action that no rule takes, `automation/config.py:161-173`);
- counter-offers and merger approaches are one-offs, always proposals to the player (`automation/config.py:128-158`);
- critical events always go to the player (`automation/events.py:117`).

Proposed (sub-task 4):

- A new automation area, "Conversations", owned by the executive committee and **off by default**. This is a new entity in PT-M9's system, which §12 rule 6 allows.
- When on, the area's owner holds, by rule:
  - **pitches:** the CMO's RFP pitches; moves: track record and listen; no fee concession above the area's guardrail;
  - **lateral interviews:** before the area's offer at the ask; moves: sell the platform and listen;
  - **pay talks:** in December, for each partner whose shown comp is below their shown book's share; moves: recognise and explain; the comp round set at zero steps and zero adjustment, as today's default.
- The holder's skill factor scales the effect, with `talk_delegate`'s noise (TST's `delegate_noise`). The rule's moves are fixed (`simcore.talks.engine.delegated_moves`).
- **Merger talks, client crises and rainmaker talks stay the player's.** They belong to one-offs and critical events, which PT-M9 never delegates. On Holiday they are not held, so today's defaults apply.
- With the area off, a delegated firm plays exactly as today.

## Part F: Frame check

### F.1 The levers, and whether each exists

| Conversation | Lever | Where | Status |
| --- | --- | --- | --- |
| Pitch | win chance | `rivals/rfp.py:287-311` `player_score` | **Hook to add, inside the lane ("pitches")**: a term from a field on `Pitch` (`rivals/models.py:201-206`), zero by default |
| Pitch | fee (big-matter RFP) | `rivals/rfp.py:437-453` (`new_matter`'s index) | **Hook to add, inside the lane ("pitches")**: index x (1 - concession), concession 0 by default |
| Lateral | ask, guarantee ask | `partnership/models.py:212-213` | Exists (the talk writes the candidate's shown terms within bounds) |
| Lateral | acceptance | `partnership/laterals.py:238-246` `accept_probability` | **Hook to add, inside the lane ("hiring")**: a term from a field on `LateralCandidate`, zero by default |
| Pay talk | points | `partnership/actions.py:105-111`, `367-375`, `397-409` (`CompRound`, `PromisePoints`) | Exists, with its own limits |
| Pay talk, rainmaker | confidence | `partnership/models.py:102` `nudge`; `partnership/governance.py:101-102` | Exists |
| Rainmaker | counter-offer | `partnership/flight.py:208-224` `counter` | Exists |
| Merger | terms | `mergers/models.py:77-82` `Terms`; the terms action | Exists |
| Merger | their answer | `mergers/terms.py:152-198` `their_answer` | **Hook to add, inside the lane ("mergers")**: a goodwill term from a field on `Deal` (`mergers/models.py:96-118`), zero by default |
| Client crisis | the event's answer | the firm events' answer action (PT-M6) | Exists |
| Client crisis | loyalty | `interfaces.py:440` `bump_relationship` | Exists |
| Delegation | an area that holds talks | `automation/config.py:108-122` `AREA_RULES`; `automation/rules.py:616` `RULES`; `balance.yaml` `automation.areas` | New entity in PT-M9's system (§12 rule 6 allows it); off by default |
| State cache | new fields hash only once used | `ptk/balance/state_cache.py:111-117` `DEFAULT_OMITTED` | Exists (PT-M19d); the three new fields are listed there |
| Streams | ids 340-349 | `ptk/sim/streams.py` `OWN_ROWS` | Free; the lane's range |
| sim-core | an additive minor | SC-0022 decision 3 | Allowed; no open pull request on 2026-12-12 |

### F.2 Verdict: no missing hooks

Every lever the six conversations need either exists or is a hook inside an area the brief gives lane A: pitches, hiring, partnership pay, mergers and client relations. Each hook is a field whose default is zero, read where the value is computed today. So with no conversation held, every result is identical: golden snapshots by construction, and the state cache through `DEFAULT_OMITTED`. Building may proceed once `pt-m27-done` exists.

### F.3 Points settled by design rather than by a hook (recorded in the brief's Decisions made)

1. **Departures belong to lane C.** PT-M30 owns "the hooks into departures, client relations and intake". The rainmaker talk and the pay talk therefore add **no hook to departures** (`partnership/flight.py`). They act only through the counter-offer and the confidence nudge that exist today. Client relations are named in both lanes. Lane A adds no hook there either: it moves a relationship only through the existing `interfaces.bump_relationship`. So the two lanes touch no common function.
2. **A pitch's fee move applies to big-matter RFPs only.** A panel review's fee concession would last for the panel's term. It would need a per-client price term read by the rate cards (`matters/rates.py:118-160` `ClientCards`), which are PT-M7c's pricing, not pitches. Panel pitches move the win chance only. A panel concession is a follow-up.
3. **Delegated conversations are off by default** (Part E), so balance scripts and saves without the area play as today.
4. **The LLM's reply checks** are ported into Partner Track's conversation service, not lifted into `simcore_llm` in 1.1 (Part B).

### F.4 Files other phase 3 lanes may also touch

These are not missing hooks; they are merge-conflict risks to watch:

- `partnership/laterals.py`: PT-M30's returning alumni may hire through it.
- `rivals/rfp.py`: PT-M30's alumni may help win work.
- `partnership/models.py`: new fields from either lane, appended.
- `streams.py`, `balance.yaml`, `state_cache.py`'s `DEFAULT_OMITTED`: every lane appends.

Each lane appends in its own block. Merges keep both sides.
