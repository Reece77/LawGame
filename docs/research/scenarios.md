# Scenarios, challenges and the tutorial (PT-M29 design note)

PT-M29's sub-task 1 (brief `docs/tasks/PT-M29-scenarios-and-tutorial.md`, lane B). Written on `main` at `cecdbc5` (2026-12-12), before `pt-m27-done`. Tags as in the other dossiers: **S** sourced, **D** derived, **A** assumed. Part E is the frame check. **It finds missing hooks, so building waits for them** (the brief: "stop and report before building if any are missing").

## Part A: What a start in 2010 needs

### A1 What a 2005 game has built by January 2010

A save that starts in January 2010 must show the world a 2005 game shows in that month. This is what the world holds by then, and where it comes from:

| System | What has changed by January 2010 | How the engine gets it |
| --- | --- | --- |
| Macro indices, shocks | the 2008 crash and its recovery | dated points in `macro_history.yaml`, read by month (`ptk/sim/macro.py:54`, `:67`); start-independent |
| FX | sterling from $1.82 (2005 average) to $1.62 in January 2010 (`fx_history.yaml:19`, S) | dated rows, read by month (`ptk/sim/geo/fx.py:157`); start-independent |
| The seeded world after 2025 | none before 2026 | `macro_seed.world_data(data, balance, seed)`: from the master seed only |
| Salary scales, ownership and bar rules, legal eras, funding rules | dated rows (London's scale steps; ABS licensing ahead; the e-discovery era) | dated data, read by month |
| Rivals | five fiscal years along their history pin (`firms.yaml` `path`); 2005-2009's dated events (`firms.yaml` `events`); generated firms' AR(1) demand shocks; boutiques spun off; key people aged, moved and retired; each December's year record | **played**: `rivals/economy.py`, `rivals/history.py`, `rivals/boutiques.py`, `rivals/people.py` each month, on streams keyed by turn |
| Clients | history's failures (Lehman, Bear Stearns, Washington Mutual, GM, Chrysler: `clients.yaml` `fails`) and their estates; relationships, panels and general counsel moves | failures are dated data (`macro.py:210`); relationships and panels are **played** |
| The bench | real judges' terms; generated judges | **played** |
| Standing | rivals' reputation drift, press, directory bands, the tables published 2006-2009 | **played** (`reputation/phase.py`, `rankings/`) |
| The market's rate card | four January rate rises (2006-2009) | **played** (`matters/rates.py:220`): the dormant firm's `rate_index` reads 1.232 in January 2010 on seed 1 |

Half the world is dated data that any start month can read. The other half (rivals, clients' relationships, the bench, standing) exists only because five years were played.

### A2 Two ways to build it

| | Play 2005-2009 unseen | Seed 2010 directly |
| --- | --- | --- |
| Fidelity to a 2005 game's January 2010 | exact by construction for everything the player did not touch | each system needs its own 2010 builder and its own test against a played world |
| Rivals' sizes | the history pin as played; measured (below) | interpolate `path` between FY2009 and FY2012; generated firms, boutiques and events would need separate seeding |
| Cost at game creation | 4.8-5.1 s for 60 months (seeds 1-3, this container), once per save | near zero |
| Upkeep | none: each later system is part of the played world automatically | a second world builder for every system, kept in step forever |
| Precedent | TST M15b (`tst/sim/modes/world.py`, `play_world`, ADR-0024), the module this milestone ports | none |

**Measured** (seeds 1-3, `main` at `cecdbc5`): a 2005 game whose player firm was emptied at turn 0 (no people, no partnership record, no client relationships) plays 60 months with no error and reaches January 2010 in 4.8-5.1 s. Every real rival's trailing-year revenue then equals a normal 2005 game's to the cent (107 real rivals; mean and largest difference 0.00%; no rival's status differs; total $61.1bn, $61.0bn and $60.9bn). A passive player does not move the history pin, so a 2010 start's rivals are what a 2005 game shows in that month.

**Recommendation (ADR PT-0030, proposed):** play 2005-2009 unseen with the player's firm dormant, as TST does. A balance run builds each seed's January 2010 world once and shares it between both 2010 starts.

### A3 The calendar

Keep the world's turn 0 at January 2005 (`SaveMeta.start_ym` stays `(2005, 1)` for every save). A 2010 start is a save whose first played turn is 60, recorded in a new `modes` sub-state (`GameMode.start_turn`, as TST's). The alternative, rebasing turn 0 to January 2010, would shift every turn-stamped field the five dormant years wrote (rivals' records, judges' terms, people's births and employments, clients' failures, office leases). Every dated reader already converts with `start_ym`, so keeping the world's calendar changes nothing for them.

Consequences:
- The campaign still ends after turn 359 (`ptk/sim/turn.py:395`, `balance.yaml campaign.standard_turns` 360), December 2034. A 2010 start plays **300 months**, because the seeded world ends in 2034 and dynasty (PT-M31) owns the years after it.
- CLAUDE.md §9's "Turn 0 = the scenario's start month" should read "turn 0 = the world's start month (January 2005); a save's first month is its mode's start turn". That is a wording change to CLAUDE.md, for Reece or the product manager to make.
- Anything that means "since the firm began" must read `FirmState.founded_turn`, not turn 0 (E2.1 lists where it doesn't).

### A4 The dormant firm and the founding

While the world plays, the player's firm record (id 1) exists, so each January's market rate rise reaches it, but it has no people, no partnership record and no client relationships. The measured run also shows what else reaches a dormant firm: the event director writes events for it (auto-chosen by the script), and it gets press moments, a renewing insurance policy (`policy_renewed`, five times) and list publications. None of this touches a rival: the revenue comparison above is exact. At the founding month the firm is founded as a 2005 game founds it, at that month:

1. the founders and starting staff are built at the founding turn from a new stream `scenario_people` (an id in 350-359): a key of its own avoids any collision with `people_gen`'s keys from the dormant years;
2. the founders' books are drawn from the clients that exist in that month, at that month's wallets and demand (no failed client, no estate);
3. the partnership is founded with partners admitted that month, and the revolver is the scenario's;
4. the firm's own reputation is seeded at its start values that month. Rivals keep their played standing;
5. the dormant firm's records are cleared (events, modifiers, press moments, list rows, the insurance policy, its pnl), so the firm starts clean, as TST's `found_player` does;
6. the ledger: the save's opening entries are each rival's balances brought forward as one entry (TST's `opening_entries`), then the founders' capital at the founding turn. The dormant player's own entries are dropped.

Steps 1-4 need hooks in code this lane does not own (E2.1). Steps 5-6 are in lane (`ptk/sim/modes/world.py`).

## Part B: The two starts

Both are new rows in `scenarios.yaml` (in lane) with a new field naming the founding month. Amounts are in 2010 money. Every number below is a **starting proposal (A)**, to be tuned in sub-task 3 until each start's survival reading holds.

### B1 New York, 2010: the post-crash boutique

- **Story.** In 2009 the large firms laid off associates and de-equitised partners (S: `docs/research/v1-market.md` line 260, "2008-2009 deferrals and layoffs"). Two partners leave a shrinking firm to found a boutique for the work the crash made: restructuring, and the litigation that follows it.
- **Founders.** A restructuring partner (the player's, a new background `restructuring_partner`, or the nearest existing background) and a commercial litigator (`trial_lawyer`, age about 47).
- **Staff.** Three associates (restructuring 3rd year, litigation 4th and 2nd year: laid-off associates are cheap to hire in 2009, A) and one paralegal.
- **Money.** Partners' capital $500,000 and a $750,000 revolver (A, between `biglaw_spinout`'s and `solo_founder`'s in 2005 dollars, times the market index).
- **Why it should survive.** Restructuring reads `credit` (low when defaults are high, ADR PT-0014 §2), which stands near its 2009 trough in January 2010 (0.37 in July 2009, `macro_history.yaml:47`, D) and recovers after it. The book is strong early, and the firm must diversify before the work fades.

### B2 London, 2010: a City firm

**Rules (England and Wales):**
- Solicitors admitted in England and Wales (`ew`, `bar_rules.yaml`); trainees by training contract (`trains_by_contract`, ADR PT-0022 6, 8) on `london_scale` pay (`bar_rules.yaml:484`).
- A limited liability partnership: most City firms had converted by 2010 (S: the Limited Liability Partnerships Act 2000; A for the share). Partnership accounting is unchanged (ADR PT-0003).
- Ownership: alternative business structures arrive on the dated rows PT-M24 already holds (ADR PT-0010, PT-0026). Funding: conditional fees before April 2013, DBAs after (PT-M26). Brexit: PT-M20's rows.
- **Sterling books.** The brief asks for them. On the frame, a home office is in US dollars by definition, with the treasury (cash, receivables, WIP, the revolver, partners' accounts) in dollars (ADR PT-0021 §4-5). E2.2 lists the hooks this needs.
- The London market: London's real clients (PT-M23 home cities), the city's mix and card (`cities.yaml:95-105`), the Magic Circle and the UK firms in `firms.yaml` (Clifford Chance `:2404`, Linklaters `:2447`, Freshfields `:2490`, Allen & Overy `:2533`, Slaughter and May `:2573`).

**The start.** A corporate partner and a disputes partner leave a Magic Circle firm (backgrounds: `biglaw_ma_partner` and `trial_lawyer`, both admitted `ew`), with two associates (corporate 3rd year, disputes 2nd year) and one trainee joining in September. Capital £400,000 and a £600,000 revolver (A), in sterling if E2.2's decision allows, else their dollar value at January 2010's rate ($1.6158, S).

### B3 The survival reading

This is a T5-style reading for each new start: the `steady` script plays from the founding month on standard difficulty, and the start passes if the firm has not dissolved by its 36th month (December 2012) on 80-95% of seeds 1-40 (32-38 seeds). The brief prints and gates it. `steady` needs a founding-month option (its hiring classes and its first January are dated from the start), which goes in its own module in `ptk/balance/` (in lane). Each run shares its seed's January 2010 world.

## Part C: Challenges

A challenge is a start, a **goal** judged each month (met: the challenge ends a success at once; at the deadline it is judged either way; a game that ends before it fails), **limits** (actions refused with the challenge named, as TST's `challenges.check`), and a **score**. Seven are proposed, each measured from figures the game already publishes:

| # | Challenge | Start | Goal | Deadline | Limits |
| --- | --- | --- | --- | --- | --- |
| 1 | Back from the brink | New York 2010 | the revenue table (the Am Law 200 analogue, `rankings/lists.py`) | the table published in 2016 (fiscal 2015) | none |
| 2 | Through the crash | BigLaw spin-out 2005 | not dissolved, 40 lawyers or more, PEP at least $1M in fiscal 2010 | December 2010 | no `lay_off` |
| 3 | The City challenger | London 2010 | revenue at least $150M in fiscal 2020 (A; in sterling if E2.2 allows) | December 2020 | no office outside the UK before 2015 (`open_office`) |
| 4 | Lockstep and proud | any 2005 or 2010 start | PEP at least $2M (2005 dollars) | December 2020 | no `deequitise`; no comp change away from lockstep |
| 5 | Partners' money only | any start | the top 100 of the revenue table | the table published in 2026 | no `capital_convert`, `capital_list`, `capital_place` (PT-M24); no `accept_funding`, `seek_portfolio`, `open_facility` (PT-M12, PT-M26) |
| 6 | Ten cities | New York 2010 | offices in ten cities in three or more regions; PEP at least $1M | December 2022 | none |
| 7 | The founder's firm | Solo founder 2005 | 500 lawyers, with the founding partner managing partner throughout | December 2034 | none; ironman allowed |

**Score.** A met goal scores `challenges.score.base`, plus up to `challenges.score.early` for months to spare (linear), times the difficulty's `challenges.score.mult` (easy below 1, hard and ironman above). A failed challenge scores 0 and is listed. All keys go in `balance.yaml` (A until tuned).

**Rankings.** One row per finished challenge game (save name, challenge, start, difficulty, result, month, score) is kept per save directory, in `rankings.json` beside the saves, outside any save, so deleting a save keeps its row. The Rankings screen shows the best rows per challenge. This is TST's Hall of Fame pattern (`tst/api/history_views.py`), not TST's industry lists: Partner Track's own lists were ported in PT-M16 (`ptk/sim/rankings/`) and are untouched.

## Part D: The tutorial

A guided first six months for any start, which can be skipped at any step and **changes no rule and no result**:
- Its state (on or off, the current step, skipped) is a save-level row the API keeps outside `GameState`. Golden snapshots and the state cache never see it.
- It issues no action and draws on no stream. Each step is ticked by reading state the player can see (TST's `step_done` pattern), and each points to a screen and the control that makes the decision. The coach's lines are written text in `tutorial.yaml`, never the LLM.

| Step | When | Screen and decision | Ticked when |
| --- | --- | --- | --- |
| 1 Welcome | month 1 | Overview, Inbox: what a month is, Continue | the first month is played |
| 2 First hire | months 1-3 | Recruitment: `open_search`, `interview`, `make_offer` | a hire joins the firm |
| 3 First matter | months 1-3 | Matters, Matter: a founder's client instructs; `assign_to_matter`, `set_matter_lead` | the player staffs a matter |
| 4 First bill | months 2-4 | Finance: WIP, bills, collections, the revolver | the firm's first bill is paid |
| 5 First pitch | months 3-6 | Clients, Market: an RFP; `pitch_rfp` | a pitch is made |
| 6 The first December | the first December (month 12 of a January start; announced in month 6) | Partnership: the comp round (`comp_round`), January's rate rise (`set_rate_policy`), the revolver's reset | the first December is played |

The brief names the first December as a step, so the guided part covers months 1-6 and the last step waits for December (A). The golden check is the brief's: snapshots replayed with the tutorial on and off agree byte for byte.

## Part E: Frame check

Checked on `main` at `cecdbc5` (2026-12-12). For each thing the milestone builds: the hook it needs in code it does not own, where that hook is, and whether it is there. "In lane" means the brief gives this milestone the code (`ptk/sim/modes/`, `scenarios.yaml`'s starts and challenges, the tutorial, the New Game screen's mode choice), so the work is building, not a missing hook.

### E1 Hooks present

| Need | Hook on `main` | Status |
| --- | --- | --- |
| Dated history readable at any month | `turn_to_ym(turn, start_ym)` throughout; macro `ptk/sim/macro.py:54`, `:67`; FX `ptk/sim/geo/fx.py:157`; clients' failures `macro.py:210` | present |
| The world without a player's people | the turn runs 60 months with the player firm emptied (measured, A2; the partnership phase needs the firm's partnership record removed, `ptk/sim/partnership/governance.py:67` reads its MP) | present |
| A campaign end that does not move | `close_at_campaign_end`, `ptk/sim/turn.py:394-399` (an absolute turn) | present |
| A sub-state for the mode | `SUB_STATES`, `ptk/sim/state.py:289`; new fields at their defaults are left out of the digest (`state_cache.DEFAULT_OMITTED`) | present |
| RNG ids 350-359 | `OWN_ROWS`, `ptk/sim/streams.py:27` (append; ADR PT-0012's table) | present |
| Scenario rows | `Scenario`, `ptk/sim/data_models.py:182-194`; `available` | present (new field for the founding month: in lane) |
| Monthly stop reasons for continue-until | `check_continue`, `ptk/sim/turn.py:425` (sim-core's); pending pitches, proposals and votes in their sub-states | present |
| Screens | `frontend/src/screens/NewGameScreen.tsx`, `MainMenu.tsx`, `RankingsScreen.tsx` | present |

### E2 Missing hooks

**E2.1 Founding a firm after turn 0.** Game creation builds the world and the founders together, at turn 0, and several systems read "the founders" as "turn 0":

| # | Where | What is fixed | Hook needed (inert at its default) |
| --- | --- | --- | --- |
| 1 | `backend/ptk/sim/setup.py:46-125` | `new_game` always builds founders, books, partnership and the founders' capital with the world; nothing builds the world alone, or founders on an existing world | a world-only build (no founders, no books, no partnership) and a founding step that takes a turn; `new_game` composed of the two, results unchanged |
| 2 | `backend/ptk/sim/setup.py:78`, `:94`, `:120`, `:138` | `founded_turn=0`; the state's turn 0; the capital entry at turn 0; founders and staff built at turn 0 | the founding turn as a parameter |
| 3 | `backend/ptk/sim/matters/setup.py:182-183` | books drawn from 2005's demand (`base_monthly_demand(data)`) and 2005's wallets (`wallets(clients, data, balance)` with no month), so a client history has failed by 2010 (Lehman) can be drawn into a 2010 book | `founders_books(..., turn)` reading that month's demand and wallets (`wallets` already takes `turn, start`, `ptk/sim/matters/market.py:67-73`) |
| 4 | `backend/ptk/sim/matters/setup.py:195`, `:208`, `:230-231` | the `book` stream drawn at turn 0; relationships `since_turn` and `last_instructed_turn` 0 | the same `turn` |
| 5 | `backend/ptk/sim/partnership/setup.py:43`, `:64` | partners `admitted_turn=0`; returns a `PartnershipState` holding only the new firm | the founding turn; return the firm's record to add, not a whole state |
| 6 | `backend/ptk/sim/reputation/phase.py:27-39` | `seed` sets every firm, rivals included, to its 2005 mean: at a later start it would erase the rivals' played standing | seed one firm (the player's) at its start values, leaving the others |
| 7 | `backend/ptk/sim/matters/rates.py:162-176` | the founders' book card: book clients are those with `since_turn == SETUP_TURN`, and the book and fade windows count from turn 0, not from `founded_turn` | read the firm's `founded_turn` for both. A 2010 firm would otherwise get no book protection, its fade already complete |

Checked and not needed: `ptk/sim/firmorg/practices.py:140`, `:145` (the home office's stub for entering a practice: zero rent, read only for the team's city); `ptk/sim/automation/rules.py:585` already reads `founded_turn`.

**E2.2 A London home: the frame's home is the United States.** A firm whose home city is London is, on `main`, a US firm sitting abroad:

| # | Where | What is fixed | Hook needed |
| --- | --- | --- | --- |
| 8 | `backend/ptk/sim/geo/jurisdictions.py:511-515`; `backend/ptk/sim/geo/local.py:43-50`; ADR PT-0021 §4-5 | the home office's currency is the reporting currency (dollars); only `state.geo.offices` are localised; the treasury (cash, receivables, WIP, the revolver, capital) is in dollars | the home office's functional currency from the home city's jurisdiction. **Decision needed (Reece or the product manager):** does "sterling books" mean (a) home income and expenses in sterling, consolidated to dollars as an office abroad is (the smaller change), or (b) a sterling treasury and capital with sterling KPIs (a change to ADR PT-0021 §5 and every dollar read, `ptk/sim/ledger.py:42`, `:336`)? |
| 9 | `backend/ptk/sim/matters/intake.py:284-296`, `:407-423` | a client with no city is the home market, which is the US; a London client is reached only through an `Office` in London (`office_in`), so a London-home firm pays the reach penalty in its own city and treats New York's market as home | the firm's home city counts as its office for that city's clients, and the home market is the home region's |
| 10 | `backend/ptk/sim/geo/regions.py:26`; `backend/data/regions.yaml:7-9`, `:22` | `HOME_REGION` is index 0, the US, "the reporting region, whose reputation and rankings are kept", and working there is "not abroad" (partner flight) | a firm's own home region, apart from the reporting region |
| 11 | `backend/ptk/sim/reputation/phase.py:36`, `:138-144`; `backend/ptk/sim/reputation/formulas.py:86`, `:98`, `:142` | reputation is kept only in the home region | the player's reputation kept in its home region (London's) |
| 12 | `backend/ptk/sim/rankings/lists.py:145`, `:204` | league tables and directory bands only in the home region | the same, for the player's home region |
| 13 | `backend/ptk/sim/matters/market.py:27`, `:39` | the `demand` stream's home market key | the home market keyed by the firm's home region (or a decision that the US stays the stream's key) |

**E2.3 Challenges' limits.** TST refuses a challenged action in its one dispatcher. Partner Track has two, and a third path inside the turn:

| # | Where | What is missing | Hook needed |
| --- | --- | --- | --- |
| 14 | `backend/ptk/sim/player_actions.py:219-240` (`apply_action`, also used by automation, `ptk/sim/automation/actions.py:293`); `backend/ptk/sim/firmorg/actions.py:571` (`apply_org_action`) | no place to refuse an action for a game's rules | a registered pre-action check in both dispatchers, none registered by default; delegates' hiring in the turn (`hiring_hook`, `ptk/sim/turn.py:404-415`) checked by the same function |

### E3 In lane (built by this milestone)

1. `ptk/sim/modes/` ported from TST (`tst/sim/modes/` at `9b79e27`) and adapted: `models.py` (`GameMode`), `world.py` (play the world dormant, opening entries, founding, A4 steps 5-6), `scenarios.py` (starts, goals, the judge), `challenges.py` (limits, score), `tutorial.py` and `tutorial_config.py`, `config.py`, `continue_until.py`, and custom starts (a scenario file in the save directory with Partner Track's fields only: founding month, home city, capital, revolver, co-founders, staff). Not ported: TST's industry `rankings.py` (PT-M16 ported its pattern), `serial.py` (found again or retire: not in the brief).
2. `scenarios.yaml`'s two starts and the challenges; `tutorial.yaml`; the score keys in `balance.yaml`.
3. The `modes` sub-state, its migration and DB row; the tutorial's row; `rankings.json`.
4. The survival reading and its gate (a module in `ptk/balance/`), with a per-seed cache of the January 2010 world.
5. The New Game screen's mode choice, the tutorial's overlay, challenge results on the Rankings screen; the e2e.

## Part F: Decisions this note asks for

1. **ADR PT-0030** (proposed): play the world unseen; the world's calendar stays January 2005; a 2010 start plays 300 months to December 2034.
2. **E2.1 and E2.3**: hooks in game creation, books, the partnership's founding, reputation's seed, the book card and the action dispatchers. They are small and inert at their defaults. Who builds them: this lane once the owners agree, or a frame-fix milestone, as PT-M19c and PT-M19d were?
3. **E2.2**: a home outside the reporting region, and what "sterling books" means. This is the larger change, touching PT-M19's currency frame and the home-region assumptions in reputation, rankings and intake. Options: (a) build E2.2 in a frame milestone before London; (b) ship New York 2010 in PT-M29 and London when the frame allows; (c) model London 2010 as a US-reporting firm whose home office is London, with sterling only through an office abroad's books. Proposed default: **(b)**.
