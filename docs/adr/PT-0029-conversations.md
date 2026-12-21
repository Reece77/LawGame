# ADR PT-0029: Conversations: what they may change, and how

- Status: **Accepted** (PT-M28, 2026-12-13; the brief's decisions of 2026-12-12)
- Date: 2026-12-13
- Builds on:
  - ADR PT-0005: the LLM proposes and the engine disposes (inherited TST ADR-0005, ADR-0023).
  - PT-0012: streams.
  - PT-0013: real people.
  - PT-0019: sim-core.
  - sim-core SC-0023 (1.1, `simcore.talks`).
- Research: `docs/research/conversations.md` (Parts A-F; the frame check is Part F).

## Context

PT-M28 turns six moments into conversations the player takes part in. Tech Startup Tycoon's v6 talks show how to bound them: closed move sets, published effect tables, hidden scaling and clamped totals. Its engine is lifted, generic, into sim-core 1.1 as `simcore.talks`. The frame check found no missing hooks. Lane C (PT-M30) owns the hooks into departures and client relations, so this lane moves those only through levers that already exist.

## Decision

1. **Six kinds on sim-core's engine** (`ptk/sim/talks/`). The kinds are `pitch`, `lateral`, `pay_talk`, `merger`, `client_crisis` and `rainmaker`, in stream-key order (append only).
   - Five are two-sided talks (`simcore.talks.engine`).
   - Merger talks use the meeting pattern (`simcore.talks.meetings`), with up to three of the other firm's partners, by book.
   - Moves, effect tables, trait weights and output steps are data in `balance.yaml` `talks:`.

2. **When each can be held** (`ptk.sim.talks.subjects`). Each needs a subject:
   - a pitched RFP before its award month;
   - an open lateral candidate;
   - an equity partner in December who is not the managing partner;
   - a merger deal in talks, terms or a counter;
   - an open `client_walkout` event;
   - an open approach to a partner.

   A pitch, interview, crisis or retention talk is held once on its subject. A pay talk or a merger round is held once on its subject in a month. Holding none is today's game.

3. **What each may change, through existing levers only:**

   | Kind | What it moves | Bound | Where it applies |
   | --- | --- | --- | --- |
   | pitch | the award score | at most +-0.4 points | `rivals/rfp.py` `player_score` |
   | pitch, big-matter RFP with a fee concession | the opened matter's rate index | 5% off (`talks.pitch_fee_cut_bp`) | `_open_matter` |
   | lateral | the ask | at most +-5% | the candidate's `ask_cents` |
   | lateral | the guarantee asked | at most +-1 year, within 0-3 | the candidate's `guarantee_ask_years` |
   | lateral | acceptance | at most +-0.5 logit points | `accept_probability`'s new `talk` term |
   | pay talk | confidence | at most +-3 points | `Partner.nudge` |
   | rainmaker | confidence | at most +-3 points | `Partner.nudge` |
   | merger talks | the other partnership's mean in `their_answer` | goodwill within +-0.15 utility points | `their_answer` |
   | client crisis | the walkout event's answer | one of its own choices (the one the moves add up to, `talks.crisis_choices`) | the event |
   | client crisis | the relationship | at most +-5 points | `interfaces.bump_relationship` |

   The pitch's fee concession is the one derived lever. Its other moves are words: the pay talk's points and gate stay the comp round's actions, and the rainmaker's counter stays the counter-offer.

   Every new hook reads `talk_value(state.talks, ...)`, which is 0.0 when no conversation was held. A float plus 0.0, or times 1.0, is unchanged, so with no conversation every result is bit-identical.

4. **Nothing but the held record is stored.**
   - `HoldTalk` (a player action, ADR-0014) carries every prompt's claimed moves.
   - The engine re-opens the conversation from its stream and replays it. The draws depend only on the month, the kind and the subject:
     - `talk_open` 340 is keyed (kind index, subject id);
     - `talk_delegate` 341 has the same key, for a delegate's factor;
     - `talk_meeting` 342 is keyed (deal id, round).
   - The engine re-checks the outcome with `simcore.talks.bounds`, applies the levers and appends a `HeldTalk` (kind, subject, turn, values, checked moves) to `TalksState`.
   - Records are kept `talks.keep_months` (36).
   - `GameState.talks` is in `DEFAULT_OMITTED`, so the state digest is unchanged until a conversation is held.
   - Schema v24 (`0024_talks`) stores it as one JSON row.

5. **Hidden values and the LLM.**
   - Receptiveness, the speaker's factor and personality factors are hidden fields; the views drop them.
   - The screen and any prompt read `Preview`, which is `check_public`ed. It carries the public facts, the prompts, the moves, the answers and their shown reactions, worded from the published strength only (strong, warm, level, cool, cold). The outcome is never previewed.
   - The optional LLM layer (`ptk/conversations.py`) may only:
     - classify a free-text answer into moves from the kind's closed set (anything else is dropped, and the engine turns unfounded moves into `neutral`);
     - word a reply for a reaction the engine already decided. A reply with a number, an amount, a percentage, a claimed outcome, a word of blame, misconduct or a private matter, or too many words, is replaced by the template.
   - Every conversation works from templates without an LLM.

6. **Delegation (sub-task 4).**
   - A new automation area, "Conversations" (`automation.areas.conversations`, rule `conversations`), is owned by an executive committee member. It is the last area, so every other area keeps its `auto_quality` key.
   - It is **off by default**: `AreaDef.opt_in`. `owners.default_area_keys` (what "every area" means to `ptk.balance.automated` and the tests' `automate_all`) leaves it out, so a firm that automates everything plays as before. The player gives it by name.
   - **Amended by PT-M30b (the product manager, 2026-12-20):** the area is **on by default** (`opt_in: false`), so "automate every area" gives it. The reading: a 100-lawyer automated firm over 36 months, seeds 1-20, held 112 conversations with every median (lawyers, equity partners, cash) unchanged. `opt_in` stays for any later area.
   - When on, its owner holds, each month:
     - the pitch meeting for each RFP the firm pitched, with track record and listen; with offer a fee concession in place of listen only on a big matter, and only under the `fee_move` guardrail (0 by default);
     - an interview with each open lateral candidate after diligence, with sell the platform and listen;
     - in December, pay talks with up to `pay_talks` (5) equity partners whose share of last December's allocation is below their share of this year's own work (`comp_last_cents` and `working_ytd_cents`, both shown), widest gap first, with recognise and explain the round.
   - Each is a `HoldTalk` with `delegated=True`. The same moves are used at every prompt (`fixed_rounds`). The skill is the holder's, moved by stream `talk_delegate`'s draw (`delegate_noise`). A mistake holds the talk with the first move only.
   - `HoldTalk(delegated=True)` is refused from the player, and for merger talks, client crises and rainmaker talks from anyone: those are one-offs and critical events, which PT-M9 never delegates.

7. **Real people** (PT-0013): no template, prompt or accepted reply attaches misconduct, blame, scandal, private life, health or death to anyone. Moves that push back (`deflect`, `call_bluff`, `press`) are named for the situation, never a person.

## Consequences

- PT pins sim-core 1.1.0.
- A delegated firm holds pitches, lateral interviews and December pay talks only when the "Conversations" automation area is on (off by default in PT-M28, on by default from PT-M30b; sub-task 4).
- The bounds are lane A's (`talks:`). Retuning them later belongs to the next balance milestone (CLAUDE.md §12 rule 6).
