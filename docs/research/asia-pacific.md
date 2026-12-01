# Asia-Pacific: research dossier (PT-M21 sub-task 1)

**Status:** compiled 2026-12-01 for PT-M21; a second pass the same day closed most gaps (s8, which wins where it differs from s1-s6) (Hong Kong, Singapore, Tokyo, Beijing and Shanghai, Sydney). Research only. The data files PT-M21 adds (`jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml` rows, the rules providers in `ptk/sim/geo/rules/asia_pacific.py`, the region's rivals in `firms.yaml` and its series in `macro_history.yaml`) will cite this file's sections, for example "s1.3" or "s5.1".

**Tags:**
- **[S]** seen in the cited source this session.
- **[D]** derived from [S] figures, with the arithmetic shown.
- **[A]** assumed, with the basis given.
- "not found" means not found this session. It never means zero.

Many [S] facts were read from a search engine's summary of the named page rather than from the page itself. Those are marked "(snippet)".

**Exchange rates.** Exchange rates are the Federal Reserve's H.10 monthly averages, already in `backend/data/fx_history.yaml` (PT-M19 dossier, `world-framework.md` s1). Where this file converts a single year's figure, it states the rate it used. Rates marked [A] are approximate annual averages from general knowledge, not read this session. The game should re-derive any such conversion from `fx_history.yaml`.

**ADR PT-0013.** This file holds firm-level and institutional facts only. It names no individual lawyer and records no allegation against any person.

**Read this first: known weaknesses.**
- **Revenue.** Local revenue is published only for Australian firms (press surveys) and Chinese firms (The American Lawyer's China 40/45). Hong Kong, Singapore and Japanese local firms publish none. Their scale must be built from headcount (s6) [A].
- **Market size.** Market size in 2005 is sourced only for Australia (ABS) and roughly for the PRC (2008). Hong Kong's, Singapore's and Japan's are not found. The game's `demand` multiples will be [A] from headcount and from the international firms' office sizes (s2.3).
- **Billing rates.** Asian billing rates were not found in any reliable series (s3.1). The rate cards will be [A], anchored on salaries and rents.
- **Missing demand years.** Several demand series lack their early years: A-share IPOs before 2006, Japan's outbound M&A before 2013, SIAC cases before 2008 and China's outbound M&A before 2008. Their indices are rebased to the first sourced year, and the gaps are filled [A] in s5.7.
- **Singapore and Hong Kong sources.** The Singapore Ministry of Law's site and the Hong Kong LegCo papers could not be opened this session. Their rules rest on search summaries, press reports and the Law Society of Hong Kong's own pages.

---

## Source key

- **CJO-2022:** China Justice Observer, "Foreign Law Firms in China over the Last Thirty Years", 2 Oct 2022, chinajusticeobserver.com/a/foreign-law-firms-in-china-over-last-thirty-years.
- **PRC-RO-REGS:** State Council, Regulations on Administration of Foreign Law Firms' Representative Offices in China (adopted 19 Dec 2001, effective 1 Jan 2002), English translation by Lehman Law, lehmanlaw.com.
- **PRC-MOJ-2002:** MOJ provisions implementing the 2001 regulations. Reported in China Law & Practice, 1 Sep 2002, and in a China Daily (Ningbo) listing, 11 Nov 2016.
- **CB-2014:** China Briefing, "Shanghai FTZ law firm pilot" items, 26 Mar 2014 and 27 Nov 2014, china-briefing.com/news/law-firms/.
- **PUDONG-2025:** Pudong government, 7 May 2025, english.pudong.gov.cn/2025-05/07/c_1097495.htm.
- **GD-2023:** InvestHK Greater Bay Area policy page; China Justice Observer, "Chinese and foreign law firms can jointly operate in Guangdong from March 2023".
- **HK-2026:** HKSAR government press release, 10 Jun 2026, info.gov.hk/gia/general/202606/10/P2026061000561.htm.
- **SH-HKJ-2026:** Shanghai government bulletin, 22 Jan 2026 (Hong Kong and Macau joint law firms), english.shanghai.gov.cn.
- **MINLAW:** Singapore Ministry of Law press releases:
  - "Award of Qualifying Foreign Law Practice licences" (Dec 2008);
  - "Award of the second round of QFLP licences" (Feb 2013);
  - the 2008 Legal Profession (Amendment) Act fact sheet;
  - the 2012 JLV/FLA release;
  - the 28 Dec 2020 renewal release;
  - the 16 Oct 2025 committee report.

  All read as snippets (the site returned 404 to the fetch tool).
- **LAWCOM:** Law.com / Legal Week / The American Lawyer items, dated where cited.
- **SICC:** Singapore judiciary, SICC FAQs and user guides, judiciary.gov.sg; Kluwer Arbitration Blog, 14 Jan 2015.
- **MOJ-JP:** Japan Ministry of Justice:
  - the 2017 white-paper excerpt, moj.go.jp/content/001268628.pdf;
  - the gaiben statistics table, moj.go.jp/content/000004509.pdf;
  - housei07_00023.html (the 2014 Act);
  - housei07_00042.html (the 2022 joint corporations).
- **AOS-2020:** A&O Shearman, "Japan eases restrictions on foreign lawyers", 21 Sep 2020.
- **CAO-JP:** Cabinet Office (OTO), www8.cao.go.jp/kisei-kaikaku/oto/otodb/english/houseido/hou/lh_11030.html.
- **HKLS:** Law Society of Hong Kong:
  - "Profile of the Profession" (counts at 31 Oct 2026), hklawsoc.org.hk;
  - "Foreign Law Firms";
  - the OLQE FAQ;
  - monthly statistics.
- **HKYB-2005:** Hong Kong Yearbook 2005, ch. 2, yearbook.gov.hk/2005/en/02_08.htm.
- **ACC-2019:** Association of Corporate Counsel, "ACC opposes proposed law to limit number of foreign lawyers in Hong Kong firms", 2019, acc.com; Law.com, 24 Oct 2018 and 9 Jan 2019.
- **NSWLS-2015:** Law Society of NSW, "Practice of foreign law in Australia", 1 Jul 2015, lawsociety.com.au.
- **NSW-ILP:** NSW Legal Profession Amendment (Incorporated Legal Practices) Act 2000, legislation.nsw.gov.au act-2000-073; Legal Profession Act 2004, act-2004-112.
- **CENSUS-2005:** US Census Bureau, 2005 Service Annual Survey, NAICS 5411, www2.census.gov/services/pdf/sas/data/Historical/2005_sas54.pdf.
- **ABS-8667:** Australian Bureau of Statistics:
  - Legal Practices 2001-02;
  - Legal Services 2007-08, abs.gov.au (8667.0).
- **ABS-CAPEX:** ABS, Private New Capital Expenditure (5625.0), SDMX dataflow `ABS,CAPEX,1.0.0`, read 1 Dec 2026.
- **NBS-2006:** National Bureau of Statistics of China, China Statistical Yearbook 2006, table 23-6, stats.gov.cn/sj/ndsj/2006/html/W2306e.htm.
- **SPC-2010:** Xinhua, via the Supreme People's Court site, 16 Feb 2010, court.gov.cn/zixun/xiangqing/299.html (PRC lawyers' 2008 fees).
- **CJO-2023:** China Justice Observer, 11 Sep 2023, "China publishes 2022 data on Chinese lawyers".
- **JFBA:** JFBA white paper 2006, as cited in Columbia Journal of Asian Law (journals.library.columbia.edu, cjal 3264); Harvard ILAG Japan national report 2023.
- **NPS-2024:** Urbis for the Law Society of NSW, 2024 National Profile of Solicitors (June 2025).
- **CBRE:** CBRE office rent and occupancy-cost releases, as reported by:
  - FacilitiesNet, 19 Aug 2005 and 17 Jan 2006;
  - AFP/Dawn, 22 Nov 2006;
  - CBRE, 8 Dec 2009;
  - GlobeSt, 26 Jun 2013 (snippet).
- **DTZ-2005:** DTZ occupancy cost per workstation, 7 Feb 2005, via scoop.co.nz.
- **TAX:**
  - Hong Kong Inland Revenue Department annual report 2008-09;
  - Davis Wright Tremaine, Apr 2008, and Arnold & Porter, Dec 2008 (the PRC's Enterprise Income Tax Law);
  - Japan MOF corporate tax table, mof.go.jp/english/tax_policy/tax_system/corporate/04_3.pdf;
  - Orbitax (Singapore Budget 2007).
- **HKEX-FB:** HKEX Fact Books 2015 and 2021; HKEX annual market statistics 2024 and 2025FY, hkex.com.hk.
- **SSE-2016:** Shanghai Stock Exchange, A股IPO市场年度报告 (2016), table 1 (Wind data), sse.com.cn.
- **CN-IPO:** Chinese press on A-share IPO totals, each dated where used:
  - Caixin, 19 Dec 2007;
  - Sina, Feb 2009;
  - taiwan.cn, 31 Dec 2009;
  - ycwb.com, 30 Aug 2020;
  - NBD/Sina, Jan 2023;
  - Deloitte China IPO reviews, 2023 and 18 Dec 2025.
- **PWC-CN:** PwC, China M&A 2024 Review and Outlook, Feb 2025, pwccn.com (the Chinese mainland's outbound deals, from Refinitiv and CV Source).
- **JP-OUT:**
  - Global Finance, 18 Oct 2018 (Refinitiv, 2013-2017);
  - Nikkei Asia and Financier Worldwide (2018);
  - MARR/RECOF, as reported by IFLR and Lexology (2022), MARR 2024 and the MARR review of 5 Jan 2026;
  - Tsuji, *iBusiness* 17(2), Jun 2025.
- **SIAC:**
  - Mangan, Choong and Lingard, *A Guide to the SIAC Rules* (OUP, 2018), citing SIAC;
  - SIAC Annual Report 2013;
  - Kluwer Arbitration Blog, 24 Feb 2011;
  - press releases and law-firm notes for 2017-2025 (Morgan Lewis, Bird & Bird, MoFo; internationalarbitration.co, 25 May 2026).
- **DEALOGIC-CN-US:** Chinese companies' US IPOs (Dealogic), via CNBC, 15 Oct 2025, and press reports.
- **LSEG:** LSEG (Refinitiv) full-year M&A reviews, 2021 and 2023; MUFG/Dealogic, 2025.
- **AU-DEALS:**
  - Law.com, 23 Jun 2009 (Deacons/Norton Rose), 5 and 15 Dec 2011 (KWM), 28 Sep 2011 and 26 Sep 2013 (Ashurst), 23 Apr 2012 (Allens/Linklaters), 28 Jun 2012 and 17 Jul 2013 (HSF), 4 Dec 2012 (K&L Gates/Middletons);
  - Allens 200 history site, "Joining forces with Linklaters";
  - HSF Kramer press releases, Apr and Jun 2025.
- **AU-REV:**
  - Lawyers Weekly, 19 Nov 2007 (IBISWorld FY2005-06 revenue);
  - Law.com, 21 Jul 2010 (FY2008-09 and FY2009-10) and 5 Dec 2014 (Minter Ellison FY2013-14);
  - Wikipedia, "Big Six (law firms)" (BRW FY2011-12 revenue; the AFR's 2022 headcounts);
  - IBISWorld company page, Clayton Utz.
- **CN-REV:**
  - Wikipedia, "List of largest China-based law firms by revenue", citing Law.com's China 45 in the 2026 Global 200 (2025 figures);
  - Law.com, "China 40", 28 Sep 2017;
  - Global Legal Post and The Lawyer's China Elite 2016 (snippets).
- **JP-HEAD:**
  - Washington University Global Studies Law Review ("Changes in the role of lawyers… Japan"; 2008 counts);
  - Law Gazette, "Japan: eastern eye" (data to 2014);
  - Wikipedia, "List of largest Japan-based law firms by head count" (June 2023);
  - firm press releases: Nishimura & Asahi, 1 Apr 2007; Anderson Mori & Tomotsune, 26 Jan and 2 Mar 2015.
- **SG-HEAD:**
  - NALB Dec 2012 extract;
  - Singapore Business Review, Feb-Mar 2016;
  - ALB Asia, Nov 2024 (snippets);
  - Wikipedia firm pages.
- **HK-HEAD:** Wikipedia, "List of Hong Kong law firms by size", citing ALB Asia's Top 50 of 12 Dec 2018; Wikipedia, "Johnson Stokes & Master" and "Deacons (law firm)"; Law.com, 21 Dec 2007 and 9 Jan 2008.
- **CHAMBERS:** Chambers Asia-Pacific ranking pages, 2024-2026 editions (snippets). Bands are current, not 2005.
- **INTL-OFF:**
  - Law.com, "How the top international law firms stack up in Asia", 15 Sep 2011;
  - Law.com, 10 Apr 2012 ("Top US firms saw China lawyer count grow 10%").

---

## 1. Rules for foreign firms, 2005-2034

Each subsection ends with what a US firm may do there, as the game's presence types (ADR PT-0022 §2) would express it. "Local law" means the jurisdiction's own law; "foreign law" means any other law, including international and treaty law.

### 1.1 The PRC (Beijing and Shanghai)

| Date | Rule | What it permits or forbids | Source | Tag |
| --- | --- | --- | --- | --- |
| 26 May 1992 | MOJ/SAIC interim provisions | Pilot: one representative office (RO) per foreign firm, in 19 named cities; 12 firms approved in 1992 | CJO-2022 | [S] |
| 19 Dec 2001, in force 1 Jan 2002 | State Council regulations on foreign law firms' ROs | Caps on number and location lifted. Provincial justice bureau forwards within 3 months; MOJ decides within 6 months (Art. 9). Registration renewed yearly, annual review by 31 March (Arts 10, 22) | PRC-RO-REGS | [S] |
| same, Art. 7 | Entry | The firm practises lawfully at home with no ethics penalties. Each representative has at least 2 years' practice outside China; the chief representative at least 3 years, and is a partner or equivalent | PRC-RO-REGS | [S] |
| same, Art. 15 | Permitted work | Foreign-law and treaty advice; home-country matters; instructing PRC firms on PRC-law matters for clients. No other legal services | PRC-RO-REGS | [S] |
| same, Art. 16 | Forbidden | An RO may not employ PRC-licensed practising lawyers; its support staff may not give legal services | PRC-RO-REGS | [S] |
| same, Art. 19 | Residency | Representatives must be in China at least 6 months a year, or they are not re-registered | PRC-RO-REGS | [S] |
| same, Arts 25-31 | Penalties | Fines of CNY 50,000-200,000 for illegal practice; a revoked licence bars a new RO for 5 years | PRC-RO-REGS | [S] |
| about Sep 2002 | MOJ implementing provisions, Art. 10 | A firm may add a further RO only after its latest RO has run 3 consecutive years with a clean record | PRC-MOJ-2002 | [S] for the rule; [A] the date, from the publication date |
| 2002-2025 | Scope | Foreign firms still may not employ PRC lawyers as lawyers or practise PRC law | CJO-2022; HK-2026 ("shall not undertake any Mainland legal matters") | [S] |
| 27 Jan 2014 | MOJ approves the Shanghai Free Trade Zone pilot | Two routes: mutual secondment between FTZ-based ROs and PRC firms, and the "joint operation" (联营) of a foreign firm's RO with a PRC firm | CB-2014 | [S] |
| 18 Nov 2014 | Shanghai measures (Hu Fu Ban Fa [2014] No. 63): joint operation | PRC party: a Shanghai partnership at least 3 years old, more than 20 PRC lawyers, no penalties in 3 years. Foreign party: a Shanghai RO for 3 years, or 3 years elsewhere in China plus a Shanghai RO; no penalties. One side in the FTZ. Each keeps its own name, finances and liability. The joint operation serves PRC and foreign law to Chinese and foreign clients, the PRC-law part through the PRC firm's lawyers | CB-2014 | [S]; whether it may litigate: not stated |
| 18 Nov 2014 | Shanghai mutual secondment | Seconded lawyers about 5 years' experience; at most 3 per firm; an agreement of more than 2 years; the chief representative may not be seconded | CB-2014 | [S] |
| 2015 | First joint operations | The first was approved in 2015, and three more followed from 2015 (four foreign firms named in the sources) | SCMP art. 1767906; pudong.gov.cn, 13 Oct 2023 | [S]; month not found |
| May 2025 | Count | 11 joint-operation offices in Shanghai, 3 of them approved since February 2025 | PUDONG-2025 | [S] |
| 2019; Jul 2021 | Hainan | 2019: Hainan's FTZ adopts joint operation. 2021: its negative list lets PRC firms employ foreign legal consultants and foreign firms handle some commercial non-litigation matters involving Hainan | Xinhua (summary); Legal Business; Law.com, 4 Aug 2021 | [S] (summary only) |
| 14 Mar 2023 | Guangdong pilot measures on joint operation | The Shanghai model extended to Guangdong (Qianhai and others) | GD-2023 | [S] |
| ROs over time | 1992: 12; 2002: 96; 2009: 188; 2014: 232 (peak); 2017: 215; 2018: 211; 2019: 185 | — | CJO-2022; CJO, 25 Apr 2021 (citing MOJ) | [S] |
| 2014 → 2019 | 232 → 185 ROs | −47, about −20% [D] | — | [D] |

**Ownership.** Only PRC-licensed lawyers may own a PRC law firm. Even Hong Kong and Macau parties to a joint law firm in Shanghai are capped at 49% (SH-HKJ-2026) [S]. The general rule is [A], from that cap and from the bans above; no explicit statutory text was found.

**Hong Kong firms under CEPA** (for completeness; a US firm is not a CEPA party):
- 2016: the first joint law firms in Qianhai and Hengqin.
- 2025: Shanghai's Hong Kong and Macau joint law firms. The Hong Kong side holds at most 49%, a mainland lawyer is in charge, the firm may litigate except in criminal matters, and Hong Kong lawyers handle only Hong Kong or Macau law (SH-HKJ-2026) [S].

**For the game [A]:**
- **2005-2034.** A US firm in Beijing or Shanghai is present only as a `representative_office`, with no PRC-law work in any month. Its licence takes 6-9 months (3 + 6 months, Art. 9) [D]. A second PRC office waits 3 years after the first (PRC-MOJ-2002 Art. 10) [S].
- **From December 2014, in Shanghai only.** An `association` (the FTZ joint operation) is open to a firm whose Shanghai or other PRC RO has run 3 years. It is the PRC firm's lawyers, not the foreign firm's, who do the joint operation's PRC-law work, so the foreign firm itself still does none. The game's honest reading is that an association widens the foreign firm's reach to clients who need both laws (a referral relationship), without opening PRC-law matters to it.
- **Later pilots.** Guangdong (from March 2023) and Hainan are outside the game's five cities.
- **To 2034.** No rule change is scheduled. The game should hold the closure fixed to 2034 [A].

### 1.2 Singapore

| Date | Rule | What it permits | Source | Tag |
| --- | --- | --- | --- | --- |
| 2000 | Joint Law Venture (JLV) and Formal Law Alliance (FLA) | A foreign law practice (FLP) collaborates with a Singapore law practice (SLP); until December 2008 the only route to Singapore-law work for a foreign firm | MINLAW (snippet); Law.com, 2 Mar 2009 | [S] (snippet) |
| throughout | Foreign Law Practice | Foreign law only | MINLAW (snippet) | [S] (snippet) |
| 2008 | Legal Profession (Amendment) Act 2008 | Creates the Qualifying Foreign Law Practice (QFLP) licence, strengthens the JLV, moves foreign vehicles to licensing | MINLAW fact sheet (snippet) | [S] (snippet) |
| applications closed 9 Oct 2008; awarded 5 Dec 2008 | First QFLP round | 20 proposals, 6 licences (three US and three UK firms), each for 5 years | MINLAW (snippet) | [S] |
| from Dec 2008 | QFLP scope | Singapore law in "permitted areas", in effect commercial work, through lawyers registered for it. Excluded: constitutional and administrative law, conveyancing, criminal law, family law, succession and trusts, and domestic litigation and general practice | MINLAW 2012 and 2025 notices (summaries); trade.gov Country Commercial Guide | [S]; the litigation exclusion's current wording not verified |
| from 2008 | Foreign Practitioner Examinations (FPE) | A foreign lawyer who passes may practise Singapore law in the permitted areas (Legal Profession (Regulated Individuals) Rules 2015) | SILE FPE pages (snippet) | [S]; first sitting not found |
| 2012 | JLV and FLA enhancements | Concurrent partnership in the JLV and its SLP; profit and equity sharing allowed | MINLAW 2012 (snippet) | [S] (snippet) |
| opened 1 Jul 2012; awarded 19 Feb 2013 | Second QFLP round | 23 applications, 4 licences (three US firms and one UK firm); 10 awarded in all | MINLAW (snippet) | [S] |
| May 2014 | Count | About 150 foreign firms in Singapore; 9 QFLPs; 11 in a JLV or FLA | Law.com, 8 May 2014 | [S] |
| 5 Jan 2015 | Singapore International Commercial Court opens | Registered foreign lawyers may act in "offshore cases" (no substantial connection to Singapore); elsewhere they may address foreign law with leave | SICC | [S] for the rules; [A] the exact day |
| Dec 2020 | Renewal | All 9 QFLP licences renewed | MINLAW, 28 Dec 2020 (snippet) | [S] |
| 16 Oct 2025 | Licensing review (committee chaired by the Attorney-General) | Recommends simplifying the JLV/FLA/QFLP patchwork, and a one-third cap on foreign lawyers in licensed FLPs with 5 or more Singapore lawyers | MINLAW (snippet) | [S]; enactment not found |

QFLP holders: 6 (2008), 10 awarded by 2013, 9 in 2014 and in 2020 [D: 6 + 4 = 10, then one exit].

**For the game [A]:**
- **From 2005.** A US firm in Singapore is a `licensed_firm`, practising foreign law only. In the frame's terms that is a licence with `local_law: false`.
- **From 2005, alternatively.** A `joint_venture` (the JLV) reaches Singapore law through its Singapore partner. Its local-law work is done by the Singapore practice's lawyers, so the venture needs Singapore-admitted partners (a `local_partner_bp`).
- **From December 2008, by licence (QFLP).** Singapore law is opened in the permitted areas only. Those are, in the game's practices: corporate and M&A, capital markets, banking and finance, private equity, restructuring (non-contentious), international arbitration, antitrust and competition, financial regulation, energy and projects, technology and privacy, IP (non-contentious), tax advisory and insurance (advisory) [A]. Closed: commercial litigation in Singapore's courts, white collar (criminal), real estate (conveyancing), private client (succession and trusts), employment disputes in court, and mass torts. This mapping is [A] on the excluded list above.
- **Licence terms.** A licence takes the round's months to grant: about 2 months from close to award in 2008 (9 Oct → 5 Dec), 6 months in 2012-13 (31 Aug → 19 Feb) [D]. It lasts 5 years, and the rounds are rare (2008, 2012).
- **Licence numbers.** The game should cap licences at the historical numbers or open a round only in 2008 and 2012, because the licence is scarce, not a fee [A].
- **From January 2015.** SICC offshore cases may be led by registered foreign lawyers [S].
- **To 2034.** No scheduled change. The 2025 review's one-third cap is not enacted as far as found; the game should treat it as a dated possibility, not a fact [A].

### 1.3 Japan (Tokyo)

| Date | Rule | What it permits | Source | Tag |
| --- | --- | --- | --- | --- |
| 1 Apr 1987 | Foreign Lawyers Act (Act No. 66 of 1986) in force | Registration as gaikokuho-jimu-bengoshi (gaiben) with MOJ approval and on the JFBA register; foreign law only; no employment of or partnership with bengoshi | MOJ-JP 2017 | [S] |
| 1994 | Revision | Joint enterprises (gaikokuho kyodo jigyo) with bengoshi, fee-sharing but not profit-sharing; gaiben needed 5 years' experience | MOJ-JP 2017; zjapanr.de (summary) | [S] |
| enacted 2003, in force **1 Apr 2005** | Amendment | Gaiben may **employ bengoshi** and form full partnerships and joint enterprises with them (employment notified to the JFBA). The bengoshi do the Japanese-law work; the gaiben still advise on foreign law only | MOJ-JP 2017 ("2005年4月1日施行"); CAO-JP | [S] |
| to Aug 2020 | Experience | 3 years' qualified experience, at most 1 of them in Japan | AOS-2020 | [S] |
| promulgated 25 Apr 2014, in force **1 Mar 2016** | Act No. 29 of 2014 | A foreign-law professional corporation (外国法事務弁護士法人); members gaiben only; foreign law only | MOJ-JP housei07_00023 | [S] |
| in force **29 Aug 2020** | 2020 amendment | Up to 2 of the 3 years may be in Japan. "International arbitration" widened (over 50% foreign ownership, foreign governing law, or a seat outside Japan); international mediation added; purely domestic arbitration still closed | AOS-2020; Kluwer Arbitration Blog | [S] |
| **1 Nov 2022** | Joint corporations | Joint corporations of bengoshi and gaiben, with branches; gaiben members handle foreign law only; the Act renamed (外国弁護士による法律事務の取扱い等に関する法律) | MOJ-JP housei07_00042 | [S] |

Registered gaiben, from MOJ-JP's table and the 2014 and 2017 white papers [S]:

| End 2002 | End 2003 | End 2004 | End 2005 | End 2006 | End 2007 | 1 Apr 2008 | 1 Apr 2013 | 1 Apr 2014 | 1 Apr 2017 | 1 Apr 2019 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 190 | 206 | 231 | 248 | 255 | 266 | 267 | 360 | 386 | 411 | 421 |

- 2014 nationality: 136 US and 49 UK. In 2019, 221 were US-qualified.
- 2005 to 2019: 421 / 248 = 1.70, about +70% [D].
- After 2019: not found.

**For the game [A]:**
- **US lawyers in Tokyo.** A US lawyer registers as a gaiben: 3 years' experience, at most 1 in Japan (2 from August 2020); registration takes some months (not found; [A] 4 months, as Hong Kong's). Gaiben lead foreign-law work.
- **Presence.** From January 2005 a US firm in Tokyo is a `licensed_firm` (the registered gaiben office), foreign law only. In the frame's terms its `local_law` turns on from April 2005, when it employs bengoshi.
- **Japanese-law work** is open to the office from April 2005 only if, and only as far as, the office employs bengoshi (lawyers admitted in Japan) to lead it. Before April 2005 it is closed except through a 1994-style joint enterprise. The game starts in January 2005, so in practice it is closed for three months [S for the date].
- **Later changes.** The 2016 corporation and the 2022 joint corporation change the firm's legal form, not what work it may do. The game can record them as dated events, with no change to the rule above.
- **To 2034.** No further change scheduled.

### 1.4 Hong Kong

| Date | Rule | What it permits or forbids | Source | Tag |
| --- | --- | --- | --- | --- |
| 1994 | Legal Practitioners Ordinance (Cap. 159) Part IIIA and the Law Society's rules | Registration of foreign lawyers and foreign firms; registered associations of foreign and Hong Kong firms. A Hong Kong firm may employ registered foreign lawyers only up to the number of its Hong Kong solicitors (1:1) | ACC-2019; Law.com, 9 Jan 2019 | [S] for the 1:1 rule and its 1994 date; [A] Part IIIA's date |
| since the mid-1990s | Overseas Lawyers Qualification Examination (OLQE) | Admission as a Hong Kong solicitor: 2 years' post-admission experience (common-law lawyers) or 5 years (others), within the last 10 years, in the home jurisdiction's law (1999 amendment) | HKLS OLQE FAQ (snippet); LegCo LN325 (1999-2000) | [S] for the rules; start year from a snippet only |
| ongoing | Foreign Lawyers Practice Rules (Cap. 159R) | A registered foreign firm notifies its place of business and makes annual declarations; foreign LLPs allowed | HKLS "Foreign Law Firms" | [S] |
| 2018-19 | Law Society proposal | 2:1 (solicitors to foreign lawyers) with two years to comply, and foreign lawyers confined to their home law | ACC-2019; SCMP 2169022; Law.com, 24 Oct 2018 | [S] (proposal only; adoption not found) |

Counts [S]:

| Date | Solicitors | Registered foreign lawyers | Foreign firms | Associations | Source |
| --- | --- | --- | --- | --- | --- |
| 2005 | over 5,600 (690 local firms) | 769 | about 37 | 7 | HKYB-2005 (the 37 looks low against later totals of 82-100; treat with caution) |
| 31 Dec 2007 | 5,913 (4,746 in private practice) | — | — | — | LegCo paper (agent's citation) |
| Sep 2010 | — | about 1,155 "limited licences" (a different measure) | — | — | APEC legal services inventory |
| 30 Jun 2024 | — | 1,471 (32 jurisdictions) | — | 30 | HKLS monthly statistics (snippet) |
| 31 Dec 2024 | — | about 1,542 | 94 (21 jurisdictions) | — | LegCo Policy Pulse PP2025-04 (snippet) |
| 31 Oct 2026 | 12,238 (930 firms) | 1,799 (30 jurisdictions) | 94 (19 jurisdictions) | 45 | HKLS Profile of the Profession |

2005 → 2026: registered foreign lawyers 1,799 / 769 = 2.34 (+134%); associations 7 → 45 [D].

**Currency.** The Hong Kong dollar is held at 7.80 HK$/$ inside the 7.75-7.85 convertibility band from 18 May 2005 (`world-framework.md` s1.3) [S]. Every month of 2005-2025 lies in 7.7497-7.8498 [S]. The peg is already in `currencies.yaml` (PT-M19).

**For the game [A]:**
- **Presence.** A US firm in Hong Kong is a registered foreign firm, foreign law only, as a `licensed_firm` with `local_law: false`.
- **Hong Kong-law work** needs Hong Kong solicitors. A US firm gets it either by an `association` with a Hong Kong firm (open throughout; the Hong Kong firm's solicitors do the Hong Kong-law work), or by becoming a Hong Kong firm through its own Hong Kong solicitors, hired or OLQE-qualified (`full_practice`).
- **1:1 ratio.** A firm practising Hong Kong law in its own name may have no more registered foreign lawyers than Hong Kong solicitors in the office [S, the 1:1 rule]. In the frame's terms that is `foreign_cap` relative to local lawyers, which the frame's absolute cap cannot say (`docs/tasks/PT-M21-asia-pacific.md`, Decisions made 2).
- **Foreign-lawyer registration** follows from home admission. The time to register is not found; [A] 3 months.
- **To 2034.** The 2:1 proposal was not adopted as far as found. The game keeps 1:1 to 2034 [A].

### 1.5 Australia (Sydney)

| Date | Rule | What it permits | Source | Tag |
| --- | --- | --- | --- | --- |
| assent 8 Nov 2000; in force 1 Jul 2001 | NSW Legal Profession Amendment (Incorporated Legal Practices) Act 2000 | Any corporation may be an incorporated legal practice (ILP) with at least one solicitor director, so non-lawyer ownership is possible; NSW the first jurisdiction to deregulate a firm's structure fully | NSW-ILP | [S] |
| 2004/05 | NSW Legal Profession Act 2004 (other states similar) | ILPs and multidisciplinary partnerships (Part 2.6); a foreign-lawyer registration regime | NSW-ILP | [S] for Part 2.6; [A] the foreign-lawyer detail, by analogy with the Uniform Law |
| 21 May 2007 | A personal-injury firm lists on the ASX | A$35m offer at A$1; called the world's first listed law firm; a second listed firm followed in Aug 2007 | Law.com, 23 May 2007; Lawyers Weekly 2011 | [S] (listing is PT-M24's) |
| 1 Jul 2015 | Legal Profession Uniform Law (NSW and Victoria; WA later [A]) | Australian-registered foreign lawyers may practise foreign law, appear in non-court tribunals where foreign law is essential, and do consensual dispute resolution. No Australian law and no court appearances; Australian-law advice only as incidental, and only on an independent Australian practitioner's advice. No residency requirement. Up to 90 days a year without registration (no office, no principal role) | NSWLS-2015 | [S] |

**For the game [A]:**
- **Presence.** Australia is open throughout 2005-2034. A US firm takes `full_practice`, its Australian-law work led by Australian-admitted lawyers, hired or admitted.
- **Foreign lawyers** register for foreign law (the city's leading bar for foreign-law work).
- **Ownership.** NSW allows any owner (ILPs, from July 2001). That ownership rule belongs to PT-M24 (outside capital) and is recorded only as a date here.
- **Registered foreign lawyers:** count not found.

### 1.6 Summary for the frame

| Jurisdiction | 2005 | 2015 | 2025 | Local-law work by the US firm itself |
| --- | --- | --- | --- | --- |
| PRC | representative office, foreign law only; a second office 3 years after the first | the same; in Shanghai an FTZ association from Dec 2014 (a 3-year-old RO) | the same | **never** |
| Singapore | foreign law practice; JLV with a Singapore practice | QFLP licence (if one of the 2008/2012 rounds' winners): permitted areas only | the same (licences renewed 2020) | only the permitted areas, only with a licence |
| Japan | gaiben office; from Apr 2005 may employ bengoshi | the same | the same, as a corporation if it wishes | only by its employed bengoshi |
| Hong Kong | registered foreign firm; association with a Hong Kong firm; or a Hong Kong firm with Hong Kong solicitors (1:1) | the same | the same | only through Hong Kong solicitors, within 1:1 |
| Australia | open | open (Uniform Law from Jul 2015) | open | by Australian-admitted lawyers |

---

## 2. Market size in 2005, by city and practice

### 2.1 Totals [S, D]

- **US benchmark.** 2005 revenue of NAICS 5411 (legal services): **US$221.6bn**; offices of lawyers US$208.0bn, +5.8% on 2004 (CENSUS-2005) [S]. New York's own share and its large-firm market: not found here; the game's New York D0 is already set (`v1-market.md`).

| Market | Figure | US$ | vs the US in 2005 (bp of US$221.6bn) | Source / tag |
| --- | --- | --- | --- | --- |
| Australia, solicitor practices, 2001-02 | A$8,378.6m; operating margin 29.7%; labour 54.7% of costs; 5.4 employed people per principal | 4.36bn [D: ×0.52, A$ 2001-02 average, A] | 197 [D] | ABS-8667 [S] |
| Australia, all legal services, 2007-08 | A$18bn, of which solicitor and other legal services A$15.2bn | 16.2bn / 13.7bn [D: ×0.90, A] | 731 / 617 [D] | ABS-8667 [S] |
| Australia, large firms, 2007-08 | 55 businesses with income over A$25m (0.5% of businesses) earned A$5.8bn, 38.2% of the segment | 5.22bn [D] | 236 [D] | ABS-8667 [S] |
| PRC, all lawyers' fees, 2008 | RMB 30.9bn (tax paid over RMB 4bn) | 4.45bn [D: ÷6.95, A] | 201 [D] | SPC-2010 [S] |
| PRC, the top 35 firms, 2015; top 40, 2016 | US$5.5bn; US$6.1bn | — | — | Law.com, 2017 [S] |
| Singapore, legal value added, 2008 | S$1.5bn (value added, not revenue); S$2.2bn in 2016; legal exports S$363m (2008) | 1.06bn [D: ÷1.41, A] | 48 [D] (not like-for-like) | MinLaw speeches 2011 and 2018 [S] |
| Hong Kong, 2005 | not found | — | — | — |
| Japan, 2005 | not found | — | — | — |

### 2.2 Lawyers [S]

| Market | 2005 | Later | Source |
| --- | --- | --- | --- |
| Hong Kong solicitors | over 5,600; 769 registered foreign lawyers | 5,913 (2007); 12,238 and 1,799 (Oct 2026) | HKYB-2005; HKLS |
| Singapore practising lawyers | about 4,000 (2002); 4,200 (2007) | 5,200 (2012); 6,512 (2023) | Wikipedia, citing the Straits Times, 12 Mar 2012, and the Law Society (secondary) |
| Japan, bengoshi | 22,059 (end 2005) | 44,101 (2022) | JFBA |
| PRC lawyers | 153,846 lawyer staff, 114,471 full-time; 12,988 firms (8,598 partnerships) | about 166,000 (2009); over 651,600 and 38,600 firms (end 2022) | NBS-2006; CJO-2023 |
| Australian practising solicitors | not found | 57,577 (2011); 66,211 (2014); 83,643 (2020); 97,500 (2024). NSW: 24,543 (2011); 41,304 (2024) | NPS-2024 |

### 2.3 The international market in each city: a proxy [D, A]

The game's cities are markets for a US firm's work, not each country's whole legal market. The best proxy found is the international firms' own offices.

**Clifford Chance, September 2011** (INTL-OFF) [S], lawyers / partners:

| Hong Kong | Singapore | Tokyo | Beijing | Shanghai | Sydney |
| --- | --- | --- | --- | --- | --- |
| 138 / 32 | 72 / 15 | 51 / 9 | 29 / 6 | 22 / 5 | 21 / 7 (plus Perth 17 / 7) |

Other headcounts [S]:
- **US firms in China, April 2012:** the 250 largest US firms had 2,249 lawyers in 132 offices in China, +10% on the year (Law.com, 10 Apr 2012).
- **Largest Hong Kong offices, 2012:** Baker McKenzie and Mayer Brown, about 170 lawyers each.
- **Hong Kong offices, 2018** (HK-HEAD), registered lawyers / partners:

| Linklaters | Baker McKenzie | Clifford Chance | Allen & Overy | Freshfields | HSF |
| --- | --- | --- | --- | --- | --- |
| 168 / 29 | 168 / 43 | 162 / 37 | 110 / 24 | 95 / 25 | 90 / 18 |

**Proposed city sizes, as a multiple of New York's D0** (the `demand` key, the frame's measure) [A]. The basis is the international firms' office sizes relative to a large New York office (a Magic Circle or US firm's New York office of 2005 is about 150-300 lawyers), and each country's market from s2.1:

| City | Proposed `demand` | Basis |
| --- | --- | --- |
| Hong Kong | 0.25 | The region's largest international market. One firm's Hong Kong office is about the size of its whole Washington practice; capital markets and China-related work are booked there |
| Singapore | 0.12 | About half Hong Kong's international offices (CC 72 vs 138) |
| Tokyo | 0.15 | Small foreign offices (CC 51) but a very large domestic market (22,000 bengoshi); foreign firms reach only finance and outbound M&A |
| Beijing | 0.08 | ROs: foreign law only. CC 29; the largest US firms' China offices of 10-40 lawyers |
| Shanghai | 0.07 | As Beijing, a little smaller (CC 22) |
| Sydney | 0.20 | A large open market (large firms A$5.8bn in 2007-08, about a quarter of the US benchmark's scale per lawyer [D]) where the US firm competes with local champions on their own ground |

These need review at data time (sub-task 2) against T-targets; they are [A] throughout.

### 2.4 Practice mix [A, with partial evidence]

No survey splits revenue by practice in any of the six cities. Partial evidence:
- **Hong Kong.** International firms dominate capital markets (qualitative). One office's capital-markets work was "now only about a third of office revenue" (Legal Business; firm and date unclear). PRC firms in Hong Kong increasingly focus on disputes [S, snippets].
- **PRC firms' 2024 new hires** (not revenue): disputes 29.4%, capital markets 22.1%, corporate and M&A 17.6%, PE/VC 13.2%, IP 13.2% (China Business Law Journal, law.asia) [S].

Proposed `mix` keys (multipliers on New York's practice demand, 1.0 where not listed) [A]:

| Practice | Hong Kong | Singapore | Tokyo | Beijing | Shanghai | Sydney |
| --- | --- | --- | --- | --- | --- | --- |
| capital_markets | 3.0 | 1.2 | 0.8 | 2.0 | 2.0 | 0.9 |
| corporate_ma | 1.3 | 1.1 | 1.5 (outbound) | 1.4 | 1.4 | 1.0 |
| private_equity | 1.2 | 1.3 | 0.6 | 0.8 | 1.0 | 0.9 |
| banking_finance | 1.5 | 1.6 | 1.4 | 0.8 | 0.9 | 1.2 |
| international_arbitration | 1.8 | 3.0 (SIAC) | 0.8 | 1.0 | 0.8 | 0.6 |
| energy | 0.6 | 1.5 (projects) | 0.8 | 0.9 | 0.6 | 2.5 (resources) |
| restructuring | 1.0 | 0.9 | 0.5 | 0.4 | 0.4 | 0.9 |
| real_estate | 0.8 | 0.7 | 0.6 | 0.3 | 0.4 | 1.2 |
| commercial_litigation | 0.8 | 0.6 | 0.3 | 0.3 | 0.3 | 1.1 |
| white_collar, employment, private_client, mass_torts, insurance, healthcare | 0.5 | 0.5 | 0.3 | 0.2 | 0.2 | 0.8 |

Whatever the mix, a city's local-law share of each practice is closed to a foreign firm where s1 says so: the mix sizes the market, and the rules decide who may take it.

---

## 3. Rates, salaries, leverage and rents against New York

### 3.1 Billing rates

| Market | Figure | Source | Tag |
| --- | --- | --- | --- |
| Hong Kong, court guide rates (party and party) | Unchanged from 1997 to 2017. On KPMG's survey of rates actually charged, the Law Society recommended a 55% average rise in 2013; new rates from 1 Jan 2018. The HK$ figures were not retrieved | Mayer Brown note, Dec 2017 (snippet) | [S] |
| PRC firms, 2021 | Industry average RMB 3,010 an hour (about US$472 [D: ÷6.45, A]), +3.5% on the year; domestic clients pay less than overseas ones | China Business Law Journal, 12 Jan 2022 | [S] |
| Tokyo, 2026 | Partners ¥80,000-150,000 an hour at international firms, ¥50,000-120,000 at leading domestic firms; international associates ¥35,000-70,000 | globallawexperts.com (commercial estimate) | [S, weak] |
| Singapore, Sydney | not found | — | — |
| Asia-Pacific report, 2024 | Valeo's report on AmLaw, Magic Circle and Silver Circle firms' Asian rates | prnewswire.com (paywalled) | [S]; figures not read |

**Proposed `rate_bp`** (the local card as bp of the firm's New York card) [A]. The basis is international firms charging global rates to their international clients in Asia, with local champions lower:

| City | Proposed `rate_bp` | Basis |
| --- | --- | --- |
| Hong Kong | 9000 | Partners on near-global rates for capital markets |
| Singapore | 8500 | As Hong Kong, a little lower |
| Tokyo | 9000 | ¥80,000-150,000 partner rates ≈ US$550-1,000 [D at ¥145/$, A] |
| Beijing | 7500 | Foreign-law advice to Chinese clients, who pay less (CBLJ) |
| Shanghai | 7500 | As Beijing |
| Sydney | 6500 | Australian partners' pay (s3.2) and rates well below New York's; the strong A$ of 2011-2013 is in the FX index, not here |

### 3.2 Salaries

| Market | Figure | Source | vs New York first-year (bp) |
| --- | --- | --- | --- |
| Hong Kong, US firms | Some US firms paid every associate on the New York scale (US$160k first-year), 2012 | Legal Week, Feb 2012 (snippet) [S] | 10000 [D] |
| Hong Kong, US vs UK firms | US firms' starting pay about 75% above UK firms' in the same city, 2012 | 2012 report (snippet) [S] | UK firms about 5714 [D: 10000/1.75] |
| Hong Kong, 2016 | When New York moved to US$180k, most leading US firms held back in Asia; a few extended it to Hong Kong | Law.com, 21 Jun 2016 [S] | partial |
| Hong Kong, 2018 | Newly qualified: HK$70,000-82,000 a month, average HK$76,000 | Aquis Search 2018 survey [S] | about 6000 [D: 76,000 × 12 / 7.8 ≈ US$117k vs US$190k] |
| Sydney, top tier, July 2006 | First-year average A$68,000 (Melbourne A$63,500); +8% in each of FY2005 and FY2006 | Lawyers Weekly [S] | about 4100 [D: 68,000 × 0.75 = US$51k vs US$125k] |
| Sydney, top-tier partners, 2006 | Average A$1,015,000 (a recruiter's survey) | Lawyers Weekly [S] | — |
| PRC, 2009 | Foreign-firm associates under 3 years: RMB 60,000-200,000, average RMB 122,430 | LawInn 2009 survey (snippet) [S] | about 1120 [D: 122,430 / 6.83 = US$17.9k vs US$160k]. This is local hires; US-qualified associates in Beijing were paid on the US or Hong Kong scale [A] |
| Japan, Singapore, PRC top domestic firms, 2005-2010 | not found (Japan's big four first-years ¥7.2-8.4m base plus 2-4 months' bonus in 2026, weak) | legalalphabet.com [S, weak] | — |

**Proposed `pay_bp`** (New York's scale times the city's bp; the frame has no other local scale outside London, `docs/tasks/PT-M21-asia-pacific.md` Decisions made 2) [A]:

| Hong Kong | Singapore | Tokyo | Beijing | Shanghai | Sydney |
| --- | --- | --- | --- | --- | --- |
| 8500 | 7500 | 8000 | 6000 | 6000 | 4500 |

The basis is a US firm's mix of expatriates on the US scale and local hires on local pay.

### 3.3 Leverage

| Market | Figure | Source | Tag |
| --- | --- | --- | --- |
| Australia, 2024 | Firms with 40 or more principals: 3.2 employed solicitors per principal (NSW 3.2); the national average 1.7 | NPS-2024 | [S] |
| Australia, 2001-02 | 5.4 employed persons of all kinds per principal | ABS-8667 | [S] |
| Clifford Chance's Asian offices, 2011 | Hong Kong 3.3, Singapore 3.8, Tokyo 4.7, Beijing 3.8, Shanghai 3.4, Sydney 2.0 lawyers per partner [D: from s2.3's table, (lawyers − partners)/partners: 106/32, 57/15, 42/9, 23/6, 17/5, 14/7] | INTL-OFF | [D] |
| Hong Kong local firms, 2018 | Deacons 2.7, Woo Kwan Lee & Lo 2.0, P.C. Woo 3.5, ONC 1.6 associates per partner [D: (lawyers − partners)/partners from s6.3] | HK-HEAD | [D] |
| Japanese big four | not found | — | — |

New York's large firms run about 3-4 associates per partner in 2005 (`firm-economics.md`). The region's offices are about New York's leverage, and Sydney's lower [D].

### 3.4 Office rents

Prime office cost, US$ per square foot a year (CBRE) [S]. The vs-New-York column is bp of New York's figure in the same release [D].

| Date and measure | Hong Kong Central | Tokyo | Sydney | Singapore | New York | vs New York (bp) |
| --- | --- | --- | --- | --- | --- | --- |
| Mid-2005, occupancy cost | not found | 131.10 (Inner Central) | not found | not found | 53.69 (Midtown) | Tokyo 24418 |
| End 2005, asking rent | 58.81 (+45% on the year; 4.8% vacancy) | 111.45 | 33.22 | not found | 44.85 | Hong Kong 13113; Tokyo 24849; Sydney 7407 |
| Late 2006, occupancy | 116 | 145.68 | not found | ranked 37th | not found | — |
| Sep 2009, occupancy | 138 | 172 | not found | rents −53.4% on the year | 69 | Hong Kong 20000; Tokyo 24928 |
| 2013, occupancy | 242 | 145.73 (Marunouchi/Otemachi) | not found | not found | 120.65 | Hong Kong 20058; Tokyo 12079 |

- **DTZ 2005, occupancy cost per workstation** (US$ a year) [S]: Hong Kong 8,860; Sydney 7,790; Singapore 3,990; London West End 19,330 (no New York figure). Against Hong Kong = 10000: Sydney 8792 and Singapore 4503 [D] (DTZ-2005).
- **Beijing and Shanghai:** not found.

**Proposed `rent_per_seat_cents`** (2005 dollars, as the frame's other cities; New York is $4,000 a seat a month, `london-and-us-cities.md` s7) [A]:

| City | Proposed rent a seat a month | Basis |
| --- | --- | --- |
| Hong Kong | $5,200 | Year-end 2005 asking 1.31 × New York [D]; rising fast |
| Singapore | $2,400 | About 45% of Hong Kong's cost per workstation [D] |
| Tokyo | $8,000 | About 2.0-2.5 × New York's in 2005 [D]. The game takes 2.0, because a law firm's per-seat space in Tokyo is tighter [A] |
| Beijing | $2,600 | Not found; [A] about Singapore's, with serviced offices common for ROs |
| Shanghai | $2,600 | As Beijing [A] |
| Sydney | $3,000 | 0.74 × New York's asking rent [D] |

---

## 4. Tax on an office's profit

| Jurisdiction | Rate | Entity-level tax on a partnership? | Source | Tag |
| --- | --- | --- | --- | --- |
| Hong Kong | Corporations 17.5%, then 16.5% from 2008/09; unincorporated businesses 16%, then 15% from 2008/09; two-tier rates from 2018/19 (8.25%/7.5% on the first HK$2m) | **Yes:** unincorporated businesses, mainly partnerships, pay profits tax at the standard rate | IRD 2008-09; gov.hk; KPMG 2018 | [S] |
| Singapore | 20% before YA2008; 18% from YA2008; 17% from about YA2010 | No: partnerships are transparent; partners pay their own rates | Orbitax (Budget 2007); Chambers Corporate Tax 2026 | [S]; the year of the 17% cut is not confirmed by a dated primary source |
| Japan (Tokyo, combined) | 40.69% before 2012; 38.01% 2012-2014; 32.11% (2015); 29.97% (2016) | not found; [A] a gaiben office of a foreign partnership is taxed as a permanent establishment at the corporate rate on its attributable profit | MOF | [S] rates; [A] treatment |
| PRC | 33% before 2008; 25% from 1 Jan 2008 (Enterprise Income Tax Law) | Partnerships are outside the EIT Law; individual partners 5-35%. A foreign firm's RO is taxed on deemed profit [A: RO practice, not read this session] | DWT Apr 2008; Arnold & Porter Dec 2008 | [S] rates; [A] for ROs |
| Australia | 30% company rate | No: partnerships are transparent [A] | general knowledge | [A] |

**For the game's `tax_bp` (ADR PT-0022 §5)** [A]:
- **Hong Kong:** 1600 to 2008, then 1500 (the unincorporated rate; the frame takes one rate, so the game uses 1500 throughout, or a provider can date it).
- **Singapore:** 0 (transparent).
- **Japan:** 0 for consistency with ADR PT-0022 §5's transparency rule [A]. The permanent-establishment tax is a candidate for a later milestone.
- **PRC:** 2500 from 2008 (3300 before), applied to the RO's profit as its deemed-profit tax [A].
- **Australia:** 0 (transparent).

The frame takes a single `tax_bp` per jurisdiction. A dated rate needs the provider's `tax_bp(jurisdiction, ym)` (ADR PT-0022 §4), which the frame allows.

---

## 5. Demand: the region's cycles, 2005-2025

Each index is 2005 = 1.00 [D] unless stated. US$ conversions of HK$ use 7.8 [A, the peg's centre], so the HK$ and US$ indices are equal.

### 5.1 Hong Kong capital markets (HKEX Main Board and GEM) [S]

Sources: HKEX-FB 2015 (2005-2015) and 2021 (2016-2021); 2022 from HKEX statistics via press (snippet); 2023-2025 from HKEX annual statistics (2024 revised in the 2025 report; 2025 provisional). Total equity includes secondary raisings.

| Year | New listings | IPO HK$bn | IPO US$bn [D] | IPO index [D] | Total equity HK$bn | Total index [D] |
| --- | --- | --- | --- | --- | --- | --- |
| 2005 | 67 | 165.65 | 21.2 | 1.00 | 301.71 | 1.00 |
| 2006 | 62 | 333.85 | 42.8 | 2.02 | 524.54 | 1.74 |
| 2007 | 84 | 292.44 | 37.5 | 1.77 | 590.85 | 1.96 |
| 2008 | 49 | 65.98 | 8.5 | 0.40 | 427.25 | 1.42 |
| 2009 | 73 | 248.23 | 31.8 | 1.50 | 642.12 | 2.13 |
| 2010 | 113 | 449.48 | 57.6 | 2.71 | 858.72 | 2.85 |
| 2011 | 101 | 259.79 | 33.3 | 1.57 | 490.39 | 1.63 |
| 2012 | 64 | 90.04 | 11.5 | 0.54 | 305.36 | 1.01 |
| 2013 | 110 | 168.96 | 21.7 | 1.02 | 378.86 | 1.26 |
| 2014 | 122 | 232.52 | 29.8 | 1.40 | 942.72 | 3.12 |
| 2015 | 138 | 263.09 | 33.7 | 1.59 | 1,115.64 | 3.70 |
| 2016 | 126 | 195.32 | 25.0 | 1.18 | 490.05 | 1.62 |
| 2017 | 174 | 128.54 | 16.5 | 0.78 | 581.39 | 1.93 |
| 2018 | 218 | 288.01 | 36.9 | 1.74 | 544.13 | 1.80 |
| 2019 | 183 | 314.24 | 40.3 | 1.90 | 454.25 | 1.51 |
| 2020 | 154 | 400.14 | 51.3 | 2.42 | 746.96 | 2.48 |
| 2021 | 98 | 331.34 | 42.5 | 2.00 | 773.27 | 2.56 |
| 2022 | 90 | 104.57 | 13.4 | 0.63 | 251.89 | 0.83 |
| 2023 | 73 | 46.32 | 5.9 | 0.28 | 155.98 | 0.52 |
| 2024 | 71 | 87.97 | 11.3 | 0.53 | 192.22 | 0.64 |
| 2025 | 119 | 285.84 | 36.6 | 1.73 | 644.43 | 2.14 |

- **2006 record.** HKEX's own records name 2006 as the IPO record before 2010 (HK$333.9bn), with the year's largest IPO at HK$124.9bn (US$19.1bn) [S].
- **2014-2015 peak.** The total-equity peak of 2014-2015 is secondary raisings: HK$710bn in 2014 and HK$853bn in 2015 [S].
- **2008.** IPO funds fell 77% in 2008 (index 1.77 → 0.40) [D].

**What the acceptance criterion reads [D].** The brief names four marks: 2007's peak, 2008, 2015 and 2021.
- **2007:** high (IPO index 1.77; total 1.96).
- **2008:** the fall (IPO 0.40).
- **2015:** a high year in Hong Kong itself (IPO 1.59, total 3.70), whose fall came in the mainland's market (s5.2) and in Hong Kong's 2016 (IPO 1.18; total 1.62).
- **2021:** a high year (2.00, 2.56), followed by 2022-2023's slump (0.63 → 0.28) after the restrictions of July 2021 (s5.3).

So the dossier's reading of the brief's "2015" and "2021" is the turn in each year: the fall that followed (2016, and 2022-2023), not a fall in the year itself.

**For the game [A].** The Hong Kong capital-markets driver should blend the IPO index (weight 0.6) and the total-equity index (0.4), smoothed over three months, because lawyers' work on a listing starts six to twelve months before it prices. Practical form: the driver at year *y* is the blended index of year *y* and *y* + 1, weighted 0.5 each, as a lead [A].

### 5.2 Mainland China: A-share IPOs [S]

Index 2006 = 1.00, because 2005 proceeds were not found. US$ conversions use approximate annual averages [A] (2006 7.97, 2007 7.61, 2008 6.95, 2009 6.83, 2010 6.77, 2011 6.46, 2012 6.31, 2014 6.16, 2015 6.28, 2016 6.64, 2017 6.75, 2018 6.62, 2019 6.91, 2020 6.90, 2021 6.45, 2022 6.73, 2023 7.08, 2024 7.19, 2025 7.18); the game should re-derive them from `fx_history.yaml`.

| Year | IPOs | RMB bn | US$bn [D] | Index (2006 = 1) [D] | Source |
| --- | --- | --- | --- | --- | --- |
| 2005 | not found | not found | — | — | — |
| 2006 | 66 (70 per CSRC) | 157.2 | 19.7 | 1.00 | Caixin, 19 Dec 2007, citing the CSRC |
| 2007 | 126 | 476.8 | 62.7 | 3.03 | cs.com.cn, 25 Dec 2020 (Wind via Caixin: 120 / 447.0) |
| 2008 | 77 | 103.6 | 14.9 | 0.66 | Sina, Feb 2009 |
| 2009 | 98 | 202.2 (on a 111-issuer basis) | 29.6 | 1.29 | taiwan.cn, 31 Dec 2009 |
| 2010 | 346 | 488.5 | 72.2 | 3.11 | SSE-2016 [D: the boards' sum] |
| 2011 | 280 | 281.0 | 43.5 | 1.79 | SSE-2016 [D] |
| 2012 | 154 | 103.4 | 16.4 | 0.66 | SSE-2016 [D] |
| 2013 | 0 | 0 | 0 | 0.00 | SSE-2016: no IPOs from Oct 2012 to Jan 2014 |
| 2014 | 125 | 66.9 | 10.9 | 0.43 | SSE-2016 [D] |
| 2015 | 219 | 157.6 | 25.1 | 1.00 | SSE-2016 [D] (Deloitte: 220 / 158.8) |
| 2016 | 227 | 149.6 | 22.5 | 0.95 | SSE report |
| 2017 | 420 | 218.6 | 32.4 | 1.39 | ycwb.com, 30 Aug 2020 |
| 2018 | 103 | 137.5 | 20.8 | 0.87 | ycwb.com |
| 2019 | 202 | 253.4 | 36.7 | 1.61 | ycwb.com |
| 2020 | about 382 (to 25 Dec) | 479.3 | 69.5 | 3.05 | Wind, via NBD, Jan 2023 |
| 2021 | not found | 542.6 | 84.1 | 3.45 | Wind, via NBD |
| 2022 | 424 | 587.0 (record) | 87.2 | 3.73 | NBD, Jan 2023 |
| 2023 | 313 | 356.3 | 50.3 | 2.27 | Deloitte |
| 2024 | 100 | 66.8 | 9.3 | 0.42 | Deloitte, 18 Dec 2025 |
| 2025 | 114 (estimate) | 129.6 (estimate) | 18.1 | 0.82 | Deloitte, 18 Dec 2025 |

SSE-2016's board split behind 2010-2015 is IPO counts and proceeds (RMB 100m) for the Main Board, the SME Board and ChiNext [S]:

| Year | Main Board | SME Board | ChiNext |
| --- | --- | --- | --- |
| 2010 | 25 / 1,894.06 | 204 / 2,027.73 | 117 / 963.34 |
| 2011 | 38 / 1,014.01 | 115 / 1,018.95 | 127 / 776.73 |
| 2012 | 25 / 333.57 | 55 / 349.25 | 74 / 351.49 |
| 2014 | 43 / 311.77 | 31 / 197.66 | 51 / 159.46 |
| 2015 | 89 / 1,086.90 | 44 / 181.86 | 86 / 307.63 |

Counts and proceeds differ between Wind, the CSRC and the accounting firms by listing or issue date; for example, 2010 is RMB 491.1bn in one report and 485.6bn in another [S].

**Suspensions and the crash:**
- **First suspension:** about September 2008 to July 2009 (BIS/NBER studies, summary) [S].
- **Second suspension:** October 2012 to January 2014 (SSE-2016; a 14-month suspension per Reuters) [S].
- **Third suspension:** July 2015, 156 days, with 62 issuers affected; IPOs restarted in November 2015 (TechCrunch, 6 Nov 2015) [S].
- **The 2015 crash:** the Shanghai Composite peaked at about 5,166 on 12 June 2015 and fell to about 2,650-2,850 in January 2016 [A: widely reported, not checked this session].

**For the game [A].** The PRC cities' work for a foreign firm is foreign-law work on mainland issuers' offshore listings and outbound deals (s1.1), so the PRC offices' capital-markets driver should be Hong Kong's (s5.1) and the US listings' (s5.3), not the A-share series. A-share listings are PRC-law work, closed to a foreign firm. The A-share series is still the right signal for the 2015 crash's effect on Chinese clients' activity: the game should apply it as a dampener on the PRC offices' corporate and capital-markets demand in 2015-2016 (index 1.00 → 0.95, with the halt) [A].

### 5.3 Chinese companies' US listings and the 2021 restrictions [S, A]

| Year | Value | Deals | Source |
| --- | --- | --- | --- |
| 2014 | about US$25bn in a single IPO; the record year | — | CNBC, 15 Oct 2025 (Dealogic) [S] |
| 2018 | US$5.9bn (year to date) | 17 | Dealogic [S] |
| 2021 | about US$13.0-13.6bn | 39 | Dealogic, via press [S] |
| 2022 | US$0.47bn | 11 | [S] |
| 2023 | not found (the largest about US$190m) | — | [S] |
| 2024 | about US$0.6bn (to 10 Dec) | 20 | ION/Dealogic [S] |
| 2025 | US$0.876bn (to mid-October) | 23 | CNBC [S] |

Other years not found.

Dated events [A: widely reported; not checked this session]:
- the US Holding Foreign Companies Accountable Act, signed December 2020;
- a large ride-hailing company's US IPO on 30 June 2021, and the cybersecurity review announced on 2 July 2021;
- PCAOB inspection access confirmed on 15 December 2022;
- the CSRC's overseas-listing filing rules, issued February 2023 and effective 31 March 2023.

2021 → 2022: about US$13bn → US$0.47bn, −96% [D].

### 5.4 China's outbound M&A [S]

Source: PWC-CN (Refinitiv and CV Source). Index 2008 = 1.00, because 2005-2007 were not found.

| Year | US$bn | Deals | Index [D] |
| --- | --- | --- | --- |
| 2008 | 10.3 | 126 | 1.00 |
| 2009 | 32.5 | 144 | 3.16 |
| 2010 | 40.6 | 188 | 3.94 |
| 2011 | 42.0 | 206 | 4.08 |
| 2012 | 57.8 | 191 | 5.61 |
| 2013 | 50.1 | 198 | 4.86 |
| 2014 | 54.9 | 272 | 5.33 |
| 2015 | 54.5 | 380 | 5.29 |
| 2016 | **198.1** | 920 | 19.23 |
| 2017 | 115.3 | 806 | 11.19 |
| 2018 | 88.6 | 627 or 667 | 8.60 |
| 2019 | 56.2 | 667 or 627 | 5.46 |
| 2020 | 40.9 | 403 | 3.97 |
| 2021 | 45.2 | 502 | 4.39 |
| 2022 | 42.1 | 490 | 4.09 |
| 2023 | 18.9 | 354 | 1.83 |
| 2024 | 12.3 | 259 | 1.19 |

- **2018 and 2019 deal counts:** the chart's labels leave unclear which of 627 and 667 is which year's.
- **2024:** "the lowest level since the global financial crisis in 2008" (PwC) [S].
- **2025:** not found.
- **2016-2017:** capital controls from late 2016 and the August 2017 outbound guidelines cut 2017 by 42% [D: 115.3/198.1 − 1].

### 5.5 Japan's outbound (in-out) M&A [S]

The sources mix definitions: RECOF/MARR count all transactions including minority stakes; Refinitiv counts announced deals.

| Year | Deals | Value | Source |
| --- | --- | --- | --- |
| 2005-2012 | not found | not found; 2012 about US$115bn on Mergermarket's basis [D: 2018 was "almost 50 percent above the previous record set in 2012", 171.8/1.5] | Mergermarket via Financier Worldwide [S] |
| 2013 | 633 | US$48.1bn | Refinitiv, via Global Finance, 18 Oct 2018 |
| 2014 | 672 | US$57.1bn | same |
| 2015 | 762 | US$87.5bn | same |
| 2016 | 783 | US$97.0bn | same |
| 2017 | 790 | US$66.9bn (JPMorgan: US$79bn) | same |
| 2018 | 777 (RECOF's record count) | US$171.8bn (Mergermarket) / US$184bn (JPMorgan) | Nikkei Asia; Financier Worldwide; JPMorgan 2019 outlook |
| 2019 | 826 | not found | RECOF, via Tsuji (2025) |
| 2020 | not found | not found | — |
| 2021 | 625 | about US$55bn [D: 26.7 / (1 − 0.517)] | IFLR/Lexology (2022's change) |
| 2022 | 625 | US$26.7bn | MARR/RECOF, via IFLR/Lexology |
| 2023 | about 661 [D: 665/1.006] | ¥8.16tn / US$54.8bn | MARR |
| 2024 | 665 | ¥9.53tn / US$63.6bn | MARR |
| 2025 | 657 | ¥18.2tn, a record (about US$121.6bn) | MARR, 5 Jan 2026 |

- **The 2018 peak** includes the pharmaceutical acquisition announced in 2018 and completed in January 2019, quoted at US$62bn (ANZ) or US$81.5bn (Dealogic) [S].
- **2013-2022:** about 634 deals a year, about ¥13.11bn a deal (Daiwa, 25 May 2023, RECOF data) [S]; about ¥8.3tn a year [D: 634 × 13.11bn].

**For the game [A].** No single series runs from 2005, so the Tokyo outbound driver is built from the anchors above:
- 2005-2007: 0.6, 0.8, 0.8. Basis: RECOF's narrative of rising outbound deals before 2008.
- 2008: 0.9 (a few large deals despite the crisis).
- 2009-2010: 0.5, 0.6.
- 2011-2012: 1.0, 1.4 (the strong yen; 2012's record).
- 2013-2017: 0.6, 0.7, 1.1, 1.2, 0.8 [D: Refinitiv values / US$80bn, with US$80bn ≈ the 2012 record's Refinitiv-basis equivalent, A].
- 2018: 2.1; 2019: 1.0; 2020: 0.6; 2021: 0.7; 2022: 0.35; 2023: 0.7; 2024: 0.8; 2025: 1.5.

Each value is a rough index, 1.00 ≈ US$80bn a year.

### 5.6 Singapore arbitration: SIAC's new cases [S]

Sources: SIAC's guide (2009-2016), the SIAC 2013 annual report (2012 and 2013), the Kluwer Arbitration Blog (2008: 99 cases, or 85 excluding ad hoc appointments), and press releases for 2017-2025. Index 2008 = 1.00, because 2005-2007 were not found. 2004: 78 cases [S]. 2000-2005 averaged 34 international cases a year [S].

| Year | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cases | 99 | 160 | 198 | 188 | 235 | 259 | 222 | 271 | 343 | 452 | 402 | 479 | 1,080 | 469 | 357 | 663 | 625 | 886 |
| Index [D] | 1.00 | 1.62 | 2.00 | 1.90 | 2.37 | 2.62 | 2.24 | 2.74 | 3.46 | 4.57 | 4.06 | 4.84 | 10.91 | 4.74 | 3.61 | 6.70 | 6.31 | 8.95 |

- **2020 is an outlier:** a large batch of related filings in the COVID year [A: Bird & Bird's note on the 2020 report]. The game should treat it as a spike, replacing 2020 with the mean of 2019 and 2021 (474) [A].
- **Sums in dispute:** US$4.07bn (2017); US$11.86bn (2024); US$14.53bn (2025) [S].
- **For the game [A]:** 2005-2007 are 0.85, 0.90, 0.95 of 2008, rising from 2004's 78 cases.
- **Singapore's funds** (the variable capital company from 2020) and Singapore's M&A totals: not found.

### 5.7 Australia's resources [S]

Source: ABS-CAPEX: actual private new capital expenditure, mining, current prices, original series. Each year is the sum of four quarters [D].

| Year | A$bn | Index | Year | A$bn | Index | Year | A$bn | Index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2005 | 14.2 | 1.00 | 2012 | **94.5** | 6.65 | 2019 | 33.9 | 2.39 |
| 2006 | 22.2 | 1.56 | 2013 | 93.9 | 6.61 | 2020 | 35.2 | 2.48 |
| 2007 | 26.1 | 1.84 | 2014 | 83.5 | 5.88 | 2021 | 38.1 | 2.68 |
| 2008 | 35.1 | 2.47 | 2015 | 65.2 | 4.59 | 2022 | 44.2 | 3.11 |
| 2009 | 35.6 | 2.51 | 2016 | 42.9 | 3.02 | 2023 | 51.2 | 3.61 |
| 2010 | 39.9 | 2.81 | 2017 | 37.3 | 2.63 | 2024 | 52.1 | 3.67 |
| 2011 | 62.1 | 4.37 | 2018 | 34.6 | 2.44 | 2025 | 54.4 | 3.83 |

- The boom peaked in 2012-2013 and the trough came in 2018-2019 [D].
- Resources and Energy Quarterly (Dec 2024) put FY2024-25 mining capital expenditure at about A$54bn [S].
- Australia's M&A totals: not found.

**For the game [A].** Capital expenditure is not legal demand: a mine's legal work is front-loaded (approvals, project finance, offtake, M&A) and lags commodity prices less than spending does. The Sydney energy and resources driver should be the capex index led by one year, compressed by its square root (so 2012's 6.65 is about 2.6 times 2005's work, not 6.65 times) [A]:

| Year | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Driver | 1.25 | 1.36 | 1.57 | 1.58 | 1.68 | 2.09 | 2.58 | 2.57 | 2.42 | 2.14 | 1.74 | 1.62 | 1.56 | 1.55 | 1.57 | 1.64 | 1.76 | 1.90 | 1.92 | 1.96 | 1.96 |

[D: √(index of year + 1), with 2025 held at √3.83 = 1.96.]

### 5.8 Regional indicators [S]

- **Asia-Pacific M&A, 2021:** about US$1.3tn, an all-time high, +48% (LSEG).
- **Asia-Pacific M&A, 2023:** excluding Japan about US$696.0bn, −27.5%, the lowest in a decade; targets in Asia-Pacific US$602.1bn, −25.9% (LSEG).
- **Asia-Pacific excluding Japan, 2025 to 30 September:** US$634bn, +40% (MUFG/Dealogic).
- **Not found:** a consistent Asia-Pacific M&A series for 2005-2025, and the region's law-firm revenue growth.

### 5.9 Dated shocks

| Date | Shock | Tag |
| --- | --- | --- |
| Aug 2007 - Sep 2008 | The credit crunch to Lehman (15 Sep 2008); Hong Kong IPO funds −77% in 2008 | dates [A]; fall [D] |
| Sep 2008 - Jul 2009 | The first A-share IPO suspension | [S] (study dates) |
| 11 Mar 2011 | The Tohoku earthquake and tsunami | [A] |
| Oct 2012 - Jan 2014 | The second A-share IPO suspension (no IPOs in 2013) | [S] |
| Sep - Dec 2014 | Occupy Central, Hong Kong | [A] |
| Jun 2015 - Jan 2016 | The A-share crash; the IPO halt from July 2015 (156 days) | [S] for the halt; [A] for the index levels |
| 11 Aug 2015 | The yuan's devaluation (about 2%) | [A] |
| 2016-2017 | China's outbound M&A peaks at US$198bn (2016), then capital controls (late 2016; guidelines August 2017); 2017 −42% | [S]; [D] |
| Jan - Feb 2016 | The Bank of Japan adopts negative rates | [A] |
| Jun - Dec 2019 | Hong Kong's protests | [A] |
| 30 Jun 2020 | Hong Kong's National Security Law in force | [A] |
| 2020-2022 | COVID; the Hong Kong-mainland border largely closed until Jan-Feb 2023; Shanghai's lockdown, Apr-May 2022 | [A] |
| Dec 2020 | The US HFCAA | [A] |
| Jul 2021 | The restrictions on overseas tech listings; Chinese US IPOs about US$13bn (2021) → US$0.47bn (2022) | event [A]; values [S] |
| Dec 2022 | PCAOB access agreed | [A] |
| Feb - Mar 2023 | The CSRC's overseas-listing filing regime | [A] |
| 19 Mar 2024 | The Bank of Japan ends negative rates | [A] |
| 2025 | Hong Kong's IPO rebound (HK$286bn; index 1.73); Japan's outbound ¥18.2tn, a record | [S] |

### 5.10 After 2025 [A]

- Each new series continues as a seeded path from its December 2025 level (ADR PT-0015). Its volatility comes from 2005-2025's log changes [D at data time from the tables above].
- A seeded recession moves each series by its 2008 move, scaled by the recession's depth, as PT-M19's FX paths do. The 2008 moves:
  - Hong Kong IPOs ×0.23 (1.77 → 0.40);
  - China outbound M&A: not available (2008 is the first year);
  - Japan outbound: not available;
  - SIAC: none (arbitration is countercyclical; 2009 rose);
  - Australian resources: none in capex, which kept rising through 2009.

  The frame does not yet seed regional series after 2025 (`docs/tasks/PT-M21-asia-pacific.md`, Decisions made 2).

---

## 6. The region's real rivals

ADR PT-0013: firm-level facts only. Bands are Chambers Asia-Pacific's current (2024-2026) bands, from snippets: a firm's band in 2005 is not found. Revenue in US$ is [D] at the rate shown; the game re-derives from `fx_history.yaml`.

AUD → USD rates used [A: approximate annual averages, not read this session]: FY2005-06 0.75; FY2008-09 0.75; FY2011-12 1.03; FY2013-14 0.92; FY2024-25 0.65.

### 6.1 Australia (Sydney): the firms

Sources: FY2005-06 revenue is IBISWorld's, via Lawyers Weekly, 19 Nov 2007; FY2011-12 revenue is BRW's, via Wikipedia (AU-REV).

| Firm (key) | Founded | FY2005-06 revenue | FY2008-09 | FY2011-12 | Later | Band (Corporate/M&A) | Events |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mallesons Stephen Jaques (`mallesons`) → King & Wood Mallesons | not found | A$475m (+6.7%) ≈ US$356m [D] | A$552.6m | A$424m ≈ US$437m [D] | KWM: China revenue about US$1bn (2015); KWM US$1,345m (2025, China 45) | Band 1 | KWM from 1 Mar 2012 (s7) |
| Freehills (`freehills`) → Herbert Smith Freehills | not found | A$465m (+11.3%) ≈ US$349m [D] | A$491.7m | A$565m ≈ US$582m [D] | HSF worldwide £1.4bn / US$1.9bn (year to 30 Apr 2025) | Band 1 | HSF from 1 Oct 2012; HSF Kramer from 1 Jun 2025 (s7) |
| Minter Ellison (`minter_ellison`) | 1827 (oldest predecessor) | A$410m ≈ US$308m [D] | A$493m; A$503m in FY2009-10, the largest Australian firm by revenue | A$419.2m ≈ US$432m [D] | A$418m (FY2013-14) ≈ US$385m [D]; A$703.2m (FY2020-21, snippet) | not found | — |
| Clayton Utz (`clayton_utz`) | not found | A$391m ≈ US$293m [D] | A$490.2m | A$455.4m ≈ US$469m [D] | about A$610.6m FY2025 (IBISWorld estimate) ≈ US$397m [D] | not found | — |
| Allens Arthur Robinson (`allens`) | not found | A$370m ≈ US$278m [D] | not found | A$440m ≈ US$453m [D] | not found | Band 1 | Alliance with Linklaters from 1 May 2012 (s7) |
| Blake Dawson (`blake_dawson`) → Ashurst Australia | not found | A$305m (−5.3%) ≈ US$229m [D] | A$370m | A$398m ≈ US$410m [D] | not found | not found | Ashurst from 1 Mar 2012; full merger 1 Nov 2013 (s7) |
| Gilbert + Tobin (`gilbert_tobin`) | 1988 | not found | not found | not found | not found | Band 1 | — |
| Corrs Chambers Westgarth (`corrs`) | not found | not found | not found | not found | 749 people (2022, AFR) | not found | — |
| Middletons (`middletons`) | not found | not found | not found | about 300 lawyers, 70 partners (2012) | — | — | Joined K&L Gates 1 Jan 2013 (s7) |

- **The AFR's 2022 headcounts** (all staff): MinterEllison 1,113; Allens 1,007; Clayton Utz 923; KWM 892; HSF 873; Corrs 749; Ashurst 738 [S].
- **A 2024 magazine's "2022 revenue"** (MinterEllison $423.4m, Clayton Utz $389.1m, Allens $316.1m) gives no currency or year and is not used [S, unreliable].
- **2005 partner and lawyer counts:** not found.

### 6.2 The PRC (Beijing and Shanghai)

2025 revenue and lawyers are from The American Lawyer's China 45, via Wikipedia (CN-REV), in US$.

| Firm (key) | Founded | Lawyers about 2005 | About 2015 | 2025 revenue / lawyers | Band (Corporate/M&A, PRC firms) | Events |
| --- | --- | --- | --- | --- | --- | --- |
| King & Wood (`king_wood`) → KWM | not found | about 800 (undated) | China revenue about US$1bn | US$1,345m / 2,940 | Band 1 | KWM verein from 1 Mar 2012; the China-Australia partnership ended 30-31 Mar 2026 (after the game's history window) |
| Dacheng (`dacheng`) | not found | about 835 (undated) | Dentons with Dacheng: US$2.1bn gross (2015, the combined group) | US$974m / 9,279 | not found | Combination with Dentons signed 26 Jan 2015, completed Nov 2015, a Swiss verein; Dacheng had 4,000+ lawyers; combined about 6,500 lawyers in about 120 offices |
| Jun He (`jun_he`) | 1989, Beijing | about 150 (2005); about 400 (2010) | about RMB 1.3bn ≈ US$256m [D at 6.28 → about US$207m; the source's US$ figure kept as given] | US$326m / 781 | Band 1 | — |
| Zhong Lun (`zhong_lun`) | 1993, Beijing | not found (966 fee-earners in 2014) | among the top three by revenue (2015) | US$556m / 1,683 | Band 1 | An LLP from April 2012 |
| Fangda Partners (`fangda`) | not found | not found | not found | US$301m / 800 | Band 1 | — |
| Han Kun (`han_kun`) | not found | not found | not found | US$255m / 805 | Band 1 | — |
| Commerce & Finance (`commerce_finance`) | not found | not found | not found | US$99.5m / 764 | not found | — |
| Global Law Office (`global_law_office`) | not found | not found | not found | US$94.2m / 479 | not found | — |
| Tian Yuan (`tian_yuan`) | not found | not found | not found | US$169m / 979 | not found | — |
| Haiwen & Partners (`haiwen`) | not found | not found | not found | US$62.7m / 470 | unclear | — |

- **Scale, 2025:** the largest Chinese firms by revenue were Yingke (US$1,490m, 19,292 lawyers), AllBright (US$656m) and Grandall (US$514m) [S].
- **The China 40, 2016:** combined revenue of US$6.1bn [S].
- **The Jun He check:** the source's 2015 figure (RMB 1.3bn ≈ US$256m) does not convert at 2015's rate (6.28 gives about US$207m) [D]. The dossier records both, and the game should pin to the RMB figure converted at `fx_history.yaml`'s rate.

### 6.3 Hong Kong

| Firm (key) | Founded | Lawyers / partners | Events |
| --- | --- | --- | --- |
| Johnson Stokes & Master (`jsm`) → Mayer Brown JSM | 1863 | Before 2008: 260+ lawyers, 41 equity partners; described as Hong Kong's largest firm in 2008 | Merged with Mayer Brown, effective 28 Jan 2008; the JSM name dropped 1 Sep 2018; the Hong Kong practice split from Mayer Brown on 2 Dec 2024, as a revived JSM of 128 lawyers and 45 partners |
| Deacons (`deacons`) | 1851 | 196 registered lawyers, 53 partners (2018; second in Hong Kong) | The Australian arm left for Norton Rose on 1 Jan 2010 (s7); the Hong Kong firm was not part of that deal |
| Woo Kwan Lee & Lo (`woo_kwan_lee_lo`) | 1973 | 77 lawyers, 26 partners (2018) | — |
| P.C. Woo & Co (`pc_woo`) | 1945 | 54 lawyers, 12 partners (2018) | — |
| ONC Lawyers (`onc`) | not found | 42 lawyers, 16 partners (2018) | — |

Revenue: not found for any. For the game [A], scale comes from headcount × a revenue per lawyer. The basis would be Hong Kong rates (s3.1) against the Australian firms' revenue per lawyer, which is not found here and is to be derived at data time.

### 6.4 Singapore

Headcounts are from SG-HEAD [S]. Revenue: not found for any.

| Firm (key) | Founded | Lawyers 2012 / 2015 / 2022 / 2024 | Bands (Corporate/M&A; disputes) | Events |
| --- | --- | --- | --- | --- |
| Allen & Gledhill (`allen_gledhill`) | 1902 | 357 / 355 / 420 / 466 | Band 1; Band 2 | — |
| Rajah & Tann (`rajah_tann`) | 1976 | 355 / 334 / 332 / 359 | Band 2; Band 1 | Shanghai office 2003; an LLP from 1 Jan 2008; regional affiliates from 2011 (Bangkok, Ho Chi Minh City, Vientiane), alliances 2013 (Malaysia, Cambodia, Indonesia, Myanmar), the Philippines 2017 |
| WongPartnership (`wongpartnership`) | 1992 | — / 302 / 332 / 362 (111 partners, 2021) | Band 1; Band 1 | — |
| Drew & Napier (`drew_napier`) | 1889 | 233 / 278 / 331 / 390 | Band 3; Band 1 | An LLC from 2000; a regional network from 2020 |
| Shook Lin & Bok (`shook_lin_bok`) | 1918 (Kuala Lumpur); Singapore from 1964, independent from 1975 | not found | not found | A cyber incident discovered 9 Apr 2024 (a firm-level event; no person concerned) |

### 6.5 Japan (Tokyo)

Headcounts are from JP-HEAD [S]. Revenue: not published by any.

| Firm (key) | Formed | Lawyers 2008 | About 2014-15 | June 2023 | Band (Corporate/M&A, domestic) | Events |
| --- | --- | --- | --- | --- | --- | --- |
| Nishimura & Asahi (`nishimura_asahi`) | 1 Jul 2007 (Nishimura & Partners with Asahi Law Offices' international division) | 407 (1 Oct 2008) | 452 | 655 | Band 1 | Nishimura & Partners merged with Tokiwa Sogo in 2004; Japan's largest firm from 2007 |
| Mori Hamada & Matsumoto (`mori_hamada`) | Dec 2002 | 260+ | 319 | 567 | Band 1 | Rebranded "Mori Hamada" about Dec 2024 |
| Nagashima Ohno & Tsunematsu (`nagashima_ohno`) | 2000 | 312 Japanese attorneys (1 Oct 2008) | 333 | 534 | Band 1 | — |
| Anderson Mori & Tomotsune (`anderson_mori`) | 1 Jan 2005 (Anderson Mori with Tomotsune & Kimura) | 240+ (1 Jan 2008) | 308 | 580 | not found | Integrated a US firm's Tokyo office, Apr 2015 (about 50 of its 60 lawyers) |
| TMI Associates (`tmi`) | 1 Oct 1990 | not found | 261 | 563 | not found | A joint venture with a UK firm, 2001; Nagoya office 2012 |

- **Before 2000:** the largest domestic firms had about 100 lawyers; by 2008 the big four had 300 or more each [S].
- **Baker McKenzie Tokyo:** 144 lawyers (2023) [S].
- **Counting methods** differ across the lists (Japanese attorneys only, or all lawyers).
- **For the game [A]:** Japanese firms' scale comes from headcount × revenue per lawyer, as for Hong Kong.

### 6.6 International firms already in the game

The Magic Circle and US firms (`firms.yaml`'s London and New York rivals) are present in Asia through their own offices (s2.3). Under the frame a rival competes in its headquarters' region only (`ptk/sim/geo/cities.py` `rival_region`). They therefore do not appear on an Asian client's panel unless PT-M19c lets a rival be present in more than one region. That is a limit for PT-M19c, recorded in the brief's Decisions made 2.

---

## 7. Australia's combinations, 2010-2013 (and 2025)

Sources: AU-DEALS [S].

| Deal | Effective | Form | Sizes then | Combined |
| --- | --- | --- | --- | --- |
| Deacons Australia → Norton Rose | partners voted 22 Jun 2009; **1 Jan 2010** | joined the Norton Rose group as Norton Rose Australia | Deacons Australia: 146 partners (Sydney, Brisbane, Melbourne, Canberra, Perth) | about 700 lawyers in Asia-Pacific, over 1,800 worldwide; group turnover about £420m |
| Mallesons Stephen Jaques + King & Wood → **King & Wood Mallesons** | votes Nov 2011 (over 95% in favour); **1 Mar 2012** | a **Swiss verein** of three partnerships (Australia, the PRC, Hong Kong), because PRC rules barred a full merger | Mallesons about 170 partners | over 380 partners and about 1,800 lawyers. Merged with a London firm in 2013, which stopped operating in 2017 |
| Blake Dawson + **Ashurst** | sealed Sep 2011; rebranded Ashurst and combined in Asia **1 Mar 2012**; full financial merger **1 Nov 2013** (voted Sep 2013) | two stages: a combination, then one global profit pool | Ashurst 230 partners, 900+ lawyers; Blake Dawson 190-192 partners, 820+ lawyers | about 1,800 lawyers, 3,500+ people, 28 offices in 16 countries |
| Allens Arthur Robinson + Linklaters | **1 May 2012** (partner votes 20 Apr 2012); Allens Arthur Robinson renamed Allens | an **alliance**: separate firms, "Allens Linklaters" branding, two joint ventures in Asia (energy and resources; infrastructure) | Allens about 176 partners in 14 offices in 9 countries | not combined |
| Freehills + Herbert Smith → **Herbert Smith Freehills** | votes Jun 2012; **1 Oct 2012** | a **full merger**, one profit pool from the start | Herbert Smith about 240 partners and 1,300 lawyers; Freehills about 190 partners and 800 lawyers | about 2,800 lawyers including 460 partners, 20 offices; revenue about £770-800m before the merger |
| Middletons + **K&L Gates** | votes 3-4 Dec 2012; **1 Jan 2013** | a full financial merger | Middletons about 300 lawyers including 70 partners, 4 offices | over 2,000 lawyers in 46 offices |
| HSF + Kramer Levin → **HSF Kramer** | votes Apr 2025; **1 Jun 2025** | a full combination | Kramer Levin 300+ lawyers; HSF £1.4bn (US$1.9bn) in the year to 30 Apr 2025 | about 2,700 lawyers, about 630 partners, 26 offices; combined revenue over US$2bn |

**Corrections to the brief's list [S]:**
- **Allens-Linklaters** took effect on 1 May 2012, not in January 2012.
- **Anderson Mori & Tomotsune** was formed on 1 January 2005. Its 2015 event was integrating a US firm's Tokyo office, not a merger of the two Japanese firms.
- **Nishimura & Asahi** (1 July 2007) took only Asahi's international division.
- **Deacons.** Only Deacons Australia joined Norton Rose; Deacons Hong Kong stayed independent.

**For the game [A].** These are history events for the rivals' pins (ADR PT-0008), as PT-M13's merger history is:

| Date | Rival | Event in the game |
| --- | --- | --- |
| 1 Jan 2010 | `deacons_au` (if modelled) | leaves the field into Norton Rose (a London rival) |
| 1 Mar 2012 | `mallesons` + `king_wood` | combine as a verein, `kwm` |
| 1 Mar 2012 | `blake_dawson` | rebrands into Ashurst (a London rival), with full merger 1 Nov 2013 |
| 1 May 2012 | `allens` | allies with Linklaters, an alliance with no change of scale |
| 1 Oct 2012 | `freehills` | merges into Herbert Smith (a London rival) |
| 1 Jan 2013 | `middletons` | merges into K&L Gates (a US rival, if modelled) |

---

## 8. Second pass: gaps closed (2026-12-01)

A second research pass on 1 December 2026 closed most of the first pass's gaps. Where it confirms or corrects s1-s6, this section wins; the data files cite it as "s8.x".

### 8.1 New sources

- **SG-RIR-2015:** Legal Profession (Regulated Individuals) Rules 2015, r 4, Singapore Statutes Online (AGC), sso.agc.gov.sg/SL/LPA1966-S701-2015, version current at 2 Dec 2026.
- **LBO-2025:** Legal Business Online, "SG to simplify foreign law firm licensing, tighten local practice rules", 22 Oct 2025.
- **ITA-SG:** US International Trade Administration, *Singapore Country Commercial Guide: Licensing Requirements for Professional Services*, trade.gov, 22 Aug 2025.
- **PRC-MOJ-73:** MOJ Order No. 73 (司法部关于执行《外国律师事务所驻华代表机构管理条例》的规定), fadada.com law database (secondary).
- **GUOHAN-2026:** State Council, 国函〔2026〕38号, 27 Apr 2026 (published 8 May 2026), gov.cn.
- **SH-GAZ-2014:** Shanghai Municipal Government Gazette 2014 No. 24 (沪府办发〔2014〕63号), shanghai.gov.cn.
- **SAT-2010-18:** State Administration of Taxation, 国税发〔2010〕18号, fgk.chinatax.gov.cn; KPMG China Tax Weekly, May 2016 (snippet).
- **HKLS-2026:** Law Society of Hong Kong, *Information for Registration as a Foreign Lawyer* and *… as a Foreign Law Firm* (03/2026); the OLQE FAQ.
- **HKYB-2010, HKYB-2015:** Hong Kong Yearbooks 2010 and 2015, ch. 2, yearbook.gov.hk.
- **ROBERTSONS-2018:** Robertsons, "Are Foreign Lawyers No Longer Welcome in Hong Kong?", 3 Dec 2018.
- **JFBA-WP:** JFBA, 弁護士白書 基礎的な統計情報, table 1-4-1, editions 2020-2025, nichibenren.or.jp.
- **MOJ-JP-2025:** MOJ, 外国法事務弁護士 承認申請 提出書類一覧表, March 2025, moj.go.jp/content/001435815.pdf.
- **WA-LPUL:** Legal Profession Uniform Law Application Act 2022 (WA), legislation.wa.gov.au (snippet).
- **FRED-A:** Federal Reserve annual averages on FRED (AEXJPUS, AEXCHUS, AEXSIUS, AEXHKUS, AEXUSAL), fetched 1 Dec 2026. These replace the first pass's [A] annual rates.
- **EC-2007/2017/2022:** US Census Bureau Economic Census, sector 54, geographic area series (EC0754A1, EC1754BASIC, EC2254BASIC), census.gov.
- **SAS-2008:** US Census Bureau Service Annual Survey 2008, NAICS 54, census.gov.
- **AMLAW-2006:** Adam Smith, Esq., "The 2006 AmLaw 100", April 2006; Law Society Gazette on the Am Law 100's 2005 revenue.
- **DOJ-HK-2008:** Department of Justice, Hong Kong, *Consultancy Study on the Demand for and Supply of Legal and Related Services*, Supply Study (2008; data for 2005), doj.gov.hk.
- **CSD-645:** Hong Kong C&SD Table 645-75002 (Annual Survey of Economic Activities, legal activities), via the C&SD API; C&SD Statistical Digest of the Services Sector, 2018 and 2021 editions.
- **LEGCO-2026:** Secretary for Justice's written reply, 15 Jul 2026, info.gov.hk.
- **SINGSTAT-M601481:** SingStat Table Builder M601481, SSIC 6910 Legal Services (data as at March 2026).
- **JFBA-INC:** JFBA 弁護士実勢調査 average gross receipts, quoted on career sites (secondary); MOJ 法曹三者の人口の推移.
- **CN-FEES:** 中国律师年鉴 figures as quoted in papers (snippets); the All China Lawyers Association via lawyers.org.cn; NBS yearbook 2010 table 22-6.
- **NLJ:** National Law Journal billing surveys: 2005 (snippet), 2008 (LawFuel summary, 6 Dec 2008), 2013 (ALM press release, snippet); ABA Journal, 11 Dec 2007.
- **HK-SHR:** Conventus Law, "HK solicitors' hourly rates for party-and-party taxation", 12 Dec 2017; OLN Law, 13 Dec 2017.
- **SICC-2023:** [2023] SGHC(I) 17, elitigation.sg.
- **CN-GUIDE-2006:** 粤价〔2006〕298号 (Guangdong, under 发改价格〔2006〕611号), gz.gov.cn.
- **CBLJ:** China Business Law Journal billing surveys, law.asia: 2017 (snippet), 29 Nov 2019, 28 Apr 2021, 2022 (snippet); "Chinese law firms revenue struggles" (2024 data).
- **DOYLES-2016:** Doyle's Guide pricing reports, Sydney 2016 (construction; employment).
- **TL-CE:** The Lawyer's China Elite 2015 (via Legally India, 29 Sep 2015) and 2016 (via Australasian Lawyer, 26 Sep 2016).
- **LAWCOM-CN:** Law.com China 40 / China 45 (2017-2019, snippets) and Asia 50 (2019, snippet).
- **LW-2007:** Lawyers Weekly, "Deacons, Corrs and Blakes top revenue growth" (FY2006-07).
- **POINTBLANK-2025:** Point Blank, "firmrevenue", 8 Oct 2025, from the 2025 Global 200.
- **AL-2024:** Australasian Lawyer, 10 Mar 2024, citing the 2023 Global 200.
- **ALB-2024:** Asian Legal Business, Nov 2024 (Singapore firms' lawyers and partners).

### 8.2 Rules, confirmed and corrected

**Singapore** [S unless marked]
- **Permitted areas** (SG-RIR-2015 r 4(1), in force 18 Nov 2015, unamended at 2 Dec 2026). All areas are permitted except:
  - constitutional and administrative law;
  - conveyancing;
  - criminal law;
  - family law;
  - succession (wills, intestacy, probate and administration);
  - trusts where the settlor is an individual;
  - appearing or pleading in any Singapore court, representing a client in court proceedings, or advising mainly on the conduct of such proceedings;
  - appearing before quasi-judicial or regulatory tribunals.

  The last two hold unless a written law permits otherwise, as the SICC's registration does.
- **Business exceptions** (r 4(2)). Advice on constitutional, administrative or criminal law is brought back where its main purpose is advising a business on commercial and corporate law. Securitisation and land-law advice on commercial deals are not "conveyancing".
- **So a QFLP may not litigate** in Singapore's courts, except under a statutory route such as SICC registration (151 foreign lawyers on the SICC register, snippet). s1.2's practice mapping holds: commercial litigation, white collar, real estate (conveyancing) and private client (succession and trusts) are closed; employment and mass torts are closed as court work [D].
- **The FPE's legal basis:** the Foreign Practitioner Examinations Rules came into force on 29 Sep 2011 (snippet). The first sitting is [A] 2012, from that date and an annual cycle. SILE says the FPE is under review after the 2025 sitting.
- **Counts:**
  - Foreign law practices: 74 (2020; snippet, and it sits oddly against ITA-SG's "about 130"); 141 (January 2026, snippet).
  - Registered foreign lawyers: 1,316 (May 2023), 1,374 (Dec 2024) and 1,418 (Jan 2026), from Law Society data (snippets).
  - QFLPs: nine, with 550+ lawyers in Singapore (LBO-2025).
- **The October 2025 review** (LBO-2025; consultation to 14 Jan 2026, snippet). Ten recommendations:
  - one collaboration framework to replace the JLV, FLA and QFLP;
  - a local partner firm must be independent and substantive (at least 5 Singapore lawyers and 3 equity partners, each for 3 years);
  - the QFLP cap on Singapore-qualified lawyers cut from 80% to 50%;
  - a review of the permitted areas.

  The nine QFLP licences are renewed for two years, to the end of 2027. **No enactment found by 2 Dec 2026.**
- **Licence fees and processing times:** not found.

**For the game [A]:**
- The QFLP licence's practices stay as in `jurisdictions.yaml`.
- The QFLP cap on Singapore-qualified lawyers (80%, perhaps 50%) is a `foreign_cap`-like rule of the opposite sense (a cap on local lawyers), which the frame cannot say. It is recorded for PT-M19d.
- The licences' end in 2027 and a possible new framework are a dated possibility, not a scheduled change.

**PRC** [S unless marked]
- **MOJ Order No. 73:** adopted 25 Jun 2002, issued 4 Jul 2002, **in force 1 Sep 2002**, amended by an MOJ decision of **2 Sep 2004**, no later amendment found (PRC-MOJ-73, a secondary database). This confirms s1.1's [A] date.
- **Shanghai joint operation** (SH-GAZ-2014):
  - The Justice Bureau's measures are dated 4 Nov 2014 and were forwarded on 18 Nov 2014.
  - The Chinese firm must be a partnership at least 3 years old with at least 20 full-time lawyers. The foreign firm must have had a PRC representative office for at least 3 years with no penalty.
  - Each firm may have one joint operation only, for a term of at least 2 years.
  - **Art. 9:** the joint operation may take instructions in its own name for PRC and foreign matters within each firm's licensed scope, **but the foreign firm, its office, its representatives and staff may not handle PRC legal affairs.** It litigates in the PRC only through the Chinese firm's lawyers [D].

  This settles the game's reading in s1.1: an association opens no PRC-law work to the foreign firm.
- **The first joint operation** was licensed in **April 2015** (15 Apr 2015 reported) (Law.com, snippet).
- **New, 2026:** the State Council approved a **temporary adjustment, in Shanghai, of the RO Regulations' provisions**, effective from issue and with no end date (GUOHAN-2026). The articles changed are in an annex not read. This is the only post-2025 change found. The game should treat it as a dated event whose content is unknown, and keep the closure of PRC law [A].
- **RO taxation** (SAT-2010-18, in force 1 Jan 2010):
  - Where an office's books are unreliable, it is taxed on **deemed profit of at least 15%**. On the expense basis, taxable income = expenditure ÷ (1 − rate) × rate.
  - At 25% EIT that is about **4.41% of expenditure** [D: 0.15 / 0.85 × 0.25]. Before May 2016 the formula also deducted business tax: 0.15 / 0.80 × 0.25 = 4.69% [D, with the 5% business tax A].
  - From May 2016, 6% VAT on service revenue [A, the standard rate].

  **For the game [A]:** a PRC office's tax is better read as about 4.4-4.7% of its costs than as 25% of its profit. That needs a provider's `tax_bp` on another base, which the frame cannot say (it taxes profit). Recorded for PT-M19d; the data keeps 25% of profit until then.

**Hong Kong** [S unless marked]
- **Registration:** the Foreign Lawyers Registration Rules (Cap 159S) were implemented on **9 Sep 1994**, and every foreign law firm must register (LPO ss 39A, 39B, 50B). The amending ordinance was enacted in July 1994 (snippet) (HKLS-2026).
- **OLQE:** first held in **1995** (secondary only).
- **Counts:**

  | Year | Foreign law firms | Registered foreign lawyers | Registered associations | Solicitors | Source |
  | --- | --- | --- | --- | --- | --- |
  | 2010 | 72 | 1,266 | 30 | 6,782 | HKYB-2010 |
  | 2015 (31 Dec) | 77 | 1,299 | — | 8,647 | HKYB-2015 |

  2010 → 2015: +33 lawyers (+2.6%), +5 firms [D]. The 2005 Yearbook's "about 37 foreign firms" (s1.4) stands as reported but is low against 72 in 2010.
- **The 1:1 ratio holds.** The 2018 proposal of 2:1 (local solicitors to foreign lawyers), with two years to comply, was consulted on to 31 Dec 2018 and **not adopted**. The Law Society's 03/2026 pack still states 1:1 (ROBERTSONS-2018; HKLS-2026).
- **Fees and time** (HKLS-2026):
  - A foreign lawyer's first registration costs HK$9,000 (HK$4,500 or HK$13,500 by the month applied), and it is renewed yearly at HK$9,000. The certificate is issued **about 4 weeks** after the papers are complete.
  - A foreign firm pays HK$35,000 to register (HK$17,500 or HK$29,500), renewed at HK$12,000, and must open its Hong Kong office within 2 months.
  - The OLQE costs HK$6,600.

  **For the game:** `hk_rfl` registration 1 month [S], replacing the 3 months [A] in `bar_rules.yaml`. The licensed firm's 3 months may stay [A], within the 2-month rule plus papers.

**Japan** [S]
- **Registered gaiben** (JFBA-WP, at 1 April): 2020 436; 2021 448; 2022 456; 2023 458; 2024 495; 2025 530 (+21.6% over 2020-2025 [D]). Earlier points from the same chart: 1988 31, 2008 267, 2013 360, 2018 412.
- **Joint corporations:** none existed at 1 April 2025, although allowed from November 2022.
- **MOJ approval:** the fee is ¥27,500 in revenue stamps (MOJ-JP-2025). The standard processing time was not found; the game keeps 4 months [A].

**Australia** [S unless marked]
- **NSW Legal Profession Act 2004:** Part 2.7 ("Legal practice by foreign lawyers"). The Act commenced on **1 Oct 2005**, with the Regulation 2005 the same day (snippet).
- **Western Australia** joined the Uniform Law on **1 Jul 2022** (WA-LPUL, snippet).
- **NSW registered foreign lawyers:** not found. The Law Society's reports list registration only as an activity.

**Nothing dated 2034** was found in any of the five jurisdictions. The nearest scheduled items are Singapore's QFLP licences to the end of 2027 and Shanghai's 2026 adjustment (no end date).

### 8.3 Market size

**Exchange rates** (FRED-A, annual averages; currency per US$, the Australian dollar as US$ per A$) [S]:

| Year | HK$ | S$ | CNY | JPY | US$/A$ |
| --- | --- | --- | --- | --- | --- |
| 2004 | 7.7891 | 1.6902 | 8.2768 | 108.15 | 0.7365 |
| 2005 | 7.7775 | 1.6639 | 8.1936 | 110.11 | 0.7627 |
| 2006 | 7.7681 | 1.5882 | 7.9723 | 116.31 | 0.7535 |
| 2007 | 7.8016 | 1.5065 | 7.6058 | 117.76 | 0.8391 |
| 2008 | 7.7862 | 1.4140 | 6.9477 | 103.39 | 0.8537 |
| 2010 | 7.7687 | 1.3629 | 6.7696 | 87.78 | 0.9200 |
| 2015 | 7.7524 | 1.3746 | 6.2827 | 121.05 | 0.7522 |
| 2020 | 7.7559 | 1.3800 | 6.9042 | 106.78 | 0.6899 |
| 2024 | 7.8030 | 1.3363 | 7.1957 | 151.46 | 0.6597 |

**New York, the benchmark** [S]. NAICS 5411, employer firms:

| Geography | Year | Establishments | Receipts | Employees | Source |
| --- | --- | --- | --- | --- | --- |
| New York State | 2007 | 14,575 | $37.94bn | 129,554 | EC-2007 |
| New York City | 2007 | 5,939 | $30.75bn | 83,583 | EC-2007 |
| Manhattan | 2007 | 4,028 | $29.60bn | 75,902 | EC-2007 |
| United States | 2007 | 191,102 | $239.40bn | 1,203,763 | EC-2007 |
| New York State | 2017 | 13,876 | $47.51bn | 128,077 | EC-2017 |
| New York City | 2017 | 5,998 | $38.83bn | 82,036 | EC-2017 |
| United States | 2017 | 186,453 | $297.70bn | 1,174,350 | EC-2017 |
| New York State | 2022 | 12,849 | $59.41bn | 170,285 | EC-2022 |
| New York City | 2022 | 5,615 | $49.95bn | 126,295 | EC-2022 |
| United States | 2022 | 182,081 | $374.57bn | 1,395,948 | EC-2022 |

- **US total, 2005:** $221.856bn (SAS-2008) [S].
- **New York, 2005** [D, with the shares held from 2007 A]: New York State's 2007 share was 15.85% (37.94 / 239.40), New York City's 12.84%. Applied to 2005, New York State is about **$35.2bn** and New York City about **$28.5bn**.
- **Large firms:** the Am Law 100's fiscal-2005 revenue was $56.7bn (+11.4%). Twelve New York-headquartered firms' 2005 revenue sums to $8.2bn (AMLAW-2006), a lower bound that omits several elite New York firms [D].

**Each market, against New York State in 2005 ($35.2bn):**

| Market | Measure | Figure | US$ [D, FRED-A] | Share of NY State 2005 [D] | Source |
| --- | --- | --- | --- | --- | --- |
| Hong Kong | legal sector revenue, 2004 (13,610 people) | HK$10.1bn | 1.30bn | 3.7% | DOJ-HK-2008 [S] |
| Hong Kong | legal activities' receipts, 2019 / 2021 / 2024 | HK$32.6bn / 35.0bn / 33.5bn (2024: 2,782 companies, 22,821 people) | 4.16bn / 4.51bn / 4.30bn | 2024: 7.2% of NY State 2022 | CSD-645 [S] |
| Singapore | legal services' operating revenue, 2010 / 2015 / 2020 / 2024 | S$2,120m / 2,823m / 3,626m / 4,399m (781 → 1,255 establishments) | 1.56bn / 2.05bn / 2.63bn / 3.29bn | 2010: 4.1% of NY State 2007; 2024: 5.5% of NY State 2022 | SINGSTAT-M601481 [S] |
| Japan | lawyers' gross receipts, 2006 / 2010 (upper bounds: an average of respondents' receipts × JFBA members; employed lawyers' pay is counted twice) | ≈¥798bn / ≈¥952bn | ≈6.9bn / ≈10.8bn | ≤19.5% (2006) | JFBA-INC [S, secondary]; [D] 22,056 × ¥36.2m; 28,828 × ¥33.04m |
| PRC | lawyers' fees, 2004 / 2005 / 2007 / 2009 / 2015 | RMB13.3bn / ≈16.1bn [D: geometric interpolation 2004-2007] / 23.6bn / 32.4bn / 67.9bn (2008: 28.4bn yearbook, 30.9bn MOJ) | 1.60bn / ≈1.96bn / 3.10bn / 4.74bn / 10.8bn | 2005: 5.6%; 2015: 23% of NY State 2017 | CN-FEES [S, secondary] |
| Australia | legal services' income, 2007-08 (solicitor practices A$15.2bn; capital cities 87.6% of fee income) | A$18bn | 15.2bn [D: × 0.8464, the 2007-08 average] | 40% of NY State 2007 | ABS-8667 [S] |
| Australia | legal services, 2025 (IBISWorld) | A$35.8bn | ≈23.6bn [D: × 0.6597] | — | IBISWorld [S] |

Notes:
- **Hong Kong's largest firms:** the 31 largest establishments averaged nearly HK$170m in 2004 (US$21.8m) [S], about HK$5.3bn together [D: 31 × 170m], half the sector. Establishments rendering legal services (with barristers' chambers): 1,786 (2007), 2,038 (2010), 2,470 (2015), 2,853 (2020) [S, CSD-645 digests].
- **Hong Kong's share of GDP:** legal activities' value added was about 0.74% of GDP in 2024 [D: HK$23.2bn over an implied GDP of HK$3,155bn, from LEGCO-2026's 1.1% for legal, accounting and auditing together].
- **The PRC's national fee total** stopped appearing in the MOJ's annual analysis from about 2016 [S].
- **The game's city sizes** (s2.3) are the international firms' markets, not these totals. These totals are the ceiling.
  - Hong Kong's whole market was about 3.7% of New York State's in 2004, and the large firms about half of it [D]. A `demand` of 0.25 against New York's large-firm D0 is high unless Hong Kong's booked work includes the region's offshore capital markets work done there. It does, which is why the dossier kept it [A].
  - PT-M21's data review (sub-task 2, after PT-M19d) should test 0.15-0.25 against T-targets. The same applies to Singapore (whole market about 4% of New York's: 0.12 is within reach [D]), the PRC (foreign-law work is a small share of a market about 5.6% of New York's: 0.07-0.08 [A]) and Sydney (a whole market about 40% of New York's, large firms about a third of it: 0.20 [D: 0.40 × 0.38 (s2.1's large-firm share) ≈ 0.15, plus international work A]).

### 8.4 Billing rates

**The New York baseline** (NLJ) [S]:
- 2005: the first $1,000 top partner rate in an NLJ survey (snippet).
- 2006 and 2007: firmwide averages $321 and $348 (ABA Journal).
- 2008: partners $451, associates $282.
- 2009: firmwide average $372 (snippet).
- 2013, firms whose largest office is in New York: **partners $882, associates $520** (snippet), so associates are 0.59 of the partner rate [D].
- 2018: the partner average about $805, nationally (snippet).

| City | Year | Rate (local) | US$ [D] | Against New York [D] | Source |
| --- | --- | --- | --- | --- | --- |
| Hong Kong | 2005 (fieldwork 2006) | average solicitor rate, all firm sizes: civil litigation for corporations HK$2,932; non-litigation HK$2,833; most solicitors HK$2,001-3,000. The top end "generally as high as London's, possibly higher" | 377 / 364 | 11,740 bp of the 2006 US big-firm firmwide average ($321); all Hong Kong firms against big US firms, so not like-for-like | DOJ-HK-2008 [S] |
| Hong Kong | court guide rates (recovery, not market): 1997-2017 over 10 years HK$3,200-4,000; from 1 Jan 2018 over 15 years HK$5,800, 9-15 years HK$5,200, newly admitted HK$2,600, trainee HK$1,700 | — | 2018 top band 740 | 9,190 bp of 2018's US partner average | HK-SHR [S] |
| Singapore | 2023: lead counsel S$800, partner S$500, senior associate S$400, associate S$300 (rates accepted by the court) | 596 / 372 / 298 / 223 | not derivable (no 2023 New York figure) | SICC-2023 [S] |
| Tokyo | about 2026: international firms' partners ¥80,000-150,000, associates ¥35,000-70,000; leading domestic firms' partners ¥50,000-120,000 | 533-1,000 (partners) | — | globallawexperts.com [S, weak]; no historical series found; Japan has no fee scale |
| PRC | 2006: Guangdong's guide ceiling RMB200-3,000. 2017: PRC firms' average RMB2,788. 2019: senior partners RMB2,500-5,000. 2020: average of 30 firms RMB2,909 (juniors about 1,200, top partners up to 10,000). 2021: RMB3,010 | 2006 25-376; 2020 average 445 | 5,045 bp of New York's 2013 partner rate (cross-year, a blend against a partner rate: indicative) | CN-GUIDE-2006; CBLJ [S] |
| Sydney | 2016: construction, top bands A$750-900; employment, highly ranked A$800+, top A$950+ | 632-670 (construction top) | 7,381 bp of New York's 2013 partner rate (cross-year: indicative) | DOYLES-2016 [S]; 2009: rates held flat for the first time in over a decade (snippet) |

**For the game [A, revised]:**
- **Hong Kong 9000:** big-firm rates near London's. The all-firm average already above the US big-firm firmwide average in 2005 supports it.
- **Singapore 8500:** 2023's partner S$500 is well under New York's, but international firms in Singapore charge global rates to international clients; 8500 stays [A].
- **Tokyo 9000** [A, unchanged].
- **Beijing and Shanghai 7500:** PRC firms at about half New York's; foreign firms' China offices charge their global rates to overseas clients (CBLJ: top PRC firms are "very close" to international firms).
- **Sydney 6500 → 7000:** 2016's top Sydney rates at about 0.74 of New York's 2013 partner rate.

### 8.5 Local firms' revenue

**PRC** [S unless marked; US$ as published, or [D] at FRED-A]:

| Firm | FY2014 | FY2015 | FY2016-2019 | FY2023 | FY2025 (s6.2) |
| --- | --- | --- | --- | --- | --- |
| Dacheng | US$350m (RMB2.25bn); 3,112 lawyers, 1,156 partners | RMB2.9bn (≈US$462m [D]) | — | — | US$974m / 9,279 |
| KWM (China) | ≈US$280m; 1,104 lawyers | RMB2.1bn ≈ US$334m [D]; 1,217 lawyers | KWM (verein) 2017 US$1.07bn; 2018 US$1.13bn; 2019 US$1.079bn (≈3,260 lawyers, snippet) | ≈US$1.2bn (snippet) | US$1,345m / 2,940 |
| Zhong Lun | US$230m | RMB2.0bn ≈ US$318m [D] | 2016 US$373m (+18.4%, snippet); 2017 US$444m; 2018 US$527m (snippet); 2019 ≈US$535m (snippet) | US$622-654m (sources conflict, snippet) | US$556m / 1,683 |
| Jun He | ≈US$157m | RMB1.3bn ≈ US$207m [D]; ≈382 lawyers (RPL RMB3.4m) | — | ≈US$323m (794 lawyers, snippet) | US$326m / 781 |
| Fangda | — | — | 2018 US$219.4m (snippet) | — | US$301m / 800 |

- **Totals:** the top 30 PRC firms earned US$2.5bn in 2014 (RMB15.8bn) and RMB20.16bn in 2015 (snippet). The China 40 earned US$6.1bn in 2016 and the China 45 US$8.7bn in 2018 (+17.1%) (TL-CE; LAWCOM-CN).
- **The 2024 market** (111 firms; CBLJ): median firm revenue RMB250m (2019), 223m (2021), 158.6m (2023) and 133.2m (2024). The 2024 average was RMB516m. Revenue per lawyer averaged about RMB962k (median 633k; highest RMB4.5m). The "red circle" firms fell 4-10% in 2024.
- **Revenue per lawyer, 2015:** Jun He RMB3.4m; KWM China RMB1.7m.
- **The s6.2 Jun He check is settled:** at FRED-A's 2015 rate (6.2827), RMB1.3bn is US$207m [D]. The first pass's US$256m is the source's own conversion and is not used.
- **The 2025 column** is labelled "2025" on Wikipedia but cites the 2026 Global 200, which normally covers FY2025 [A].

**Australia** (A$ unless shown) [S]:

| Firm | FY2005-06 | FY2006-07 | FY2008-09 / FY2009-10 | FY2011-12 | 2019-2022 (US$, Global 200) | FY2024 (RPL; lawyers [D]) |
| --- | --- | --- | --- | --- | --- | --- |
| Mallesons / KWM Australia | 475m | 495-500m | 552.6m / 494.4m | 424m | — | (verein A$1,893m; not Australia alone) |
| Freehills / HSF | 465m | 482m (pre-audit) | 491.7m / — | 565m | — | (HSF global A$2,629m) |
| Minter Ellison | 410m | 434m | 493m / 503m | 419.2m | 2019 US$400.2m (snippet); 2022 US$423.4m | 672.7m (A$498.3k; ≈1,350) |
| Clayton Utz | 391m | 431m | 490.2m / — | 455.4m | 2019 US$376.8m; 2020 384.3m; 2021 423.3m (snippets); 2022 US$389.1m (about 200 partners) | 585.4m (A$499.9k; ≈1,171) |
| Allens | 370m | — | — | 440m | 2019 US$320.9m (snippet); 2022 US$316.1m | 533.0m (A$472.6k; ≈1,128) |
| Blake Dawson / Ashurst Australia | 305m | 337m | 370m / — | 398m | — | (Ashurst global A$2,002m) |
| Corrs | 208m | 232m | — | — | — | 524.6m (A$755.9k; ≈694) |

Sources: FY2005-07 LW-2007 and AU-REV; FY2009-10 LAWCOM 2010; FY2011-12 BRW; 2019-2022 AL-2024 and Law.com snippets; FY2024 POINTBLANK-2025. The first pass's unreliable "2022 revenue" row (s6.1) is now sourced as US$ Global 200 figures (AL-2024). Gilbert + Tobin: not found.

**Hong Kong** [S]
- **JSM / Mayer Brown JSM (Asia), about 2007:** turnover US$160m (£80.5m), "more than 260 lawyers", 41 equity partners (Law.com, 21 Dec 2007). The figure is for the combined Asian practice. That is about US$615k a lawyer [D: 160m / 260].
- **Deacons:** 57 partners and 249 registered lawyers (undated). No revenue.
- **The other Hong Kong firms:** no revenue found.

**Singapore** (ALB-2024) [S]:
- Lawyers / partners, November 2024: Allen & Gledhill 466 / 151; Drew & Napier 390 / 120; WongPartnership 362 / 126; Rajah & Tann 359 / 168.
- About 2014 (snippet): Allen & Gledhill had 357 fee-earners; Rajah & Tann 341 in Singapore and 428 across Asia. Rajah & Tann earns 40-50% of its revenue outside Singapore (snippet).
- **Revenue:** not found for any firm. The aggregators' estimates are unsourced and not used.

**Japan** [S]
- Lawyers, 2019 (Law.com Asia 50, snippet): Nishimura & Asahi 615; Anderson Mori & Tomotsune 491; Mori Hamada & Matsumoto 487; Nagashima Ohno & Tsunematsu 442.
- The firms state sales as undisclosed (recruiting profiles, snippets). **Revenue: not found** from any credible source.

**For the game [A]:** revenue for the firms without published revenue (Hong Kong, Singapore, Japan) is their lawyers × a revenue per lawyer.

| Market | Revenue per lawyer [A] | Basis | Example [D] |
| --- | --- | --- | --- |
| Hong Kong | US$450k (2005) | JSM's US$615k in 2007, less the boom | Deacons, about 200 lawyers × US$450k ≈ US$90m |
| Singapore | US$300k (2005), rising to US$400k (2025) | The elite PRC and Australian band, US$330-500k; Singapore's rates (s8.4) under Hong Kong's | Allen & Gledhill, 2024: 466 × US$400k ≈ US$186m |
| Japan | US$350k (2008), US$400k (2025) | The same band | Nishimura & Asahi: 2008, 407 × 350k ≈ US$142m; 2023, 655 × 400k ≈ US$262m |

The rivals' history pins (sub-task 4) then carry these as [A] with this basis. Revenue per lawyer at the published firms [D]:
- PRC, FY2025: Jun He US$417k, Fangda US$377k, Zhong Lun US$330k, Tian Yuan US$173k, Global Law Office US$197k, Haiwen US$133k, Commerce & Finance US$130k, Dacheng US$105k.
- Australia, FY2024: A$473-756k ≈ US$312-499k at FRED-A's 2024 rate.

## 9. Gaps

After the second pass (s8), these remain **not found**:

- **Rules:**
  - Singapore: the FPE's first sitting; an official year-by-year count of foreign law practices and registered foreign lawyers; licence fees and processing times; the review committee's recommendation on permitted areas in full.
  - PRC: the contents of the 2 Sep 2004 amendment; the articles changed by Shanghai's 2026 adjustment.
  - Hong Kong: the gazette commencement notice for Part IIIA; a primary source for the first OLQE.
  - Japan: the MOJ's processing time for a gaiben's approval.
  - Australia: any count of NSW registered foreign lawyers.
- **Market size:**
  - Hong Kong's legal receipts for 2005-2018 (C&SD's series starts in 2019; 2004 is the DOJ study's).
  - Japan's Economic Census sales for law offices.
  - Singapore before 2010, and its legal employment.
  - The PRC's fee totals for 2006, 2010-2014 and after 2015.
  - Australia after 2008 (ABS) and NSW's share.
  - New York's 2005 figure is derived from 2007's share.
- **Rates:**
  - Tokyo before 2026.
  - Singapore before 2023.
  - Sydney before 2014.
  - Foreign firms' China offices.
  - New York's own averages for 2005-2010 (NLJ national figures used).
  - The paywalled Asia-Pacific rate reports.
- **Local firms' revenue:**
  - Singapore's and Japan's firms (none published) and Hong Kong's beyond JSM's 2007 figure.
  - King & Wood's before 2012.
  - Fangda, Haiwen, Global Law Office, Commerce & Finance and Tian Yuan before 2018.
  - Gilbert + Tobin.
  - Corrs before FY2024 except FY2005-07.
  - FY2015 for the Australian firms.
  - The Australian practices of HSF, KWM and Ashurst after FY2012.
- **Demand** (unchanged from the first pass):
  - A-share IPOs for 2005.
  - Japan's outbound M&A for 2005-2012 and 2020 on one basis.
  - SIAC for 2005-2007.
  - China's outbound M&A for 2005-2007 and 2025.
  - Australia's M&A totals.
  - An Asia-Pacific M&A series.
- **Office rents** in Beijing and Shanghai.

**The game's figures stay [A] where these are missing, with the basis given in s2-s8.** The [A] values the second pass changes are:
- Sydney's `rate_bp` 6500 → 7000 (s8.4);
- `hk_rfl`'s registration time 3 → 1 month (s8.2);
- a PRC office's tax, better read on its costs (s8.2), which needs the frame (PT-M19d).

These are applied to the data when sub-task 2 resumes on PT-M19d's hooks.
