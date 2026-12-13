# Case merit, settlement and trials: research dossier (PT-M30a sub-task 1)

**Status:** compiled 2026-12-12 for PT-M30a (hidden merit, settlement, funders screening merit, trial weeks; new ADR PT-0032; T26's proposed band). This is research only. Data files will cite this file by part and section (for example "A s3" or "C s2"). It adds to `docs/research/litigation-finance.md` (T24) and does not replace it.

**Tags:**
- **[S]**: seen in the cited source this session.
- **[S, excerpt]**: seen only in a search engine's excerpt or summary; the page itself was blocked or not fetched.
- **[D]**: derived from sourced figures, with the arithmetic shown.
- **[A]**: assumed, with the basis given.
- "not found" (n/f) means searched for without success. It never means zero.

**Source numbers are per part:** "[12]" in Part B is Part B's source 12.

**ADR PT-0013:**
- Judges appear only as courts and as aggregate court statistics. Nothing here attributes a ruling, a tendency or a side to any judge.
- Funders and law firms appear as firm-level facts only. No individual is named in connection with any claim, loss or misconduct.
- Academic authors appear only as citations.

**Read this first: known weaknesses.**
- **The 89-94% funded-success figure is from excerpts.** It is an Australian figure (Menzies Research Centre via IMF Bentham, 2019; `litigation-finance.md` A s2.4).
- **Firm-level funded-success records are wider: 75-95% by count.**
  - Omni Bridgeway reports a legal and financial success rate above 75% over its record. Of its 822 completed investments, 179 were losses (22% by count [D]).
  - Burford's single-case complete losses were 19% of concluded cases, dollar-weighted (2017).
  - LCM reported 4.6% loss-making completions by FY21 [S, excerpt], then lost 7 of its 8 concluded investments in FY26 (C s3).
  - T26's funded row below therefore proposes 75-94%, not 89-94% alone. The product manager decides.
- **Settlement by named litigation stage** (after discovery, after an expert report, on the courthouse steps) was found only for US securities class actions (Cornerstone, D s2) and English Commercial Court trials listed (B s2).
- **How much each stage narrows a lawyer's estimate of merit** was not found as a measured quantity. Part D gives what does exist:
  - funders' revaluation factors at court events;
  - lawyers' calibration a few months before trial;
  - parties' decision errors against settlement offers.
  - The narrowing schedule is therefore [A].
- **Rates for some trial and motion steps were not found:** judgment as a matter of law (Rule 50) grant rates, motion in limine rates, witnesses per trial day, and English summary judgment (CPR 24) frequency.
- **US trial-length counts include short hearings.** Federal "trials" in Table T-2 include one-day bench proceedings, so the median is 1 day. The state-court jury average (almost 4 days) and the English Commercial Court average (7-9 days) are the better guides to a commercial trial (E s1).
- **Cross-sectional ratios.** England and Wales's "trials per claim" figures divide the same period's counts. They do not follow a cohort of claims.

## Summary: candidate bands for T26 (for the product manager's approval; not yet used for tuning)

T26 is "settlement and trial win rates by stage sit in the dossier's bands". The game's named cases are large commercial matters handled by large firms: commercial and securities litigation, patents, employment, enforcement defence and international arbitration (`backend/data/practices.yaml`). The bands are read for that mix.

| Row | Measure (over the player's contested cases, seeds 1-40) | Proposed band | Tag | Where |
| --- | --- | --- | --- | --- |
| T26.trial | Court cases ending in a trial verdict | 2-6% | [S]/[D] | A s1, B s2 |
| T26.award | Arbitrations ending in a contested final award | 40-60% | [D] | B s5 |
| T26.settled | Court cases ending in settlement (or a withdrawal by agreement) | 60-80% | [S]/[D] | A s2, B s2-s3 |
| T26.dispositive | Court cases ended by a dispositive ruling before trial (dismissal or summary judgment) | 5-20% (securities class actions 40-57%) | [S]/[D]/[A] | A s2, A s4, A s6 |
| T26.sj | Court cases ended by summary judgment | 3-8% | [S] | A s4 |
| T26.win | Claimant's win rate at trial, all case types | 50-70% (contract 60-70%; patent owner at trial 62-76%) | [S] | A s3, B s4 |
| T26.time | Months from filing to a trial's start (US courts) | 20-36 | [S] | A s5, B s1-s2 |
| T26.length | A commercial trial's length | 3-10 court days; at least 80% within two weeks | [S] | E s1 |
| T26.offer_error | Cases tried after a rejected offer in which the claimant did no better than the offer | 50-70% | [S] | D s3 |
| T26.funded | Funded cases ending in a recovery (won or settled with a payment), by count | 75-94% | [S]/[S, excerpt] | C s3 |
| T26.accept | A funder's acceptance rate on cases put to it | 2-10% (3-5% typical) | [S] | C s1 |

**Notes on the bands:**
1. **T26.trial and T26.settled are court cases only.** Arbitration ends in an award far more often: about half of ICC closures (B s5). The game should read the two forums separately.
2. **T26.win is the claimant's rate.** Where the firm defends, its own win rate is one minus the claimant's.
3. **T26.offer_error tests the settlement mechanic's beliefs, not its frequency.** If players and clients misjudge cases the way real parties do, claimants who reject offers and go to trial mostly do no better.
4. **The bands are deliberately wide.** They pool several sources across case types, and only the funded row (T26.funded) is tied to an existing target (T24).

---

## Part A: How US civil cases end

### 1. How far federal civil cases go (US Courts, Table C-4, fiscal years to 30 September)

Stage shares are [D]: the table's counts divided by its total. "Trial" is the table's own "percent reaching trial" [S].

| Category | Year | Cases ended | No court action | Before (pre)trial | During/after pretrial | Trial | Jury share of trials |
|---|---|---|---|---|---|---|---|
| All civil | FY2005 | 270,973 | 23.1% | 67.6% | 7.9% | **1.4%** (3,899) | 67% |
| All civil | FY2019 | 311,520 | 18.5% | 70.4% | 10.3% | **0.7%** (2,228) | 70% |
| All civil | FY2024 | 396,486 | 19.4% | 74.3% | 5.8% | **0.5%** (1,815) | 69% |
| Patent | FY2005 | 2,692 | 32.9% | 50.7% | 12.5% | **3.9%** | 70% |
| Patent | FY2019 | 3,362 | n/f | n/f | n/f | **1.9%** | n/f |
| Patent | FY2024 | 3,171 | 34.9% | 55.3% | 7.7% | **2.2%** | 91% |
| Patent, ANDA (drug patents) | FY2024 | 276 | 10.9% | 54.0% | 27.2% | **8.0%** | 0% (all bench) |
| Other contract (diversity) | FY2005 | 12,548 | 29.5% | 53.5% | 13.9% | **3.0%** | 60% |
| Other contract (diversity) | FY2024 | 10,704 | 21.5% | 61.2% | 15.3% | **1.9%** | 49% |
| Antitrust | FY2005 / FY2024 | 707 / 518 | 28.7 / 39.4% | 61.1 / 50.2% | 8.5 / 8.1% | **1.7 / 2.3%** | 75 / 83% |
| Trademark | FY2005 / FY2024 | 3,605 / 3,427 | 38.0 / 23.3% | 50.4 / 66.0% | 10.2 / 9.2% | **1.4 / 1.5%** | 49 / 60% |
| Copyright | FY2005 / FY2024 | 4,494 / 6,737 | 39.3 / 45.6% | 53.3 / 50.4% | 6.4 / 3.7% | **0.9 / 0.3%** | 66 / 90% |

- **The FY2024 total includes a mass-tort docket.** 161,623 diversity "other personal injury" cases swell it. Without them the trial share is (1,815 − 116) / (396,486 − 161,623) = **0.72%** [D] [1].
- **The long-run trend:** 11.5% of federal civil cases were resolved by trial in 1962, against 1.8% in 2002 (Galanter, "The Vanishing Trial", as cited) [S, excerpt] [19].
- **State courts in 2005:** trials were just under 3% of general civil dispositions: real property 5%, tort 3%, contract 2% [S] [7].
- **Federal torts in 2002-03:** 1,647 trials out of 98,786 terminations, about 2% (1.67% [D]), against about 10% in 1985 [S] [9].
- **For the game:** the named commercial mix (contract, patent, antitrust) reaches trial in roughly **2-4%** of federal cases, and drug-patent cases in about 8% [D]. Large commercial cases are at the upper end. T26.trial proposes 2-6%, with B s2's English Commercial Court reading.

### 2. Settlement rates

- **Overall rate:** 66.9% of cases settled across two federal districts in 2001-02: 71.6% in E.D. Pa. and 57.8% in N.D. Ga. "No reasonable estimate" supports a rate above 90% (Eisenberg & Lanvers 2009, about 3,300 cases) [S, excerpt] [6].
- **By case type:** tort settles most, then contract, then employment discrimination, then constitutional tort. The range runs from 87.2% (tort, E.D. Pa.) to 27.3% (constitutional tort, N.D. Ga.) [S, excerpt] [6]. A contract-only rate was not found; the paper's PDF returned 403.
- **Securities class actions (core federal filings 1997-2018):**
  - 49% settled, 43% dismissed, under 1% remanded and 7% continuing. Under 1% reached a trial verdict.
  - Cohort dismissal rates ran from 42% (2014) to 57% (2013) [S] [14].
  - Resolutions in 2024: 124 dismissed and 93 settled, which is 57% dismissed and 43% settled [S, excerpt; D] [15].
- **Merger-related securities filings** settle at a rate 28 percentage points below core filings [S] [14].

### 3. Claimants' win rates at trial

**State courts, 2005 (BJS Civil Justice Survey)** [S] [7][8]:

| Measure | Claimant (plaintiff) win rate |
|---|---|
| All general civil trials | 56% |
| Tort | 52% |
| Contract | 66% |
| Bench / jury (all civil) | 68% / about 54% |
| Contract: bench / jury | 69% / 62% |
| Business against business (contract), 1,991 trials | 65.8% |
| Seller plaintiff | 75% |
| Medical malpractice | 23% |
| Product liability (not asbestos) | 20% |

**Federal tort trials, 2002-03:** claimants won 48% overall: 54% of bench trials and 46% of jury trials [S] [9].

**Patents (PwC 2018, fiscal years 1998-2017; read from chart labels)** [S] [11]:

| Period | Patent owner success, bench | Patent owner success, jury |
|---|---|---|
| 1998-2002 | 43% | 73% |
| 2003-07 | 51% | 76% |
| 2008-12 | 57% | 76% |
| 2013-17 | 52% | 74% |

- **Any decision:** patent owners succeeded in 37% (practising entities) and 25% (non-practising entities) [S] [11].
- **At trial:** 66% (practising) and 62% (non-practising) [S] [11].
- **Median damages, 2013-17:** $10.2m for jury awards, $1.9m for bench awards [S, excerpt] [11].

**Securities class actions:** a trial verdict is rare. It came in under 1% of 1997-2018 filings [S] [14].

### 4. Summary judgment (Federal Judicial Center)

**FY2006** (139,247 cases, excluding prisoner, Social Security, asbestos and bankruptcy cases; 45,827 motions) [S] [16]:

| Measure | All cases | Contract | Tort | Employment discrimination |
|---|---|---|---|---|
| Cases with at least one motion | 16.8% (23,332 / 139,247) [D] | 15-19% | 10-13% | 35-37% |
| Motions decided, granted in whole or part | 63.5% (11,966 / 18,831) [D] | 55-59% | 56-61% | 74-77% |
| Cases with a motion granted in whole or part | 6.6% (9,196 / 139,247) [D] | 6-7% | n/f | 16-20% |
| Cases ended by summary judgment (sample) | 4-5% | 3-4% | 1-3% | 11-15% |
| Median weeks from filing to a ruling | 15-23 | 14-22 | n/f | n/f |

- **Motions never ruled on:** 50-62% of motions had no ruling, usually because the case ended first [S] [16].
- **The 1975-2000 trend (six districts)** [S] [17]:
  - Cases with a motion granted in whole or part rose from 6% to 12%.
  - Cases ended by summary judgment rose from 3.7% to 7.8%.
  - Of the motions courts acted on, grants per denial were 1.42 in contract cases and 2.59 in civil rights cases.

### 5. Time to trial and to disposition

**Median months from filing to trial, federal civil cases** (12 months to June; national caseload profile) [S] [4]:

| 2007 | 2008 | 2009 | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 24.5 | 25.6 | 25.6 | 25.4 | 24.7 | 25.3 | 25.7 | 26.8 | 26.5 | 27.1 | 26.6 | 26.9 | 27.2 | 28.4 | 28.3 | 33.8 | 35.7 | 35.0 |

- **To disposition, all federal civil cases (median months):** 8.7 (2007), 6.8 (2012), 7.8 (2018), 8.1 (2024) [S] [4].
- **FY2024 (Table T-3):** 34.7 months from filing to the start of trial: 36.2 for jury trials and 29.0 for bench trials [S] [3].
- **FY2024 (Table C-5):** median 13.7 months to disposition. That is 8.3 months for cases with no court action and 31.6 months for cases ended during trial [S] [2].
- **State courts, 2005:** 26 months from filing to verdict for jury trials and 20 for bench trials. Contract cases took 23 and 17 months to final disposition [S] [7][8].
- **Patents:**
  - Median time to trial was about 2.4 years in 2005-2014 (PwC 2015) and had not increased by 2018 [S] [11][12].
  - Median 1,031 days for 2021-23 cases, and 844 days for drug-patent cases (Lex Machina 2024) [S, excerpt] [13].
  - By district: E.D. Va. 1.0 year and D. Del. 2.0 years (2015) [S] [12].
- **2020's slowdown:** it shows in 2022-2024's 33.8-35.7 months. `macro_history.yaml`'s dated court slowdown already lengthens open cases.

### 6. Motions to dismiss after *Twombly* and *Iqbal* (FJC, 23 districts) [S] [18]

| | 2006 | 2010 |
|---|---|---|
| Cases with a motion to dismiss for failure to state a claim within 90 days (all) | 4.0% | 6.2% |
| Same, contract cases | 5.6% | 8.3% |
| Orders granting all or some relief | 65.9% | 75.0% |
| Granted without leave to amend | 45.0% | 39.7% |
| Contract: granted all or some relief | 64.9% | 66.4% |
| Contract: granted without leave to amend | 43.8% | 36.1% |

- **Ended by dismissal [D]:** 5.6-8.3% of contract cases saw a motion. With 36-44% of those granted without leave to amend, about **2-4%** of contract cases end by an early dismissal.
- **T26.dispositive:** that 2-4%, plus summary judgment's 3-8%, gives the proposed **5-20%** for commercial cases. Securities class actions are far higher (s2).

### 7. Appeals

- **State courts, trials concluded in 2005** [S] [10]:
  - 15% of 26,950 trials were appealed: tort 11%, contract 20%.
  - 61% of appeals were decided on the merits; 20% were dismissed and 19% withdrawn or settled.
  - Of appeals decided on the merits, 35% reversed or modified the judgment: 40% after jury trials, 25% after bench trials. They took 14 months on average.
- **Federal courts of appeals, FY2024 (Table B-5):** private civil appeals ended on the merits were reversed in 12.0% of cases, against 7.6% for all appeals. Regional circuits ranged from about 8% to 15% [S] [5].
- **Who wins on appeal:** losing defendants won reversal of jury verdicts about 31-33% of the time, against 12-13% for losing plaintiffs (Clermont & Eisenberg 2001, 2002) [S, excerpt] [20].
- **Not built:** appeals are not in PT-M30a's brief. Recorded for a follow-up.

### Sources (Part A)

1. US Courts, Judicial Business Table C-4, FY2005: https://www.uscourts.gov/sites/default/files/statistics_import_dir/c4_1.pdf ; FY2019: https://www.uscourts.gov/sites/default/files/data_tables/jb_c4_0930.2019.pdf ; FY2024: https://www.uscourts.gov/sites/default/files/2024-12/jb_c4_0930.2024.pdf
2. US Courts, Table C-5 FY2024: https://www.uscourts.gov/sites/default/files/2024-12/jb_c5_0930.2024.pdf
3. US Courts, Table T-3 FY2024: https://www.uscourts.gov/sites/default/files/2025-01/jb_t3_0930.2024.pdf ; Table T-2 FY2024: https://www.uscourts.gov/sites/default/files/2025-01/jb_t2_0930.2024.pdf
4. US Courts, National Judicial Caseload Profiles: June 2012 https://www.uscourts.gov/sites/default/files/statistics_import_dir/district-fcms-profiles-june-2012.pdf ; June 2018 https://www.uscourts.gov/sites/default/files/data_tables/fcms_na_distprofile0630.2018.pdf ; June 2024 https://www.uscourts.gov/sites/default/files/data_tables/fcms_na_distprofile0630.2024.pdf
5. US Courts, Table B-5 FY2024: https://www.uscourts.gov/sites/default/files/2024-12/jb_b5_0930.2024.pdf
6. Eisenberg & Lanvers, "What is the Settlement Rate and Why Should We Care?", 6 J. Empirical Legal Stud. 111 (2009): https://scholarship.law.cornell.edu/facpub/203 (abstract; PDF 403)
7. BJS, Civil Bench and Jury Trials in State Courts, 2005 (2008): https://bjs.ojp.gov/content/pub/ascii/cbjtsc05.txt
8. BJS, Contract Bench and Jury Trials in State Courts, 2005 (2009): https://www.bjs.ojp.gov/content/pub/ascii/cbajtsc05.txt
9. BJS, Federal Tort Trials and Verdicts, 2002-03: https://bjs.ojp.gov/content/pub/ascii/fttv03.txt
10. BJS, Appeals of Civil Trials Concluded in 2005 (2011): https://bjs.ojp.gov/content/pub/ascii/actc05.txt
11. PwC, 2018 Patent Litigation Study: https://www.ipwatchdog.com/wp-content/uploads/2018/09/2018-pwc-patent-litigation-study.pdf
12. PwC, 2015 Patent Litigation Study: https://ipcloseup.com/wp-content/uploads/2015/05/2015-pwc-patent-litigation-study.pdf
13. Above the Law, "3 takeaways from the Lex Machina 2024 patent report" (excerpt): https://abovethelaw.com/2024/02/3-takeaways-from-the-lex-machina-2024-patent-report/
14. Cornerstone Research, Securities Class Action Filings: 2019 Year in Review: https://securities.stanford.edu/research-reports/1996-2019/Cornerstone-Research-Securities-Class-Action-Filings-2019-YIR.pdf
15. NERA, 2024 full-year trends press release (excerpt): https://www.nera.com/about/press-releases/2025/new-nera-report---recent-trends-in-securities-class-action-litig.html
16. FJC (Cecil & Cort), Report on Summary Judgment Practice Across Districts, 13 August 2008 (FY2006 data): https://www.uscourts.gov/file/sujulrs2pdf ; FJC, Summary Judgment Activity memo (FY2006, revised June 2007): https://fjc.gov/sites/default/files/2012/sujufy06.pdf
17. FJC (Cecil, Eyre, Miletich & Rindskopf), Trends in Summary Judgment Practice: 1975-2000 (2007): https://www.uscourts.gov/sites/default/files/summary_judgment_1975-2000.pdf
18. FJC (Cecil, Cort, Williams & Bataillon), Motions to Dismiss for Failure to State a Claim After Iqbal (March 2011): https://www.uscourts.gov/sites/default/files/motioniqbal_1.pdf
19. Galanter's 1962 and 2002 trial shares, via a Columbia Law Review note (excerpt): https://www.columbialawreview.org/wp-content/uploads/2016/04/Pfautz-M..pdf
20. Clermont & Eisenberg, "Appeal from Jury or Judge Trial: Defendants' Advantage", 3 Am. L. & Econ. Rev. (2001) (excerpt): https://legal1.cit.cornell.edu/articles/aler.pdf

---

## Part B: England and Wales, and international arbitration

### 1. County Court (MoJ, Civil Justice Statistics Quarterly) [S] [1][2][3]

| Measure | Q4 2016 | Q4 2019 | Q4 2024 | Year 2024 |
|---|---|---|---|---|
| Claims issued | 473,000 | 477,000 | 439,000 | 1,731,000 |
| Claims defended | 71,000 | 74,000 | 69,000 | 263,000 |
| Trials, all tracks | 13,828 | 17,000 | 12,000 | 48,000 |
| Small claims trials (share of trials) | 9,474 (69%) | 12,000 (75%) | 9,000 (77%) | n/f |
| Fast, intermediate and multi-track trials | 4,354 | 4,200 | 2,600 | n/f |
| Mean weeks from issue to trial, small claims | 30.4 | 37.1 | 50.0 | n/f |
| Mean weeks from issue to trial, fast and multi-track | 54.0 | 60.9 | 78.0 | n/f |

- **Weeks to trial over time:**
  - Fast and multi-track claims ran 52-61 weeks from 2009 to 2019 [S] [3].
  - In 2025 the series switched from means to medians, which cannot be compared with the earlier means. The fast, intermediate and multi-track median was 57.4 weeks in Q4 2025 [S, excerpt] [4].
- **Derived ratios** [D]:
  - Claims defended: 263k / 1,731k = **15.2%** (2024).
  - Trials per defended claim: 48k / 263k = **18%** (2024), and 23% in Q4 2019.
  - Trials per fast, intermediate or multi-track allocation, Q4 2024: 2,600 / 10,840 = **24%**.
- **Default judgments:** about 93% of 2024's judgments were by default (1,011,000 of 1,090,000) [S] [3].
- **For the game:** this is the volume market. The firm's named cases are High Court and Commercial Court work (s2), so these figures bound the lower end only.

### 2. The Business and Property Courts and the Commercial Court

- **Business and Property Courts, 2023** [S] [5]:
  - 13,852 claims in total.
  - Commercial Court 900, London Circuit Commercial Court 331, Business List 1,728, Technology and Construction Court 480, Patents 46.
  - 64% of Commercial Court cases had an international party.
- **Commercial Court Report 2022-23** (October 2022 to September 2023) [S] [6]:
  - 885 claims issued (723 the year before).
  - 123 trials listed, of which 39 were heard (37 in the report's introduction; the report is inconsistent). The report calls this a settlement rate of "around 68%"; earlier years ran about 44-59%.
  - 212 reserved judgments.
  - London Circuit Commercial Court: 55 trials listed, 78% settled before judgment.
- **Commercial Court, 2023-24:** 743 claims issued; 95 trials listed and 41 heard, a settlement rate of about 57% (70% the year before) [S, excerpt] [7].
- **Trials heard per claim issued** [D]: 39 / 885 = **4.4%** (2022-23) and 41 / 743 = **5.5%** (2023-24). This sets the upper end of T26.trial's 2-6%.
- **Time** [S] [9]: the average Commercial Court action took 819 days (about 27 months [D]) in 2025.
- **Lead time** [S] [6]: in January 2024 the court was offering trials of two to three weeks or more from May 2025, about 15-16 months after fixing [D].

### 3. Settlement in England and Wales

- **Commercial Court:** two-thirds of claims settled before a defence was filed (12 years to 2025) [S] [9]. Of trials listed, 57-78% settle before trial or judgment (s2).
- **Mediation (CEDR Mediation Audit 2025, year to September 2024)** [S] [10]:
  - 70% of mediations settled on the day and 17% shortly after, 87% in all (2022: 72% and 92%).
  - About 21,000 civil and commercial mediations a year.
- **Low-value personal injury claims (Jackson Final Report)** [S] [12]:
  - 79-84% settled before issue, 16-21% after issue, and 0.2% were tried.
  - Out of the firm's market. Recorded only to show the shape of the funnel.
- **Not found:** commercial settlement rates at named stages such as after disclosure or after experts' reports.

### 4. Claimants' success at trial in England and Wales

- **Commercial Court trials, 2014-2025:** claimants fully succeeded in **48%** and partly in **11%**, 59% together. Only 5% of claims were challenged on appeal [S] [9].
- **Commercial fraud claims** reaching judgment since 2014 split about evenly [S, excerpt] [13].
- **Policyholders** succeeded in 56% of claims [S, excerpt] [13].
- **CPR 24 summary judgment and strike-out frequency: not found.** The Commercial Court reports count paper applications (4,309 in 2022-23) without splitting them [S, excerpt] [6].

### 5. International arbitration

**ICC 2024** [S] [14]:
- 841 cases registered and 1,789 pending.
- Awards approved: 413 final, 112 partial and 52 by consent.
- Cases ending in a final award took a mean 26 months and a median 22 months (2023: 27 and 25).
- 391 cases were withdrawn before a final award, 92% of them by agreement or without objection. Of the withdrawals:
  - 57% came before the tribunal was appointed;
  - 31% after the terms of reference or the case management conference;
  - 3% after a partial award.
- 15% of awards by three-member tribunals were by majority.
- **How closures split** [D]: 413 + 52 + 391 = 856. Contested final award 413 / 856 = **48%**; withdrawn, mostly settled, 391 / 856 = **46%**; consent award 52 / 856 = **6%**. T26.award proposes 40-60%.

**LCIA:**
- Median 16 months from request to final award (2013-15 data) and 20 months (616 final awards, 2017 to May 2024). The later figure excludes settled cases [S, excerpt] [16][17].
- By size: 12 months for disputes under US$1m, almost 3 years for disputes over US$100m [S, excerpt] [16].
- Awards come about 4 months after the proceedings close [S, excerpt] [16].
- The share of LCIA cases that settle: not found.

**Investor-state (UNCTAD, 958 concluded cases, 1987-2023)** [S, excerpt] [18]:
- For the state 38%, for the investor 28%, settled 18%, discontinued 13%, breach found but no damages 3%.
- **ICSID 2023 merits outcomes:** investors' claims upheld 55%, states won on the merits 31%, jurisdiction declined 14% [S, excerpt] [18].
- **Claimants' success in commercial (not investor-state) arbitration: not found.**

### 6. Costs by stage (Jackson Final Report 2010, Appendix 3) [S] [12]

The data are 15 large IP cases from one City firm, 1999-2007: 12 tried and 3 settled. They stand in for commercial litigation.

| Event | Cumulative share of costs | Average week |
|---|---|---|
| Claim form | 6% | 0 |
| Defence | 11% | 12 |
| Reply | 18% | 21 |
| Disclosure | 32% | 37 |
| Witness statements | 53% | 51 |
| Expert reports | 66% | 56 |
| Start of trial | 81% | 58 |
| End of trial | 90% | 59 |
| Judgment | 100% | 70 |

**Increments** [D] (approximate, because each column averages per-case shares):

| Stage | Share of costs |
|---|---|
| Pleadings | about 18% |
| Disclosure | +14 points |
| Witness statements | +21 points |
| Experts | +13 points |
| Trial preparation | +15 points |
| The trial itself | +9 points |
| Judgment | +10 points |

The game's case phases (`practices.yaml`: pleadings, discovery, motions and trial, with trial at a 25% share for `case`) are close to this. Reading "motions" as witnesses, experts and trial preparation makes trial 19% here [D], against 25% in the game.

### Sources (Part B)

1. MoJ, Civil Justice Statistics Quarterly Oct-Dec 2016: https://assets.publishing.service.gov.uk/media/5a747d93e5274a7f9c58664c/civil-justice-statistics-quarterly-oct-dec-2016.pdf
2. MoJ, Civil Justice Statistics Quarterly Oct-Dec 2019: https://assets.publishing.service.gov.uk/media/5e5f90c3e90e077e3ab9e01b/civil-justice-statistics-quarterly-Oct-Dec.pdf
3. MoJ, Civil Justice Statistics Quarterly Oct-Dec 2024: https://gov.uk/government/statistics/civil-justice-statistics-quarterly-october-to-december-2024/civil-justice-statistics-quarterly-october-to-december-2024--2
4. MoJ, Civil Justice Statistics Quarterly, Apr-Jun 2024, Jul-Sep 2025 and Oct-Dec 2025 bulletins (gov.uk collection; excerpts)
5. MoJ, The Business and Property Courts of England and Wales, 2023 (infographic): https://assets.publishing.service.gov.uk/media/66605ce4d470e3279dd3362d/BPC_Infographic.pdf
6. Judiciary, The Commercial Court Report 2022-2023: https://www.judiciary.uk/wp-content/uploads/2024/03/14.448_JO_Commercial_Court_Report_2223_WEB.pdf
7. Judiciary, Commercial Court annual reports 2023-24 and 2024-25 (excerpts): https://www.judiciary.uk/guidance-and-resources/commercial-court-annual-report-2023-24/ ; https://www.judiciary.uk/guidance-and-resources/commercial-court-annual-report-2024-2025/
8. Portland, Commercial Courts Report 2024 (excerpt): https://portland-communications.com/publications/commercial-courts-report-2024/
9. Legal Futures on Solomonic and HFW, "Inside London's Commercial Court" (March 2026): https://www.legalfutures.co.uk/latest-news/research-highlights-how-even-handed-commercial-court-judges-are
10. CEDR, The CEDR Mediation Audit 2025: https://learn.cedr.com/hubfs/CEDR%20Mediation%20Audit%202025.pdf
11. CEDR, Tenth Mediation Audit 2023 (excerpt): https://www.cedr.com/wp-content/uploads/2023/02/Tenth-CEDR-Mediation-Audit-2023.pdf
12. Review of Civil Litigation Costs: Final Report (TSO, 2010), ch. 2 and Appendix 3: https://www.judiciary.uk/wp-content/uploads/2013/05/jackson-final-report-140110.pdf
13. Stewarts, "Commercial fraud claims: analysing trends in volumes, courts and success rates"; Insurance Times on HSF and Solomonic (excerpts): https://www.stewartslaw.com/news/commercial-fraud-claims-analysing-trends-in-volumes-courts-and-success-rates/
14. ICC, Dispute Resolution 2024 Statistics: https://iccwbo.org/wp-content/uploads/sites/3/2025/06/2024-Statistics_ICC_Dispute-Resolution_992.pdf
15. Faegre Drinker, "ICC Releases Statistics for 2023" (excerpt): https://faegredrinker.com/en/insights/publications/2024/6/arbitration-institution-digest-part-3-icc-releases-statistics-for-2023
16. Linklaters, "LCIA Casework Report 2023"; CMS, "LCIA publishes latest costs and duration analysis" (excerpts): https://www.linklaters.com/insights/blogs/arbitrationlinks/2024/june/lcia-casework-report-2023 ; https://cms.law/en/gbr/legal-updates/lcia-publishes-latest-costs-and-duration-analysis-are-parties-getting-value-and-efficiency-for-money
17. LCIA, "LCIA releases costs and duration data" (2015) (excerpt): https://lcia.org/News/lcia-releases-costs-and-duration-data.aspx
18. UNCTAD, IIA Issues Note (November 2024) (excerpt): https://unctad.org/system/files/official-document/diaepcbinf2024d5_en.pdf
19. Judiciary, Commercial Court Guide, 11th edition (2022), sections J6-J12: https://www.judiciary.uk/wp-content/uploads/2022/06/Commercial-Court-Guide-11th-edition.pdf
20. CMS, "Court of Appeal summarises approach to new factual theories and delayed judgments" ([2020] EWCA Civ 408) (excerpt): https://cms.law/en/gbr/legal-updates/court-of-appeal-summarises-approach-to-new-factual-theories-and-delayed-judgments

---

## Part C: What funders screen, and how funded cases end

### 1. Acceptance rates and the funding process

| Figure | What it measures | Year | Tag | Source |
|---|---|---|---|---|
| 59 of 1,561 (under 4%) | Burford: investments closed out of requests for capital | 2017 | [S] | [1] |
| 1,561 → 493 → 151 → 59 | Burford's funnel: requests → pipeline (fuller diligence) → investment committee → closed | 2017 | [S] | [1] |
| 31.6% / 30.6% / 39.1% / 3.8% | Pass rate at each of Burford's stages, then overall: 493/1,561, 151/493, 59/151, 59/1,561 | 2017 | [D] | [1] |
| 77 of 1,727 (4.5%) | Omni Bridgeway: applications approved worldwide | FY to June 2021 | [S] | [3] |
| 3-5% | Funding opportunities funders accept ("extraordinarily low, and very consistent") | 2024 | [S] | [4] |
| 2%, 10%, 4%, 3%, 3%, 6% | Six anonymised funders' acceptance rates | 2024 | [S] | [4] |
| About 5% to committee, about 66% of those accepted | One funder's two stages: 5% x 66% ≈ 3.3% | 2024 | [S]; [D] | [4] |
| About 3% | Woodsford: share of the cases presented that it funds | 2019 | [S] | [5] |
| About 3 months | Burford: diligence, first contact to closing, on average | 2022 | [S] | [2] |
| About a month | Omni Bridgeway: due diligence | 2021 | [S] | [6] |
| 30-45 days | Bentham IMF: exclusivity in its term sheet | n.d. | [S, excerpt] | [7] |
| 1 in 20 | Claims considered that are funded (Australia) | 2019 | [S, excerpt] | `litigation-finance.md` A s2.4 |

**Omni Bridgeway's stages** [S] [6]:
1. Inquiry.
2. Non-disclosure agreement.
3. Detailed information.
4. Non-binding term sheet, which starts exclusivity.
5. Due diligence: documents, the legal team, and lien, background and financial checks, with outside experts for niche fields.
6. The funding agreement, negotiated alongside diligence.
7. Investment committee.
8. Deployment.

**Burford's diligence** [S] [2] rests on:
- outside counsel's privileged assessment;
- key documents and witness evidence;
- economic analysis;
- where needed, product tear-downs, witness interviews or mock cross-examinations;
- the lawyers' quality.

Its committee uses probabilistic modelling [S] [8].

### 2. What funders screen for

| Criterion | Stated threshold | Tag | Source |
|---|---|---|---|
| Merits | "Merits of 60% success rate are mentioned on various funders' websites" | [S] | [4] |
| Merits | "There are no 90% odds in litigation, even with the strongest case and the best lawyer" (Burford) | [S] | [1] |
| Merits | Cases "that we believe can be won on their merits"; no number published (Harbour) | [S] | [10] |
| Damages to budget | About 10x or more "reasonably attainable proceeds", excluding speculative or punitive damages (Omni Bridgeway) | [S] | [6] |
| Damages to budget | A rule of thumb of 10:1 "hard" damages to the investment | [S] | [5] |
| Damages to budget | 10x, 8x and 4x all described as typical | [S] | [4] |
| Damages to budget | Budgets end up about twice the estimate, so 10:1 shrinks in practice | [S, excerpt] | [11] |
| Size | "Extremely rare" to fund a case under £10m outside a portfolio (Harbour); £3m, £5m and £10m minimum claims cited; minimum investment $1m (Omni Bridgeway); damages above $20m (Lake Whillans) | [S] | [10][4][6][5] |
| Enforceability | The defendant can pay and is within reach of enforcement | [S] | [10][4] |
| Enforceability | Burford's three pillars: merits, damages or a realistic settlement value, and enforceability (the defendant's credit) | [S] | [2] |
| Counsel | "First-class litigators with relevant experience" | [S] | [10] |
| Claimant | Likely to act rationally on settlement offers | [S] | [4] |
| Claimant | Keeps "the majority of the damages" after costs and the funder's return | [S] | [10] |
| Duration | No numeric cap found; funders price for it | [S] | [8] |

**For the game [D]:** a funder's screen is in practice its own estimate of merit against a threshold of about 60%, plus a stakes-to-budget test of about 8-10x. With 3-5% accepted, the funded set is strongly selected. That selection is how funded cases' success (s3) can sit well above all cases' (A s3, about 55%).

### 3. How funded cases end

| Funder | Figure | Year | Tag | Source |
|---|---|---|---|---|
| Burford | "Most of our matters settle"; a minority go to adjudication, at a higher ROIC but a lower IRR | 2023 | [S] | [8] |
| Burford | Loses "only 8% of our deployed capital in cases that are adjudicated and go against us" | 2023 | [S] | [8] |
| Burford | Single cases: 19% of concluded cases were complete losses (dollar-weighted); portfolios 3% | 2017 | [S] | [1] |
| Burford | Single cases' net ROIC 54%, which needed 90% on the winners | 2017 | [S] | [1] |
| Burford | Concluded since inception: ROIC 82%, IRR 27% (2022: 88%, 29%); 2024: ROIC 87% | 2023-24 | [S]; [S, excerpt] | [8][12] |
| Burford | Weighted average life of concluded assets 2.2 years by cost, 2.4 by realisations | 2023 | [S] | [8] |
| Burford | A median 41% of a commitment drawn in year 1 and 63% by year 3; 78% on average for concluded matters (settlement cuts draws short) | 2023 | [S] | [8] |
| Omni Bridgeway | "Legal and financial success rate > 75%" over its record | 31 July 2026 | [S] | [13] |
| Omni Bridgeway | Multiple on invested capital 2.3x since inception; FY25 completions 2.5x, FY26 2.3x | FY25-26 | [S] | [13][14] |
| Omni Bridgeway | 822 completed investments, 179 losses: 22% by count [D], 17% of capital deployed, recovering 0.15x | at 30 June 2026 | [S, excerpt] | [15] |
| LCM | 237 completed investments; 4.6% made a financial loss | FY21 | [S, excerpt] | [16] |
| LCM | 7 of 8 concluded investments lost in the year to 30 June 2026; the firm moved to an orderly run-off | 2026 | [S] | [18] |
| IMF Bentham; Australian funded claims | 89% (FY2019); 89-94% | 2019 | [S, excerpt] | `litigation-finance.md` A s2.4 |

**For T26.funded [D]:**
- Success by count across the firm-level records:
  - Omni Bridgeway: 1 − 179/822 = 78%.
  - Burford's single cases: about 81% by dollars (1 − 19%).
  - LCM: 95% by FY21.
  - Australia: 89-94%.
- LCM's FY26 shows a single funder can collapse in one year. The band is for the market over many cases: **75-94%**.
- PT-M27 read the game's funded cases at about **40%** (they lose about 60%; `docs/tasks/PT-M27-phase-2-balance.md`, decision 5). The brief's criterion is that screening moves this toward the band. Reaching it is PT-M30b's tuning.

### Sources (Part C)

1. Burford Capital, Annual Report 2017: https://s206.q4cdn.com/737820215/files/doc_financials/2017/ar/bur-28711-annual-report-2017-web.pdf
2. Burford Capital, SEC correspondence (CORRESP), 2022: https://www.sec.gov/Archives/edgar/data/1714174/000171417422000006/filename1.htm
3. Law360, "How Firms Can Improve Their Chances For Litigation Funding" (10 February 2022), hosted by Therium: https://www.therium.com/content/uploads/2022/06/How-Firms-Can-Improve-Their-Chances-For-Litigation-Funding.pdf
4. Mulheron, "A Review of Litigation Funding in England and Wales", Legal Services Board, May 2024: https://legalservicesboard.org.uk/wp-content/uploads/2024/05/A-review-of-litigation-funding.pdf
5. Above the Law, "How Can You Access Litigation Funding? A Primer" (March 2019): https://abovethelaw.com/2019/03/how-can-you-access-litigation-funding-a-primer/
6. Omni Bridgeway, "Step by step: the nuts and bolts of the funding process, part one" (2021): https://omnibridgeway.com/insights/blog/blog-posts/global/2021/09/29/step-by-step-the-nuts-and-bolts-of-the-funding-process-part-one
7. Omni Bridgeway, "How to get your case financed: getting to the term sheet" (2017; excerpt): https://omnibridgeway.com/insights/blog/blog-posts/global/2017/08/16/how-to-get-your-case-financed-getting-to-the-term-sheet
8. Burford Capital, Annual Report 2023: https://s206.q4cdn.com/737820215/files/doc_financials/2023/ar/2024-03-28-Burford-Capital-2023-Annual-Report-FINAL-1449672-1.pdf
9. Risk & Insurance on Westfleet 2025: https://riskandinsurance.com/litigation-finance-capital-commitments-rebound-23-after-two-year-contraction/
10. Harbour Litigation Funding, "What we look for": https://www.harbourlitigationfunding.com/working-with-us/what-we-look-for/
11. Burford Capital, "Managing the cost of litigation" (excerpt): https://www.burfordcapital.com/insights-news-events/news-press-releases/managing-the-cost-of-litigation
12. Burford Capital, 2024 Annual Report (excerpt): https://s206.q4cdn.com/737820215/files/doc_financials/2024/ar/2024-Annual-Report-3.pdf
13. Omni Bridgeway, Investment Portfolio Report at 30 June 2026 (ASX): https://announcements.asx.com.au/asxpdf/20260731/pdf/0727xbqh2lwgkp.pdf
14. Omni Bridgeway, FY25 Annual Report (ASX): https://announcements.asx.com.au/asxpdf/20250828/pdf/06ngppk23c1fs7.pdf
15. AltStreet, Omni Bridgeway review; Omni Bridgeway Q2 2023 call (excerpts): https://altstreet.investments/platforms/reviews/omni-bridgeway ; https://www.alphaspread.com/security/asx/obl/earnings-calls/q2-2023
16. LCM results FY21 and FY23 (excerpts): https://www.lse.co.uk/rns/LIT/final-results-2021-sneamczroo7cyf4.html ; https://www.marketscreener.com/quote/stock/LITIGATION-CAPITAL-MGMT-49601878/news/Litigation-Capital-Mgmt-Full-Year-Results-2023-Year-ended-30-June-2023-44871937
17. Chambers, LCM profile (excerpt): https://chambers.com/law-firm/litigation-capital-management-litigation-support-58:23110135
18. Legal Futures, "Listed litigation funder goes into run-off after string of losses" (October 2026): https://www.legalfutures.co.uk/latest-news/listed-litigation-funder-goes-into-run-off-after-string-of-losses/print/

---

## Part D: How a case's merit becomes known, and how cases settle

### 1. Court events move a funder's view; its own diligence does not

Burford marks a case's value up or down only at "objective" litigation events. Its policy covers more than 70 event types, each with a range 10 points wide [S] [1].

**A worked example from its 2023 report** [S] [1]:
- A 65% risk haircut at entry stays until a milestone.
- A favourable trial ruling with a +50% factor cuts the haircut to 32.5%.
- An adverse ruling with a −50% factor raises it to 82.5%.

**Weighted-average factors, 2023** [S] [1]:

| Event | Favourable | Adverse |
|---|---|---|
| Significant pre-trial ruling | +23% (range 5-40%) | −43% |
| Trial judgment or award | +54% (range 25-60%) | −59% |
| Appeal judgment | +72% | −100% |
| Settlement | +49% | n/a |

**Other statements:**
- The motion to dismiss and summary judgment are the key stages [S] [2].
- "Court decisions always trump our own assessments" [S] [3].
- Funders prefer developed cases because "some of the risks ... have been overcome" (Omni Bridgeway) [S] [4].
- One funder's sweet spot is after the complaint and perhaps after surviving a motion to dismiss, but before trial [S] [4].

**For the game [A]:**

| Stage | The firm's range |
|---|---|
| Intake | Wide |
| Early case assessment (PT-M7a) | Narrows with the lead's skill |
| Pleadings and the motion to dismiss | Narrows a little |
| Discovery | Narrows most (A s4: half of summary judgment motions are decided only after discovery) |
| Experts | Narrows again (B s6: expert reports come after 53-66% of the costs) |
| A pre-trial ruling | Moves the parties' beliefs by a ruling-sized step, as Burford's factors do |

No source measures the narrowing. Its sizes are balance keys.

### 2. Lawyers' calibration (481 US lawyers, cases set for trial in 6-12 months) [S] [5]

- **Confidence:** a mean of 64% (median 70%) that they would meet their own minimum goal.
- **Results:** 44% fell short of the goal, 32% met it and 24% beat it.
- **By confidence band:**
  - At 0-45% confidence (about 27% on average), lawyers succeeded about 48% of the time.
  - At 46-65% they were roughly calibrated.
  - Above 65% they were significantly overconfident; the 86-100% band succeeded about 70% of the time [S, excerpt] [6].
- **Experience** did not improve calibration.

**For the game [A]:** the visible range always holds the true merit (the brief's property test). A range on its own cannot make the firm overconfident. Overconfidence could come from the client or partner advice built on the range, a decision for ADR PT-0032. The range itself stays honest.

### 3. Decision errors against settlement offers (2,054 cases tried or arbitrated after talks failed) [S] [7][8]

- **Claimants** did as well as or worse than the rejected offer in 61% of cases, at a mean cost of $43,100.
- **Defendants** did worse in 24% (21% where insured), at a mean cost of $1.14m.
- One or both sides did worse in 85% of cases [S, excerpt] [9].
- These figures back T26.offer_error's proposed 50-70% for claimants.

### 4. Settlement by stage: US securities class actions (Rule 10b-5, 2015-2024, N = 730) [S] [10]

Shares are [D]: N / 730. The percentage-of-damages medians are read from the chart's text layer [S].

| Stage at settlement | Cases | Share | Median settlement, % of damages |
|---|---|---|---|
| Before a motion to dismiss is filed | 64 | 8.8% | 10.3% |
| Motion to dismiss filed, not ruled | 113 | 15.5% | 5.8% |
| After the dismissal ruling, before a class-certification motion | 227 | 31.1% | 7.0% |
| Class-certification motion filed, not ruled | 144 | 19.7% | 6.3% |
| After the class-certification ruling, before summary judgment | 113 | 15.5% | 8.3% |
| Summary judgment motion filed, not ruled | 38 | 5.2% | 6.6% |
| After the summary judgment ruling | 31 | 4.2% | 11.5% |

- **Median settlement:** 7.3% of "plaintiff-style damages" in 2024, the same as the 2015-2023 median.
- **By size:** 28.2% for cases under $25m of damages and 3.4% for cases over $1bn.
- **Duration:** a median 3.2 years from filing to the settlement hearing.
- **Amounts by stage:** median amounts rise with stage, from $3.4m to $71.7m [S] [10].

**For the game [D]:**
- Settlements cluster after each ruling: 31% after dismissal, 16% after class certification, and 4% after summary judgment, with a pause while each motion is pending.
- In the game's phases this means offers concentrate after pleadings (the motion to dismiss) and after discovery (summary judgment). The current model makes offers at a flat monthly rate in discovery and motions (`settlement.base_bp`).
- Settlements are well below claimed damages. In the game a settlement is priced as both sides' expected recovery: their beliefs about merit times the stakes, discounted for cost and risk. That is what the brief asks for.

### Sources (Part D)

1. Burford Capital, Annual Report 2023 (as C [8])
2. Burford Capital, Annual Report 2017 (as C [1])
3. Burford Capital, SEC correspondence, 2022 (as C [2])
4. Law360 via Therium (as C [3])
5. Goodman-Delahunty, Granhag, Hartwig & Loftus, "Insightful or Wishful: Lawyers' Ability to Predict Case Outcomes", Psychology, Public Policy, and Law 16(2), 2010: https://turtletalk.blog/wp-content/uploads/2010/06/goodman-delahunty-insightful-or-wishful-16-psych-pub-pol.pdf
6. UC Irvine News, May 2010 (excerpt): https://news.uci.edu/2010/05/11/loftus
7. Kiser, Asher & McShane, "Let's Not Make a Deal: An Empirical Study of Decision Making in Unsuccessful Settlement Negotiations", J. Empirical Legal Stud. 5(3), 2008 (abstract): https://econpapers.repec.org/RePEc:wly:empleg:v:5:y:2008:i:3:p:551-591
8. Plaintiff Magazine, "Making the right decision at mediation" (February 2009): https://www.plaintiffmagazine.com/issues/2009-february/making-the-right-decision-at-mediation
9. Kellogg School summary of Kiser et al. (excerpt): https://www.kellogg.northwestern.edu/academics-research/research/detail/2008/lets-not-make-a-deal-an-empirical-study-of/
10. Cornerstone Research, Securities Class Action Settlements: 2024 Review and Analysis: https://securities.stanford.edu/research-reports/1996-2024/Securities-Class-Action-Settlements-2024-Review-and-Analysis.pdf

---

## Part E: What a trial week looks like

### 1. Length

| Figure | What it measures | Tag | Source |
|---|---|---|---|
| Almost 4 days (bench almost 2) | Average state general civil jury trial, 2005 | [S] | [1] |
| 13% of jury trials, 70% of bench trials | Finished within a day (state, 2005) | [S] | [1] |
| 3 days (jury), 1 day (bench) | Median contract trial (state, 2005) | [S] | [2] |
| 17 days | Average certified class action trial (state, 2005) | [S] | [1] |
| 55.1% / 17.7% / 23.1% / 4.2% | Federal civil trials lasting 1 day / 2-3 / 4-9 / 10 or more (3,295 trials, FY2024; includes short bench hearings) | [S]; shares [D] | [3] |
| 9, 7 and 9 days | Commercial Court average trial length, 2020-21, 2021-22 and 2022-23 (excluding reading days) | [S] | B [6] |
| 46% (28 of 57) within 4 days; the longest 56 days | Commercial Court contested trials, 2022-23; 4 days is one sitting week, as Fridays are not normally trial days | [S] | B [6] |
| 80% within two weeks; average 9 days | Commercial Court, 2024-25 | [S, excerpt] | B [7] |

**For the game [D]:** a large commercial trial runs about one to two court weeks. "A trial week" is therefore a fair unit: one week of five court days that the player follows. A longer trial can run as several weeks or as one week standing for it (a design choice for ADR PT-0032).

### 2. A US civil jury trial, step by step

| Step | Figure | Tag | Source |
|---|---|---|---|
| Jury selection (voir dire) | Median 2 hours in civil cases, state and federal; 30 minutes (South Carolina) to 16 hours (Connecticut) | [S] | [4] |
| A court day | 9:00-12:00 and 1:30-4:30 with two 15-minute breaks, about 5.5 hours in court [D]; eight jurors | [S] | [5] |
| Openings and closings | Up to 30 minutes each per party (one court's published practice) | [S] | [5] |
| Instructions | Preliminary instructions after voir dire; final instructions after closings; proposed instructions due two weeks before trial | [S] | [5] |
| Judgment as a matter of law | Rule 50: may be moved at any time before the case goes to the jury; grant rates not found | [S, excerpt] | [6] |
| Deliberation | Median 3.0 hours (state) and 4.0 hours (federal) | [S] | [4] |
| Damages adjusted before the end of trial | About 16% of state trials | [S] | A [7] |
| Witnesses per day; motions in limine | Not found | n/f | n/f |

### 3. An English Commercial Court trial (Commercial Court Guide, 11th edition) [S] B [19]

1. Skeleton arguments (up to about 50 pages) and a chronology.
2. The judge's pre-reading.
3. A short claimant's opening, then brief openings by the other parties.
4. Witnesses of fact.
5. Experts.
6. Written closings, with time for the judge to read them.
7. Oral closings: the claimant first, then the defendants, then the claimant's reply.
8. Judgment reserved and handed down in writing, by convention within three months of the hearing ([2020] EWCA Civ 408) [S, excerpt] B [20].

### 4. The shape for the game [A]

A trial week is five court days. The tags show which steps are sourced:
- **Day 1:** jury selection (US) or reading and openings (England and Wales) [S].
- **Days 2-3:** the claimant's witnesses of fact.
- **Days 3-4:** the defence's witnesses and the experts [S].
- **Day 5:** closings, instructions, and deliberation and the verdict (US), or reserved judgment (England and Wales, delivered within three months) [S].
- **Rulings during the week:** objections, a motion for judgment as a matter of law, and the scope of expert evidence.

**Under ADR PT-0013**, every ruling follows the strength of the motion (the parties' evidence and craft), never the judge's identity, and never favours a side. A judge's procedural traits may set the week's pace (docket speed) and how often rulings come (strictness), as `balance.yaml`'s `judges:` keys already do for discovery and sanctions.

### Sources (Part E)

1. BJS, Civil Bench and Jury Trials in State Courts, 2005 (as A [7])
2. BJS, Contract Bench and Jury Trials in State Courts, 2005 (as A [8])
3. US Courts, Table T-2 FY2024 (as A [3])
4. NCSC, State-of-the-States Survey of Jury Improvement Efforts (April 2007): https://www.courts.wa.gov/subsite/mjc/docs/2017/State%20of%20the%20States%20Survey%20of%20Jury%20Improvement%20Efforts.pdf
5. US District Court for the District of Nebraska, a judge's published civil jury trial practices: https://www.ned.uscourts.gov/internetDocs/jpar/RFR-Civil%20Jury%20Trial%20Practices.pdf
6. Federal Rule of Civil Procedure 50 (excerpt): https://law.cornell.edu/rules/frcp/rule_50

---

## Part F: Frame check (sub-task 1)

**Result: no missing hooks.**
- Every hook PT-M30a needs exists on `main` (`cecdbc5`), or sits in a file the brief gives lane D: `ptk/sim/cases/` (new), the hooks into matters' progress, staffing, the funding offer screen, outcomes, the Trial screen, and stream ids 370-379.
- Checked on 2026-12-12 against `main`. PT-M27's branch (`claude/pt-m27-phase-2-balance-9qostp`) touches none of these files, so `pt-m27-done` should not move them.
- Paths below are under `backend/` unless they start with `docs/` or `frontend/`.

| Need (brief) | Hook on `main` | Where | Status |
| --- | --- | --- | --- |
| A hidden merit per contested matter, drawn at intake | `Matter.merits` is already a `hidden_field` (logit points for our side, Normal(0, `outcomes.merits_sd`)), drawn in intake's fixed draw order | `ptk/sim/matters/models.py:189`; `ptk/sim/matters/intake.py:127` | Present. Merit by practice and claim type (sub-task 2) draws on a new stream in 370-379, so the `intake` stream's order does not move, and neither do the golden snapshots with merit off |
| The firm sees a range, never the value | `MeritsAssessment(turn, lo, hi)`; `merits_range` holds the true merits by construction; `merits_words`; the API shows words only; the event context leaves merits out | `ptk/sim/matters/models.py:102`; `ptk/sim/matters/assessment.py:40,51`; `ptk/api/matters.py:5,201`; `ptk/events/context.py:7` | Present. Narrowing with discovery and experts adds to the same range, in lane D's own `cases/` |
| Discovery, motions and trial phases, and the moment a case reaches trial | `advance_phases` returns the phases done; summary judgment at the end of motions; `resolve` at the last phase or at `max_slip_months` | `ptk/sim/matters/progress.py:183,399,416,418` | Present (the hooks into matters' progress are lane D's) |
| Outcomes, identical with merit off | `case_merits`, `resolve` and `settle` read `matter.merits` and `p_win` | `ptk/sim/matters/progress.py:204,212,489` | Present (outcomes are lane D's, with defaults that leave results identical) |
| Settlement offers and the client's answer | `SettlementOffer` pending item; offers in discovery and motions from the other side's noisy view; the `RespondSettlement` action; the relationship moves by the offer against the true expected recovery | `ptk/sim/matters/models.py:141`; `ptk/sim/matters/progress.py:429`; `ptk/sim/matters/actions.py:458` | Present. Counter-offers and the client's decision on the firm's advice extend these |
| Judges procedural only, and real judges | `JudgeTraits` (docket speed, trial appetite, discovery strictness, settlement pressure, summary judgment, sanctions) and `Judge.real`. Judges' effects touch path, timing and cost, never the side. Summary judgment decides by the same `p_win` | `ptk/sim/matters/models.py:35,224`; `ptk/sim/matters/progress.py:164,399`; `data/balance.yaml` (`judges:`) | Present. Trial-week rulings follow the motion's strength, not the judge's traits, and the side-bias test runs over 30-year runs |
| A single case's funder offer to screen | `funding_offer` (stream `funding`, 120, at the case's opening) | `ptk/sim/billing/funding.py:86` | Present (the litigation funding offer screen is lane D's; the default funds as now) |
| A portfolio funder's acceptance, price and budget | `eligible_cases`, `draw_offer`, `budget_cents` | `ptk/sim/finance/portfolio.py:77,88,118` | Present (the same screen) |
| Experts and trial teams | Matter teams (`TeamRole`: lead, senior, junior, paralegal) and staffing; outside experts' fees as disbursements on account `1300_disbursements`, posted the way PT-M25's outsourcing posts them | `ptk/sim/matters/models.py:26`; `ptk/sim/matters/staffing.py`; `ptk/sim/competitors/outsourcing.py:52` | Present (staffing, experts and trial teams, is lane D's) |
| A player action with its own draws (a trial day's choice, a counter-offer) | `apply_matter_action(state, action, draws, ...)`; `assess_case` draws from the action's generator | `ptk/sim/matters/actions.py:505,572` | Present |
| The key-trial crisis event | `verdict_due` fires when a critical case enters its last phase | `ptk/sim/firmevents/triggers.py:400-407` | Present. The trial week sits beside it and does not change it |
| Stream ids 370-379 | Free: `OWN_ROWS` stops at 322 | `ptk/sim/streams.py:27-121`; `docs/adr/PT-0012-rng-streams.md` | Free |
| Persistence | Matters are stored as JSON by `market_io`; the assessment already round-trips | `ptk/db/market_io.py:218,233` | Present. A cases table, if one is needed, is lane D's migration |
| The Trial screen and the Case view | Routes under `/game/:slug`; the Matter screen shows settlement offers | `frontend/src/App.tsx:42`; `frontend/src/screens/MatterScreen.tsx:127` | Present |

**Notes for building (none of these is a missing hook):**
1. **Which side the firm is on.**
   - A `Matter` has no claimant or defendant flag. Merits are "for our side", and a settlement is "a share of the stakes the client would recover".
   - Contingency cases are claimant cases. Merit by claim type needs a side for each matter kind.
   - Lane D keeps the side in its own data file (`backend/data/cases.yaml`, new), keyed by matter kind. It does not add a field to `practices.yaml`, which is PT-M12's file and has passed to the next balance milestone under CLAUDE.md §12 rule 6.
2. **The firm-owned funding arm** (PT-M26, stream `arm_tranche`, 322) draws its tranches' outcomes from seeded rates, not from the firm's cases, so merit screening does not reach it. T24's rows read single-case and portfolio funding, which do use the firm's cases. Recorded, not changed.
3. **`simcore.cases`** (sim-core v0.7.0, pinned) is a generic staged case with hidden odds and a shown range that always holds them; PT's risk claims run on it. Lane D may use it read-only. PT-M27a (lane E) moves the pin to sim-core 1.0, so building waits for `pt-m27-done` and that pin, as the brief says.
4. **Merit off.**
   - Today's outcomes already read `matter.merits` (PT-M7a). With merit off, that path, its draws and its results stay exactly as they are.
   - Merit on replaces the merit's draw and adds the new stages, through a `cases.enabled` switch in `balance.yaml`.
5. **Settlement timing.** Part D s4 shows settlements clustering after rulings. Today's offers come at a flat monthly rate in discovery and motions (`settlement.base_bp`, a PT-M3a key). The new stage-priced offers live in lane D's own keys. `settlement.base_bp` stays as it is for merit off.
