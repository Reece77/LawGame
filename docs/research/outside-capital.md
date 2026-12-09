# Outside capital: ABS, listing and private equity: research dossier (PT-M24 sub-task 1)

**Status:** compiled 2026-12-09 for PT-M24 (the ownership and conversion rules, the listed-firm history, the market code lifted into `sim-core`, and T22's proposed band). Research only. Data files will cite this file's parts and sections (for example "A s1", "B s9"). **PT-M24 is paused after this sub-task.** The frame check (Part E) found six missing hooks and one open design question, which must be settled before anyone builds.

**Tags:** **[S]** seen in the cited source this session; **[D]** derived from [S] figures, with the arithmetic shown; **[A]** assumed, with the basis given (a fact seen only in a search snippet, or behind a refused page, counts as [A]). "Not found" means not found this session; it never means zero. Part A's sources are keyed R, Parts B and C's F. **ADR PT-0013:** this file covers firms, investors and institutions only. It names no individual and records no misconduct by anyone; holdings are given by role at most, never by name. Prices after December 2025 are marked "post-2025" and are not game history.

**Read this first: known weaknesses.**
- **No IPO prospectus or admission document could be opened** (IPH, Gateley, Keystone, RBG, Anexo). Lock-ins are verified only for DWF (in full), Knights (the largest holder's) and Gateley's 2019 extension. Early dividend policies are mostly [A].
- **Peak market capitalisations** of the AIM firms assume the IPO share count.
- **US MSO deals** before 2026 are mostly [A]; the dated, named deals found are from 2026 (outside history).
- **Australia's 2000-2004 statutes** (NSW and Victoria) could not be opened; their dates are [A]. Slater and Gordon's listing is [S].
- **Five premises in the brief or common reports were wrong** (B, "corrections"): DWF listed at 122p (100p was the 2023 take-private price); Knights at 145p; Ince entered administration in April 2023, not 2022; Rosenblatt placed at 95p; Allegro's 2023 bid was A$0.55 after a 100:1 consolidation.

Parts: **A** the dated rules · **B** the listed and investor-backed firms · **C** valuation multiples, dividends, lock-ins and price paths (with T22's proposed band) · **D** what the game takes from this · **E** the frame check.

---

## Part A: The dated rules (2005-2025)

Research date: 2026-12-09. Institutions and firms only. Source keys R1-R34 are listed at the end of this part.

### A1. England and Wales

| Fact | Value | Tag |
|---|---|---|
| Legal Services Act 2007: Royal Assent | 30 October 2007 | [S] R1 |
| Reserved legal activities (s.12(1)) | Six: rights of audience; conduct of litigation; reserved instrument activities; probate activities; notarial activities; administration of oaths | [S] R4 |
| Bodies with non-lawyer managers must be licensed | Required by s.72 | [S] R7 |
| Legal disciplinary practices (LDPs) | Recognised bodies allowed non-lawyer involvement from March 2009 to 6 October 2011 | [S] R7 |
| LDP start date | 31 March 2009 (an amendment to rule 12 of the SRA Code) | [A] search snippet |
| LDP limits | At most 25% non-lawyer managers, holding at most 25% of shares or votes. Each non-lawyer must be approved. | [S] R7 |
| "Material interest" (Sch. 13 para 3) | 10% or more of shares or votes in the body or its parent, or significant influence over its management. Licensing rules may set a lower threshold. | [S] R5 |
| Owner approval (Sch. 13 para 6) | The holding must not compromise the regulatory objectives or the s.176 duties, and the holder must be "fit and proper" | [S] R5 |
| Head of Legal Practice (Sch. 11 para 11) | Required at all times; must be an authorised person approved by the licensing authority | [S] R6 |
| Head of Finance and Administration (Sch. 11 para 13) | Required at all times and approved; need not be an authorised person | [S] R6 |
| Lawyer manager (Sch. 11 para 9(2)) | At least one manager must be an authorised person | [S] R6 |
| First licensing authority | The Council for Licensed Conveyancers, designated from October 2011; it issued the first licences in 2011 | [S] R2 |
| First ABS licence | 6 October 2011 (CLC) | [A] snippet; matches `bar_rules.yaml` |
| The Law Society as licensing authority (SI 2011/2866) | Made 29 Nov 2011; in force 23 Dec 2011. The SRA licenses in practice. | [S] R3 (SRA's role [A]) |
| SRA opened ABS applications | January 2012 (3 January per trade press) | [S] R2; day [A] |
| First SRA ABS licences | Three, announced 28 March 2012 (a consumer co-operative's legal arm and two small firms) | [S] R2 |
| Other licensing authorities | Bar Standards Board; the IP regulator; ICAEW (probate from 2014); CILEx Regulation (ABS from 17 Sep 2019) | [A] snippets |

**SRA-licensed ABS firms** (at 31 October, the SRA's reporting year):

| Year | ABS firms | All firms | Tag |
|---|---|---|---|
| 2013/14 | 325 | not found | [A] snippet |
| 2014/15 | 424 | 10,336 | [S] R9 |
| 2015/16 | 550 | 10,415 | [S] R9 |
| 2016/17 | 681 | 10,420 | [S] R9 |
| 2017/18 | 791 | 10,407 | [S] R9 |
| 2018/19 | 877 (8%) | 10,341 | [S] R8 |
| 2019/20 | 945 (9%) | 10,107 | [S] R8 |
| 2020/21 | 1,040 (11%) | 9,860 | [S] R8 |
| 2021/22 | 1,141 (12%) | 9,636 | [S] R8 |
| 2022/23 | 1,202 (13%) | 9,328 | [S] R8 |
| 2023/24 | 1,257 (14%) | 9,147 | [S] R8 |
| 2024/25 | 1,294 (14%): 983 companies, 263 LLPs, 45 partnerships, 3 other | 8,928 | [S] R8 |
| Growth | 1,294 / 424 = 3.05x from 2014/15 to 2024/25; share 4.1% to 14.5% | | [D] |

**For the game:** the existing `ew` ownership rows (LDP from 2009-03, `abs` from 2011-10) stand. A solicitors' firm could take outside capital through the SRA from about January 2012 (first SRA licences March 2012); `abs` from 2011-10 is the CLC's date. Proposed: keep 2011-10 as the rule's date and make the SRA's licence take months to grant, so the first conversions land in 2012.

### A2. Scotland and Northern Ireland

| Fact | Value | Tag |
|---|---|---|
| Legal Services (Scotland) Act 2010 | Royal Assent 9 Nov 2010; s.49 needs at least 51% held by solicitors or other regulated professionals; s.49 fully in force 2 Jul 2012 | [S] R10, R11 |
| Licensed providers in practice | Never operational before the Regulation of Legal Services (Scotland) Act 2025 (Royal Assent 27 Jun 2025), which repeals s.49 (repeal not yet in force) | [S] R11-R13 |
| Northern Ireland | No ABS regime; the 2007 Act's ABS provisions do not extend there | [A] |

### A3. Australia

| Fact | Value | Tag |
|---|---|---|
| NSW incorporated legal practices | Legal Profession Amendment (Incorporated Legal Practices) Act 2000; commenced 1 Jul 2001 | [A] (NSW legislation refused the fetch) |
| ILP requirements | At least one legal practitioner director; no statutory cap on non-lawyer shareholders; duties to the court and the client rank above shareholders | [A], partly [S] R28 |
| Victoria | Incorporated practices from 1996 legislation; non-lawyer ownership from the Legal Profession Act 2004 (about 2005) | [S] R28; 2004 Act [A] |
| First listing | Slater and Gordon, ASX, May 2007 (21 May per snippets) | [S] R28, R30; day [A] |
| Second listing | Integrated Legal Holdings, August 2007 | [A] |
| Legal Profession Uniform Law | NSW and Victoria from 1 July 2015; Western Australia from 1 July 2022 | [A]; WA [S] R29 |

**For the game:** `au_nsw` has no ownership rows. Proposed: `{ from_ym: [2005, 1], rule: abs }` with listing allowed from the start (NSW ILPs since 2001), since Sydney is the game's Australian city.

### A4. Arizona

| Fact | Value | Tag |
|---|---|---|
| Court vote | Announced 27 Aug 2020: ER 5.4 eliminated; ABSs to be licensed; legal paraprofessionals created | [S] R14 |
| In force | 1 January 2021 (ACJA s.7-209, adopted October 2020) | [S] R14, R15 |
| Compliance lawyer | Each ABS appoints at least one Arizona-licensed compliance lawyer | [S] R15 |
| "Authorized person" | 25% or more of economic interests, or decision-making authority (the current page); 10% in earlier text | [S] R15; 10% [A] |
| Licences | 51 granted in 2024 (more than double 2023, so at most 25 that year); 114 active at 31 Dec 2024; 31 pending; 47 of 2024's 51 to traditional law firms | [S] R16; 2023 [D] |
| Renewal | One year, extended to two in 2024 | [S] R16 |
| A Big Four arm | KPMG Law US applied January 2025; licence approved 27 Feb 2025; may not act for the firm's audit clients | [S] R17 |

### A5. Utah

| Fact | Value | Tag |
|---|---|---|
| Sandbox | Standing Order 15 and the Office of Legal Services Innovation, effective 14 Aug 2020 (rules 5.4A and 5.4B; one rule 5.4 from 31 Aug 2020) | [S] R19 |
| Extension | Voted April 2021 (announced 3 May 2021): from 2 to 7 years, to August 2027 | [S] R20; end [D] |
| Entities | 26 authorised of 47 applications by May 2021 | [S] R20 |
| Narrowing | Fall 2024: scope narrowed; the ABS-only portion closed at the end of 2024; closed to new applications | [S] R18 |

### A6. Washington, D.C.

| Fact | Value | Tag |
|---|---|---|
| Rule 5.4(b) | Effective 1 January 1991 | [S] R22 |
| Scope | Non-lawyers who work in the firm (economists, accountants and the like) may hold financial interests or manage, if they agree in writing to the Rules and lawyer owners answer for them | [S] R21 |
| Passive investors | Barred: outsiders may not buy in for investment (Comment [8]) | [S] R21 |

**For the game:** `us_dc`'s `limited_non_lawyer` row is right; it gives no route to investors' money.

### A7. US management-services organisations (MSOs) and the ABA

| Fact | Value | Tag |
|---|---|---|
| What an MSO is | An investor-owned company that runs a practice's administration and non-lawyer staff under a long-term management services agreement; lawyers keep the legal work and the practice | [S] R24, R25 |
| Fees | Flat, cost-plus or otherwise not tied to the firm's revenue | [S] R24 |
| Texas Ethics Opinion 706 | February 2025: a percentage-of-revenue MSO fee is prohibited fee-splitting | [S] R23, R24 |
| Permissive US jurisdictions (17 Jun 2025) | Arizona, D.C., Utah, Puerto Rico (non-lawyers up to 49%) | [S] R24, R26 |
| California AB 931 | Reported signed 12 Oct 2025: California lawyers may not share contingency fees with out-of-state ABSs; contracts from 1 Jan 2026 | [S] R27; details [A] |
| ABA Resolution 402 | August 2022: reaffirmed the 2000 policy against non-lawyer ownership; Model Rule 5.4 unchanged | [A] (the ABA site refused) |
| Deals | About 7 law-firm MSO deals reported in 2025 by one adviser; named deals (Rimon with Alpine Investors; Charlesbank with an MSO serving Wood Smith Henning & Berman) undated; most named deals are from 2026 | [A] snippets; R25, R26 |
| Standards | None from the ABA or a state bar; no court ruling | [S] R25 |

**For the game:** the MSO route opens in the US in 2024 (the first reported deals and opinions) [A]; the MSO owns no legal practice, takes a fee not tied to revenue, and its investors own the MSO's value, not the firm's profit.

### A8. Where it stays barred

| Jurisdiction | Rule | Tag |
|---|---|---|
| Other US states | Model Rule 5.4: barred throughout 2005-2025 | [A] (R24 lists only AZ, DC, UT, PR) |
| Canada | Barred; British Columbia's sandbox (from late 2020) pilots services, not ownership | [S] R34; dates [A] |
| Germany | BRAO reform from 1 Aug 2022: any liberal profession may be a partner; pure investors barred | [A]; matches `bar_rules.yaml` `de` |
| France, Belgium | No outside investors (Europe dossier part A) | `bar_rules.yaml` |
| Spain | Ley 2/2007 from 16 Jun 2007: professionals hold the majority of capital and votes (three quarters until Ley 25/2009, 27 Dec 2009) | [S] R33; 2007 threshold [A] |
| Italy | Law 124/2017 (4 Aug 2017): up to one third non-professional capital, lawyer-majority board | [S] R31, R32 |
| Singapore | Legal disciplinary practices from 2015: non-lawyer employees up to 25%; no investors | [A] |
| Hong Kong, Japan, the PRC, the Gulf | Lawyers only | [A] |

### Part A source key

| Key | Source |
|---|---|
| R1 | https://www.legislation.gov.uk/ukpga/2007/29/introduction |
| R2 | https://www.gov.uk/government/news/djanogly-uk-consumers-benefiting-from-solicitors-big-bang |
| R3 | https://www.legislation.gov.uk/uksi/2011/2866/made |
| R4 | https://www.legislation.gov.uk/ukpga/2007/29/section/12 |
| R5 | https://www.legislation.gov.uk/ukpga/2007/29/schedule/13 |
| R6 | https://www.legislation.gov.uk/ukpga/2007/29/schedule/11 |
| R7 | https://www.sra.org.uk/solicitors/guidance/legal-disciplinary-practices/ |
| R8 | https://www.sra.org.uk/sra/research-publications/authorisation-annual-report-24-25/ |
| R9 | https://www.sra.org.uk/sra/research-publications/authorising-profession-2021-22/ |
| R10 | https://www.legislation.gov.uk/asp/2010/16/introduction |
| R11 | https://www.legislation.gov.uk/asp/2010/16/section/49 |
| R12 | https://www.legislation.gov.uk/asp/2025/8/introduction |
| R13 | https://www.legislation.gov.uk/asp/2025/8/notes/division/3?view=plain |
| R14 | https://www.azcourts.gov/Portals/0/201/Press%20Releases/2020Releases/082720RulesAgenda.pdf |
| R15 | https://www.azcourts.gov/cld/Alternative-Business-Structure |
| R16 | https://www.azcourts.gov/Portals/0/26/ABS%20Committee%20Annual%20Report%20to%20Supreme%20Court%20for%202024%20(02_28_2025).pdf |
| R17 | https://www.law.georgetown.edu/legal-ethics-journal/blog/kpmgs-subsidiary-law-firm-approved-by-arizona-supreme-court-to-provide-legal-services/ |
| R18 | https://utahinnovationoffice.org/ |
| R19 | https://legacy.utcourts.gov/utc/rules-approved/category/regulatory-reform/ |
| R20 | https://legacy.utcourts.gov/utc/news/2021/05/03/utah-supreme-court-to-extend-regulatory-sandbox-to-seven-years/ |
| R21 | https://www.dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/law-firms-and-associations/professional-independence-of-a-lawyer |
| R22 | https://www.azcourts.gov/Portals/0/74/LSTF/Meetings/02132019/DCBarABSPPFeb2015.pdf |
| R23 | https://www.hklaw.com/en/insights/publications/2025/08/law-firm-msos-and-legal-ethics-regulations-lessons-from-texas |
| R24 | https://www.hklaw.com/en/insights/publications/2025/07/restructuring-law-firms-through-management-service-organizations |
| R25 | https://yalelawjournal.org/forum/private-equitys-law-firm-workaround-msos-rule-54-and-the-governance-gap |
| R26 | https://www.sidley.com/en/insights/newsupdates/2026/03/private-equity-investment-in-us-law-firms-part-ii |
| R27 | https://news.bloomberglaw.com/legal-ethics/california-bans-contingent-fee-sharing-with-alternative-firms |
| R28 | https://www.uianet.org/en/news/floating-the-firm-an-australian-innovation |
| R29 | https://www.lpbwa.org.au/uniform-law |
| R30 | https://en.wikipedia.org/wiki/Slater_and_Gordon (secondary) |
| R31 | https://www.cortecostituzionale.it/scheda-pronuncia/2026/138 |
| R32 | https://www.studiocataldi.it/articoli/27767-le-nuove-societa-tra-avvocati-facolta-e-limiti.asp |
| R33 | https://www.boe.es/buscar/act.php?id=BOE-A-2007-5584 |
| R34 | https://www.lawsociety.bc.ca/about-us/priorities/innovation-sandbox/about-the-innovation-sandbox/ |

Refused or failed this session (items stay [A]): americanbar.org, California's legislature site, NSW legislation, Singapore's statutes and ministry pages.

---

## Part B: The listed and investor-backed firms (2007-2025)

Firm-level facts only. Sources F1-F54 are at the end of Part C.

**Corrections to the brief and to common reports** [S]: DWF's IPO price was 122p, not 100p (100p was Inflexion's 2023 take-private price; F43, F46). Knights listed at 145p (F38). Gordon Dadds / Ince entered administration on 12 April 2023 (F36). Rosenblatt's placing price was 95p (F40); 105p in later reports looks like the first-day level [A]. Allegro bought Slater and Gordon at A$0.55 a share after a 100:1 consolidation, delisting it on 28 April 2023 (F8, F9).

### B1. Slater and Gordon (ASX: SGH), 2007-2023

| Item | Fact | Tag |
|---|---|---|
| Listing | Listed 21 May 2007; the first listed law firm | [S F1, F10] |
| IPO | A$1.00; 35m shares (about A$35m), of which A$17.3m to seven vendor holders; vendors kept 48.8% | [S F1, F2] |
| Day one | Closed A$1.40; market cap about A$151m; at the offer price 107.9m shares x A$1.00 = A$108m | [S F1, F2]; [D] |
| Revenue (A$m, June years) | 2007 63; 2008 80; 2009 103; 2010 125; 2011 182; 2012 218; 2013 298; 2014 419 (EBITDA 17; 22; 26; 32; 50; 58; 73; 101) | [S F6] |
| FY14 | NPAT A$63.0m; EPS 31.3c | [S F2] |
| Quindell PSD (30 Mar 2015) | GBP 637m upfront plus about GBP 40m earn-out; about 6.9x adjusted EBITDA (company basis); funded by an A$890m entitlement offer at A$6.37 and about A$375m of debt | [S F5, F6] |
| Peak | A$7.87 (February 2015); about A$2.75bn market value in April 2015 | [S F2]; value [A] |
| Collapse | 27 Nov 2015: -51% in a day to 94c, down 88% from April | [S F3] |
| Losses | FY16 loss about A$1bn, mostly Quindell impairment; H1 FY17 revenue A$322m, loss A$425m, net liabilities A$126m | [S F4, F10]; FY16 [A] |
| Low | 12.5c (February 2017) | [S F4] |
| Recapitalisation | December 2017: UK business to lenders; lenders took about 95%, holders kept about 5%; 100:1 consolidation; holder class actions settled for A$36.5m | [S F7] |
| Exit | Allegro bid A$0.55 (agreed 24 Feb 2023); delisted 28 Apr 2023; about A$78m | [S F8, F9]; value [A] |
| Dividends | Paid FY08-FY15 (4c FY08; about 26% payout FY14); none after 2016 | [S F2]; later [A] |

### B2. Shine Justice (ASX: SHJ), from 2013

| Item | Fact | Tag |
|---|---|---|
| Listing | About 15 May 2013; market cap A$155m; insiders kept about 65%; up about 50% on listing | [S F11]; day [A] |
| Revenue at IPO | 2012: A$85m, EBITDA A$24m, NPAT A$15m | [S F11] |
| IPO multiples | 155/85 = 1.8x revenue; 155/15 = 10.3x P/E; about 6.5x EBITDA | [D] |
| Peak and fall | A$3.30 (early 2015); 54c on 29 Jan 2016 (-73% in a day) after guidance was halved | [S F12] |
| Revenue later | FY22 A$214.8m; FY23 225.6; FY24 197.8; FY25 204.9 | [S F13] |
| Now | Still listed; A$0.60 post-2025, trailing P/E 10.6, EV/EBITDA 6.35 | [S F14] |
| Dividends | FY22 6.0c; FY23 1.5c; FY24 5.5c; FY25 5.0c (payout about 35% to over 100%); early payout about 22-24% | [S F13]; [D] |

### B3. IPH (ASX: IPH; patent and trade mark attorneys), from 2014

| Item | Fact | Tag |
|---|---|---|
| Listing | 19 Nov 2014 at A$2.10; opened A$3.15 (+50%); about A$326m at the offer price | [S F15]; [D] |
| Growth | Acquisitive (Pizzeys, Cullens and others); about A$1.5bn market cap by December 2020 | [S F15, F18] |
| Revenue | FY22 A$374.3m; FY23 482.9; FY24 605.6; FY25 706.2 | [S F16] |
| Peak | A$10.42 (18 Aug 2022) | [A] |
| Now | Listed; P/E 11.6, EV/EBITDA 6.3, payout above 100% (post-2025) | [S F17] |

### B4. Gateley (AIM: GTLY), from 2015

| Item | Fact | Tag |
|---|---|---|
| Listing | 8 June 2015; the first UK law firm to list | [S F19, F20] |
| IPO | 95p; GBP 30m raised, of which partners received GBP 25m (over 80%); market cap GBP 100m; outside investors about 30% | [S F19, F20] |
| Revenue | FY15 about GBP 60.9m (67.1/1.102), PBT about 9.8m; FY16 67.1m (PBT 11.0m); FY24 172.5m; FY25 179.5m (underlying PBT 23.3m) | [D]; [S F21, F22] |
| IPO multiples | 1.6x revenue; about 10x PBT; about 13x P/E at 20% tax | [D] |
| Prices | Peak 258p (Sep 2021); year ends 2021 231.5p, 2022 175p, 2023 154.5p, 2024 139p, 2025 103.5p | [S F24-F28] |
| Dividends | FY16 5.6p (5.9% on the IPO price); FY24-FY25 9.5p (about 71% of underlying EPS) | [S F21, F22] |
| Lock-in | October 2019: partners agreed a further five-year lock-in | [S F23] |

### B5. Keystone Law (AIM: KEYS), from 2017

| Item | Fact | Tag |
|---|---|---|
| Listing | 27 Nov 2017 at 160p; GBP 15m (about 10m to the company, 5m to sellers); market cap about GBP 50m; day one +20% | [S F29] |
| Revenue | FY Jan-2018 GBP 31.6m; FY22 69.6m; FY23 77.3m; FY24 89.0m; FY25 98.8m | [S F30, F31] |
| Multiples | 1.6x revenue at IPO; about 41x P/E at the 865p peak (Sep 2021); about 23x at end-2025 | [D] |
| Prices | Year ends 2021 830p, 2022 about 440p, 2023 510p, 2024 574p, 2025 626p | [S F24-F28] |
| Dividends | Over GBP 45m returned since listing, 96% of adjusted earnings; specials | [S F32] |
| Lock-in | Holders and management locked in for 1-2 years by role | [A] |

### B6. Gordon Dadds / The Ince Group (AIM), 2017-2023

| Item | Fact | Tag |
|---|---|---|
| Listing | August 2017 by reverse takeover; placing at 140p (about GBP 20m); market cap about GBP 40m; revenue GBP 25m (1.6x) | [S F33, F34]; [D] |
| Growth | Acquisitions tripled revenue in 18 months; January 2019 placing at 140p, 25% below the market | [S F35] |
| Prices | 2020 44.5p; 2021 35p; 2022 5.15p | [S F24, F25, F36] |
| End | Suspended early 2023 (accounts late); administration 12 April 2023; business sold; delisted | [S F36, F26] |

### B7. Knights (AIM: KGH), from 2018

| Item | Fact | Tag |
|---|---|---|
| Listing | June 2018 at 145p; GBP 50m (30m to the company, mostly to repay debt, 20m to sellers); market cap GBP 103.5m; free float 48.2% | [S F37, F38] |
| Lock-in | The largest management holding (45.5%) locked for 3 years; no other lock-ins reported | [S F37] |
| Revenue | FY Apr-2018 GBP 35m (adjusted operating profit 6.8m); FY21 103m; FY24 150.0m; FY25 162.0m (underlying EBITDA 42.9m) | [S F37-F39] |
| Multiples | 3.0x revenue, about 15x operating profit at IPO | [D] |
| Prices | Peak 470p (autumn 2020); profit warning 22 Mar 2022, about -47% in a morning; low 64p (summer 2023); year ends 2021 410p, 2022 107p, 2023 111p, 2024 105p, 2025 179p | [S F24-F28, F38] |
| Dividends | FY25 4.81p (about 2.7%) | [S F39] |

### B8. Rosenblatt / RBG Holdings (AIM: RBGP), 2018-2025

| Item | Fact | Tag |
|---|---|---|
| Listing | 8 May 2018 at 95p; about GBP 43m raised; market cap about GBP 76m; free float 48.3% | [S F40, F41] |
| Prices | Peak 165.5p (July 2021); 2023 11.25p after case investments were written to zero; 2024 2.85p | [S F24-F27, F41] |
| End | Notice of intention to appoint administrators 31 Jan 2025; wound down; delisted 2025 | [S F42, F28] |
| Dividends | Suspended July 2023 | [S F41] |

### B9. DWF Group (LSE Main Market), 2019-2023

| Item | Fact | Tag |
|---|---|---|
| Listing | Unconditional dealings 15 March 2019; the first law firm on the premium segment | [S F43] |
| IPO | 122p; 77.9m shares (61.5m new) for GBP 95.2m, 26.0% of 300m; market cap about GBP 366m; primary about GBP 75m (about 19m to repay members' capital) | [S F43, F44] |
| Revenue | FY Apr-2019 net revenue GBP 272.4m; adjusted EBITDA 33.6m; adjusted EPS 6.8p; net debt 35.3m | [S F45] |
| IPO multiples | 1.34x net revenue; 11.9x EV/EBITDA; 17.9x adjusted P/E | [D] |
| Lock-in | Partner-sellers kept a majority under a company lock-up to the FY2024 results: 20% released after FY20, then 10% a year plus 10% a year on individual performance; good leavers released, bad leavers clawed back; about 10% to employee trusts | [S F43, F44] |
| Dividend policy | Up to 70% of profit after tax; partners on fixed pay with the rest as dividends | [S F44] |
| Prices | 2019 123p; 2020 81.5p; 2021 114p; 2022 80.4p; 65.5p on 7 Jul 2023 | [S F24, F25, F46] |
| Take-private | Inflexion at 100p, about GBP 342m: 53% above 65.5p and 72% above the three-month average; about 0.90x net revenue (about GBP 380m); delisted October 2023 | [S F46, F26]; [D] |

### B10. Anexo (AIM: ANX), 2018-2025, and Frenkel Topping

| Item | Fact | Tag |
|---|---|---|
| Anexo listing | 20 June 2018 at 100p; GBP 25m | [S F47] |
| Anexo prices | 2019 about 173p; 2020 130p; 2021 134p; 2022 105.5p; 2023 68p; 2024 69p | [S F24-F27] |
| Anexo take-private | July 2025: 60p in loan notes or bidco shares (about GBP 70.8m), by an investor and the lawyer-owners together; delisted September 2025 | [S F48, F49, F28] |
| Frenkel Topping | Listed long before 2015; taken private by a private-equity bidco, recommended 30 Sep 2025, about GBP 65.8m (about 1.6x annualised revenue) | [S F50]; [D] |

### B11. Private equity into UK firms (2021-2025)

| Deal | Fact | Tag |
|---|---|---|
| DWF / Inflexion (2023) | GBP 342m take-private (B9); Inflexion's sector total nearly GBP 450m | [S F46, F51] |
| Lawfront (Blixt) | Buy-and-build of regional firms keeping their brands, from August 2021; revenue above GBP 130m by 2025 | [S F52] |
| HF / CBPE | 30% minority stake, December 2024; turnover GBP 52m (2023), target 100m by 2027 | [S F53] |
| Beyond Law Group / Waterland | Buy-and-build, 2024 | [S F51] |
| Totals | PE into UK law: 2023 GBP 377m; 2024 534m (a record); about 1.2bn over five years | [S F51] |
| Growth | 12 PE-backed firms grew revenue 30% in two years (598m to 780m) against 15% for the top 50 | [S F54] |
| Not verified | No PE stake found in Stephenson Harwood, Fieldfisher or Irwin Mitchell | — |

## Part C: Multiples, dividends, lock-ins and price paths

### C1. Valuation multiples [D]

| Firm | At IPO | Later or at exit |
|---|---|---|
| Slater and Gordon | about 1.7x revenue; about 7x forward P/E (10x at the day-one close) | about 24x P/E (March 2015); equity almost wiped out by 2017 |
| Shine | 1.8x revenue; 10.3x P/E; about 6.5x EBITDA | 10.6x P/E; 6.35x EV/EBITDA |
| IPH | revenue not found | 11.6x P/E; 6.3x EV/EBITDA; 1.75x EV/sales |
| Gateley | 1.6x revenue; about 13x P/E | about 7.8x underlying P/E (end 2025) |
| Keystone | 1.6x revenue | 41x P/E at the 2021 peak; about 23x end 2025 |
| Gordon Dadds | 1.6x revenue | administration 2023 |
| Knights | 3.0x revenue; about 15x operating profit | |
| DWF | 1.34x net revenue; 11.9x EV/EBITDA; 17.9x adjusted P/E | taken private at about 0.90x net revenue |
| Frenkel Topping | | about 1.6x annualised revenue at take-private |

**Bands.** At listing, law firms floated at **1.3-3.0x revenue** (most 1.6-1.8x) and **7-18x earnings** (most 10-13x). In 2024-2025 the survivors traded at about **6-8x P/E** (Gateley, Knights) or **10-12x P/E and about 6.3x EV/EBITDA** (Shine, IPH); Keystone, paying out nearly all its earnings, was the exception at **20-25x**. Take-privates came at about **0.9x revenue**, at 13-72% premiums to depressed prices.

### C2. Dividends

Listed firms paid out heavily: DWF's stated policy was up to 70% of profit after tax; Gateley about 71% of underlying EPS; Keystone 96% of adjusted earnings since listing; Shine 22-24% early and 35% to over 100% later; IPH above 100%. Yields ran about 3-10%. **The pattern:** dividends replace part of partners' pay, since partners become employees on fixed pay with the rest through dividends (DWF, F44). Dividends are cut or suspended in trouble (Slater and Gordon from 2016, RBG from 2023).

### C3. Partners' lock-ins

Verified: DWF's lock-up ran five years, released in tranches (20% after the first year, then 10% a year plus 10% a year on performance) with good-leaver and bad-leaver terms; Knights' largest holder was locked for three years; Gateley's partners agreed a further five-year lock-in in 2019. Keystone's 1-2 years is [A]. **Pattern [D]:** three to five years, in tranches, with clawback for bad leavers; the DWF lock-up's end (FY2024) coincided with its take-private in 2023.

### C4. Share-price paths (prices only, excluding dividends) [D from S]

| Firm (IPO price, year) | About 1 year | About 3 years | About 5 years | Peak vs IPO | Outcome vs IPO |
|---|---|---|---|---|---|
| Slater and Gordon (A$1.00, 2007) | about +45% | n/f | about +500% (year 7) | +687% (Feb 2015) | lenders took 95% (2017); about -100% for the IPO's holders |
| Shine (A$1.00, 2013) | about +50% | -46% | -40% | +230% (2015) | listed, about -40% |
| IPH (A$2.10, 2014) | n/f | n/f | about A$1.5bn cap | about +396% (2022) [A] | listed, +70% (post-2025) |
| Gateley (95p, 2015) | +13% | n/f | +53% | +172% (2021) | listed, +9% (end 2025) |
| Keystone (160p, 2017) | n/f | +216% | +175% | +441% (2021) | listed, +291% (end 2025) |
| Gordon Dadds / Ince (140p, 2017) | +35% (1.5 years) | -68% | -96% | about +35% | administration 2023 |
| Knights (145p, 2018) | n/f | +183% | -56% (2023 low) | +224% (2020) | listed, +23% (end 2025) |
| RBG (95p, 2018) | n/f | -39% | -88% | +74% (2021) | wound down 2025, about -100% |
| Anexo (100p, 2018) | +73% | +34% | -32% | about +73% | taken private at 60p, -40% |
| DWF (122p, 2019) | +1% | -34% | | about +1% | taken private at 100p, -18% |

**Pattern.** Listed law firms usually traded 10-50% above their offer price in the first year. The AIM cohort peaked in 2020-2021 at 1.7-5.4x its IPO price, then lost 30-90% from its peaks in the 2022 profit warnings and the 2022-2023 small-cap de-rating. Of ten listings, three ended in insolvency or a lenders' takeover (Slater and Gordon, Ince, RBG), two were taken private below their IPO price (DWF, Anexo), and five remain listed (Shine, IPH, Gateley, Keystone, Knights).

### C5. T22: the proposed band (for the product manager's approval; not adopted)

The brief's acceptance criterion asks for listed firms' multiples and price paths inside the dossier's band, proposed as T22. **Proposed, on seeds 1-40, for every listing in the game (the player's and seeded rivals'):**

1. **Multiple at listing:** market value at the offer price between **1.2x and 3.0x** trailing revenue, and between **7x and 18x** trailing profit after the post-conversion salaries (C1).
2. **Multiple while listed:** the price-earnings ratio stays between **5x and 45x** in at least 95% of listed months (C1: 6x for Gateley in 2025 to 41x for Keystone at its peak).
3. **Price paths:** the first year's change from the offer price is between **-50% and +80%** in at least 90% of listings; the peak is at most **8x** the offer price (Slater and Gordon's 7.9x); and over five years at least **one listing in four** ends below its offer price, delisted or insolvent (C4: 5 of 10).
4. **Take-private:** at **0.6x to 1.5x** trailing revenue and a **10-75%** premium to the three-month average price (B9, B10).

These bands are wide because the evidence is ten small firms over eighteen years. **This proposal goes to the product manager before anyone tunes to it** (Reece's instruction).

### Parts B and C source key

| Key | Source |
|---|---|
| F1 | https://www.lawyersweekly.com.au/sme-law/1063-buying-a-slice-of-slater-amp-gordon |
| F2 | https://www.uianet.org/en/news/floating-the-firm-an-australian-innovation |
| F3 | https://www.fool.com.au/2015/11/27/5-things-to-know-about-the-slater-gordon-limited-share-price-collapse/ |
| F4 | https://legalfutures.co.uk/latest-news/dire-results-slater-gordon-admits-survival-depends-lenders |
| F5 | https://www.legalfutures.co.uk/latest-news/slater-gordon-strikes-677m-deal-to-buy-quindells-professional-services-division/print/ |
| F6 | https://announcements.asx.com.au/asxpdf/20150330/pdf/42xl8sp416jvvb.pdf |
| F7 | https://www.legalfutures.co.uk/latest-news/slater-gordon-avoid-insolvency-shareholders-accept-hedge-fund-takeover/print/ |
| F8 | https://announcements.asx.com.au/asxpdf/20230224/pdf/45lznc8vldv2vq.pdf |
| F9 | https://www.lawyersweekly.com.au/biglaw/37208-slaters-officially-delists |
| F10 | https://en.wikipedia.org/wiki/Slater_and_Gordon (secondary) |
| F11 | https://www.legalfutures.co.uk/latest-news/newly-listed-australian-law-firm-plans-follow-slater-gordon-uk |
| F12 | https://www.legalfutures.co.uk/latest-news/shine-wears-off-listed-law-firm-faces-shareholder-class-action |
| F13 | https://stockanalysis.com/quote/asx/SHJ/financials/ |
| F14 | https://stockanalysis.com/quote/asx/SHJ/statistics/ |
| F15 | https://www.lawyersweekly.com.au/biglaw/30147-iph-on-what-makes-a-firm-float-successful |
| F16 | https://stockanalysis.com/quote/asx/IPH/financials/ |
| F17 | https://stockanalysis.com/quote/asx/IPH/statistics/ |
| F18 | https://blog.patentology.com.au/2016/11/public-listings-australian-ip-firms.html |
| F19 | https://www.legalfutures.co.uk/latest-news/gateley-set-to-raise-30m-from-aim-listing-as-slater-gordons-acquisition-of-quindell-completes/print/ |
| F20 | https://www.legalbusiness.co.uk/law-firms/blogs/gateleys-partners-take-home-over-80-of-30m-raised-in-landmark-law-firm-listing/ |
| F21 | https://www.legalfutures.co.uk/latest-news/gateley-seeing-benefits-uks-first-listed-law-firm/print/ |
| F22 | https://gateleyplc.com/insight/market-announcements/audited-results-2025-strategic-focus-operational-discipline-positioned-for-growth/ |
| F23 | https://law.com/international-edition/2019/10/17/aim-listed-gateley-locks-partners-in-for-a-further-five-years |
| F24 | https://www.legalfutures.co.uk/latest-news/law-plc-delivers-for-investors-as-listed-firms-share-prices-soar/print/ |
| F25 | https://www.legalfutures.co.uk/latest-news/law-plc-has-its-worst-year-as-all-listed-firms-share-prices-fall/print/ |
| F26 | https://www.legalfutures.co.uk/latest-news/mixed-year-for-law-plc-as-keystone-leads-the-way-for-listed-firms/print/ |
| F27 | https://www.legalfutures.co.uk/latest-news/keystone-and-nahl-lead-way-in-mixed-year-for-law-plc/print/ |
| F28 | https://www.legalfutures.co.uk/latest-news/mixed-fortunes-for-law-plc-as-knights-leads-the-way/print/ |
| F29 | https://www.legalfutures.co.uk/latest-news/keystone-shares-jump-20-first-day-trading/print/ |
| F30 | https://www.law.com/international-edition/2018/04/25/keystone-law-sees-revenue-jump-24-in-first-results-since-ipo/ |
| F31 | https://stockanalysis.com/quote/lon/KEYS/financials |
| F32 | https://www.legalfutures.co.uk/latest-news/confidence-in-the-future-listed-law-firm-pays-special-dividend |
| F33 | https://www.legalcheek.com/2017/08/gordon-dadds-raises-20-million-as-shares-hit-london-stock-exchange/ |
| F34 | https://www.legal-monitor.com/news/stephenson-harwood-advises-arden-partners-londons-second-law-firm-listing |
| F35 | https://www.legalfutures.co.uk/latest-news/listed-law-firm-to-raise-10m-acquisition-warchest/print/ |
| F36 | https://www.legalfutures.co.uk/latest-news/listed-law-firm-heads-into-administration-as-cash-runs-out/print/ |
| F37 | https://www.legalfutures.co.uk/latest-news/knights-raises-50m-from-oversubscribed-ipo/print/ |
| F38 | https://www.legalfutures.co.uk/latest-news/knights-share-price-dives-after-profits-warning/print/ |
| F39 | https://www.ajbell.co.uk/news/articles/knights-posts-double-digit-profit-decline-acquisition-related-costs |
| F40 | https://www.legalfutures.co.uk/latest-news/rosenblatt-looking-to-raise-record-43m-through-aim-float/print/ |
| F41 | https://legalfutures.co.uk/latest-news/rbg-shares-hit-all-time-low-after-it-writes-off-contingent-work |
| F42 | https://businesscloud.co.uk/news/listed-rbg-holdings-plc-fails-to-appoint-administrators/ |
| F43 | https://dwfgroup.com/-/media/dwf-global-site/pdfs/investors/ipo/offer-price-announcement.pdf |
| F44 | https://lexismarkettracker.lexisnexis.com/documents/0031/31768/154344/MT_Announcement%20of%20confirmation%20of%20Intention%20to%20Float_1%20February%202019_DWF%20Group%20Ltd.pdf |
| F45 | https://dwfgroup.com/en/news-and-insights/press-releases/2019/7/full-year-results-statement-april-2019 |
| F46 | https://www.legalfutures.co.uk/latest-news/dwf-board-recommends-accepting-342m-offer-for-firm/print/ |
| F47 | https://www.legalfutures.co.uk/latest-news/positive-start-to-listed-life-for-one-of-laws-latest-plcs/print/ |
| F48 | https://www.legalfutures.co.uk/latest-news/lawyer-owners-bid-to-take-anexo-private-after-listing-failed-to-deliver/print/ |
| F49 | https://www.ajbell.co.uk/news/articles/anexo-agrees-takeover-offer-dbay-advisors-funds |
| F50 | https://www.ajbell.co.uk/news/articles/brief-frenkel-topping-agrees-harwood-private-equity-offer |
| F51 | https://www.legalfutures.co.uk/latest-news/private-equity-invests-1-2bn-in-the-law-in-just-five-years |
| F52 | https://www.legalfutures.co.uk/latest-news/sixth-and-biggest-acquisition-so-far-for-pe-backed-lawfront/print/ |
| F53 | https://www.legalfutures.co.uk/latest-news/share-payout-for-staff-as-national-firm-takes-private-equity-cash/print/ |
| F54 | https://www.hazlewoods.co.uk/insights/legal/pe-backed-law-firms-have-outpaced-the-growth-rate-of-the-uks-biggest-law-firms/ |

Refused or not found this session: the IPO prospectuses and admission documents; Law Gazette, LSE RNS and Investegate pages.

## Part D: What the game takes from this (proposals for sub-tasks 2-5; nothing is built)

1. **Routes by date.** England and Wales: an ABS from 2011-10 (`ew` has the row), with the SRA's licence taking months, so the first conversions land in 2012, and listing allowed (AIM from 2015 is history, not a rule). Australia (`au_nsw`): incorporated practices and listing from the game's start (add the ownership row). Arizona: an ABS from 2021-01 (no bar in the data: E2 item 7). Utah: sandbox from 2020-08 to 2027-08, closed to new ABS-only entities from 2025-01. D.C.: limited non-lawyer partners only, no investors. Every other US state, and Europe, Asia and the Gulf as now: lawyers only. US MSOs: from 2024 [A], taking a fee not tied to revenue (Texas Opinion 706), and never owning a legal practice.
2. **What converting changes.** Partners become employees on fixed pay with the rest through dividends (DWF); payout 50-100% of profit after tax; corporation tax applies to a company (ADR PT-0003 4).
3. **Lock-ins.** Three to five years in tranches, with good-leaver release and bad-leaver clawback (C3); flight rises when they end.
4. **Pricing.** Lift TST's `markets_public` multiple (revenue run rate times a multiple from growth, margin and rates, with AR(1) sentiment), retuned so a law firm lists at 1.6-1.8x revenue and 10-13x earnings (C1).
5. **History.** The listings in B as firm-level events of seeded peers: listing, raises, profit warnings, take-privates and insolvencies by date to 2025, then seeded.


---

## Part E: Frame check (PT-M24 sub-task 1)

Checked against `main` at `a01f93b` (LawGame) and `sim-core` `main` at `91a677f` (0.6.0), 2026-12-09. A **hook** is missing when PT-M24 must change how a system it does not own behaves (partnership, flight, founder, rivals, geo's tax) and that system offers no extension point, so the lane would have to edit another milestone's code. Additive integration that every milestone does (a sub-state in `state.py`, a call in `turn.py`, appended accounts, actions through the action registry, a strategy line in `strategies.py`, stream rows 300-309) is not counted.

### E1. What the frame already has

| Need | Frame | Where |
| --- | --- | --- |
| A `capital` sub-state that leaves recorded runs' hashes alone | sim-core's `SubStateRegistry`; the digest's `DEFAULT_OMITTED` (PT-0022 17) | `ptk/sim/state.py:197-219`; `ptk/balance/state_cache.py:111` |
| Player actions (convert, accept terms, list, pay a dividend, raise, buy back) | the action registry | `ptk/sim/player_actions.py:196-216` (`REGISTRY.handler`) |
| Share capital, dividends, investors' equity, a management fee to an MSO | the chart is append-only; ledger lines carry an office dimension and a currency | `data/accounts.yaml`; `ptk/sim/ledger.py:1-31` |
| An entity's profit (a London ABS: the London offices' profit) | office P&L by the office dimension | `ptk/sim/geo/consolidation.py` (`office_pnl`) |
| Dated ownership by bar, ABS from October 2011 in England and Wales, D.C.'s limited rule | `bar_rules.yaml ownership` rows, checked in date order | `data/bar_rules.yaml:26-92`; `ptk/sim/geo/data.py:148, 203-205` |
| RNG ids 300-309 | SC-0002: games register 20-199 or from 300; 200-299 are the core's | `ptk/sim/streams.py`; sim-core `docs/adr/SC-0002` decisions 5-6 |
| A `capital` strategy | `STRATEGIES` merges region modules' variants | `ptk/balance/strategies.py:311-338` |
| Lifted market machinery drawing on the caller's stream | SC-0002 decision 7; SC-0012, SC-0014, SC-0017 patterns; consumers in `tests/consumers/` | sim-core; nothing for markets, valuation, cap tables or share prices exists in 0.6.0 |
| Investors' consent on a conversion's ratification, a partners' vote's threshold | none for outside holders (see E2 item 6) | |

### E2. Missing hooks

1. **A converted firm's financing.** Phase 7 runs every firm with a partnership through capital instalments, capital returns, draws, the January-April true-up and the December allocation of the whole profit to partners' current accounts. There is no switch for a firm (or part of one) that is now a company paying its shareholder-employees salaries and its shareholders dividends, and no point where outside holders' share of profit is taken before the pool is allocated.
   - `ptk/sim/partnership/books.py:194` (1. capital instalments), `:200` (2. capital returned), `:222` (4. draws), `:233` (5. true-up), `:235-247` (6. December, `allocate_year` at `:241`).
   - `ptk/sim/partnership/comp.py:97-112` (`allocate_year`: the pool is accrual profit less working capital less retention; outside shareholders do not appear).
   - Note: `ptk/sim/partnership/common.py:48-59` counts only 4xxx income and 5xxx/6xxx costs, so a non-controlling share posted to a new 7xxx or 3xxx account would not reduce the pool.
   - Proposed hook: an `OwnershipHook` asked in phase 7 per firm (inert default): `outside_share_cents(...)` taken before the pool, and `is_company(...)` under which steps 1-5 are skipped and step 6 allocates through the hook (salaries already paid in phase 6, dividends declared by the board).
2. **Flight under lock-ins, earn-outs and shareholder pressure.** A partner's chance to leave and to stay reads only their pay, loyalty and market value; the one adjustment (a merger's integration) is hard-wired.
   - `ptk/sim/partnership/flight.py:124-158` (`leave_chance_bp`; the merger multiplier imported at `:150-157`), `:222-240` (`stay_probability`: firm pay plus counter against the offer).
   - `ptk/sim/partnership/flight.py:403-470 (capital returned at `:442-447`)` (`depart_partner`: capital and current account returned over 36 months; no forfeiture of unvested shares or an unearned earn-out, no good-leaver and bad-leaver terms).
   - Proposed hook: a registered flight-modifier list (the merger's multiplier becomes its first entry, results unchanged) giving a multiplier and a retention value (unvested shares, earn-out) per partner, and a departure hook that settles a leaver's shares.
3. **Corporation tax on a converted entity.** The firm-level tax rate is a function of the jurisdiction and month only, so an England and Wales ABS company cannot pay corporation tax while a partnership pays none (ADR PT-0003 4 says an ABS company does).
   - `ptk/sim/geo/jurisdictions.py:256` (`RulesProvider.tax_bp(jurisdiction, ym)`), `:308` (`DataRules.tax_bp`); `ptk/sim/geo/consolidation.py:146-180` (`local_tax_entries`, called per office at `:163`).
   - Proposed hook: `tax_bp` gains an optional `office` (or an entity-form argument) with the data's answer as the default, and the US needs a path too (an Arizona ABS is a company).
4. **The founder's personal book takes only partnership money.** It mirrors the player's partner current account and capital; salary as a shareholder-employee, dividends, shares held and their sale have no way in.
   - `ptk/sim/founder/phase.py:90-100` (no partnership, no mirror; `personal.mirror(... ix.partner_account(...))` at `:99`), `:74`.
   - Proposed hook: a list of personal-income sources the founder phase reads beside `partner_account` (inert default), and shares as a personal asset in net worth.
5. **Rivals' dated history and behaviour cannot express capital events.** Event kinds are a closed literal dispatched in `dated_events`; a rival has no ownership state; rival actions are a closed tuple.
   - `ptk/sim/rivals/data.py:30` (`EventKind`), `:37-47` (`RIVAL_ACTIONS`); `ptk/sim/rivals/history.py:275-330` (dispatch on `merger`, `rename`/`outside_merger`, `absorbed`, `collapse`); `ptk/sim/rivals/models.py:66` (`RivalFirm`).
   - None of the dossier's listed firms (Slater and Gordon, Shine, Gateley, Keystone, Knights, DWF, Ince, RBG) is a modelled rival (`data/firms.yaml`); Gateley appears only as HBJ Gateley's Scottish merger (`:4830`).
   - Proposed hook: an event-kind registry (`list`, `take_private`, `investment`, `administration`), a capital field on `RivalFirm` left out of the digest at its default, and a rival-action registry for seeded behaviour after 2025.
6. **Partners' votes for a conversion and investors' seats.** Vote kinds are a closed literal with hand-written thresholds, utilities, titles and effects, and only equity partners vote; converting needs a partners' vote (ratification) and private-equity terms give investors seats or vetoes.
   - `ptk/sim/partnership/models.py:25-32` (`VoteKind`); `ptk/sim/partnership/governance.py:82-83` (`voters`), `:129-141` (`threshold_for`), `:211-290` (utility), `:393-410` (`vote_title`); `ptk/sim/partnership/effects.py:46-93` (effects).
   - Proposed hook: a vote-kind registry (threshold, utility, title, effect) and an optional veto holder on a vote.
7. **No Arizona or Utah, and no entity without an office.** The brief's US routes are an England and Wales ABS, an Arizona ABS or an MSO. The world has no `us_az` or `us_ut` bar (`data/bar_rules.yaml:20-76`, the US bars), no Phoenix or Salt Lake City (`data/cities.yaml`), and nothing in the state lets a firm hold an entity or licence in a jurisdiction where it has no office (`ptk/sim/geo/models.py:28`, `Office` is the only presence; `GeoState` at `:121`). `cities.yaml` and the US bar list (`data/jurisdictions.yaml:26`) are not this lane's.
   - Proposed: either the frame adds Arizona and Utah bars (and whether an ABS entity needs an office there is decided), or the brief drops the Arizona route to an MSO-only US path. **A design question for the product manager.**
8. **Australia's ownership rows.** `au_nsw` has no `ownership` rows (`data/bar_rules.yaml:372-380`), so the API shows the default. This is data the lane owns (ownership fields), not a hook: listed for completeness.

### E3. sim-core

Nothing is missing in sim-core's frame for the lift: the market code enters as a new package (`simcore.markets`) with the patterns of SC-0012, SC-0014 and SC-0017, draws on streams the caller passes in (so no core stream is added and TST's `ipo` 33 and `market_sentiment` 34 keep their draws), and is exercised by the three fixture consumers. Two constraints bind the lift: the no-game-nouns guard bans "firm", "partner" and "client" (TST's `AnalystsBalance.firms` and `CapEntry` holder kind "firm" are renamed), and `tests/unit/test_lifted.py` hard-codes the lifted packages, so it gains `markets`. TST pins `v0.3.0` (`backend/pyproject.toml:18`), imports no lifted package, and its main is run against each candidate by sim-core's downstream job; an additive 0.7.0 cannot move it. TST's `formulas.md` has no take-private formula (only a sale's delisting), so taking a firm private is new formula work, recorded in ADR PT-0026.

### E4. Verdict

**Six hooks are missing (E2 items 1-6) and one design question is open (item 7).** Per the brief, PT-M24 stops here and builds nothing until a frame patch (like PT-M19d) adds them, each inert at its default with golden snapshots and the state cache unchanged, and the product manager answers item 7.
