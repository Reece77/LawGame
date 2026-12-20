# Partner Track playtest 1, automated (PT-M30d)

December 2026. Build played: `main` at `b05c0f6` (PT-M30a and PT-M30b's brief merged; PT-M30c not yet). PT-M30c (PR #71) merged while this report was in review. It worked from issue #70's Session A list, so some A- items may already be fixed on `main`; the findings below describe the build played. Text mode: templates (no API key). Case merit: off (the default), so Trials stayed empty.

The playtest pack ("Partner Track playtest 1") was played as a new player would: through the real screens in Chromium, driven by Playwright. Before each decision I read the screen and wrote down what I would do; after it, I noted what happened. The API was used only to create the saves (`ptk new-game`, `ptk practice-save`) and, read-only, to check a number I had already read on a screen. The four replay scripts and their journals are in `harness/` and `screens/` (see [Harness](#harness)).

PT-M30c's list went to issue [#70, "Playtest findings for PT-M30c"](https://github.com/Reece77/LawGame/issues/70): one comment per session, IDs A-, B-, C- and D-. This report repeats those IDs so every finding has one owner and one line.

## Contents

- [Score sheet](#score-sheet)
- [Overall](#overall)
- [Sessions](#sessions)
- [Bug and friction log](#bug-and-friction-log)
- [The ten worst confusions](#the-ten-worst-confusions)
- [Screenshots: Majors](#screenshots-majors)
- [Fix lists by owner](#fix-lists-by-owner)
- [Deviations from the pack](#deviations-from-the-pack)
- [Harness](#harness)

## Score sheet

1 broken, 2 frustrating, 3 fine, 4 good, 5 show a friend.

| Area | Sessions | Score | Evidence (best or worst moment) |
|---|---|---|---|
| First-hour clarity | A | 2 | In month 1, Overview says "Nothing needs you this month" while the tutorial lists six things to do. The Inbox is empty ("Nothing yet."), because January's RFPs arrive after the first Continue. Tutorial step 1's "Show me" opens the page you're already on. My first three moves (hire, staff, pitch) came from the checklist, not the screens. |
| Overview and Inbox | A | 2 | Worst: cash at $0.00 in May 2005 (the revolver auto-drew $101,785), a critical matter "on the brink" in May 2007, and starved 1-hour matters in Nov 2007. What next flagged none of them, only "13 RFPs to pitch for". Inbox items stay NEW for months. |
| Hiring | A | 2 | The offer dialog is clear ("LIKELY, 1.00× ask; below $125,800 always declined"). But 3 of 6 "LIKELY" offers were declined, interviews and references spent 49 of 55 energy with no cost on the buttons, and Luis Martinez accepted and resigned in the same month (Apr 2005) and still cost a $31,000 fee. |
| People depth | A | 3 | Best: ability ranges narrow with time (Justin Nelson 65–153 → 113–134), traits appear ("Rainmaker"), and the Keeping Justin Nelson arc ran over three years. Worst: the Person screen has no morale, pay, contract or current matters, and ability runs 54–200 on a game whose attributes are 1–20. |
| Matters and staffing | A | 2 | May 2007: "Default staffing" on a critical matter behind pace removed the three most familiar lawyers (familiarity 20, 19, 12), cut the lead to 1 hour and left them idle. A refusal read "The engine refused that ... for person 40; at most 222 fit". |
| Clients and winning work | A | 3 | Won the Masco panel (Jul 2005) and Sara Lee. Lost five pitches without a reason. The claim checkboxes (References, Track record, Continuity, "Ai efficiency") have no help. Introducing a colleague cost relationship (70 → 68) with no explanation. |
| Money | A | 3 | Best: Finance's "Explain: PEP = RPL × margin × leverage" breaks the year down line by line. Worst: Partnership's "Profit (last year)" never matches Finance's profit (2006: $1,287,648 vs $1,844,541), and nothing explains "Undistributed profit". |
| Partnership | A, B | 2 | Counters kept 0 of the 8 partners I countered in 2009 (every row stayed "likely to go"). The counter's amount sits in an unlabeled "100,000" box. In Dec 2009, "You lost the election" appeared while I stayed MP and the winner had already resigned. |
| 2008 crisis felt real | B | 2 | Demand moved the right way (PE $109M → $42M, Restructuring $57M → $101M a month), and partners fled. But the Lehman month said "For once nothing is on fire", with no crisis news, and 2009 was the firm's best year (fees $26.9M, profit $4.4M). |
| Decisions changed the outcome | B | 2 | There's no lever to cut capacity. Counters never kept anyone. The restructuring lateral (Nicole Lewis, $1.5M guaranteed) billed $30–60k a month in a $77–124M market. Votes admitted two partners, and that was the one choice that visibly stuck. |
| Rivals and the market | B, C | 3 | A lively market: real firms approach my people, league tables (Corporate #143), Dewey & LeBoeuf merging in Oct 2007, Heller Ehrman dissolving in 2008. Offers to partners are odd: Cravath offered Caleb Cook $268k while he was on $1.35M, and he took it. |
| Going abroad | C | 3 | Best: the Cities, Jurisdictions and Presence-and-limits panels (courts, arbitration, "cases argued by a local advocate", PRC representative-office limits). Worst: London never passed its first 3 clients in nine years, while Hong Kong with 1 lawyer billed $40.2M in 12 months. Opening an office is one unconfirmed click. |
| Exchange rates | C | 3 | Finance's Currencies panel and translation reserve are clear. Sterling's 2016 fall shows by October ($1.3140, −14.3%) but not in July ($1.4197). There's no Brexit news. London was too small to move PEP. |
| Technology and AI | D | 3 | The "hours by task" table makes AI legible (Review: 74 hours per 100, clients expect 45, bill cut 41.1%). The fixed-fee product showed "Clients taking it 100%" and 0 matters for twelve years. Knowledge and AI could never be delegated. |
| Outside capital | D | 4 | Capital says plainly why a New York firm can't take outside money ("the bar's rules forbid outside ownership"; ABS "the home office converts the whole firm"), with a rich history of listed law firms. There was no London office in pt-2022, so the ABS route couldn't be tried. |
| Mergers | D | 2 | Targets said "merger or verein", and the form said "it does not merge". The verein went to the vote on default terms I never saw, forecast "1–18 of 18 votes likely yes"; it failed 4–14. |
| Risk | D, B | 3 | The insurance line is detailed (limit, deductible, experience 0.80, market rate 1.93% of fees). But Feb 2009's renewal at +643% came with no choice, no malpractice claim arose in twelve years of D, and a dismissed disciplinary case still offers "Cooperate". |
| Delegating | C, D | 1 | The executive committee "opens at stage 3", and no screen says how to get there. "Give" silently reverted in 8 of 12 areas. Under delegation the firm withered: New York 57 → 4 lawyers (C) and 114 → 6 (D), with no warning. |
| Pacing | all | 4 | Turns take 1–3 s. January turns took 2.5–3.2 s every year to 2034 (budget 5 s). The Holiday runs about 2 s a month. It stops often, which is right for criticals but tiresome for each settlement offer. |
| Realism | all | 2 | The history is right: first-years at $145k in 2006 and $160k in 2007, Dewey's merger, Heller's collapse, the listed-firm timeline. The economics aren't: 2007 fees $3.28M for 60 lawyers in pt-2008, realisation 264%, $4.96M revenue per lawyer, partners leaving for a fifth of their pay. |
| Text | all | 2 | Raw keys (corporate_ma, modified_lockstep, "Admission bp 5001"), broken templates ("nobody leads on -."), grammar ("1 years guaranteed", "1 of their clients are"), a "Clinic Director" placeholder, milestone ids in help ("PT-M11"), and a year-end letter thanking partners after a −$3.95M allocation. |
| Fun | all | 3 | Session A's founding years were absorbing: every hire and pitch mattered. B to D turned into watching partners leave whatever I did, and D ended on a disabled "Campaign over" button. |

## Overall

- **Would you start a new game tomorrow (0–10)?** 5. The founding years and the world's history pull me back. The partner exodus and the shrinking firm push me away.
- **The one thing to fix first:** partner retention. In B, C and D the firm bled partners whatever I did: every approach read "likely to go", counters kept 0 of 8, and under delegation the firm shrank to a handful of lawyers. This drowned out every other system the sessions were meant to test.
- **The one thing not to change:** Finance's "Explain" line (PEP = RPL × margin × leverage, with every factor shown) and Offices' rules panels. They teach the business without a manual.
- **Hours played (automated, including reading and exploration):** A about 4, B about 2, C about 2½ (including a first run I restarted), D about 1½.
- **Text mode:** templates (no API key).

## Sessions

### A: founding (seed 42, BigLaw spin-out, Standard; save `pt1-founding`), Jan 2005 to Jun 2008

- **First three moves, written before acting:** hire an associate, staff a matter, pitch for work.
- **Hiring:** recruiter searches for Corporate Associate 3 and others; interviews and references; offers. Taylor Young declined at the ask; Luis Martinez accepted and resigned (Apr 2005); Sofia Hall and later Jordan Stewart, Emily Wright and Morgan Rivera accepted.
- **Matters:** staffed Masco Governance advice by hand (Heather +40 h, 23% over budget, realisation 93.2%), then compared with default staffing on Sara Lee Public M&A (May 2007; see P-9).
- **Pitches:** Lear, Walgreen, FedEx and Omnicom lost; Masco panel won Jul 2005; Sara Lee won.
- **People:** read two Person screens: Sofia Hall (hired) and Justin Nelson (inherited).
- **Each December:** read Finance and Partnership. "2005: we billed $2.86M and kept $1.84M, but drew only $1.02M and nobody says where the rest went." "2006: fees doubled, and so did recruiting fees ($1.03M) for a summer class I never saw counted." "2007: $7.07M from seven lawyers, which can't be right."
- **Partnership decisions:** a lateral (Caleb Cook, Dec 2006; he left for Cravath in Dec 2007 at a fifth of his pay); a capital call ($610,000, Apr 2008; failed 1–1); a second lateral (Logan Phillips, Apr 2008).
- **Stop, Jun 2008:** 7 lawyers; 2007 revenue $7.07M, profit $4.54M; PEP last year $1.45M (trailing $2.03M); cash $1.92M.

### B: the 2008 crisis (`pt-2008`), Jun 2008 to Dec 2010

- **Prediction (Jun 2008):** suffer: Corporate, PE, Capital markets, Banking, Real estate; gain: Restructuring, Litigation, White collar. It was right on direction (Corporate $178M → $129M a month, PE $109M → $42M, Banking $63M → $21M, Real estate $67M → $29M, Restructuring $57M → $101M).
- **Capacity decision (Nov 2008, utilisation 53%):** there is no lay-off, hour-cut or class-deferral lever, so I carried the associates, set pay to Lag 95% and the January rate rise to 0%.
- **Counter-cyclical move:** lateral restructuring partner Nicole Lewis (book $4.45–6.1M, 7 clients; $1.5M, 1 year guaranteed); I also pitched Chrysler's panel with her.
- **Exodus:** 11 of 15 equity partners left in 2009; I countered 8, and all 8 left. 13 clients followed them.
- **Election:** in Dec 2009 a managing-partner election was "lost" with no warning. Votes: 2009 admitted Laura Rodriguez and Adam King; Jessica Miller and James Taylor failed twice.
- **Stop, Dec 2010 vs Jun 2008:** 38 lawyers vs 59; cash $10.8M vs $16.3M; PEP 2009 $687k (Partnership) vs $837k for 2007; trailing PEP $1.04M.
- **Key question:** 2008 felt real in the demand table and the exodus, not in the money. My choices hardly mattered.

### C: going abroad (`pt1-abroad2`, a pt-2008 copy), Jun 2008 to Dec 2017

- **London (Jan 2009):** team lift from Lovells. 3 clients after 4 months, first fees in month 7, 12-month profit positive at month 14. It peaked at $1.1M profit in 2010, then shrank to 1 lawyer by 2013.
- **Hong Kong (Jan 2011):** team lift from Mayer Brown JSM. Six clients in 3 months; $7.3M fees in its first year and $40.2M by 2017, with 1 lawyer. No PRC-law instruction could be tried (see N-5).
- **Dubai DIFC (Jan 2012):** team lift from Al Tamimi, International arbitration. 6 clients; profitable from mid-2013; $1.2M fees in 2017.
- **FX:** GBP $1.4197 in Jul 2016 (−8.9% on a year) and $1.3140 in Oct 2016 (−14.3%). It was invisible in PEP, because London was tiny.
- **Delegated (Jan 2014):** filled 9 seats; 6 areas automated (the executive committee was out of reach). Then a year at a time.
- **December 2017 verdict:**

| Office | Verdict | Lawyers | Clients | 12-month fees | 12-month profit |
|---|---|---|---|---|---|
| London | failure | 1 | 3 | $357k | −$238k |
| Hong Kong | absurd success | 1 | 7 | $40.2M | $33.5M |
| Dubai | modest | 2 | 6 | $1.2M | $467k |

  The firm had 8 people on the books, PEP $5.96M and realisation 264%.
- **The known weakness:** confirmed for London and Dubai (no growth past the first clients), reversed for Hong Kong.

### D: the modern era (`pt-2022`), Dec 2022 to the end

- **Technology:** Generative AI piloted in Jan 2023 and rolled out in Apr; training at 40 h; "Technology transaction" fixed-fee product launched. Adoption reached 84% by 2034. The product sold nothing.
- **Capital:** closed to a New York-only firm, and the screen says why.
- **Mergers:** no merger target would merge. A verein with Lopez Torres passed their partners (78%) and failed ours (4–14).
- **Risk:** the first policy was bought in the first month; no claims arose; regulatory criticals came twice.
- **Conversation:** a retention talk with Carlos Roberts (STRONG, STRONG, WARM; no outcome shown).
- **Trial week:** not possible: Trials was empty all campaign (case merit off).
- **Market:** the Big Four and ALSPs appear in Market news only; I didn't pursue them. Finance funding offered nothing.
- **Delegated (May 2023), then a year at a time.** A mid-2023 exodus (rivals offering $1.7–5.3M; every counter "likely to go") took the firm from 114 lawyers to 50 by 2025 and 6 by 2030.
- **January turns:** 3.2, 3.2, 2.9, 2.9, 2.5, 2.9, 2.5, 2.9, 2.5, 3.1, 3.1, 2.5 s (2023–2034).
- **Ending:** none. Continue turns into a disabled "Campaign over"; 5 people on the books; 2034 revenue $23.4M, PEP $4.74M, ranked 173 of 176 by revenue.

## Bug and friction log

Severity: Blocker (can't continue), Major (breaks a system or badly misleads), Minor (friction), Polish. Replay: the save, the month and the screen; every save is made by the command given in [Harness](#harness), and the session scripts reach each month with the same decisions. No Blockers: every session reached its stopping point.

### Screens and help (owner PT-M30c; full text in issue #70)

| ID | Sev. | Finding | Replay |
|---|---|---|---|
| A-1 | Major | What next never flags cash at $0.00, a critical matter "on the brink", or starved matters | pt1-founding May 2005, May 2007, Nov 2007; Overview |
| A-2 | Major | Summer programme count and cost never shown; 2006 recruiting fees $1,030,900 | pt1-founding Jan–Dec 2006; Recruitment, Finance |
| A-3 | Minor | Overview lacks lawyers, revenue, PEP, revolver | any; Overview |
| A-4 | Minor | Month 1 is empty ("Nothing needs you", "Nothing yet.") | pt1-founding Jan 2005; Overview, Inbox |
| A-5 | Minor | Energy unexplained; buttons don't show its cost | pt1-founding Feb 2005; Recruitment |
| A-6 | Minor | Ability scale (54–200) vs 1–20 attributes; strain and morale have no scale | any; People, Person |
| A-7 | Minor | Person screen lacks morale, pay, contract and matters | pt1-founding Aug 2007; people/3 |
| A-8 | Minor | Matter header "WIP" is cumulative, unlike Bills' unbilled WIP | pt1-founding Jun 2005, May 2007; matters/1, matters/4 |
| A-9 | Minor | Staffing refusal "person 40", "The engine refused that"; 222 h cap hidden | pt1-founding Nov 2007; matters/7 |
| A-10 | Minor | Pitch claims have no help; lost RFPs give no reason | pt1-founding Feb–Jul 2005; Market |
| A-11 | Minor | Counter acts in one click; its amount box has no visible label (see B-1) | pt1-founding Jul 2006; Partnership |
| A-12 | Minor | Call capital gives no feedback and doesn't say a vote follows | pt1-founding Apr 2008; Partnership |
| A-13 | Minor | Two profits disagree ("Undistributed profit" unexplained) | pt1-founding Dec 2006; Finance vs Partnership |
| A-14 | Minor | Covenant forecast unexplained | pt1-founding 2007; Finance |
| A-15 | Polish | Raw keys (corporate_ma, modified_lockstep, "Admission bp 5001") | any; Matters, Clients, Partnership |
| A-16 | Polish | No role column for summer associates | pt1-founding 2006; Recruitment |
| A-17 | Minor | Saves lists no save name | Main menu → Saves |
| A-18 | Polish | No seed field on New Game | Main menu → New game |
| A-19 | Minor | Introduce's select unlabeled; costs relationship (70 → 68) | pt1-founding Jan 2005; clients/714 |
| A-20 | Minor | Tutorial covers content; step 1 "Show me" goes nowhere; 6/6 vs checklist | pt1-founding Jan 2005–Jan 2006 |
| A-21 | Minor | Holiday answers MAJOR events itself | pt1-founding Mar 2006, Feb–May 2007 |
| A-22 | Polish | Inbox items stay NEW | any; Inbox |
| A-23 | Polish | Grammar and broken templates | pt1-founding May 2005, Oct 2005, Jan 2007 |
| A-24 | Minor | "Following the market (3.00%)" but the rate card moved +6.5% | pt1-founding Jan 2006; Org |
| B-1 | Major | Counter offers opaque: unlabeled amount, odds unchanged, 409 with no reason | pt-2008 Jan–Nov 2009; Partnership |
| B-2 | Major | MP election without warning; "You lost" while still MP; winner had resigned | pt-2008 Dec 2009; Partnership |
| B-3 | Major | Settlement offers don't say where to answer (only the matter's page) | pt-2008 Feb, Apr 2010; Inbox |
| B-4 | Major | Year-end allocation −$3.95M after a +$4.21M P&L; profit measures disagree | pt-2008 Jan 2009, Dec 2010; Inbox, Partnership, Finance |
| B-5 | Minor | Associates' approaches on Market, partners' on Partnership; Market rows lack status | pt-2008 Jan–Feb 2009 |
| B-6 | Minor | Risk: "$33.9k a year ($11.3k a lawyer)", "$235.7", stale reconciliation; +643% renewal unannounced | pt-2008 Dec 2008, Feb 2009; Risk |
| B-7 | Minor | "Practice need 0.00%" for every candidate; vote tallies 6 voters with 4 listed | pt-2008 Dec 2008–Dec 2010; Partnership |
| B-8 | Minor | Practices: $0 and "no hours" in a practice save; badge cut to "P.."; table clipped | pt-2008 Jun 2008; Practices |
| B-9 | Polish | "2009 to date" in January 2010 | pt-2008 Jan 2010; Finance |
| B-10 | Polish | Year-end letter thanks partners after a loss | pt-2008 Jan 2009; Inbox |
| B-11 | Minor | Lehman month: "For once nothing is on fire", "Quiet month"; "cut its rates 0%" | pt-2008 Sep 2008; Inbox, Overview, Market |
| B-12 | Polish | Delaware Chancery trial offers a jury consultant | pt-2008 Sep 2009; Inbox |
| B-13 | Polish | Raw "corporate_ma" on Clients; "Clinic Director"; "1 of their clients are" | pt-2008 Jul–Sep 2008 |
| C-1 | Major | Delegation maze: stage 3 unexplained; Give and Appoint need hidden picks; empty owner lists | pt1-abroad2 Jan 2014; Automation, Org |
| C-2 | Major | Opening an office is one unconfirmed click; no cost or people preview; Presence select vanishes | pt1-abroad2 Jan 2009, Jan 2012; Offices |
| C-3 | Major | No warning as the firm shrinks under delegation (New York 57 → 4) | pt1-abroad2 2014–2017; Overview |
| C-4 | Minor | A PRC-law matter can't be tried; refusals only as a monthly Inbox line | pt1-abroad2 2011; Offices, Inbox |
| C-5 | Minor | Inbox keeps only 200 items | pt1-abroad2 2016; Inbox |
| C-6 | Polish | Milestone ids in Org's help text ("PT-M11", "PT-M15") | any stage-2 save; Org |
| C-7 | Polish | Client name repeated in news and titles | pt1-abroad2 Nov 2017; Overview |
| C-8 | Minor | Office MP candidates don't say which office they sit in | pt1-abroad2 Jan 2014; Org, Offices |
| D-1 | Major | No ending: a disabled "Campaign over" and a live What next | pt-2022 Jan 2035; Overview |
| D-2 | Major | Mergers: "Possible" contradicts the form; terms unseen; "1–18 of 18" forecast | pt-2022 Jan–Apr 2023; Mergers |
| D-3 | Major | Automation Give reverts silently (8 of 12); ExCo seats offer Appoint that is refused | pt-2022 May 2023; Automation, Org |
| D-4 | Minor | Fixed-fee product: two units for price; "taking it 100%", 0 matters | pt-2022 Jan 2023–2034; Technology |
| D-5 | Minor | Conversation: no amounts; no outcome shown | pt-2022 Jan 2023; Conversations |
| D-6 | Minor | Risk: "No policy yet" at start; Cooperate on a dismissed case; reconciliation gap | pt-2022 Jan 2023; Risk |
| D-7 | Minor | Partnership vs History profit and PEP disagree; leverage 16.6× | pt-2022 Dec 2023, Dec 2024 |
| D-8 | Minor | Trials empty all campaign while settlement offers stop the Holiday | pt-2022 2023–2034; Trials |
| D-9 | Polish | Diligence "book of 0 clients"; ability 94–200 | pt-2022 Jan–Mar 2023; Mergers |

### Balance and engine behaviour (owner PT-M30b)

| ID | Sev. | Finding | Replay |
|---|---|---|---|
| P-1 | Major | Partners leave whatever you do: rivals offer 20–30% of a partner's pay and win (Caleb Cook: $268k vs $1.35M); every approach "likely to go"; counters kept 0 of 8 (B) and none in D's 2023 wave ($1.7–5.3M offers) | pt1-founding Nov–Dec 2007; pt-2008 Jan–Nov 2009; pt-2022 Jun–Aug 2023; Partnership |
| P-2 | Major | Under delegation the firm withers: New York 57 → 4 lawyers by 2017 (C), 114 → 6 by 2030 (D); hiring is either not automatable (C: no owner) or doesn't replace leavers (D) | pt1-abroad2 2014–2017; pt-2022 2023–2030; Offices, History |
| P-3 | Major | One Hong Kong lawyer bills $40.2M a year (profit $33.5M); firm realisation 264.28%, RPL $4.96M | pt1-abroad2 2015–2017; Offices, Partnership |
| P-4 | Major | pt-2008 economics: 2007 fees $3.28M for 60 lawyers; 11 equity partners projected $9,582; Jan 2009 allocation −$3.95M with all current accounts negative (−$12.9M) | pt-2008 Jun 2008, Jan 2009; Finance, Partnership |
| P-5 | Major | The crisis doesn't reach the money: 2009 fees $26.9M and profit $4.4M beat 2008's $19.8M and $4.2M | pt-2008 Jan 2010; Finance |
| P-6 | Major | Default staffing on a critical, overdue matter drops the most familiar people and sets the lead to 1 h; new matters default to 1 h when people are busy | pt1-founding May 2007, Nov 2007; matters/4, 7, 8 |
| P-7 | Major | Engine bug: Luis Martinez accepted an offer and resigned in the same month, left in May, and the $31,000 fee was still charged | pt1-founding Apr 2005; Inbox ids 31 and 39 |
| P-8 | Minor | Engine bug: JPMorgan Chase "follows Caleb Cook" after he had resigned | pt1-founding Dec 2007; Inbox |
| P-9 | Minor | "LIKELY" offers declined 3 of 6 | pt1-founding Mar 2005, Sep 2005, Aug 2006, Jan 2007; Recruitment |
| P-10 | Minor | Associates resign without any warning sign (Heather Jul 2005, Jordan Mar 2008) | pt1-founding; People |
| P-11 | Minor | Insurance premiums jump +52%, +43%, +75%, and +643% (pt-2008 Feb 2009) | pt1-founding Jan 2006–2008; pt-2008 Feb 2009; Risk |
| P-12 | Minor | Revenue per lawyer $7.07M with 7.3 lawyers (2007) | pt1-founding Dec 2007; Finance |
| P-13 | Minor | Partners' strain always 0; Masco Governance advice realisation 149.9% | pt1-founding 2007; People, Matters |
| P-14 | Minor | The restructuring lateral billed $30–60k a month in a $77–124M restructuring market | pt-2008 Apr 2009–Jan 2010; Practices |
| P-15 | Minor | London never passed its first 3 clients in nine years; Dubai stalled at 6 (the known weakness) | pt1-abroad2 2009–2017; Offices |
| P-16 | Minor | GBP reaches the referendum fall by Oct 2016, not Jul | pt1-abroad2 Jul, Oct 2016; Finance |
| P-17 | Minor | The fixed-fee product sold nothing in twelve years | pt-2022 2023–2034; Technology |
| P-18 | Minor | No merger target would merge in 2023 | pt-2022 Jan 2023; Mergers |
| P-19 | Minor | Identical events repeat yearly (systems questionnaire, vendor, the Justin Nelson arc); "A new face at Sara Lee: Carlos Stewart" three times | pt1-founding Jun 2005–2007 |
| P-20 | Minor | The Practices screen credits a reputation change equally to all 20 practices, practised or not | pt-2008 Jun 2008; Practices |

### New design items (no milestone yet)

| ID | Sev. | Finding |
|---|---|---|
| N-1 | Major | The player has no capacity levers in a downturn: no lay-off, hour cut or class deferral (rivals lay off; the pack expects the choice) |
| N-2 | Major | No crisis news: Lehman, the credit crunch and Brexit never appear as headlines or events; the world's history is otherwise rich |
| N-3 | Major | The executive committee and stage 3 are the only route to full delegation, and C's firm never reached it in nine years; Knowledge and AI can never be delegated |
| N-4 | Minor | No December pay decision: the year's pay is the agreement's formula, while the pack asks the player to "set pay" |
| N-5 | Minor | No way to take or pitch work by governing law, so jurisdiction rules (PRC, DIFC onshore advocates) can't be exercised by the player |
| N-6 | Minor | With case merit off by default, Trials is empty and a "trial week" can't be played, though cases "go to trial" in events |
| N-7 | Minor | Settlement offers stop the Holiday every few months; a standing settlement policy (or delegating it) would help pacing |

## The ten worst confusions

1. **Partners leave whatever you do (P-1, B-1).** The Counter has a bare "100,000" box, the row stays "likely to go", and they go anyway. I couldn't tell what would keep anyone.
2. **Two profits (A-13, B-4, D-7).** Finance, Partnership, the Inbox's allocation and History each give a different "profit" or "PEP", and Jan 2009 allocated −$3.95M after a +$4.21M year.
3. **Delegation (C-1, D-3, N-3).** "Opens at stage 3", "fill the chief HR officer seat", Give buttons that do nothing until a select is picked, and areas that quietly revert.
4. **"You lost the election" while still managing partner (B-2).**
5. **Default staffing (P-6).** On the matter that most needed them, it took the experienced team off and left the lead at 1 hour.
6. **Cash at $0.00 with "Nothing needs you" (A-1).** The revolver drew itself, visible only on Finance's balance sheet.
7. **Where to answer a settlement offer (B-3).** The Holiday stops for it, and the Inbox item has no link.
8. **Ability 54–200 next to attributes of 1–20 (A-6).** Morale and strain with no scale, and a Person screen without morale or pay (A-7).
9. **Mergers' "Possible" column (D-2).** It says "merger or verein", and the form says "it does not merge".
10. **The empty first month (A-4, A-20).** "Nothing needs you" beside a tutorial with six steps, and a "Show me" that shows nothing.

## Screenshots: Majors

Each Major's screen at the month given. Screenshots come from the harness runs (`screens/<session>/`), named by step.

| ID | What it shows | Screenshots |
|---|---|---|
| A-1 | What next silent at cash $0.00 and a critical matter on the brink | [A/25-overview-cash-zero.jpg](screens/A/25-overview-cash-zero.jpg), [A/66-overview-may-2007.jpg](screens/A/66-overview-may-2007.jpg) |
| A-2 | Summer class never counted; recruiting fees $1.03M | [A/47-summer-associates.jpg](screens/A/47-summer-associates.jpg), [A/59-finance-dec-2006.jpg](screens/A/59-finance-dec-2006.jpg) |
| B-1 | Counter: unlabeled amount, still "likely to go" | [B/33-partnership-mar-2009.jpg](screens/B/33-partnership-mar-2009.jpg) |
| B-2 | "You lost the election" while still MP | [B/38-december-2009-election.jpg](screens/B/38-december-2009-election.jpg) |
| B-3 | Settlement offers with no link | [B/43-inbox-jun-2010.jpg](screens/B/43-inbox-jun-2010.jpg) |
| B-4 | Allocation −$3.95M after a +$4.21M year | [B/22-partnership-jan-2009.jpg](screens/B/22-partnership-jan-2009.jpg), [B/25-finance-jan-2009.jpg](screens/B/25-finance-jan-2009.jpg) |
| C-1 | Automation: "can't automate yet", stage 3 | [C/14-automation-jan-2014.jpg](screens/C/14-automation-jan-2014.jpg) |
| C-2 | Open an office: no preview, one click | [C/03-open-london.jpg](screens/C/03-open-london.jpg) |
| C-3 | The firm at 8 people with no warning | [C/24-overview-dec-2017.jpg](screens/C/24-overview-dec-2017.jpg) |
| D-1 | The end: "Campaign over" | [D/57-the-ending.jpg](screens/D/57-the-ending.jpg) |
| D-2 | Mergers: "merger or verein" vs "it does not merge" | [D/07-mergers-approach.jpg](screens/D/07-mergers-approach.jpg) |
| D-3 | Automation before Give (result in the journal) | [D/20-automation-give.jpg](screens/D/20-automation-give.jpg) |
| P-1 | Partners leave after counters | [A/75-counter-for-caleb.jpg](screens/A/75-counter-for-caleb.jpg), [B/33-partnership-mar-2009.jpg](screens/B/33-partnership-mar-2009.jpg) |
| P-2 | The firm withers under delegation | [C/22-judge-offices-dec-2017.jpg](screens/C/22-judge-offices-dec-2017.jpg), [D/58-history-at-the-end.jpg](screens/D/58-history-at-the-end.jpg) |
| P-3 | One Hong Kong lawyer, $40.2M; realisation 264% | [C/22-judge-offices-dec-2017.jpg](screens/C/22-judge-offices-dec-2017.jpg), [C/23-partnership-dec-2017.jpg](screens/C/23-partnership-dec-2017.jpg) |
| P-4 | pt-2008: 2007 fees $3.28M for 60 lawyers | [B/03-jun-2008-finance.jpg](screens/B/03-jun-2008-finance.jpg), [B/04-jun-2008-partnership.jpg](screens/B/04-jun-2008-partnership.jpg) |
| P-5 | 2009 the best year | [B/41-finance-jan-2010.jpg](screens/B/41-finance-jan-2010.jpg) |
| P-6 | Default staffing strips the critical deal | [A/67-default-staffing-on-the-deal.jpg](screens/A/67-default-staffing-on-the-deal.jpg), [A/68-restaff-the-deal.jpg](screens/A/68-restaff-the-deal.jpg) |
| P-7 | Luis Martinez accepts and resigns | [A/23-inbox-may-2005.jpg](screens/A/23-inbox-may-2005.jpg), [A/24-luis-person-screen.jpg](screens/A/24-luis-person-screen.jpg) |
| N-1 | No capacity lever at 53% utilisation | [B/13-overview-nov-2008.jpg](screens/B/13-overview-nov-2008.jpg) |
| N-2 | The Lehman month: "nothing is on fire" | [B/09-inbox-sep-2008.jpg](screens/B/09-inbox-sep-2008.jpg) |
| N-3 | Stage 3 out of reach | [C/14-automation-jan-2014.jpg](screens/C/14-automation-jan-2014.jpg) |

## Fix lists by owner

### PT-M30c (screens and help): issue #70

One line each; the issue's comments carry the replay and detail.

- A-1: make What next flag cash at or near $0 and a drawn revolver, critical or overdue matters, and matters planned at under 10 hours.
- A-2: show the summer class's size, pay and total cost when the search opens and on Finance.
- A-3: add lawyers, last year's revenue and PEP, and the revolver to Overview.
- A-4: give month 1 a starting Inbox (the opening RFPs) and a What next that matches the tutorial.
- A-5: show each action's energy cost on its button and explain energy where it's first spent.
- A-6: show ability on the 1–20 scale, or label its scale, and give strain and morale a scale.
- A-7: add morale, pay, contract and current matters to the Person screen.
- A-8: label the matter header's WIP as "work to date" or show unbilled WIP.
- A-9: word staffing refusals with names and show the 222 h cap before submitting.
- A-10: explain each pitch claim and give a reason for each lost RFP.
- A-11 and B-1: label the counter's amount and guarantee, show the stay odds before and after, and show a refused counter's reason.
- A-12: say that Call capital needs a vote and when it is counted, and confirm the call.
- A-13, B-4 and D-7: name and reconcile the profit measures across Finance, Partnership, History and the allocation letter.
- A-14: explain the covenant forecast's inputs.
- A-15 and B-13: replace raw keys with labels everywhere (practices, agreement terms, basis points).
- A-16: add a role or practice column for summer associates.
- A-17: show the save's name on Saves.
- A-18: add a seed field on New Game.
- A-19: label Introduce's select and say what an introduction costs.
- A-20: keep the tutorial off the content, make step 1 "Show me" point somewhere, and tick the checklist with the tutorial.
- A-21: ask before the Holiday answers a MAJOR event, or say which answer it chose.
- A-22: mark Inbox items read when seen.
- A-23: fix the broken templates and grammar listed.
- A-24: make Org's "Following the market" figure match the rate card.
- B-2: flag the MP election a month ahead and make the result and its choice consistent with the MP shown.
- B-3: link settlement offers to the matter's panel from the Inbox and the Holiday stop.
- B-5: put all approaches on one screen, with status and odds on Market's rows.
- B-6: fix Risk's per-lawyer premium and money format, show the latest reconciliation, and announce renewals.
- B-7: show real practice need in the December vote and the voter count.
- B-8: show practice history in practice saves, widen the badge and fit the table.
- B-9: label last year's P&L by year in January.
- B-10: vary the year-end letter with the year's result.
- B-11: make the "quiet month" templates check the market and drop "0%" rate news.
- B-12: drop the jury option for bench courts.
- C-1: show the route to stage 3, say why an owner list is empty, and label the pick-then-Give and pick-then-Appoint steps.
- C-2: preview an office's lift cost, people, lease and fit-out, confirm before signing, and show a single presence as text.
- C-3: flag a falling headcount, and any area nobody runs, in What next.
- C-4: show refused instructions on the office's row and where PRC work is refused.
- C-5: keep the Inbox's full history or page it.
- C-6: remove milestone ids from help text.
- C-7: don't repeat the client's name in matter titles and news.
- C-8: show each office-MP candidate's office.
- D-1: add an ending screen (verdict, career summary, rank) and clear What next when the campaign is over.
- D-2: make "Possible" use the form's test, show terms before the vote, and narrow the forecast.
- D-3: report why a Give didn't hold, and remove Appoint from elected seats.
- D-4: use one unit for product price and explain take-up.
- D-5: ask the amounts in a conversation and show its outcome.
- D-6: show the opening insurance policy, hide Cooperate on dismissed cases, and fill the reconciliation history.
- D-8: hide or explain Trials when case merit is off.
- D-9: say whose book "book of 0 clients" means.

### PT-M30b (balance and engine)

- P-1: make partner approaches scale with the partner's pay and the firm's PEP, and let a fair counter usually keep them.
- P-2: make automated hiring replace leavers and keep the firm near its size; never leave hiring unowned without a warning.
- P-3: cap an office's billable revenue by its lawyers' hours (one lawyer can't bill $40M), and bound realisation.
- P-4: seed pt-2008 with last year's history and partner capital consistent with a 60-lawyer firm, so 2007 fees, projections and the 2008 allocation make sense.
- P-5: make the 2008–09 downturn reach fees and collections (pro-cyclical practices' hours, not only demand), so 2009 is worse than 2007.
- P-6: make default staffing keep familiar people on an overdue matter and never plan a lead at 1 h.
- P-7: fix the bug that lets an accepted hire resign in the same month, and refund or skip the fee.
- P-8: stop clients following a partner who has already left.
- P-9: calibrate "LIKELY" to the acceptance rate.
- P-10: give associates' resignations a visible warning (morale, an approach).
- P-11: smooth insurance renewals, and announce large rises ahead.
- P-12: check revenue per lawyer in pt1-founding's first years.
- P-13: give partners strain, and bound realisation at plausible levels.
- P-14: let a restructuring lateral's book follow them in a downturn.
- P-15: let offices abroad win their city's speciality work as they grow.
- P-16: use the month-end GBP rate so June 2016's fall shows in July.
- P-17: let fixed-fee products attract matters, or show why they don't.
- P-18: make mid-size merger targets willing in some years.
- P-19: vary or space recurring events, and keep client contacts continuous.
- P-20: credit reputation events to the practices concerned.

### New design items

- N-1: add capacity levers (lay off, cut hours, defer the incoming class) with their costs to morale and reputation.
- N-2: add dated crisis and policy headlines (Lehman, the credit crunch, the referendum) to news and events.
- N-3: give firms a reachable path to stage 3, and let Knowledge and AI be delegated.
- N-4: decide whether the player sets pay each December, as the pack assumes.
- N-5: let the player take or pitch work by governing law, so jurisdiction rules can be met.
- N-6: decide what the "trial week" means while case merit is off by default.
- N-7: add a settlement policy (or delegate it) so offers don't stop every Holiday.

## Deviations from the pack

- **Session A:** the save was made with `ptk new-game --seed 42 --tutorial`, because New Game has no seed field (A-18).
- **Session B:** the pt-2008 practice save was used as given, and some approaches (Adam Thompson, Grace Rivera, May 2009) expired while my Holiday loop was running three months at a time.
- **Session C:** my first run (`pt1-abroad`) overshot from Jan 2010 to Oct 2014 because of a bug in my Holiday loop, so I restarted on a fresh copy, `pt1-abroad2`. The fresh copy matched the first run month by month to Jan 2011. Between decisions the loop answered critical events with A and countered every approach, because C is about offices. "Delegate to the executive committee" couldn't be done (stage 2); I delegated what Automation allowed. The PRC-law matter couldn't be tried (N-5).
- **Session D:**
  - "Convert London to an ABS" couldn't be tried (no London office in pt-2022); I read why on Capital.
  - No merger was possible, so I ran a verein.
  - No malpractice claim arose to test.
  - The trial week couldn't be played (case merit off).
  - Between decisions the loop answered criticals with A and countered approaches.

## Harness

One Playwright script per session, in `harness/`:

| File | What it does |
|---|---|
| `lib.mjs` | Helpers. `session()` runs a list of `step()`s: each step writes what the screen said to `screens/<S>/journal.md`, takes a screenshot `<nn>-<step>.jpg`, acts through the UI, and logs the result. |
| `sessionA.mjs` | `ptk new-game --seed 42 --tutorial`, then Session A's decisions. |
| `sessionB.mjs` | `ptk practice-save pt-2008`, then Session B. |
| `sessionC.mjs` | `ptk practice-save pt-2008` (a copy), then Session C. |
| `sessionD.mjs` | `ptk practice-save pt-2022`, then Session D. |
| `look.mjs` | The exploration tool I read screens with while playing: `node look.mjs <path> [--do steps.mjs] [--js code] [--sel selector] [--shot S/name]`. |

To replay (from the repository root):

1. Start the API on an empty save folder: `PTK_SAVE_DIR=<dir> uv run uvicorn ptk.api.app:app --port 8001`, from `backend/`.
2. Start the front end: `PTK_API_URL=http://127.0.0.1:8001 pnpm dev --port 5174`, from `frontend/`.
3. Run the sessions: `PTK_SAVE_DIR=<dir> PT_WEB=http://localhost:5174 node docs/playtest/harness/sessionA.mjs` (then B, C and D).

In a cloud session, add `PLAYWRIGHT_CHROMIUM_PATH=/opt/pw-browsers/chromium`. The scripts answer events by their title and journal any that don't come up, so a run that drifts still reaches its stopping point. The engine is deterministic: the same clicks give the same game, as the restarted Session C showed. Nothing here runs in CI.

### The committed run

`screens/A` to `screens/D` hold one run of the four scripts on a fresh API and save folder (19.5 MB of screenshots, cut to the top 2,400 pixels of each page and 1,000 pixels wide, plus each session's `journal.md` with the full text of every screen):

| Session | Steps | Matches the played game? |
|---|---|---|
| A | 94 | Exactly: Jun 2008 cash $1,922,909.86, as played. |
| B | 48 | Close: Dec 2010 with 39 people (played: 38). Three counter clicks timed out (steps 23, 29 and 33, journaled), and the loop countered the May 2009 approaches I had let lapse. |
| C | 22 | Close: Hong Kong in Dec 2017 with 1 lawyer and $40.3M in fees (played: $40.2M); New York 4 lawyers. |
| D | 59 | Close: 2023 revenue $126,275,111 as played; the verein failed 4–14; 2034 ranked 173 of 176; January turns 2.4–4.4 s. Inbox "answer all" steps timed out on a disabled choice (steps 5, 11, 13 and 15, journaled); those events were answered at Continue. |

Events the scripts answer by title are journaled "not found" when the Inbox doesn't offer them as a choice at that step (several in Session B, where Continue from Overview had already settled them). The decisions that matter, from the lateral to the votes, all ran.
