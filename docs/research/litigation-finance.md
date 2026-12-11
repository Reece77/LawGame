# Litigation finance as a business: research dossier (PT-M26 sub-task 1)

**Status:** compiled 2026-12-09 for PT-M26 (portfolios, monetisation, England and Wales's rules, an owned arm; ADR PT-0028; T24's proposed band). Research only; data files will cite this file's parts and sections (for example "A s2.2", "C s5"). It extends PT-M12's funding notes (`docs/research/practices-v2.md` s6).

**Tags:** **[S]** seen in the cited source this session; **[S, excerpt]** or **[S-x]** seen only in a search engine's excerpt (the page itself was blocked or not fetched); **[D]** derived from sourced figures, with the arithmetic shown; **[A]** assumed, with the basis given. "not found" (n/f) means searched for without success, never zero.

**ADR PT-0013:** funders, lenders and law firms appear as firm-level facts only. No individual is named in connection with any claim, loss or misconduct; judges appear only as the courts whose decisions are cited.

**Source numbers are per part:** "[12]" in Part B is Part B's source 12.

**Read this first: known weaknesses.**
- No source gives **the share of commercial litigation that is funded**, in the US or in England and Wales (A s5). That band is an assumption (1-5%, rising from 2010 to 2025) and is the weakest part of T24's proposal.
- The US series (Westfleet) starts in 2019; 2010-2018 is an assumed ramp (A s1.1). England and Wales's funder assets are the Civil Justice Council's 2011-2021 figures (A s1.2).
- Large-firm bank pricing over LIBOR/SOFR was not found; lending bands are prime (FRED) plus assumed spreads (B, proposed bands). No advance rate against WIP was found; banks usually exclude it (B s1.1).
- Many rule dates (New York's opinions, some state statutes, the SRA's register, Australia) were seen only in excerpts and are tagged so.
- *PACCAR*'s reversal: the government promised a forward-only reversal on 17 December 2025, but no bill had passed by December 2026 (C s5). When (or whether) it takes effect in the game after 2026 is a design question for ADR PT-0028.

## Summary: candidate bands for T24 (for the product manager's approval; not yet used for tuning)

| Measure | Band | Tag | Where |
| --- | --- | --- | --- |
| Single-case price | 2-4x deployed capital, or 20-40% of recoveries | [S]/[A] | A s2.1, s6 |
| Portfolio price | 1.5-3x deployed capital, or 15-30% of recoveries | [D]/[A] | A s2.2, s6 |
| Funded share of commercial litigation (matters) | 1% (2010) rising to 5% (2025), US and E&W | [A] | A s5 |
| Funders' realised gross return on concluded matters | ROIC 50-100%; IRR 15-30% | [S]/[A] | A s3, s6 |
| Funders' loss rate (by deployed capital) | 10-20% | [S]/[A] | A s2.4 |
| Case duration, funding to resolution | 2-4.5 years | [S] | A s2.4 |
| Advance rate against billed receivables (under 90 days) | 70-85% | [S] | B s1.1 |
| Specialist lending to contingency firms (recourse) | 15-20% a year plus fees; non-recourse 18-24% | [S, excerpt] | B s1.4 |


---

## Part A: The third-party litigation funding market, 2005-2025

Compiled 2026-12-09 from public sources. Tags: **[S]** seen in the cited source this session; **[D]** derived from [S] figures (arithmetic shown); **[A]** assumption (basis given). "(excerpt)" means the figure was seen only in a search-result excerpt or summary, not on the full page. Source numbers [n] refer to the list at the end.

**Main caveats.** Every market-wide figure comes either from funders or from Westfleet Advisors, a broker (Burford has publicly called Westfleet's survey "obviously self-interested" [6, excerpt]). No official statistics exist: the US GAO (Dec 2022) found public data "limited", including on funders' returns and total funding [12, excerpt]. Westfleet's 2019-2023 reports cover fiscal years ending in June (for example, the 2022 report covers July 2021 to June 2022 [9]). The 2024 and 2025 reports are described as calendar years.

### 1. Market size

#### 1.1 US commercial litigation funding (Westfleet Advisors, US commercial funders; excludes consumer and mass-tort funders)

| Report year (period) | New commitments | Change y/y | Active funders | AUM for US commercial | Source |
|---|---|---|---|---|---|
| 2019 (Jul 2018-Jun 2019) | $2.3bn **[S]** (about $2.33bn [S, excerpt]) | first report | 41 **[S]** | $9.5bn **[S]** | [6] excerpt |
| 2020 (Jul 2019-Jun 2020) | $2.47bn **[S]** | +6% **[S]** | 46 **[S]** | $11.3bn (+18%) **[S]** | [7] excerpt |
| 2021 | $2.8bn **[S]** | +11% **[S]** | 47 **[S]** | $12.4bn (+10%) **[S]** | [8] |
| 2022 (Jul 2021-Jun 2022) | $3.2bn **[S]** | +16% **[S]** | 44 **[S]** | $13.5bn (+9%) **[S]**, later revised to $15.1bn **[S]** | [9], [2] excerpt |
| 2023 (FY to Jun 2023) | $2.7bn **[S]** | "nearly -14%" **[S]** | 39 **[S]** | $15.2bn ("essentially flat") **[S]** | [10], [2] excerpt |
| 2024 | $2.3bn **[S]** | -16% **[S]**; about -30% vs 2022 **[S]** | 42 **[S]** | $16.1bn **[S]** | [1] excerpt, [3] |
| 2025 | about $2.83bn **[D]** (2.3 × 1.23); $2.8bn with 346 new deals **[S, excerpt]** | +23% **[S]** | 39 (one new entrant) **[S]** | not published (Westfleet stopped reporting AUM) **[S]** | [4], [5] excerpt |

Checks: 2.3 × 1.06 = 2.44, close to 2.47 **[D]**. 2.47 × 1.11 = 2.74, close to 2.8 **[D]**. 2.7 × 0.84 = 2.27, close to 2.3 **[D]**. 3.2 × 0.70 = 2.24, close to "about -30% vs 2022" **[D]**. Deal count 2025: $2.83bn / $8.1m average = about 349 deals, consistent with 346 **[D]**.

**Before 2019:** no Westfleet series exists (the 2019 report was the first [8]). No reliable year-by-year US total for 2005-2018 was found; searched Westfleet, Burford and GAO. For the game, an **[A]** ramp is suggested: near zero in 2005-2006; first listed vehicles in 2007-2009 (Juridica on AIM, Burford on AIM in October 2009 [19]); a few hundred $m a year of US commercial commitments by about 2012-2013; about $1.5-2bn by 2016-2017; then the Westfleet series. Basis: AUM of $9.5bn by 2019 and the "four-fold increase since 2013" in law-firm use in Burford's 2016 survey [26, excerpt].

**Other US splits [S]:**
- Big Law (Am Law 200) share of new commitments: 2019 period, 70% of capital went to firms *outside* the Am Law 200 [6, excerpt]; 2022, 28% (Westfleet calls this "historical norms") [9, excerpt]; 2023, 35%; 2024, 37% ($850m, down from $960m); 2025, 24% [1][2][4][11]. Check: 960 / 2,700 = 35.6% and 850 / 2,300 = 37.0% **[D]**, consistent.
- Share of new capital that was insured in whole or part: 19% in 2024, about 21% in 2025 [4][11].
- Claim monetisation: 8% in 2021, 26% in 2024, about 17% in 2025 [11][4].
- Patent matters: 32% of new capital in 2024, 27% in 2025 [11][4].
- Co-investment deals (two or more funders): 7% in 2025 [4].

#### 1.2 England and Wales

| Year | Figure | Tag | Source |
|---|---|---|---|
| 2011/12 | Funder assets £198m | **[S]** | CJC Final Report, para 7.10, citing Latham & Ress (6th edn, 2022) [13] |
| 2021 | Funder assets £2.2bn ("tenfold since 2011"); E&W described as the second-largest market worldwide | **[S]** | [13] para 7.10 (a secondary source says "2022" [14, excerpt]) |
| 2025 | Industry "value" said to be £1.5-4.5bn (respondents' range quoted by the CJC) | **[S]** | [13] para 7.10 |
| 2023 / 2024 / to Sep 2025 | CAT collective-action filings: 17 / 11 / 4 | **[S]** | Solomonic data via Bloomberg [15] |

Implied growth: (2.2 / 0.198)^(1/10) − 1 ≈ 27% a year, 2011-2021 **[D]**. The CJC attributes the growth mainly to collective proceedings and portfolio funding [13].

**Regulatory events [S]:**
- *PACCAR* (UK Supreme Court, July 2023): funding agreements that pay the funder a percentage of damages are likely unenforceable damages-based agreements. Funders moved to multiples of invested capital [14].
- CJC Final Report (2 June 2025): 58 recommendations, reversal of *PACCAR*, light-touch regulation [13][14].
- The government announced on 17 December 2025 that it would legislate [14, excerpt].
- UK commercial funders under the self-regulatory ALF Code: not all funders are ALF members [13]. A current member count was not found.

#### 1.3 Australia

- IMF Bentham, the oldest and largest Australian funder, was founded and ASX-listed in 2001 [16, excerpt][17].
- IBISWorld puts industry revenue at A$120.6m (2025), with a -14.2% CAGR over 2020-25 **[S, excerpt]** [16]. These are revenue figures, not capital. Treat them as weak.
- About 30 active funders **[S, excerpt]** (Chambers 2026) [16].
- Funded class actions [S] [17]:
  - Average distribution: about 60% to group members, 15% to lawyers, 25% to funders.
  - Median funder commission: 25% (Morabito 2019), and 26% for federal class actions in 2013-18, against the ALRC's 30%.
  - Average Omni Bridgeway case length: 2.6 years. Average class action: about 3.7 years.

#### 1.4 Global

| Estimate | Figure | Tag | Source |
|---|---|---|---|
| Swiss Re Institute (Dec 2021) | $17bn global TPLF, 52% spent in the US; could exceed $30bn by 2028 | **[S, excerpt]** | [18] |
| Implied US share of the Swiss Re figure | 0.52 × 17 = $8.8bn | **[D]** | |
| Bloomberg (Dec 2025) | "roughly $20 billion market" | **[S]** | [15] |
| Market-research firms (2025) | $20.6bn and $26.8bn (definitions differ; low reliability) | **[S, excerpt]** | [18] |

The gap between the Swiss Re US figure (about $8.8bn) and Westfleet's US commercial commitments (about $2.5-3bn) reflects Swiss Re's inclusion of consumer, mass-tort and law-firm lending. It is not a contradiction **[A]**.

### 2. Pricing

#### 2.1 Single-case terms

| Structure | Figure | Tag | Source |
|---|---|---|---|
| Highest-risk single early-stage case, funder pays all fees | "about 30-40% of recoveries" | **[S]** | Burford [20] |
| Variable return | Costs first, then 30-40% of net proceeds (like a contingency fee) | **[S]** | Burford [20][21] |
| Fixed multiple, worked example | Capital back plus a 2x multiple ("3x pricing"); a step-down such as 0.5x if repaid within a year | **[S]** | Lake Whillans (a funder) [22] |
| Percentage, worked example | Capital back plus 20% of proceeds; the percentage may be capped or fall as the award grows | **[S]** | [22] |
| Hybrid, worked example | Capital back plus 1x plus 10% of proceeds | **[S]** | [22] |
| "Industry standard" (2021 commentary) | 30% of judgment or 3x invested capital | **[S, excerpt]** | Above the Law 2021 [23] |
| Return anchor | Expectations should anchor around 2x MOIC | **[S, excerpt]** | Corbin Capital 2020 [23] |

Worked outcomes on a $1m investment [22] **[S]**:
- $10m award: 3x pays $3m and 20% pays $3m.
- $20m award: 3x pays $3m and 20% pays $5m.
- $5m award: 3x pays $3m and 20% pays $2m.

"Greater of a multiple or a percentage" is a common construction in practice, but **no source seen this session states it as a market standard** (searched). Treat it as **[A]**.

#### 2.2 Portfolio terms

- Portfolio pricing is lower because the claims cross-collateralise: winners cover losers, provided the claims don't share one risk [20][22][24] **[S]** (qualitative only; no funder publishes a discount).
- Burford corporate case study 1 (illustrative, not a real deal) [21] **[S]**: $20m portfolio facility, $200m recovered, Burford "earned $60m". That is 30% of gross recoveries (60 / 200) **[D]**, and 3.0x the facility (60 / 20) **[D]**. Whether "earned" includes return of capital is ambiguous.
- Burford case study 2 (illustrative) [21] **[S]**: $15m blended facility (defence plus affirmative), $100m affirmative recoveries, Burford earned $50m. That is 50% of affirmative recoveries **[D]** and 3.3x the facility (50 / 15) **[D]**. Defence costs were funded too, which explains the higher share.
- *Merricks v Mastercard* (CAT, May 2025) **[S]** [25]: settlement of £200m on a claim once valued at £14bn [15]. The funder's ringfenced costs were £45.57m. The tribunal set a 1.5x return, giving the funder about £68m in total. The funder had argued for a £179m minimum.
  - Total paid / costs = 68 / 45.6 = 1.49x; profit = 0.49x **[D]**.
  - Claimed minimum: 179 / 45.6 = 3.9x **[D]**.
  - Settlement / claim value = 200 / 14,000 = 1.4% **[D]**.
  - The CAT can cut returns well below contracted terms in UK collective actions.

#### 2.3 Westfleet deal structure (US commercial) **[S]**

| Year | Portfolio share of new commitments | Avg portfolio deal | Avg single-matter deal | Avg all deals | Law firm vs corporate counterparty |
|---|---|---|---|---|---|
| 2019 period | law-firm portfolios 47% of capital | n/f | n/f | n/f | n/f [6] |
| 2021 | n/f | n/f | n/f | $6.5m | n/f [9, excerpt] |
| 2022 | 68% | n/f | n/f | $8.6m | Big Law 28% [9, excerpt][11] |
| 2023 | n/f | n/f | $4.8m | $7.8m | Big Law 35% [1][11] |
| 2024 | 67% (Bloomberg: "of deals"); "about two-thirds" of capital, roughly stable since 2019 (LFJ) | $16.5m | $6.6m | about $8m | firm-directed 58% / client-directed 42% **[D]** (100 − 58) [4][11][1] |
| 2025 | 64% | about $19.6m | about $4.5m | about $8.1m | client-directed 52% / firm-directed 48% **[D]** [4] |

n/f = not found (searched the press releases and trade-press summaries; the full PDFs were not readable this session).

**Internal inconsistency [D]:** with 64% of dollars in portfolios averaging $19.6m and 36% in single matters averaging $4.5m, the count-weighted average would be 1 / (0.64/19.6 + 0.36/4.5) = 1 / (0.0327 + 0.0800) = $8.9m. Portfolios would then be 0.0327 / 0.1127 ≈ 29% of deals by count. The 2025 figure of 64% is therefore a dollar share, and the reported $8.1m average is roughly consistent with it. For 2024, Bloomberg's "67% of deals" is probably also a dollar share.

#### 2.4 Duration and loss rates

| Measure | Figure | Tag | Source |
|---|---|---|---|
| Burford concluded weighted average life (WAL) | 2.1y (2022), 2.2y (2023) by deployed cost; 2.4y by realisations; concluded WAL about 2.3y before the pandemic and about 2.6y later | **[S]** / excerpt | [27][28] |
| Omni Bridgeway average case | 2.6 years; class actions about 3.7 years; the PFAS actions took 4.5 years | **[S]** | [17] |
| Burford lifetime loss rate (concluded and partly concluded) | 9.5% of deployed cost; losses on about 14% of deployments | **[S, excerpt]** | [27] |
| IMF Bentham success rate (FY2019) | 89% | **[S, excerpt]** | [16] |
| Australian funded claims (Menzies Research Centre) | 89-94% success | **[S, excerpt]** | [16] |
| Selectivity | As few as 1 in 20 claims considered get funded | **[S, excerpt]** | VLRC via [16] |
| Adverse-costs exposure, Australia | A funder can lose 170%+ of its investment (adverse costs); Omni's estimated adverse-costs exposure is about 70% of its project costs | **[S]** | [17] |
| LCM FY2025 (to Jun 2025) | 12 concluded: 6 won, 6 lost | **[S, excerpt]** | [29] |
| LCM FY2026 (to Jun 2026) | 8 concluded: 7 lost, 1 won | **[S]** | [30] |

### 3. Realised returns

#### 3.1 Burford Capital (Burford-only, concluded matters, cumulative since inception) **[S]**

| As at | ROIC | IRR | Source / note |
|---|---|---|---|
| 31 Dec 2020 | 92% | 30% | FY2022 20-F [28, excerpt] |
| 30 Jun 2021 | 95% | 30% | interim, capital-provision direct [28, excerpt] |
| 31 Dec 2021 | 93% | 30% | [28, excerpt] |
| 31 Dec 2022 | 88% | 29% | Fell because of a fast partial realisation in an antitrust portfolio [28, excerpt] |
| 31 Dec 2023 | 82% | 27% | FY2023 20-F [27, excerpt] |
| 31 Dec 2024 | 87% (or 86% incl. the Advantage Fund) | 26% | FY2024 presentation; matters concluded in 2024 alone returned 108% ROIC [27, excerpt] |

The bases differ between filings (Burford-only vs consolidated, with or without the Advantage Fund) **[S]**. ROIC of 82-95% means gross MOIC on concluded matters of about 1.8-1.95x **[D]** (MOIC = 1 + ROIC).

Group-wide portfolio [31, excerpt] **[S]**:

| Year-end | Group-wide portfolio | Burford-only |
|---|---|---|
| 2020 | $4.6bn | $3.0bn |
| 2021 | $5.3bn | $3.4bn |
| 2022 | $6.1bn | $3.9bn |
| 2023 | $7.17bn | n/f |
| 2024 | $7.39bn | n/f |
| 2025 | $7.48bn | n/f |
| Q1 2026 | $5.62bn | n/f |

Q1 2026 vs end-2025: −24.8% **[S]**. Probably the YPF reversal (see section 4) **[A]**.

#### 3.2 Others

| Funder | Figure | Tag | Source |
|---|---|---|---|
| Omni Bridgeway (ex IMF Bentham) | "Day-1" cash MOIC above 3x on the co-investments sold to Ares (2025); Ares reviewed 400+ completed cases | **[S, excerpt]** (company-reported) | [32] |
| Omni Bridgeway | Losses in 7 of 20 years since listing (FY18-FY20 and HY21 among them); 10-year TSR 17.8% a year vs ASX 7.4% | **[S]** | [17] |
| Omni Bridgeway consolidated profit/(loss), A$m | FY11 22.9; FY12 43.0; FY13 14.1; FY14 10.0; FY15 8.6; FY16 20.9; FY17 15.4; FY18 −11.1; FY19 −36.1; FY20 −11.5; HY21 −69.9 | **[S]** | [17] |
| Litigation Capital Management (LCM) | 2.4x MOIC over a 13.5-year track record | **[S, excerpt]** | [29] |
| LCM, FY2025 | 1.8x MOIC on 12 concluded cases; H1 FY25 3.7x on 7 cases | **[S, excerpt]** | [29] |
| LCM, FY2026 | Net loss on concluded investments A$64m; loss after tax A$166m; net liabilities A$54m (vs net assets A$114m a year earlier) | **[S]** | [30] |
| Juridica | Lifetime gross proceeds $105m by July 2013 | **[S, excerpt]** | [33] |
| Industry-wide | No audited industry-wide return series found (searched GAO, Westfleet, Bloomberg). Bloomberg (Dec 2025): "Few litigation funders have made money as managers historically" (Omni Bridgeway, quoted) | **[S]** | [15] |

### 4. Leading funders: firm-level facts

| Funder | Founded / listing | Capital (where published) | Headline events | Source |
|---|---|---|---|---|
| **Burford Capital** | Guernsey, Sept 2009; AIM from 21 Oct 2009; NYSE from 19 Oct 2020 (first US-listed legal-finance firm) **[S]** | Group-wide portfolio $4.6bn (2020) to $7.5bn (2025) **[S]**; IPO size reported as $130m (one timeline; unverified) **[S, excerpt]** | Acquired Gerchen Keller Capital in Dec 2016 **[S, excerpt]**. YPF/Petersen: SDNY judgment of 15 Sept 2023, $16.1bn against Argentina ($14.3bn Petersen, $1.7bn Eton Park); Burford's share was reported as about $6.2bn. The Second Circuit reversed it on 27 Mar 2026 and the shares fell 47% that day **[S, excerpt]** | [19][34][31] |
| **Omni Bridgeway** (IMF Bentham) | IMF Bentham founded and ASX-listed 2001. Merger with Omni Bridgeway (Netherlands; name dates to 1986) announced Oct 2019 and completed Nov 2019; renamed in 2020 **[S]** | Combined capital "more than $1.5bn" at the merger **[S, excerpt]**; about A$3.5bn raised across 11 funds **[S, excerpt]** | 2025: Ares took 70% of continuation "Fund 9" (about A$320m) **[S, excerpt]** | [32][16] |
| **Litigation Capital Management** | Australian origin; London (AIM) listing 2018 **[S]** | Northleaf facility raised from $100m to $125m **[S]** | Paused fundraising Jun 2025 **[S]**. Run-off from Oct 2026 with no new investments; going-concern warning **[S]** | [30][15] |
| **Juridica Investments** | AIM; "first closed-end fund of its kind" on AIM **[S, excerpt]** (2007 listing year not confirmed) | n/f | Stopped new investments Nov 2015 after disappointing results; wind-up and delisting proposed Nov 2018 **[S, excerpt]** | [33] |
| **Therium** | UK (founding year n/f) | n/f | About 25 staff (Nov 2024). Layoffs Apr 2025. Oct 2025: day-to-day management of a large part of its portfolio passed to Fortress; launched an advisory business **[S]** | [35][15] |
| **Harbour Litigation Funding** | London, 2007 **[S, excerpt]** | £60m fund (2010, headline only) **[S, excerpt]**; third-party capital raised "over $1.54bn" or "over $1.78bn" (two Chambers profiles) **[S, excerpt]** | Reports harder private fundraising (2025) **[S]** | [36][15] |
| **Fortress Investment Group** | Asset manager; legal assets are one strategy | About $6.8bn of legal-asset commitments (Lawdragon 2026) **[S, excerpt]** | Took over day-to-day management of Therium's portfolio (2025) **[S]** | [37][15] |
| **Parabellum Capital** | US, 2012 **[S, excerpt]** | Over $1.8bn committed across six funds by Q2 2024; $450m+ fund (2020); $754m fund (Jan 2024) **[S, excerpt]** | | [37] |
| **Vannin Capital** | Launched June 2011 **[S, excerpt]** | n/f | Fortress link not confirmed | [36] |
| **Augusta Ventures** | London, 2013 or 2014 (sources conflict) **[S, excerpt]** | Raised $150m from a single investor (headline) **[S, excerpt]** | | [36] |
| **Innsworth Capital** | Owned by Elliott **[S]** | n/f | Funded *Merricks v Mastercard*; return cut to 1.5x (see 2.2) **[S]** | [15][25] |
| **Woodsford, Bench Walk, Longford, Balance Legal Capital** | Not verified (searched; only ranking mentions found) | n/f | n/f | [36][37] |

### 5. Share of commercial litigation that is funded

No source seen gives the share of commercial matters or spend that is funded, in the US or in E&W (searched the GAO, Westfleet, Burford surveys and the CJC). Proxies:

- Burford 2016 survey: 28% of private-practice lawyers say their firm has *ever* used litigation finance, four times the 2013 level **[S, excerpt]** [26].
- Validity/ALM survey: 15% of law-firm lawyers have used it (year not stated) **[S, excerpt]** [26].
- Westfleet 2025: about 346 new US commercial deals a year **[S, excerpt]**. Each portfolio covers several matters, so funded matters run to perhaps 1,000-2,000 a year **[A]** (assumes about 100-110 portfolios averaging about 5-15 matters, plus about 240 single matters). Against tens of thousands of significant US commercial suits, that is a low single-digit percentage **[A]**.

### 6. Proposed bands for the game

| Parameter | Low | High | Tag and basis |
|---|---|---|---|
| Single-case price, as a multiple of deployed capital (total returned to funder incl. capital) | 2.0x | 4.0x | **[S]/[A]**: 3x ("capital + 2x") [22]; "3x" standard [23]; 2x anchor [23]; 4x top end **[A]** for early-stage cases |
| Single-case price, as a share of gross recoveries | 20% | 40% | **[S]** [20][22][23] |
| Portfolio price, as a multiple of deployed capital | 1.5x | 3.0x | **[D]/[A]**: Burford example 3.0x [21]; CAT-set 1.5x in Merricks [25]; portfolios priced "lower" [20][22][24] |
| Portfolio price, as a share of gross recoveries | 15% | 30% | **[D]/[A]**: Burford example 30% [21]; the low end assumes roughly half the single-case top **[A]** |
| Australian class-action commission | 20% | 30% | **[S]**: median 25-26%, ALRC 30% [17] |
| Duration (funding to resolution) | 2.0y | 4.5y | **[S]**: WAL 2.1-2.6y [27][28]; Omni 2.6y, class actions 3.7y, up to 4.5y [17] |
| Funder loss rate, by deployed capital | 10% | 20% | **[S]/[A]**: Burford 9.5% [27]; LCM about 50% by count in FY25 [29] suggests smaller funders run higher **[A]** |
| Funder win rate on funded cases (by count) | 50% | 90% | **[S]**: IMF Bentham 89% [16]; LCM 50% (FY25) and 12.5% (FY26) [29][30] |
| Realised gross ROIC on concluded matters | 50% | 100% | **[S]/[D]**: Burford 82-95% cumulative and 108% in 2024 alone [27][28]; LCM 2.4x MOIC (excerpt) [29]; the low end **[A]** for weaker funders |
| Realised gross IRR | 15% | 30% | **[S]**: Burford 26-30% [27][28]; the low end **[A]** |
| Net return to funder investors (after fees and overheads) | −10% | +18% a year | **[S]/[A]**: Omni 17.8% TSR over 10 years [17]; LCM and Juridica losses and run-offs [30][33] |
| Share of US commercial litigation matters funded | 1% (2010) | 5% (2025) | **[A]**: no source; see section 5 |
| Share of E&W commercial matters funded | 1% (2010) | 5% (2025) | **[A]**: no source; E&W funder assets grew about 27% a year 2011-21 [13]; collective actions are funded at close to 100% **[A]** because the CAT opt-out regime needs a funder |
| US commercial new commitments a year | $0.2bn (2008) | $3.2bn (2022 peak) | **[S]** for 2019-2025 [6]-[11][4]; before 2019 **[A]** (see 1.1) |
| UK funder assets | £0.2bn (2011) | £2.2bn (2021) | **[S]** [13] |

Game note **[A]**: from July 2023 (*PACCAR*) until legislation passes, model E&W deals as multiple-based only. In 2024-25, model a funding squeeze: commitments −16% [1], UK CAT filings down from 17 to 4 [15], and retrenchment at Therium and LCM [35][30].

### Sources

1. Bloomberg Law, "Litigation Finance's New Money Fades in 'Tight' Capital Market" (2024 report coverage), Mar 2025. https://news.bloomberglaw.com/litigation/litigation-finances-new-money-fades-in-tight-capital-market (excerpt)
2. Bloomberg Law, "Litigation Finance Industry Shrinks After Years of Growth", 2024. https://news.bloomberglaw.com/litigation/litigation-finance-industry-shrinks-after-years-of-growth (excerpt); Verisk blog https://www.verisk.com/blog/new-article-reports-a-dip-in-commercial-tplf-funding-commitments-in-2023-while-funding-to-law-firms-increased/ (excerpt)
3. Litigation Finance Insider, "The Westfleet Insider 2024 Litigation Finance Market Report", 31 Mar 2025. https://litigationfinanceinsider.com/p/the-westfleet-insider-2024-litigation-finance-market-report
4. Risk & Insurance, "Litigation Finance Capital Commitments Rebound 23% After Two-Year Contraction", 27 Mar 2026. https://riskandinsurance.com/litigation-finance-capital-commitments-rebound-23-after-two-year-contraction/
5. ABA Journal, "BigLaw's share of litigation funding dropped in 2025", 2026. https://www.abajournal.com/news/article/big-laws-share-of-the-litigation-funding-drops-in-2025 (excerpt)
6. Law.com, "Amid buyer's market, litigation funders find traction with smaller firms", 20 Nov 2019. https://law.com/2019/11/20/amid-buyers-market-litigation-funders-find-traction-with-smaller-firms (excerpt)
7. Business Wire, "$2.47 Billion of Capital Deployed Last Year Across U.S. Commercial Litigation Finance Industry", 27 Jan 2021. https://www.businesswire.com/news/home/20210127005148/en ; FindLaw https://www.findlaw.com/legalblogs/strategist/litigation-funding-grew-less-than-expected-in-2020-new-report-says/ (excerpt)
8. PR Newswire (Westfleet), "$2.8 Billion of Capital Deployed Last Year in US Commercial Litigation Finance", 23 Mar 2022. https://prnewswire.com/news-releases/2-8-billion-of-capital-deployed-last-year-in-us-commercial-litigation-finance-as-industry-shows-signs-of-maturity-301508281.html
9. Insurance Journal, "Litigation Funders Deployed $3.2B in U.S. Investments Last Year", 16 Feb 2023. https://www.insurancejournal.com/news/national/2023/02/16/708314.htm ; Westfleet 2022 report PDF (not readable; excerpt only) https://sunflowerstatejournal.com/wp-content/uploads/2024/03/WestfleetInsider-2022-Litigation-Finance-Market-Report.pdf
10. PR Newswire (Westfleet), "$2.7 Billion of Capital Committed in US Commercial Litigation Finance Industry in 2023", 27 Mar 2024. https://prnewswire.com/news-releases/2-7-billion-of-capital-committed-in-us-commercial-litigation-finance-industry-in-2023--302100047.html
11. Legal Funding Journal, "Key Findings from Westfleet's 2024 Litigation Finance Market Report", 26 Mar 2025. https://legalfundingjournal.com/?p=14781
12. US GAO, GAO-23-105210, "Third-Party Litigation Financing: Market Characteristics, Data, and Trends", Dec 2022 (released Jan 2023). https://www.gao.gov/products/gao-23-105210 (excerpt)
13. Civil Justice Council, "Review of Litigation Funding: Final Report", 2 June 2025, para 7.10 and fn 64. https://www.judiciary.uk/wp-content/uploads/2025/06/CJC-Review-of-Litigation-Funding-Final-Report.pdf
14. Solicitors Journal, "Litigation funding after PACCAR: adaptation and growth"; CMS, "Civil Justice Council final report on litigation funding", 2025. https://www.solicitorsjournal.com/sjarticle/litigation-funding-after-paccar-adaptation-and-growth ; https://cms.law/en/gbr/legal-updates/civil-justice-council-final-report-on-litigation-funding-the-key-issues (excerpts)
15. Insurance Journal / Bloomberg, "Litigation Finance Hits a Wall After Bets on Huge Gains Falter", 1 Dec 2025. https://www.insurancejournal.com/news/national/2025/12/01/849297.htm
16. Money Management, "Litigation success rate at 89% for IMF Bentham", Aug 2019; IBISWorld Australia litigation funding; Chambers Litigation Funding 2026 (Australia); Harvard CLP "A Brief History of Litigation Finance". https://www.moneymanagement.com.au/news/funds-management/litigation-success-rate-89-imf-bentham ; https://www.ibisworld.com/australia/market-size/litigation-funding/5446/ ; https://chambers.com/practice-guides/guides/litigation-funding-2026/australia/trends-and-developments (all excerpts)
17. Omni Bridgeway, submission to Treasury on class-action reforms, 5 July 2021 (PDF read in full). https://treasury.gov.au/sites/default/files/2021-10/c2021-176658-omni_bridgeway.pdf
18. Risk & Insurance, "Swiss Re Charts $17 Billion in Litigation Funding in 2021", Dec 2021; Mordor Intelligence and others. https://riskandinsurance.com/swiss-re-charts-17-billion-in-litigation-funding-in-2021-is-it-any-wonder-were-experiencing-social-inflation/ (excerpt)
19. Burford Capital Form 10-K FY2024 (SEC); RNS "Burford Capital Share Trading Begins on NYSE", 19 Oct 2020. https://www.sec.gov/Archives/edgar/data/1714174/000171417425000055/bur-20241231.htm ; https://www.lse.co.uk/rns/burford-capital-share-trading-begins-on-nyse-x7bei9x05uokl7t.html (excerpts)
20. Burford Capital, "Pricing risk: structuring agreements and the cost of legal finance capital", 2019, updated Oct 2024. https://www.burfordcapital.com/insights-news-events/insights-research/pricing-risk-structuring-agreements-and-the-cost-of-legal-finance-capital/
21. Burford Capital, "Legal finance pricing (corporate)" PDF, undated (about 2018-19; PDF read in full). https://www.burfordcapital.com/media/nkmeg1k1/legal-finance-pricing-corporate.pdf
22. Above the Law / Lake Whillans (sponsored), "Litigation Finance: Pricing", 28 May 2020. https://abovethelaw.com/2020/05/litigation-finance-pricing/
23. Above the Law, "3 questions for a litigation finance chronicler, part II", Oct 2021; Corbin Capital whitepaper, 2020. https://abovethelaw.com/2021/10/3-questions-for-a-litigation-finance-chronicler-part-ii/ ; https://www.corbincapital.com/base/common/images/public/LitigationFinanceWhitepaper.pdf (excerpts)
24. Burford, "Portfolio finance: lower cost capital"; Harbour, "Portfolio Funding" PDF. https://burfordcapital.com/insights/insights-container/portfolio-finance-lower-cost-capital ; https://www.harbourlitigationfunding.com/wp-content/uploads/2020/11/Harbour-Portfolio-Funding.pdf (excerpts)
25. CAT, *Merricks v Mastercard* settlement judgment [2025] CAT 28, 20 May 2025; Macfarlanes and Slaughter and May notes. https://www.catribunal.org.uk/judgments/12667716-walter-hugh-merricks-cbe-v-mastercard-incorporated-and-others-judgment-csao ; https://www.macfarlanes.com/what-we-think/102eli5/merricks-v-mastercard-settlement-a-landmark-judgment-and-its-implications-for-funders-102ktdb (excerpts)
26. Business Wire, "Latest Burford Capital Research Shows Explosive Growth...", 3 May 2016; ABA Journal survey coverage. https://www.businesswire.com/news/home/20160503005651/en/ (excerpts)
27. Burford Capital Form 20-F FY2023 and FY2024 results presentation (SEC 8-K ex. 99.2). https://www.sec.gov/Archives/edgar/data/1714174/000171417424000046/bur-20231231x20f.htm ; https://www.sec.gov/Archives/edgar/data/1714174/000171417425000052/bur-20240303xex992.htm (excerpts)
28. Burford Capital Form 20-F FY2022 and 6-K interim 2021. https://www.sec.gov/Archives/edgar/data/1714174/000171417423000037/bur-20221231x20f.htm ; https://www.sec.gov/Archives/edgar/data/1714174/000155837021012339/tmb-20210909xex99d1.htm (excerpts)
29. Quartr, LCM H1 and H2 2025 earnings summaries; Legal Futures, "Litigation funder announces huge loss after cases fail", 2025. https://quartr.com/events/litigation-capital-management-limited-lit-h2-2025_off2msoL ; https://www.legalfutures.co.uk/latest-news/litigation-funder-announces-huge-loss-after-cases-fail (excerpts)
30. Legal Futures, "Listed litigation funder goes into run-off after string of losses", 5 Oct 2026. https://www.legalfutures.co.uk/latest-news/listed-litigation-funder-goes-into-run-off-after-string-of-losses
31. Burford Capital 10-K FY2025 and 10-Q Q1 2026 (SEC). https://www.sec.gov/Archives/edgar/data/1714174/000171417426000007/bur-20251231.htm ; https://www.sec.gov/Archives/edgar/data/0001714174/000171417426000068/bur-20260331.htm (excerpts)
32. Omni Bridgeway, "IMF Bentham and Omni Bridgeway complete merger", 13 Nov 2019; Law.com, 15 Oct 2019; Bloomberg Law and Clifford Chance on the Ares deal, 2025. https://omnibridgeway.com/insights/blog/blog-posts/global/2019/11/13/imf-bentham-and-omni-bridgeway-complete-merger-becoming-a-global-leader-in-disputes-financing ; https://news.bloomberglaw.com/ip-law/ares-omni-bridgeway-close-a-320-million-litigation-finance-deal (excerpts)
33. Law Gazette, "Litigation funder pulls plug on new investments", Nov 2015; LSE RNS "Winding up, delisting", 22 Nov 2018; MoneyWeek, 2013. https://www.lawgazette.co.uk/news/litigation-funder-pulls-plug-on-new-investments/5052259.article ; https://www.lse.co.uk/rns/winding-up-delisting-notice-of-general-meeting-z6sw29igcczfin6.html (excerpts)
34. Bloomberg Law, "Argentina appeals $16 billion verdict"; Sullivan & Cromwell, "Second Circuit Reverses ... Judgment Against Argentina", Apr 2026; Yahoo Finance, Mar 2026. https://www.sullcrom.com/insights/memo/2026/April/Second-Circuit-Reverses-18-Billion-Judgment-Against-Argentina (excerpts)
35. Bloomberg Law, "Litigation Funder Therium Conducts Layoffs Amid Upcoming Shift", Apr 2025; Law Gazette, 2025. https://news.bloomberglaw.com/litigation-finance/litigation-funder-therium-conducts-layoffs-amid-upcoming-shift (excerpts)
36. Wikipedia, "Harbour Litigation Funding"; Chambers profiles; Law.com, "Harbour puts together £60m litigation fund", May 2010; Legal Futures, "Hundreds of millions of pounds pour into third-party litigation funding"; Law Gazette (Augusta). https://en.wikipedia.org/wiki/Harbour_Litigation_Funding ; https://www.legalfutures.co.uk/latest-news/hundreds-of-millions-of-pounds-pour-into-third-party-litigation-funding ; https://www.lawgazette.co.uk/news/funder-augusta-raises-150m-from-single-investor/5066820.article (excerpts)
37. Bloomberg Law, "Parabellum's New $754 Million Litigation Fund Is Among Largest", Jan 2024; Lawdragon 100 Global Leaders in Litigation Finance, 10 Apr 2026. https://news.bloomberglaw.com/business-and-practice/parabellums-new-754-million-litigation-fund-is-among-largest ; https://www.lawdragon.com/guides/2026-04-10-the-2026-lawdragon-100-global-leaders-in-litigation-finance (excerpts)

---

## Part B: Law-firm lending, WIP/receivables monetisation, and US rules on litigation funding (2005-2025)

Compiled 2026-12-09 for Partner Track balance. Tags: **[S]** seen in the cited source this session; **[S, excerpt]** seen only in a search-engine excerpt of that source (page not opened); **[D]** derived (arithmetic shown); **[A]** assumption (basis given). Numbers in [brackets] refer to the source list at the end. Firm-level facts only; no individual is named in connection with any failure.

---

### Topic 1. Law-firm lending and monetisation of WIP and receivables

#### 1.1 Bank lines of credit to law firms

**Structure.**
- Law firms use lines to bridge "intra-year seasonal timing differences between cash distributions and cash collections", and strong firms pay the line down to $0 for a sustained period each year [S, 1]. One lender-marketing page describes an annual clean-up of "30 consecutive days at a zero balance" [S, 2].
- After 2008 most large firms moved from **demand** lines (which the bank can call or freeze at will, and which caught some firms in the Great Recession) to **committed** lines, which banks "almost have to lend" on unless a covenant is breached [S, excerpt, 3][S, excerpt, 4].
- Bank underwriting looks at realization on receivables and WIP ("generally 85% or higher"), whether partners give personal recourse, the partner capital programme and whether a **capital loan programme** is needed [S, 1].

**Borrowing base and advance rates.**
- Asset-based lending generally advances **70-85% of eligible receivables**; unbilled receivables are commonly treated as ineligible [S, excerpt, 5 citing the OCC handbook [6]]. Another general source gives 80-85% [S, excerpt, 7].
- Law-firm-specific guides: banks advance **70-85% of eligible receivables** [S, excerpt, 8]; a construction-law practice manual puts bank approvals at **75-80%** of eligible receivables [S, excerpt, 8].
- Eligibility: invoices over **90 days** are typically excluded, plus disputed bills and over-concentrated clients [S, 2][S, excerpt, 8]. Client trust money and unearned retainers never count [S, 2].
- **WIP / unbilled time:** some banks give "a lower advance against unbilled time" only to firms with a strong realization record [S, 2]; the OCC handbook says work-in-process has limited liquidation value and is often excluded [S, excerpt, 6]. A 2012 SEC-filed business financing agreement (not a law firm) has a separate unbilled-receivables tranche at **prime + 4** [S, excerpt, 9]. A specific percentage advance against law-firm WIP: **not found** (searched "law firm borrowing base work in process advance rate", "unbilled advance rate law firm").

**Pricing.**
- Plaintiff (contingency) firms: bank rates "start at about 3% over prime for the most creditworthy customers"; many banks decline plaintiff firms; bank lines for such firms "usually top out at around $100K" (2016) [S, 10].
- Small-business/law-firm lines (2026 lender page): bank line **8-14% APR**, online line 12-22%, SBA CAPLine 10-13% [S, 2]. With prime at 6.75-7.00% in 2026 [S, 11], that is roughly **prime + 1 to prime + 7** [D: 8 - 7.00 = 1.0; 14 - 6.75 = 7.25].
- Wells Fargo small-business range of **prime + 1.75% to prime + 9.75%** (general, not law-firm) [S, excerpt, 12].
- Large-firm (Am Law) facility pricing over LIBOR/SOFR: **not found** (searched "law firms LIBOR plus line of credit", "law firm credit facility pricing 2009"). Benchmarks for non-law corporate revolvers in 2009: LIBOR + 250 bp with a 3.9% floor; another raised from LIBOR + 35 bp to + 225 bp in 2008-09 [S, excerpt, 13]. A 2010 report said a bond issue let one firm borrow below its bank-loan rate and that a large law-firm lender had been criticised for high rates [S, 14].
- Partner capital loans: one law-firm finance blog cites **prime + 1-3%** (written when that meant 9-11%) [S, excerpt, 15]; Citi runs an unsecured partner capital loan programme, rate not given [S, excerpt, 15]. A "prime minus" capital loan: **not found**.

**Prime rate (index) history, FRED series DPRIME** [S, 11]:

| Period | Prime | Annual average |
|---|---|---|
| 2005 | 5.25% → 7.25% (Dec) | 6.19% |
| 2006-07 | 8.25% peak (Jun 2006-Sep 2007) | 7.96% / 8.05% |
| 2008-12-16 to 2015-12-16 | 3.25% flat | 3.25% (2009-2015) |
| 2016-19 | 3.50% → 5.50% (Dec 2018) → 4.75% | 3.51 / 4.10 / 4.90 / 5.29% |
| 2020-03 to 2022-03 | 3.25% | 3.53% (2020), 3.25% (2021) |
| 2022-23 | 3.50% → 8.50% (Jul 2023) | 4.85% / 8.20% |
| 2024-25 | 8.50% → 7.50% (Dec 2024) → 6.75% (Dec 2025) | 8.31% / 7.37% |

SOFR annual averages [S, 11]: 2018 1.98, 2019 2.20, 2020 0.36, 2021 0.04, 2022 1.64, 2023 5.01, 2024 5.15, 2025 4.24 (%). Prime minus SOFR runs about 3.0-3.2 points [D: 2024 8.31 - 5.15 = 3.16; 2019 5.29 - 2.20 = 3.09].

**Covenants (lender marketing description, 2026)** [S, 2]: limits on distributions while drawn or when coverage slips; a minimum level of partner capital; notice on an equity partner's departure (some agreements let the bank cut the line when a named partner leaves); monthly/quarterly aging of billed and unbilled fees by client and realization by partner; retired-partner payments counted as debt and subordinated; minimum debt-service coverage **1.25x** for smaller or newer firms; annual clean-up.

**Guarantees.** Banks usually ask each equity partner to guarantee the line, sometimes limited to the partner's ownership share; online lenders want a guarantee from any 20%+ owner; non-equity partners and associates are not asked [S, 2]. Specialist lenders: "expect that all firm partners or shareholders will execute a boilerplate" personal guaranty [S, 10]. Cross-default clauses in law-firm facilities: **not found** as a sourced statement (searched with "cross default law firm credit").

#### 1.2 Industry debt levels (Citi Private Bank Law Firm Group)

- Average bank debt per equity partner **$77,600 (2008) → $49,700 (2014)**, a 36% fall; survey of 130 firms [S, 16]. [D: 49,700 / 77,600 = 0.640, so -36%.]
- Average capital contribution per equity partner **$383,300 in 2013**, 92% higher than a decade earlier [S, 16].
- 2019 follow-up (60 firms): bank debt per equity partner **$94,000 end-2008 → $57,000 end-2018** [S, excerpt, 17].
- Partners contribute roughly **30-35% of their earnings** as capital [S, excerpt, 17]; only about 15% of firms return departing partners' capital in a lump sum [S, excerpt, 17].
- Citi's head of law-firm advisory (2017 interview): high debt is "a complicating factor and not necessarily a precipitating factor" in failures; Citi was involved with about a dozen former Am Law 200 firms that failed; demand growth ~0.5%/yr from 2010 versus ~4% before 2008 [S, 18].
- Wells Fargo Legal Specialty Group: 2020 surge in requests for line increases, mostly precautionary [S, excerpt, 4]; more than 50% of surveyed firms cut or delayed partner capital contributions in 2020 [S, excerpt, 4]. A Wells Fargo survey figure on debt per partner: **not found**.

#### 1.3 Failures where debt mattered (firm-level)

**Dewey & LeBoeuf (2012).**
- April 2010: **$125 million** private-placement bond issue to refinance bank debt, bought mainly by insurance companies; bonds can run 10-15 years versus banks' 3-5 [S, 14].
- Bank line **$100 million, about $75 million drawn**, lenders later sold parts of the debt [S, excerpt, 19].
- Chapter 11 filed **2012-05-28**: **$225 million** owed to secured lenders, **$90 million** other claims, **$255 million** accounts receivable, **$13 million** cash [S, 20]. [D: secured debt / receivables = 225 / 255 = 88%.] Reports later cite ~$150 million of secured notes after an April 2012 consolidation; sources disagree [S, excerpt, 19].

**Howrey (2011).**
- Partners voted to dissolve in March 2011; creditors filed an involuntary Chapter 7 the next month; later converted to Chapter 11 [S, excerpt, 21].
- Secured lender (Citibank) claim reported at about **$40 million** (other reports $49 million) [S, excerpt, 21]; a report says the firm had borrowed beyond its line entitlement in 2009 [S, excerpt, 21].
- January 2012: estate expected to collect **$17.3 million of $30.3 million** unpaid bills [S, excerpt, 21]. [D: 17.3 / 30.3 = 57% realization on receivables in a wind-down.]

Other collapse mechanisms named by Citi: borrowing to fund space for planned growth (a firm shrank from ~900 to ~600 lawyers holding double the space needed), and concentration in a practice that vanished in 2007-08 [S, 18].

#### 1.4 Specialist lenders to contingency-fee firms

- Rates: one lender's "standard lending rate is 18%" (2006); another 17-20% p.a.; a case-expense lender 13.5-15% effective p.a. (2013); recourse lawyer loans roughly **15-20% p.a.** overall [S, 22].
- 2016 practitioner article: financiers "peg their rates at 17% to 24% plus the LIBOR" (LIBOR then 0.54%); origination points **1-5%**; on default rate +5-7 points; long defaults can exceed **30%** effective; penalty points can exceed 5% of each missed payment [S, 10]. Example: a $1 million loan netting ~$925,000 cash, or $700,000 with prepaid interest [S, 10].
- Non-recourse lender: about **18-22% p.a.** [S, excerpt, 23]. Non-recourse case funding fee of **75-125% of the amount funded**; ~$1 per $1 funded three years into a successful complex case [S, 22].
- Recourse norm: lawyer-lending is mostly **full recourse**, secured by personal guaranties and a perfected security interest in substantially all firm assets, including receivables; recourse means less case-level diligence [S, excerpt, 23][S, 22]. The non-recourse segment was described as small and probably shrinking (c. 2013) [S, 22].
- Scale: more than **250** law firms borrowed on pending cases in New York, 2000-2010; one lender had "more than $200 million" outstanding (2010); average line **$1.5 million**; another lender's typical loan **$2-3 million**; specialists claim to lend **4-5x** what a bank will [S, 22].
- Interest on case loans is often passed to clients as a litigation expense where ethics opinions permit [S, 22].

**Post-settlement / fee-receivable advances.** A funder buys an already-earned fee receivable ("legal receivable factoring"); one funder-oriented page gives **1.5-2% per month** post-settlement versus **>3% per month** pre-settlement; typically 10-50% of a fee is purchased [S, excerpt, 24]. All marketing figures.

**Law-firm portfolio funding.** The funder commits to a portfolio, pays a share of fees and expenses as incurred, is a passive investor, and cross-collateralises (losses recovered from the next winner); portfolio pricing is lower than single-case pricing because of diversification [S, excerpt, 25]. Burford committed over **$330 million** to portfolio and complex arrangements in 2016 [S, excerpt, 25]. Portfolio return/pricing figures: **not found**.

**UK disbursement funding.** Secured loans to SRA-regulated firms for expert reports and court fees; one lender cut its rate from **15% to 10% p.a.** for commercial clients in 2018 and charges £75 per drawdown [S, excerpt, 26]; one lender founded 2020 had funded 16,000+ claims by 2025 [S, excerpt, 26]; two lenders in this market later failed [S, excerpt, 26]. Other lenders' rates: **not found**.

#### 1.5 Factoring benchmark (general business)

Advance **70-95%** of invoice (70-80% most common; 80% typical UK); fee **1-5% per invoice** (1.5-4% typical), often 1.5% for the first 30 days plus increments per further 10 days [S, excerpt, 27]. All vendor sources.

#### 1.6 How it appears in the books

- **Recourse loan (bank line, specialist lawyer loan):** a liability of the firm; repayable whatever the outcome; interest is a firm expense (or recharged as a case expense where allowed) [S, 22][S, 10]. Game entry: Dr Cash / Cr Loan payable on draw; Dr Interest expense / Cr Loan payable (or Cash) monthly; guarantees make partners the backstop [A: standard double-entry; ties to ADR-0003].
- **Non-recourse funding:** repayable only on success; above usury limits because not a loan in most states [S, 28]. Game treatment [A]: record the advance as a contingent funding liability; on a win, pay the contracted return from the fee (Dr Liability + Dr Funding cost / Cr Cash); on a loss, extinguish it (Dr Liability / Cr Funding gain). Basis: no authoritative law-firm GAAP source found; most US firms report on a cash or modified-cash basis [A].
- **Client money** never secures a firm loan and never counts in the borrowing base [S, 2] (consistent with ADR PT-0005).

---

### Topic 2. US rules on litigation funding and fee sharing

#### 2.1 ABA Model Rules and guidance

- **Rule 5.4** bars sharing legal fees with non-lawyers and non-lawyer ownership; some state ethics committees find non-recourse loans to lawyers in tension with 5.4(a) [S, 22]. **Rule 1.8(e)**: a lawyer may advance court costs and expenses, repayment contingent on outcome [S, 22]. **Rule 1.8(i)** (no proprietary interest in the cause of action, except a lien and a reasonable contingent fee): text not opened this session; **not seen** [A: standard Model Rule wording].
- **Ethics 20/20 white paper on alternative litigation finance**: released 2011-12-27, filed as an informational report for the **February 2012** Midyear Meeting; no rule change; urges care with core duties [S, excerpt, 29].
- **ABA Best Practices for Third-Party Litigation Funding**: adopted **2020-08-03**, 366-10; written agreements stating non-recourse terms; settlement control stays with the client; not a disciplinary standard; no position on permissibility or disclosure [S, 30].
- **ABA Formal Opinion 484** (2018-11-27): a lawyer may refer a client to a fee-financing company; if the lawyer owns an interest in it, Rule 1.8(a) (business transaction with a client) applies; a financing fee deducted from the lawyer's payment is not fee sharing [S, excerpt, 31].

#### 2.2 New York (the player's home)

- **Judiciary Law §489(2)** safe harbour added in **2004**: champerty (§489(1)) does not apply to purchases of claims/securities for an aggregate price of at least **$500,000** [S, excerpt, 32]. *Justinian Capital v WestLB* (App. Div. 2015; Court of Appeals **2016**, 28 NY3d 160): requires a binding, bona fide obligation to pay ≥$500,000, not a price contingent on the suit [S, excerpt, 32].
- **NYC Bar Formal Opinion 2018-5**: a lawyer-funder agreement where the funder's payment depends on the lawyer receiving fees in one or more matters violates Rule 5.4(a); a traditional recourse loan repayable regardless of outcome is not covered [S, excerpt, 33]. Issue date not seen; a critique dated 2018-08-31 calls it "recently issued" [S, 34] [D: from ≈ 2018-07/08]. It is an advisory bar opinion, not a court rule.
- **NYC Bar Litigation Funding Working Group** (formed 2018-10) report of **2020-02-28**: two alternative Rule 5.4 amendments, both to permit lawyer funding; rejects mandatory disclosure of commercial funding [S, excerpt, 33]. Adoption of either amendment: **not found**.
- **NY Consumer Litigation Funding Act** (A804-C/S1104A): signed **2025-12-19**, effective 180 days later [S, excerpt, 35] [D: ≈ 2026-06]; caps the funder's recovery at **25% of the consumer's gross recovery**; bars the consumer's lawyers from holding an interest in the funder; consumer only, not commercial [S, excerpt, 35]. Earlier: 2005 Attorney General assurance with nine consumer funders [S, 28].

#### 2.3 Champerty elsewhere

- **Minnesota**: common-law champerty abolished, *Maslowski v Prospect Funding*, **2020-06-03** [S, excerpt, 36].
- States where champerty still bites litigation finance (one list): Alabama, Kentucky, Missouri, Mississippi, Pennsylvania (plus Minnesota before 2020); "approximately 11 to 14" states overall [S, excerpt, 37]. **Delaware**: sources conflict on whether champerty applies to commercial funding [S, excerpt, 37]; the specific 2016 Delaware decision: **not confirmed**.
- **North Carolina** HB 315 (Prohibit Litigation Investments Act): first state ban on third-party funding in civil proceedings, effective **2026-06-22** [S, 38]. (After the dossier window; listed for the game's post-2025 timeline.)

#### 2.4 Disclosure rules

- **Wisconsin** 2017 Act 235, §804.01(2)(bg): enacted 2018-04-03, effective ≈ **2018-04-05**; first state to require disclosure of any funding agreement without a request [S, excerpt, 39].
- **West Virginia**: 2019 registration of funders (Consumer Credit and Protection Act art. 6N); **2024** amendment adds automatic disclosure [S, excerpt, 40]; consumer fee capped at 18% p.a. of the advance, no fees after 42 months [S, excerpt, 24].
- **N.D. California**: **2017** standing order, disclosure of funding in class/collective/representative actions [S, excerpt, 41]. Month: not seen.
- **D. New Jersey** L.Civ.R. 7.1.1: adopted **2021-06-21**; funder identity, whether funder approval is needed for decisions, brief description of its interest [S, excerpt, 41].
- **D. Delaware** (Chief Judge standing order): **2022-04-18**, similar to New Jersey, applies to that judge's cases [S, excerpt, 41].
- **Montana** (2023 disclosure; 2025 further law), **Indiana** (HB 1160, disclosure and no funder control; year not confirmed), **Louisiana** (registration and disclosure; year/act number conflicting), **Kansas** SB 54 (**2025**, disclosure within 30 days), **Georgia** SB 69 (2025; effective **2026-01**; registration, disclosure, funder of ≥$25,000 jointly liable for sanctions) [S, excerpt, 40]. Sources disagree on classification; treat years as approximate.
- **Federal**: Litigation Transparency Act, H.R. 1109, introduced **2025-02-07**; a substitute posted 2025-11-14; markup did not reach a vote [S, excerpt, 42]. A 2024 predecessor: not confirmed. **Tillis tax** (Tackling Predatory Litigation Funding Act, 2025): top rate 37% + 3.8% (40.8%), later 31.8%, added to the Senate reconciliation bill in June 2025 and struck by the parliamentarian; sponsor said in Oct 2025 he would try again [S, excerpt, 43].

#### 2.5 Consumer funding statutes (brief)

Ohio §1349.55 (2008, after *Rance v Hocking* [A: from general knowledge, not seen]; no rate cap; replaced by ch. 1357 in 2026); Maine (2007/08) and Nebraska (2010) disclosure/attorney-involvement models; Oklahoma (2013, 36-month fee cap); Tennessee (2014, $360 per $1,000 plus 10% servicing); Arkansas (2015, 17% cap, effectively ended the market); Indiana (2016, 36% ceiling); Vermont (2016) [S, excerpt, 44][S, 45 for the statute list]. Consumer rates reported at **36-124%** [S, 28].

#### 2.6 Outside ownership and lawyer-owned funders

- **Arizona**: Rule 5.4 abolished by order of **2020-08-27**; ABS licensing under ACJA §7-209 effective **2021-01-01**; first licences March 2021; 114 active ABSs by end-2024 [S, excerpt, 46].
- **Utah**: regulatory sandbox (Standing Order 15) effective **2020-08-14**; entities get a waiver of 5.4 and/or UPL; due to expire 2027, later extended [S, excerpt, 46].
- **District of Columbia** Rule 5.4(b): non-lawyers may hold a financial interest or management role only if the organisation's sole purpose is legal services, all agree in writing to the Rules, and lawyers take responsibility; Comment [8]: no passive investors buying a share of profits [S, 47]. From: before 2005 [A: rule long predates the game; exact year not seen].
- **New York**: Rule 5.4 unchanged as far as found; a NY firm cannot take passive outside equity [A: no adoption of the 2020 working-group options found].
- **Lawyer-owned funder funding its own firm's cases**: no direct authority found. Nearest: Opinion 484 (lawyer-owned financing company → Rule 1.8(a) duties) [S, excerpt, 31]; NY's 2025 consumer act bars the consumer's lawyers from owning the funder [S, excerpt, 35]; 1.8(i) bars a proprietary interest beyond a contingent fee [A]. Game assumption [A]: a NY firm may not run an affiliated funder that takes a contingent return on its own matters; it may lend on recourse terms or refer to an unrelated funder.

#### 2.7 Dated rules for the game

| Jurisdiction | Rule | From | To | Effect in game | Tag |
|---|---|---|---|---|---|
| US (ABA model) | MR 5.4: no fee sharing / non-lawyer ownership | ≤2005-01 | open | Baseline: no outside equity; fee-contingent funding to firm risky | [A] (rule predates game) |
| US (ABA model) | MR 1.8(e): advance costs contingent on outcome | ≤2005-01 | open | Firm may fund client case costs from its own cash or loans | [S, 22] |
| New York | Jud. Law §489(2) $500k safe harbour | 2004 | open | Claim purchases ≥$500k (actually paid) outside champerty | [S, excerpt, 32] |
| New York | *Justinian* (Ct App) | 2016-10 | open | Safe harbour needs a bona fide ≥$500k obligation | [S, excerpt, 32] |
| US (ABA) | Ethics 20/20 ALF white paper | 2012-02 | open | Flavour: guidance, no rule change | [S, excerpt, 29] |
| Wisconsin | §804.01(2)(bg) disclosure | 2018-04 | open | Funding disclosed in WI cases | [S, excerpt, 39] |
| New York City | NYC Bar Op. 2018-5 | 2018-08 | open (advisory) | Fee-contingent portfolio funding to NY firm = 5.4 risk; recourse loans fine | [D, 33, 34] |
| US (ABA) | Formal Op. 484 | 2018-11 | open | Lawyer-owned fee-finance co. → 1.8(a) duties | [S, excerpt, 31] |
| West Virginia | Funder registration; 18% consumer cap | 2019 | open | Consumer funding regulated | [S, excerpt, 40, 24] |
| West Virginia | Automatic disclosure | 2024 | open | Disclosure | [S, excerpt, 40] |
| N.D. Cal. | Class-action funding disclosure | 2017 | open | Disclosure in class actions | [S, excerpt, 41] |
| NYC Bar | Working group report (two 5.4 options) | 2020-02 | open | Flavour only; no rule change found | [S, excerpt, 33] |
| Minnesota | *Maslowski*: champerty abolished | 2020-06 | open | Funding enforceable in MN | [S, excerpt, 36] |
| US (ABA) | TPLF Best Practices | 2020-08 | open | Funding agreements in writing, client controls settlement | [S, 30] |
| Utah | Regulatory sandbox | 2020-08 | 2027+ (extended) | Outside ownership possible in UT entities | [S, excerpt, 46] |
| Arizona | ABS (Rule 5.4 abolished) | 2021-01 | open | Outside equity possible via AZ ABS | [S, excerpt, 46] |
| D. New Jersey | L.Civ.R. 7.1.1 | 2021-06 | open | Disclosure | [S, excerpt, 41] |
| D. Delaware | Chief Judge standing order | 2022-04 | open | Disclosure in that judge's cases | [S, excerpt, 41] |
| Federal | Tillis tax on funder profits | 2025-06 | 2025-07 (struck) | Event: proposed 40.8%/31.8% tax, dropped | [S, excerpt, 43] |
| Federal | Litigation Transparency Act (H.R. 1109) | 2025-02 | open (not enacted) | Event only | [S, excerpt, 42] |
| Kansas | SB 54 disclosure | 2025 | open | Disclosure | [S, excerpt, 40] |
| Georgia | SB 69 registration/disclosure | 2026-01 | open | Disclosure; funder liability | [S, excerpt, 40] |
| New York | Consumer Litigation Funding Act | 2026-06 | open | Consumer funder recovery ≤25%; lawyers may not own the funder | [D, 35] |
| North Carolina | HB 315 ban on TPLF | 2026-06 | open | Third-party funding barred | [S, 38] |
| District of Columbia | Rule 5.4(b) non-lawyer partners, no passive investors | ≤2005-01 | open | DC office could have non-lawyer partners | [S, 47; from: A] |

---

### Proposed bands for the game

All [A] unless stated; each anchored on the sourced figures above.

| Item | Proposed band | Basis |
|---|---|---|
| Advance rate, billed receivables ≤90 days | **75%** (range 70-80%; 0% over 90 days) | 70-85% ABL; 75-80% law-firm [S, excerpt, 5, 8]; 90-day cut-off [S, 2] |
| Advance rate, WIP (unbilled) | **0%** default; **20%** (range 10-30%) only for firms with realization ≥85% and 3+ years' history | "Often excluded" / "lower advance" [S, excerpt, 6][S, 2]; 85% realization test [S, 1]; percentage itself [A] |
| Wind-down realization on receivables | 55-65% | Howrey 57% [D] |
| Bank line spread over prime, 2005-07 | +0.5 to +2.0 (all-in ≈ 7-10%) | prime 6.2-8.25% [S, 11]; spread [A] from prime+1-3 partner-loan and prime+3 plaintiff-firm figures [S, 10, 15] scaled down for commercial firms |
| 2008-15 (low rates) | +1.5 to +3.0 with a **5% floor** (all-in 5-6.25%) | prime 3.25% [S, 11]; floors common in 2009 (3.9% example) [S, excerpt, 13]; post-crisis repricing [A] |
| 2016-19 | +1.0 to +2.5 (all-in ≈ 4.5-8%) | prime 3.5-5.5% [S, 11]; competition for committed lines [A] |
| 2020-21 | +1.0 to +2.5, floor 4% | prime 3.25% [S, 11] |
| 2022-25 | +0.5 to +2.0 over prime (or SOFR +3.5 to +5) (all-in ≈ 6-10.5%) | prime 3.5-8.5%; prime−SOFR ≈ 3.1 [D]; bank line 8-14% APR in 2026 [S, 2] |
| Small/new firm (≤10 lawyers) premium | +1.0 to +3.0 on top of era spread; all equity partners guarantee | bank line 8-14% vs online 12-22% [S, 2]; guarantees [S, 2, 10] |
| Partner capital loans | prime + 0 to +2 (bank pays firm, partner owes bank) | prime + 1-3 blog [S, excerpt, 15] [A: large-firm programmes cheaper] |
| Covenants | max draw = borrowing base; 30-day annual clean-up; DSCR ≥1.25x; min partner capital; distributions frozen on breach | [S, 2] |
| Specialist recourse lender (contingency-style) | **15-20% p.a.** + 1-5% origination; default +5 points | [S, 22][S, 10] |
| Specialist non-recourse / case funding | 18-24% p.a. equivalent, or 75-125% of funded amount on success | [S, excerpt, 23][S, 22] |
| Post-settlement fee advance | 1.5-2% per month (18-24% p.a. [D: 1.5×12, 2×12]) | [S, excerpt, 24] |
| Portfolio funding to a NY firm with fee-contingent repayment | Available pre-2018-08; from 2018-08 carries a regulatory-risk event (5.4) unless structured as recourse | [S, excerpt, 33] |

---

### Sources

1. CIBC, "How banks assess the creditworthiness of law firms" (undated, ©2026). https://us.cibc.com/en/commercial/cibc-insights/financing/how-banks-assess-the-credit-worthiness-of-law-firms.html
2. Bay Street Lending, "Line of credit for law firms" (2026, lender marketing). https://www.baystreetlending.com/lending-resources/line-of-credit-for-law-firms
3. ABA Journal, "Law firms collect larger capital contributions..." (excerpt). https://www.abajournal.com/news/article/law_firms_collect_larger_capital_contributions_and_are_slower_to_repay_depa
4. Law.com, "As firms scramble for cash, banks' phones are ringing off the hook" (2020-04-20; paywalled, excerpt). https://law.com/2020/04/20/as-firms-scramble-for-cash-banks-phones-are-ringing-off-the-hook-405-58413
5. EQ Funding, "Loan types for a professional services firm" (excerpt). https://www.eqfunding.com/blog/professional-services-firm-loans-no-hard-assets
6. OCC, Comptroller's Handbook: Asset-Based Lending (excerpt). https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/asset-based-lending/pub-ch-asset-based-lending.pdf
7. US Finance Calculators, revolving credit borrowing base (excerpt). https://usfinancecalculators.com/blog/commercial-revolving-credit-facility-calculator/
8. TechBullion law-firm credit line guide; vLex construction-law manual §1.10.5.2.1 (excerpts). https://techbullion.com/law-firm-credit-line-a-practical-guide-for-legal-practices/ ; https://law-journals-books.vlex.com/vid/section-1-10-5-1038821200
9. SEC EDGAR, Fourth Amended and Restated Business Financing Agreement (2012, excerpt). https://www.sec.gov/Archives/edgar/data/1540400/000119312512212179/d45301dex1018.htm
10. Advocate Magazine, "Litigation financing: Risk vs. reward" (July 2016). https://advocatemagazine.com/article/2016-july/litigation-financing-risk-vs-reward
11. FRED, series DPRIME and SOFR (downloaded CSV). https://fred.stlouisfed.org/series/DPRIME ; https://fred.stlouisfed.org/series/SOFR
12. BOSS Magazine, line of credit for law firms (excerpt). https://thebossmagazine.com/post/line-of-credit-law-firm-sustainable-growth/
13. SEC EDGAR, Highwoods Properties 10-Q 2009; Legg Mason 8-K 2009 (excerpts). https://www.sec.gov/Archives/edgar/data/0000921082/000092108209000036/hiw3q09_final.htm
14. ABA Journal, "Dewey Refinances Its Debt in $125M Bond Offering" (2010-04-19). https://abajournal.com/news/article/dewey_refinances_its_debt_in_125m_bond_offering
15. LeanLaw, partner capital contributions; Clio, law firm financing (excerpts). https://www.leanlaw.co/blog/the-financial-mechanics-of-partner-capital-contributions-how-theyre-valued-paid-and-recorded/ ; https://www.clio.com/blog/law-firm-financing/
16. ABA Journal, "Law firms rely less on bank loans after Dewey collapse" (2015-07-20). https://www.abajournal.com/news/article/law_firms_rely_less_on_bank_loans_after_dewey_collapse
17. Law.com, "Law Firm Debt Levels Shrink as Partners Put More Skin in the Game" (2019-11-07, excerpt); Global Legal Post (excerpt). https://law.com/2019/11/07/law-firm-debt-levels-shrink-as-partners-put-more-skin-in-the-game ; https://www.globallegalpost.com/news/partners-steer-away-from-debt-in-wake-of-dewey-failure-33660709
18. Harvard CLP, The Practice, "Bank on More Failures" (Mar/Apr 2017). https://clp.law.harvard.edu/knowledge-hub/magazine/issues/why-law-firms-collapse/bank-on-more-failures
19. ABA Journal, Dewey credit-line reports (excerpts). https://www.abajournal.com/news/article/report_deadline_looms_for_dewey_to_renegotiate_100m_credit_line_another_par
20. ABA Journal, "Dewey files for bankruptcy, lists more than $300M in debt" (2012-05-29). https://abajournal.com/news/article/dewey_files_for_bankruptcy_lists_more_than_300m_in_debt
21. Law.com / Law360 Howrey coverage (excerpts). https://law.com/international-edition/2011/06/29/the-fall-of-howrey-how-did-the-leading-us-law-firm-lose-its-way ; https://www.law.com/americanlawyer/almID/1202545635792/
22. UCLA Law Review, "Re-Re-Financing Civil Litigation: How Lawyer Lending Might Remake the American Litigation Landscape, Again". https://www.uclalawreview.org/re-re-financing-civil-litigation-how-lawyer-lending-might-remake-the-american-litigation-landscape-again/
23. Plaintiff Magazine / Bloomberg Law commentary on lawyer lending (excerpts). https://plaintiffmagazine.com/recent-issues/item/litigation-financing-risk-vs-reward ; https://news.bloomberglaw.com/us-law-week/a-new-litigation-financing-solution-is-available-to-law-firms
24. LegalFunding.com, Lawfold (excerpts, funder marketing). https://www.legalfunding.com/news/post-settlement-funding ; https://lawfold.com/lawsuit-funding/
25. Burford Capital, "How law firms use portfolio finance"; "Portfolio finance: lower cost capital" (excerpts). https://www.burfordcapital.com/insights-news-events/insights-research/how-law-firms-use-portfolio-finance/
26. Legal Futures (Temple Funding rate cut; Fenchurch Legal) (excerpts). https://www.legalfutures.co.uk/associate-news/temple-funding-announces-reduction-in-interest-rate-from-15-to-10-per-annum-for-commercial-clients-disbursement-funding/print/
27. FreightWaves, Aspire, Startups.co.uk factoring guides (excerpts). https://www.freightwaves.com/checkpoint/factoring-advance-rate/
28. NYSBA, "New York's Unregulated Litigation Lending Industry". https://nysba.org/new-yorks-unregulated-litigation-lending-industry/
29. ABA Ethics 20/20 summary of actions; ABA Journal (excerpts). https://www.americanbar.org/groups/professional_responsibility/committees_commissions/aba-commission-on-ethics-20-20/work_product/
30. D&O Diary, "ABA Adopts Third-Party Litigation Funding Best Practices Proposal" (2020-08-04). https://www.dandodiary.com/2020/08/articles/litigation-financing-2/aba-adopts-third-party-litigation-funding-best-practices-proposal/
31. ABA Journal, fee financing / Formal Op. 484 (excerpts). https://www.abajournal.com/magazine/article/fee-financing-avoiding-pitfalls
32. NY Courts, *Justinian Capital SPC v WestLB AG* (2015, 2016) (excerpts). https://nycourts.gov/REPORTER/3dseries/2016/2016_07047.htm
33. NYC Bar, Formal Op. 2018-5 and Litigation Funding Working Group report (pages did not render; excerpts). https://www.nycbar.org/reports/report-to-the-president-by-litigation-funding-working-group/
34. NYLJ, "New Ethics Opinion on Litigation Funding Gets It Wrong" (2018-08-31). https://www.law.com/newyorklawjournal/2018/08/31/new-ethics-opinion-on-litigation-funding-gets-it-wrong
35. Insurance Journal; Lewis Brisbois; NY Senate A804 (excerpts). https://www.nysenate.gov/legislation/bills/2025/A804 ; https://www.insurancejournal.com/news/east/2026/01/07/853304.htm
36. Justia, *Maslowski v Prospect Funding Partners* (2020) (excerpt). https://law.justia.com/cases/minnesota/supreme-court/2020/a18-1906.html
37. FindLaw, "The Continuing Struggle Over Litigation Funding"; Dinsmore (excerpts). https://www.findlaw.com/legal/practice/financing-a-law-firm/the-continuing-struggle-over-litigation-funding.html
38. ProAssurance, "North Carolina is the First State to Ban Third-Party Litigation Funding". https://proassurance.com/knowledge-center/north-carolina-is-the-first-state-to-ban-third-party-litigation-funding
39. Wisconsin Legislature, 2017 Act 235; Skadden alert (excerpts). https://docs.legis.wisconsin.gov/2017/related/acts/235
40. Actuary.info, Bloomberg Law, CaseGlide state disclosure summaries (excerpts). https://actuary.info/insights/litigation-funding-disclosure-rules-states-pc-claims ; https://caseglide.com/answers/litigation-funding-disclosure-requirements/
41. D.N.J. Order 7.1.1; Above the Law on Delaware; FJC TPLF report (excerpts). https://www.njd.uscourts.gov/sites/njd/files/Order7.1.1%28signed%29.pdf ; https://abovethelaw.com/2022/05/litigation-funding-disclosure-in-delaware-emerging-standard
42. Rep. Issa press release; IPWatchdog (excerpts). https://issa.house.gov/media/press-releases/issa-house-colleagues-launch-reform-third-party-financed-civil-litigation ; https://ipwatchdog.com/2026/01/14/issas-latest-litigation-funding-bill-debated-house-judiciary-vote/
43. Bloomberg Law, "Litigation Finance Tax Cut Out of GOP Tax Bill by Senate Referee"; Sen. Tillis release 2025-05-22 (excerpts). https://news.bloomberglaw.com/capital-markets/litigation-finance-tax-cut-out-of-gop-tax-bill-by-senate-referee
44. National Law Review, NAMIC, ABA Journal on consumer funding statutes (excerpts). https://www.abajournal.com/news/article/indiana_and_vermont_regulate_consumer_litigation_funding ; https://namic.org/pdf/publicpolicy/190128_LitigationLendingUpdate.pdf
45. Federal Judicial Center, "Third-party litigation financing: state laws". https://www.fjc.gov/content/333093/third-party-litigation-financing-state-laws
46. Arizona Supreme Court press release 2021-03-17; IAALS; Stanford Law (excerpts). https://www.azcourts.gov/Portals/0/201/Press%20Releases/2021/031721ABScorrected.pdf ; https://law.stanford.edu/2025/06/02/regulatory-innovation-at-the-crossroads-five-years-of-data-on-entity-regulation-reform-in-arizona-and-utah/
47. D.C. Bar, Rule 5.4 Professional Independence of a Lawyer. https://www.dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/law-firms-and-associations/professional-independence-of-a-lawyer

---

## Part C: England and Wales funding rules (CFAs, ATE, DBAs, third-party funding, PACCAR)

Compiled 2026-12-09 from public sources. Tags: **[S]** seen in the cited source this session; **[S-x]** seen only in a search-result excerpt (not the page itself); **[D]** derived (arithmetic shown); **[A]** assumption (basis given). Source numbers refer to the list at the end. Only firms and courts are named; no individual is named in connection with misconduct.

Game frame: campaign runs 2005-01 to 2034-12. At game start (2005-01) England and Wales runs the *recoverable* CFA/ATE regime (loser pays the success fee and ATE premium); this switches off for most new agreements in 2013-04.

---

### 1. Conditional fee agreements (CFAs)

| Point | Detail | Tag |
|---|---|---|
| First lawful CFAs | Conditional Fee Agreements Order 1995; press account says in force 5 July 1995 for personal injury, insolvency and ECHR cases; max success fee 100% of base fee. | [S-x] [3] |
| Extended to all civil claims | CFA Order 1998 allowed CFAs in all civil claims except specified family proceedings. | [S-x] [3] |
| Recoverability from loser | Access to Justice Act 1999 s.27 (Royal Assent 27 July 1999) substituted CLSA 1990 s.58 and added s.58A; Hansard (2 March 2000) says implementation "in April this year" and max success fee stays 100%. Exact day 1 April 2000 not seen in a primary source. | [S-x] [3]; 2000-04 [A: Hansard "April", conventional 1 April start] |
| Pre-2013 mechanics | Policies/CFAs before 1 April 2013: premium and success fee "may in whole or in part be recoverable from the losing party", subject to reasonableness and proportionality. | [S] [9] |
| Jackson Review | Final report published 14 January 2010 (dated December 2009); recommended success fees and ATE premiums cease to be recoverable. | [S-x] [10] |
| LASPO 2012 s.44 (success fees) | In force 1 April 2013 except "specified proceedings" (SI 2013/77); 6 April 2016 for remaining proceedings except diffuse mesothelioma and publication/privacy (SI 2016/345); 6 April 2019 for publication and privacy proceedings (SI 2018/1287). Mesothelioma: still excluded (no commencement seen). | [S] [4] |
| Excluded categories in 2013 | SI 2013/77 art.4 carved out mesothelioma, publication and privacy, and insolvency proceedings. Insolvency recoverability ended 6 April 2016 ([9] says insolvency exception ran "up to 5 April 2016"). | [S-x] [5]; [S] [9] |
| Success fee cap | Conditional Fee Agreements Order 2013 (SI 2013/689), in force 1 April 2013: max success fee 100% of base costs (art.3); in PI first-instance claims the success fee may not exceed 25% of general damages (PSLA) plus past pecuniary loss, net of CRU (art.5); 100% on appeal. Future loss excluded. | [S] [6] |
| 10% uplift in general damages | Simmons v Castle [2012] EWCA Civ 1288: general damages in tort up 10% for judgments from 1 April 2013 (compensates claimants who now pay their own success fee). | [S-x] [11] |
| CJC 2025 on CFAs | Rec. 50: review success fee levels (esp. mesothelioma) for inflation; Rec. 51: consider damages-related caps in commercial cases (Scottish model); Rec. 55: no cap on lawyer's return under CFAs/DBAs for commercial parties. | [S] [17] |

Game reading: pre-2013 a winning CFA case pays the firm base fee + success fee (up to 100% of base) out of the loser's pocket; post-2013 the success fee comes out of the client's damages (PI: capped at 25% of damages excluding future loss).

### 2. After-the-event (ATE) insurance

- **What it covers:** the client's liability for the opponent's costs if the case is lost (adverse costs), usually own disbursements, and it can serve as security for costs. [S] [9][12]
- **Premium as share of cover:** "typically 30% to 45% of the sum insured" (Pinsent Masons guide, 3 Feb 2023) **[S]** [9]. Australian comparison: 20-40% of indemnity limit, upfront-only 20-35% **[S-x]** [13]. Stewarts: premiums "often a sizeable percentage" of the risk insured, no figure **[S]** [12].
- **Structure:** before 1 April 2013 premiums were usually deferred to the outcome and payable only on success (contingent) **[S]** [9]; since then "not all premiums will be deferred", commercial insurers may require part up front **[S]** [9]; cover above £1m rarely fully deferred; deferred/contingent premiums "markedly more expensive" **[S]** [12]; one broker estimates upfront premiums 15-30% cheaper than deferred **[S-x]** [13].
- **Recoverability:** recoverable from the loser before 1 April 2013 (LASPO s.46 in force that date, SI 2013/77) **[S]** [4b][9]. Exceptions after 2013: insolvency to 5 April 2016; publication/privacy and mesothelioma still excluded from s.46's 2016 commencement; clinical negligence: the part of the premium covering expert reports on liability and causation stays recoverable (new CLSA s.58C) **[S]** [4b][9].
- **Market size:** not found (searched "UK after the event insurance market size gross written premium"; results gave only whole-market GWP). For balance use **[A]**: a niche line in the low hundreds of £m GWP; basis: none sourced, flag for tuning.
- **Role with funders:** funders pair with ATE to cover adverse costs because a funder itself can be ordered to pay costs (see Arkin, section 4). CJC 2025 Rec. 10: ATE with robust anti-avoidance endorsements should be mandatory where funding is for a non-commercial party or collective/group proceedings **[S]** [17]. The CJC records the collapse of two volume claimant firms funded by portfolio funding (SSB Law, Pure Legal) where clients faced adverse costs after ATE insurers declined cover **[S]** [17] (firm-level facts only).

### 3. Damages-based agreements (DBAs)

- **Regulations:** Damages-Based Agreements Regulations 2013 (SI 2013/609), from 1 April 2013 **[A]** (basis: commencement date of LASPO ss.44-46 seen in [4]; the regs' own commencement article not read; regulation text seen [7]).
- **Caps (including VAT, of sums ultimately recovered):** PI 25% of general damages + past pecuniary loss, net of CRU, future loss excluded (reg 4) **[S]** [7]; employment matters 35% (reg 7) **[S]** [7b]; all other claims 50% (reg 4) **[S]** [7]. PI and "other" caps apply at first instance only (reg 4(4)) **[S]** [7].
- **Pre-2013 employment DBAs:** a 2010 employment-tribunal DBA regime existed; not verified this session [A: recollection of DBA Regulations 2010; treat as unverified].
- **Hybrid DBA problem:** the 2013 regs were widely read as allowing no payment to the lawyer except the damages share (no "win or lose" fee), so hybrids (lower DBA % plus discounted hourly fees) were seen as unenforceable **[S-x]** [14]. Zuberi v Lexlaw [2021] EWCA Civ 16 held termination clauses allowing time costs are permitted; commentary says some hybrid forms became arguable **[S-x]** [14].
- **Reform project:** MoJ commissioned an independent review in December 2018; redrafted regulations (Mulheron-Bacon) published 2019, conference October 2019 **[S-x]** [14]; not adopted by government as of a 2021 note **[S-x]** [14]. CJC 2025 Rec. 52: legislate that hybrid arrangements are lawful; Rec. 53: reform DBA Regs "as a matter of urgency" on the 2019 proposals; Rec. 54: allow uncapped DBAs in CAT opt-out collective proceedings subject to CAT approval **[S]** [17]. No implementing legislation found as of 2026-05 [S] [22] (silence on DBAs; inference **[A]**).

### 4. Third-party funding (TPF)

- **Arkin v Borchard Lines** [2005] EWCA Civ 655, **26 May 2005**: a professional funder financing part of a claim may be ordered to pay the opponent's costs, but only up to the amount of its funding (para 41) **[S]** [15]. Funder in that case had put in about £1.3m **[S-x]** [16]. Chapelgate v Money [2020] EWCA Civ 246: the "Arkin cap" is guidance, not a binding rule **[S-x]** [16].
- **Jackson Review (2009-2010):** preferred self-regulation of funders if all subscribed to a code with satisfactory capital adequacy; full regulation not then warranted given "low volume" of TPF **[S]** [17].
- **Association of Litigation Funders (ALF) and Code of Conduct:** launched 23 November 2011 **[S-x]** [18]; capital adequacy: funder must be able to cover funding liabilities for at least 36 months **[S-x]** [18]; later submissions cite a £5m minimum capital (ambiguous per-claim or overall) **[S-x]** [18]; code revised 2014 **[S-x]** [18]. Not all funders are ALF members **[S]** [17].
- **Market size:** respondents to the CJC put the E&W funding industry at £1.5-4.5bn; "grown tenfold since 2011 from £198 million to … £2.2 billion by 2021"; second-largest market worldwide **[S]** [17]. Check: 2.2bn / 198m = 11.1x **[D]**.
- **Funder pricing:** multiples "commonly … two to three and a half times the amount invested" **[S]** [12]. Pre-PACCAR, percentage-of-damages pricing was common; one law-firm fund priced "around 25% of the damages recovered" (2016) **[S-x]** [24].
- **Security for costs:** ATE cover can serve as security for costs **[S]** [12]; CJC Rec. 10 would add case-specific capital adequacy and certification by funder and lawyer **[S]** [17][19].

### 5. PACCAR and after

| Date | Event | Tag |
|---|---|---|
| 2023-07-26 | R (PACCAR Inc) v Competition Appeal Tribunal [2023] UKSC 28 (Lord Reed, Lord Sales, Lord Leggatt, Lord Stephens, Lady Rose). 4-1 majority: LFAs paying the funder by reference to damages are DBAs, so unenforceable unless DBA-compliant (and DBAs are barred in CAT opt-out cases). | date and panel [S] [20]; 4-1 and holding [S-x] [21] |
| 2023-2024 | Funders renegotiate to multiple-of-outlay returns, often with a damages cap; percentage returns avoided in UK litigation. | [S] [12][22] |
| 2024-03-19 | Litigation Funding Agreements (Enforceability) Bill: first reading in House of Lords; two clauses; carve-out after CLSA s.58AA(3); retrospective. Policy paper published 20 March 2024. | [S-x] [21]; [S] [23] |
| 2024-05 | Bill lapsed at dissolution before the July 2024 general election. | [S-x] [1][22]; month [A: Parliament dissolved end of May 2024] |
| 2024-04 | CJC review set up at the Lord Chancellor's request. | [S-x] [19] |
| 2024-10-31 | CJC interim report and consultation (84 responses). | [S-x] [19] |
| 2025-06-02 | CJC final report: 58 recommendations. Rec. 1: legislate that funding is not a DBA, reversing PACCAR, "prospective and retrospective effect". Light-touch statutory regulation by the Lord Chancellor via Regulations, review after five years (possible FCA); no fixed cap on funder returns, but returns must be "fair, just and reasonable" (court-assessed for consumer/class cases); portfolio funding to be regulated as loans by the FCA (Rec. 28); commercial funding of arbitration excluded (Rec. 6). | [S] [17][1] |
| 2025-07-04 | Sony Interactive Entertainment Europe v Alex Neill Class Representative [2025] EWCA Civ 841 (lead judgment Sir Julian Flaux C; Green LJ, Birss LJ agreeing; amended 24 July 2025): appeals dismissed; LFAs paying a multiple of outlay are not DBAs even if capped by reference to proceeds; percentage options expressed "to the extent enforceable" have no effect and do not make the LFA a DBA; severance left open. | [S] [8] |
| 2025-12-17 | Government (MoJ) announces it will legislate that LFAs are not DBAs and introduce "proportionate regulation", "when parliamentary time allows"; prospective only (unlike the 2024 bill). Press release dated 19 Dec 2025. | [S] [2][1b] |
| 2026-05-13 | King's Speech: no PACCAR bill; PACCAR still law; Competition Reform Bill silent on funding. | [S] [22] |
| 2026-07 | Funders still urging legislation; no bill introduced (Law360, 24 July 2026). | [S-x] [22b] |
| 2026-12 | Status at compile date: no PACCAR reversal in force found. | [A: no later source found] |

Game reading: from 2023-07 percentage-of-damages funding in E&W is void unless DBA-compliant; funders switch to multiples (2x-3.5x outlay). From 2025-07 multiples (even capped) are safe. A prospective reversal is pending: model as a random-timed event after 2026, not a fixed date **[A]**.

### 6. Law firms as funders or funded businesses

- **ABS:** first ABS licensed 6 October 2011 (by the Council for Licensed Conveyancers); the SRA began taking ABS applications 3 January 2012 and licensed its first in March 2012 (26-28 March) **[S-x]** [25]. ABS status allows non-lawyer owners and outside capital.
- **Referral fee ban:** LASPO ss.56-60 ban paying or receiving referral fees in personal injury or death claims from 1 April 2013 (SRA guidance) **[S-x]** [26].
- **Firm funding its own clients:** a CFA or DBA is the firm taking the case risk on its own balance sheet (no fee if lost); lawful within the caps above. Separate firm-owned funds for the firm's own clients exist (below). SRA guidance on third-party funding (9 July 2026) assumes the funder is "independent of both the claimant and their law firm"; it warns portfolio/working-capital funding can create an own-interest conflict (Code para 6.1, no consent exception) and requires disclosure to the client of any financial interest in a referral to a funder **[S]** [27]. An SRA consultation (July 2026) proposes specific conduct rules for TPLF in consumer claims **[S-x]** [27b]. CJC Rec. 13/para 8.26: disclose funder identity and any lawyer-funder connection **[S]** [1][17].
- **Examples (firm level):**
  - Capital Law (Cardiff): £50m fund launched February 2016 for cases run by its own lawyers; payout usually around 25% of damages **[S-x]** [24]; later vehicle New North Litigation Capital (2025, £50m facility) **[S-x]** [24].
  - Burford Capital (funder) obtained an ABS licence (SRA register: 1 February 2016) to run its own law firm, Burford Law; licence revoked 7 July 2023 after ceasing practice **[S-x]** [28].
  - Mishcon de Reya: MDR Solutions I, announced 8 September 2021, £150m committed by Harbour Litigation Funding, firm capital also invested; funds Mishcon's own clients' cases; operationally separate from the firm **[S-x]** [29].
  - Pogust Goodhead (claimant firm): $552.5m secured loan from Gramercy, announced 1 October 2023, described as the largest investment in a law firm globally; refinanced an earlier €178m facility **[S-x]** [30].
  - Legatus Holdings: funder (Asertis) alongside a law firm subsidiary and an insurer, reported January 2025 **[S-x]** [31].

### 7. Elsewhere (brief)

- **Australia, Victoria:** Supreme Court Act 1986 (Vic) s.33ZDA, from 1 July 2020: group costs orders let plaintiff firms in class actions take a percentage of the award or settlement (contingency fee), unique in Australia **[S-x]** [32]. First grant 1 December 2021 (G8 Education); a 25% application refused in Fox v Westpac (2021); 30% and 40% orders reported later **[S-x]** [32].
- **Australia, funders' MIS regime:** Corporations Amendment (Litigation Funding) Regulations 2020 (registered 23 July 2020, effective 22 August 2020) made funded class actions managed investment schemes and required funders to hold an AFSL **[S-x]** [33]; Full Federal Court in LCM Funding v Stanwell [2022] FCAFC 103 (June 2022) held them not MISs **[S-x]** [33]; 2022 Regulations restored exemptions, registered 9 December 2022, commencing 10 December 2022 (ASIC) **[S-x]** [33].
- **United States:** law-firm ownership, fee sharing (ABA Model Rule 5.4, Arizona ABS from 2021, Utah sandbox) and US funding rules are covered in a separate dossier section.

---

### Dated rules for the game

| Rule | From | To | Effect in plain words | Tag |
|---|---|---|---|---|
| CFA success fee + ATE premium recoverable from loser | 2000-04 | 2013-03 (new agreements) | Winning claimant's lawyer gets base + up to 100% success fee from the loser; ATE premium also paid by loser. Live at game start. | [S-x]/[A] |
| Pre-2013 agreements keep recoverability | 2013-04 | open (run-off) | CFAs/ATE taken before 1 April 2013 still recover from loser. | [S] [9] |
| Insolvency recoverability exception | 2013-04 | 2016-03 | Insolvency cases still recover success fee and ATE premium. | [S] [4][9] |
| Publication/privacy exception | 2013-04 | 2019-03 (success fee) | Defamation/privacy still recover success fee until April 2019; ATE premium excluded from s.46 commencement (no end date seen). | [S] [4][4b] |
| Mesothelioma exception | 2013-04 | open | Success fee and ATE still recoverable. | [S] [4][9] |
| Clinical negligence expert-report ATE | 2013-04 | open | Premium part covering liability/causation expert reports recoverable. | [S] [9] |
| Success fee max 100% of base; PI cap 25% of damages (excl. future loss) | 2013-04 | open | Success fee now from client's damages; PI firms get at most a quarter of damages. | [S] [6] |
| +10% general damages | 2013-04 | open | Tort general damages awards 10% higher. | [S-x] [11] |
| DBAs (contentious) allowed | 2013-04 | open | Firm may take a share of damages: PI 25%, employment 35%, other 50% (incl. VAT); pure DBA only (no fee if lost) until hybrids clarified. | [S] [7] |
| PI referral fee ban | 2013-04 | open | No paying or receiving referral fees for PI/death claims. | [S-x] [26] |
| Funder adverse-costs exposure (Arkin cap) | 2005-05 | 2020-02 (as firm rule); guidance after | Funder can pay loser's costs up to its outlay; after Chapelgate cap is discretionary. | [S] [15]; [S-x] [16] |
| ALF self-regulation, 36-month capital adequacy | 2011-11 | open | Member funders must hold capital to cover 3 years of commitments. | [S-x] [18] |
| ABS ownership of law firms (SRA) | 2012-01 | open | Outside investors/funders may own law firms; first SRA licences 2012-03. | [S-x] [25] |
| Percentage-of-damages LFAs void unless DBA-compliant | 2023-07 | open (pending reversal) | Funders must price as multiples; percentage deals unenforceable; existing ones renegotiated. | [S] [20][21] |
| Multiple-based LFAs (even capped) enforceable | 2025-07 | open | Capped multiple deals safe. | [S] [8] |
| Government commits to prospective PACCAR reversal + light regulation | 2025-12 | not enacted at 2026-12 | Announcement only; model enactment as a later random event. | [S] [2][22]; timing [A] |
| Victoria GCO (contingency %) in class actions | 2020-07 | open | Australian (Vic) plaintiff firms can take % of class recovery. | [S-x] [32] |
| Australian funders need AFSL/MIS | 2020-08 | 2022-12 | Funders under managed-investment regime; then exempt again. | [S-x] [33] |

### Sources

1. CJC final report coverage: CMS https://cms.law/en/gbr/legal-updates/civil-justice-council-final-report-on-litigation-funding-the-key-issues (fetched); 1b. Mishcon de Reya, "PACCAR reversal: government confirms intention…" https://www.mishcon.com/news/paccar-reversal-government-confirms-intention-to-introduce-new-legislation (fetched)
2. Ministry of Justice press release, "Increased access to justice for claimants…" https://www.gov.uk/government/news/increased-access-to-justice-for-claimants-to-take-on-powerful-organisations-in-court (fetched)
3. Search excerpts: Legal Week 2005 "Personal injury: a partial solution" https://www.law.com/legal-week/sites/legalweek/2005/02/02/personal-injury-a-partial-solution/ ; Hansard HL 2 March 2000 https://api.parliament.uk/historic-hansard/lords/2000/mar/02/conditional-fee-agreements-order-2000 ; AJA 1999 s.27 https://www.legislation.gov.uk/ukpga/1999/22/section/27/enacted
4. LASPO 2012 s.44 with commencement annotations https://www.legislation.gov.uk/ukpga/2012/10/section/44 (fetched); 4b. s.46 https://www.legislation.gov.uk/ukpga/2012/10/section/46 (fetched)
5. SI 2013/77 (excerpt) https://www.legislation.gov.uk/uksi/2013/77/made/data.html
6. Conditional Fee Agreements Order 2013, SI 2013/689 https://www.legislation.gov.uk/uksi/2013/689/made (fetched)
7. DBA Regulations 2013, SI 2013/609, reg 4 https://www.legislation.gov.uk/uksi/2013/609/regulation/4/made (fetched); 7b. reg 7 https://www.legislation.gov.uk/uksi/2013/609/regulation/7/made (fetched)
8. Sony Interactive v Alex Neill Class Representative [2025] EWCA Civ 841 https://caselaw.nationalarchives.gov.uk/ewca/civ/2025/841 (fetched)
9. Pinsent Masons, Out-Law guide "Litigation costs insurance" (3 Feb 2023) https://www.pinsentmasons.com/out-law/guides/litigation-costs-insurance (fetched)
10. Jackson final report (excerpts) https://www.judiciary.uk/wp-content/uploads/2013/05/jackson-final-report-140110.pdf ; HSF note https://www.hsfkramer.com/ru/notes/litigation/2010-01/final-report-published-today-lord-justice-jacksons-year-long-costs-review
11. Simmons v Castle [2012] EWCA Civ 1288 (excerpt) https://caselaw.nationalarchives.gov.uk/ewca/civ/2012/1288 ; CMS https://cms.law/en/gbr/legal-updates/court-of-appeal-confirms-jackson-s-10-increase-on-tort-damages
12. Stewarts, "Litigation funding and insurance" https://www.stewartslaw.com/expertise/litigation-costs-and-funding/litigation-funding-and-insurance (fetched)
13. Search excerpts: King & Wood Mallesons (Australia ATE) https://www.mallesons.com/au/en/insights/latest-thinking/the-role-of-after-the-event-insurance-in-class-action-funding-5-years-on.html ; Witan Solicitors https://witansolicitors.co.uk/after-the-event-insurance-options/
14. Search excerpts: Zuberi v Lexlaw and DBA reform: https://www.judiciary.uk/guidance-and-resources/the-damages-based-agreements-reform-project-drafting-and-policy-issues/ ; https://cms.law/en/gbr/legal-updates/damages-based-agreements-can-offer-flexibility-zuberi-v-lexlaw ; HFW https://HFW.COM/downloads/002712-HFW-LIT-Recent-Court-of-Appeal-judgment-likely-to-increase-the-use-of-DBAs.pdf
15. Arkin v Borchard Lines [2005] EWCA Civ 655 https://caselaw.nationalarchives.gov.uk/ewca/civ/2005/655 (fetched)
16. Search excerpts on Arkin cap/Chapelgate: https://caselaw.nationalarchives.gov.uk/ewca/civ/2020/246 ; https://www.simmons-simmons.com/en/publications/ck0amhqaqdie40b59dpmikmy9/260419-litigation-funders-liability-is-the-arkin-cap-dead
17. CJC, Review of Litigation Funding – Final Report (June 2025) https://www.judiciary.uk/wp-content/uploads/2025/06/CJC-Review-of-Litigation-Funding-Final-Report.pdf (PDF text read)
18. Search excerpts on ALF Code: Jackson LJ speech 23 Nov 2011 https://www.judiciary.uk/wp-content/uploads/JCO/Documents/Speeches/lj-jackson-speech-third-party-funding-or-litigation-funding-23112011.pdf ; HSF https://www.hsfkramer.com/notes/litigation/2011-11/new-code-of-conduct-for-litigation-funders ; ALF https://associationoflitigationfunders.com/?p=22
19. Search excerpts: CJC litigation funding page https://www.judiciary.uk/related-offices-and-bodies/advisory-bodies/cjc/current-work/third-party-funding ; Law Society https://communities.lawsociety.org.uk/news-and-features/civil-justice-council-review-of-litigation-funding/6003211.article
20. UK Supreme Court case page UKSC 2021/0078 https://www.supremecourt.uk/cases/uksc-2021-0078 (fetched)
21. Search excerpts on PACCAR and the 2024 Bill: https://www.hoganlovells.com/en/publications/uk-government-introduces-bill-to-reverse-uk-supreme-court-paccar-ruling ; https://www.macfarlanes.com/insights/102j3dq/regulatory-relief-uk-government-introduces-legislation-to-reverse-supreme-court/
22. Osborne Clarke, "King's Speech prolongs uncertainty…" (28 May 2026) https://www.osborneclarke.com/insights/kings-speech-prolongs-uncertainty-reform-litigation-funding-england-and-wales (fetched); 22b. Law360 (excerpt) https://www.law360.com/articles/2505332
23. GOV.UK policy paper, LFA (Enforceability) Bill 2024 https://www.gov.uk/government/publications/litigation-funding-agreements-enforceability-bill-2024 (fetched)
24. Search excerpts on Capital Law fund: https://www.legalbusiness.co.uk/law-firms/blogs/cutting-out-the-middle-man-capital-law-opens-50m-litigation-fund/ ; https://www.capitallaw.co.uk/?p=13766
25. Search excerpts on ABS dates: SRA research https://www.sra.org.uk/sra/research-publications/research-abs-executive-report/ ; https://www.lawcareers.net/Explore/News/30032012-First-trio-of-ABS-licences-issued
26. SRA, prohibition of referral fees in LASPO ss.56-60 (excerpt) https://www.sra.org.uk/solicitors/guidance/prohibition-of-referral-fees-in-laspo-56-60/
27. SRA guidance, "Using or arranging third party litigation funding" (9 July 2026) https://www.sra.org.uk/solicitors/guidance/using-arranging-third-party-litigation-funding/ (fetched); 27b. SRA consultation (excerpt) https://www.sra.org.uk/sra/consultations/consultation-listing/protecting-consumers-third-party-funding/
28. Search excerpts: SRA ABS register https://www.sra.org.uk/solicitors/firm-based-authorisation/abs-register/625302/ ; https://www.legalbusiness.co.uk/25440-abs-rising-burford-capital-launches-its-own-law-firm-with-akin-gump-hire
29. Search excerpts: https://www.mishcon.com/news/mishcon-de-reya-launches-mdr-solutions-i-a-150m-litigation-finance-venture ; https://www.harbourlitigationfunding.com/harbour-announces-150m-funding-venture-with-mishcon-de-reya/
30. Search excerpts: Business Wire https://www.businesswire.com/news/home/20231001679557/en/Pogust-Goodhead-and-Gramercy-Funds-Management-LLC-Announce-552.5-Million-Investment-Partnership ; https://www.legalfutures.co.uk/latest-news/class-action-specialists-secure-biggest-ever-law-firm-financing-deal
31. Search excerpt: Bloomberg Law https://news.bloomberglaw.com/business-and-practice/uk-funder-joins-with-law-firm-insurer-to-form-legal-behemoth
32. Search excerpts on Victoria GCOs: https://www.allens.com.au/insights-news/insights/2021/09/the-first-word-on-group-costs-orders-in-class-actions/ ; https://www.clydeco.com/en/insights/2022/2/first-successful-application-for-contingency-fees ; https://www.hsfkramer.com/en_US/notes/disputesaustralia/2022-06/40-contingency-fee-awarded-in-victoria
33. Search excerpts on Australian MIS regime: https://asic.gov.au/about-asic/news-centre/find-a-media-release/2022-releases/22-368mr-asic-amends-relief-for-litigation-funding-arrangements/ ; https://www.allens.com.au/insights-news/insights/2022/09/AFSL-requirement-short-lived-for-class-action-funders/ ; https://legislation.gov.au/F2022L01614/asmade/2022-12-09/es/original/pdf

---

## Part D: Frame check

Checked on `main` at `a01f93b` (2026-12-09). For each thing the milestone builds, the hook it needs in code it does not own, where that hook is, and whether it is there. "In lane" means the brief gives this milestone the code (PT-M12's single-case funding code, `ptk/sim/finance/`, its own data, the Finance screen's panel), so the work is building, not a missing hook.

### D1 Hooks present

| Need | Hook on `main` | Status |
| --- | --- | --- |
| A new sub-state for deals, funders, facilities | `SUB_STATES` registry, `backend/ptk/sim/state.py:282-300` (sim-core `SubStateSpec`); one JSON row per sub-state, as `backend/ptk/db/mergers_io.py:23-34` (plus a migration) | present |
| A step in the turn after billing (advances, interest, the borrowing base, sweeps) | the billing slot's call, `backend/ptk/sim/turn.py:210` (`billing_month`); a finance step runs after it in the same slot | present |
| Single-case funding to extend (portfolio terms, jurisdiction and date rules) | `funding_offer` `backend/ptk/sim/billing/funding.py:86`; `close_funding` `:50`; monthly advances `backend/ptk/sim/billing/phase.py:800`; the close's calls `:963`, `:984`; the waterfall's postings `settle_funding` `:989-999`; `AcceptFunding` `backend/ptk/sim/billing/actions.py:54`, `:142`, dispatch `:197` | present (PT-M12's code, in lane) |
| Recoveries through the client book before the firm's fee | `client_book.receive` / `transfer` / `pay_out`, `backend/ptk/sim/billing/phase.py:966-982` (ADR PT-0018 2) | present |
| Receivables to lend against, and their collection | `Bill` (`issued_turn`, `due_turn`, `paid_cents`, `written_off_cents`, `status`) `backend/ptk/sim/billing/models.py:106-127`; collection `backend/ptk/sim/billing/phase.py:358`; write-offs `:433` | present (read after billing; no change to collection needed) |
| WIP at standard to lend against | `Engagement.wip_cents` `backend/ptk/sim/billing/models.py:55`; `FlowAccount.wip_cents` `:86`; contingency WIP off the books (ADR PT-0018 1) | present |
| Accounts | `backend/data/accounts.yaml`: 1200 receivables (`:8`), 2300 revolver (`:17`), 2800 funders' advances (`:22`), 4400 funded fees (`:32`), 6750 funding costs (`:49`), 6800 interest (`:50`) | present; new rows (a recourse monetisation liability, ATE premiums) are this milestone's own entities |
| The firm's existing debt, for limits | the revolver and its interest, `backend/ptk/sim/partnership/books.py:217-221`; `balance.yaml` `rate_bp` `:825`; the revolver draws to cover a negative cash balance, `books.py:324-327`, so a repayment the finance step makes before phase 7 (`turn.py:235`) is funded by the bank in the usual way | present (read only) |
| A case's jurisdiction and date | `Matter.city` `backend/ptk/sim/matters/models.py:62` → `cities.yaml` `jurisdiction` (London → `ew`, `backend/data/cities.yaml:98`); `Matter.court` `:186`; `Matter.law` `:197`; `jurisdictions.yaml` `ew` `:35`; `turn_to_ym` with the save's `start_ym` | present |
| Stakes and outcome, for pricing and the waterfall | `Matter.stakes_cents` `backend/ptk/sim/matters/models.py:188`; the close's recovery `backend/ptk/sim/billing/phase.py:950-962` | present (the engine may price on hidden merits internally; the API shows terms only) |
| RNG ids 320-329 | `OWN_ROWS` `backend/ptk/sim/streams.py:27` (append; ADR PT-0012's table) | present |
| Player actions | `Decisions` `backend/ptk/sim/decisions.py:12`; billing's action union `backend/ptk/sim/billing/actions.py:60-65` | present |
| A `funded` strategy in its own module | `VARIANTS` `backend/ptk/balance/strategies.py:318` (one line, as `ptk/balance/europe.py`); `mass_torts` practice `backend/data/practices.yaml:571` | present |
| The funding panel | `frontend/src/screens/FinanceScreen.tsx` | present |

### D2 In lane, not hooks (built by this milestone)

1. **Billing models by jurisdiction and date** (DBAs in England and Wales only from April 2013, within their caps; CFAs there as the `success` model). The model is drawn with no rule filter at `backend/ptk/sim/billing/phase.py:262-268`, so a London case can draw `contingency` before 2013. Sub-task 4 adds a rule check there from this milestone's own data. It changes London cases' terms before 2013 (golden snapshots, the state cache: regenerated with the reason in `CHANGELOG.md`). The draw itself (`u[0]`) is unchanged.
2. **Funding by jurisdiction and date.** `funding_offer` checks only `from_ym` (`backend/ptk/sim/billing/funding.py:96`); the rules (PACCAR's dated effect, US states) come from this milestone's own data, keyed by `jurisdictions.yaml` key and court.
3. **Adverse costs on an English loss** (what ATE insures). Nothing on `main` charges adverse costs; this milestone computes them at the close it already extends (`settle_funding`), from its own keys, for English cases only.
4. **Base rates for lending by era.** No interest-rate series on `main` (the revolver is a flat `rate_bp`); the lending rates come from this milestone's own data (Part B's proposed bands).
5. **US forums to states** (champerty, disclosure orders): `courts.yaml` has no state field; the milestone keeps its own court-to-state map.

### D3 Missing

1. **The revolver's borrowing base has no input for collateral pledged elsewhere.** Sub-task 3 advances money against WIP and receivables; the bank revolver (PT-M4) already lends against the same assets, and its base counts every open bill and all on-book WIP: `backend/ptk/sim/partnership/phase.py:140-144` (`receivables_cents`, `wip_cents` from `backend/ptk/sim/billing/kpis.py:29-36`, `:55-56`), passed to `financing_month` `backend/ptk/sim/partnership/books.py:170`, and used by `headroom_cents` `:116-127` through `borrowing_base_cents` `backend/ptk/sim/partnership/formulas.py:317-318` (`revolver.receivables_bp` 7000, `wip_bp` 4000, `backend/data/balance.yaml:821-822`). Without a hook, a receivable or a month of WIP pledged to a monetisation lender also stays in the bank's base, so the firm borrows twice on one asset. The bank's base is read from billing state, not the ledger, so a reclassification in the books does not reach it. Contingency WIP is already outside the base (`kpis.py:35`), so lending against contingency case inventory alone needs no hook. **Hook wanted:** the revolver's base less the collateral this milestone's facilities hold (for example a `pledged: Mapping[int, int]` per firm, from the finance sub-state, subtracted in `partnership/phase.py:140-144`; zero when no facility is drawn, so no existing result moves). The code is PT-M4's partnership system, outside lane C's list.
2. **An owned funding arm (sub-task 5)** needs PT-M24's company structure, which is not on `main` (the expected dependency, `pt-m24-done`).
3. **sim-core:** nothing. Every posting is in the firm book or the client book, which exist; an arm as a separate book with a bridge would be PT-M24's structure, and lane C does not write to sim-core.

**Result: one hook is missing (item 1), in another system's code; reported before building.** Sub-tasks 2 and 4 need no missing hook. Sub-task 3 can be built without it only if monetisation is limited to contingency case inventory (off the bank's base), which falls short of the brief's "WIP and receivables".
