# Europe: Paris, Frankfurt and Brussels: research dossier (PT-M20 sub-task 1)

**Status:** compiled 2026-12-01 for PT-M20 (Europe's rows in `jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml`, `firms.yaml`, `clients.yaml` and `macro_history.yaml`; the Brexit rule; the `europe` strategy). Research only. The data files will cite this file's parts and sections (for example "B s1.3", "D s3"). **PT-M20 is paused after this sub-task** until the frame patch lands (the brief, "Decisions made" 1).

**Tags:** **[S]** seen in the cited source this session; **[D]** derived from [S] figures, with the arithmetic shown; **[A]** assumed, with the basis given (a fact seen only in a search snippet, or behind a paywall, counts as [A]). "Not found" means not found this session; it never means zero. Each part has its own source key (R, M, D and F keys). **ADR PT-0013:** this file covers firms and institutions only. It names no individual lawyer and records no misconduct.

**Read this first: known weaknesses.**
- **Market size (part B)** rests on the game's own New York large-firm figure ($14bn in 2005, `v1-market.md`), which is partly assumed. Paris (about 0.18× New York) and Frankfurt (about 0.085×) rest on assumed shares; Brussels (about 0.045×) is almost all assumed, and so is the practice mix by city.
- **The rivals' FY2005 revenues (part D)** are back-casts [A]. No French revenue table before 2012 and no German one before 2014 could be reached; later points are mostly [S]. Continental firms do not publish profit per equity partner. T11's pins should use only [S] points, as PT-M5's do.
- **European M&A value (part C s1)** is [A]: every value source was paywalled. Deal counts are [S] but inflated by wider coverage. EU merger notifications and cartel fines are [S], from the Commission's own statistics.
- **Belgium's lists are the other way round from the brief:** the **E-list** is for EU lawyers and the **B-list** for non-EU (US) lawyers (part A s3, [S]).
- **Irish roll:** the admissions are [S] for 2015-2020; the time from application to admission was not found.

Parts: **A** the rules and Brexit · **B** the markets, rates, pay and rents · **C** the demand drivers and the proposed `eu` series · **D** the rivals and their history.

---

## Part A: Practice rules: France, Germany, Belgium, the EU directives, Brexit and the Irish roll (2005-2034)

Research date: 2026-12-01. Firm-level and institutional facts only.
Tags: **[S]** seen in a source opened this session (key below) · **[D]** derived, arithmetic shown · **[A]** assumed (basis given; includes general knowledge and search-engine snippets whose page I could not open, keyed N1-N7).

### Source key

| Key | Source (opened) |
|---|---|
| R1 | Law Society of Ireland, s.33 submission to LSRA, *Annual report on admission policies 2020* — https://www.lsra.ie/wp-content/uploads/2021/06/LSI-S33-Admissions2020AR-Submission.pdf |
| R2 | LSI Gazette, "'Brexit refugees' now comprise 14% of the Irish Roll" (21 May 2019) — https://www.lawsociety.ie/gazette/in-depth/brexit-refugees-now-comprise-14-of-the-irish-roll/ |
| R3 | LSI Gazette, "Major surge" (12 Feb 2020) — https://www.lawsociety.ie/gazette/in-depth/major-surge/ |
| R4 | LSI Gazette, "Brexit and practising certificates" — https://www.lawsociety.ie/gazette/in-depth/brexit-and-practising-certificates/ |
| R5 | LSI Gazette, "Certs allow practice 'only in Ireland'" (13 Nov 2020) — https://www.lawsociety.ie/gazette/top-stories2/certs-allow-practice-only-in-ireland/ |
| R6 | LSI, "Solicitor qualified in Northern Ireland or England & Wales" — https://www.lawsociety.ie/becoming-a-solicitor/solicitor-qualified-in-northern-ireland-or-england--wales |
| R7 | LSI Gazette, "20,000 names on Irish Roll of Solicitors" (25 Oct 2019) — https://www.lawsociety.ie/gazette/top-stories/2019/10-october/20000-names-on-irish--roll-of-solicitors/ |
| R8 | CNB, "Admission d'un avocat d'un État non membre de l'UE" (Art. 100) — https://www.cnb.avocat.fr/fr/admission-dun-avocat-dun-etat-non-membre-de-lunion-europeenne |
| R9 | Barreau de Paris, "Avocats inscrits à l'étranger" — https://www.avocatparis.org/carriere/je-m-inscris/avocats-inscrits-letranger |
| R10 | Ministère de la Justice, *Statistique sur la profession d'avocat, situation au 1er janvier 2024* (pub. 2026-06) — https://www.justice.gouv.fr/sites/default/files/2026-06/statistique_profession_avocat_2024.pdf |
| R11 | Ministère de la Justice, *Infostat Justice* n° 72 (Feb 2004), avocats au 2 janvier 2003 — https://www.justice.gouv.fr/sites/default/files/migrations/portail/art_pix/infostat72.pdf |
| R12 | CNB, "Une réforme de l'exercice en société des professions libérales réglementées" (10 Feb 2023) — https://cnb.avocat.fr/actualite/une-reforme-de-l-exercice-en-societe-des-professions-liberales-reglementees-pour-plus-de-clarete |
| R13 | CNB, "Publication d'un vademecum sur les structures d'exercice" (16 Sep 2025) — https://cnb.avocat.fr/actualite/publication-dun-vademecum-sur-les-structures-dexercice-de-la-profession-davocat |
| R14 | Sénat, written question and ministerial answer, 1992 (loi 90-1259) — https://www.senat.fr/questions/base/1992/qSEQ920421016.html |
| R15 | CNB, "Point d'information sur l'accord Brexit" (25 Jan 2021) — https://cnb.avocat.fr/actualite/point-dinformation-sur-laccord-brexit |
| R16 | BRAK press release no. 7, *Mitglieder- und Fachanwaltsstatistik zum 01.01.2026* (15 Apr 2026) — https://www.brak.de/fileadmin/04_fuer_journalisten/presseerklaerungen/2026-brak-pe-nr-7-Mitglieder-und-Fachanwaltsstatistik-zum-01.01.2026.pdf |
| R17 | RAK Frankfurt am Main, *Mitteilungen* 1/2025 (incl. BRAK 1.1.2025 figures) — https://www.rak-ffm.de/fileadmin/user_upload/KA_1_2025.pdf |
| R18 | BRAK, *Entwicklung der Zahl zugelassener Rechtsanwälte 1950-2024* — https://brak.de/fileadmin/04_fuer_journalisten/statistiken/2024/1950-2024-Entwicklung-RAe.pdf |
| R19 | RAK Hamburg, member notice on Brexit consequences for UK lawyers (pre-2021 analysis) — https://rak-hamburg.de/mitglieder/mitgliederservice/meldungen/id/130 |
| R20 | BayernPortal, "Niederlassung von Rechtsanwälten aus WTO-Mitgliedstaaten (§ 206 BRAO)" — https://www.bayernportal.de/dokumente/leistung/8666219819244 |
| R21 | Justiz NRW (Gemeinsames Prüfungsamt), *Merkblatt Eignungsprüfung EuRAG*, Nov 2025 — https://www.justiz.nrw/system/files/2026-01/MerkblattEignungspr%C3%BCfungNovember%202025.pdf |
| R22 | RAK Hamburg, "Berufsausübungsgesellschaften" information sheet — https://www.rak-hamburg.de/mitglieder/berufsausuebungs-gesellschaften |
| R23 | IWW (BBP 02/2014), "Partnerschaftsgesellschaft mbB: steuerliche Behandlung" — https://www.iww.de/bbp/unternehmensberatung/partnerschaftsgesellschaft-mbh-steuerliche-behandlung-der-freiberufler-f73463 |
| R24 | Nederlandse Orde van Advocaten bij de Balie te Brussel, *Vademecum for European and non-European lawyers* (May 2016) — https://baliebrussel.be/wp-content/uploads/2023/10/Vademecum-for-European-and-non-European-lawyers.pdf |
| R25 | Ordre français des avocats du barreau de Bruxelles, "Être avocat" — https://barreaubruxelles.be/en/etre-avocat |
| R26 | Ordre français des avocats du barreau de Bruxelles, "Le barreau de Bruxelles" — https://barreaubruxelles.be/en/le-barreau-de-bruxelles |
| R27 | Orde van Vlaamse Balies, *Code of Conduct* (EN, update BOJ 9 Dec 2025, via CCBE) — https://www.ccbe.eu/fileadmin/speciality_distribution/public/documents/National_Regulations/DEON_National_CoC/EN_2026_Code-of-Conduct_OVB.pdf |
| R28 | Addleshaw Goddard, "Practice rights before the CJEU: recent EU judgments" (19 Jul 2022) — https://addleshawgoddard.com/en/news/2022/practice-rights-before-the-cjeu-recent-eu-judgments |
| R29 | Withdrawal Agreement Art. 91 (legislation.gov.uk) — https://legislation.gov.uk/eut/withdrawal-agreement/article/91?view=plain |
| R30 | Directive 98/5/EC (legislation.gov.uk): contents, Art. 5, Art. 10, Art. 16 — https://www.legislation.gov.uk/eudr/1998/5/contents |
| R31 | Directive 77/249/EEC (legislation.gov.uk) — https://www.legislation.gov.uk/eudr/1977/249/contents |
| R32 | Directive 2005/36/EC Art. 14 (legislation.gov.uk) — https://www.legislation.gov.uk/eudr/2005/36/article/14 |
| R33 | European Commission, *EU-UK timeline* (PDF) — https://ec.europa.eu/commission/presscorner/api/files/attachment/867614/EUUK%20-%20Timeline.pdf |
| R34 | Law.com International, 29 Sep 2016, headline/subhead only (paywalled) — https://law.com/international-edition/2016/09/29/slaughters-funds-more-lawyers-to-register-in-ireland-as-total-admissions-approaches-600 |

Snippet-only (page not opened, so facts using them are **[A]**): N1 LSRA admissions reports 2021/2022 (lsra.ie); N2 Cour de cassation 1re civ. 15 Jan 2015 n° 13-13.565 commentary (labase-lextenso / dalloz); N3 ordonnance 2016-394 commentary (dalloz-actualite); N4 WPK Magazin 3/2013 PartGmbB FAQ; N5 Wolters Kluwer / Uni Münster commentary on BRAO reform §59c; N6 baliebrussel.be 2024 fee table; N7 Dutch government MDP comparison document (officielebekendmakingen.nl).

---

### 1. France

#### 1.1 The profession and the Paris bar

| Fact | Value | Tag |
|---|---|---|
| Single profession | Loi 90-1259 of 31 Dec 1990: Title I in force **1 Jan 1992**; the conseil juridique profession "disappeared", practising conseils juridiques became avocats by right | [S] R14 |
| National avocats | 40,847 (2 Jan 2003); 60,223 (1 Jan 2014); 75,681 (1 Jan 2024) | [S] R11, R10 |
| Paris bar | 16,104 (2003); 24,949 (2014); 29,018 (2019); 29,865 (2020); 30,210 (2021); 30,972 (2022); 31,834 (2023); 32,729 (2024) = 43.2% of national | [S] R11, R10 |
| Paris bar 2005 | not found; linear interpolation 16,104 + 2/11 × (24,949 − 16,104) ≈ **17,700** | [D] |
| Paris growth 2014-2024 | +31.2% (+7,780) | [S] R10 |
| Paris growth 2003-2024 | 32,729 / 16,104 = ×2.03 over 21 yrs ≈ +3.4%/yr compound | [D] |
| Foreign-national avocats in France (1 Jan 2024) | 2,708, of which 2,012 in Paris; UK nationals 168, US nationals 116 | [S] R10 |
| French avocats also on a foreign bar (2024) | 2,476 (96.6% in Paris); **695 on a US bar** (28.1%) | [S] R10 |
| Non-EU lawyers on the special list (consultation/drafting only, décret 91-1197 arts 204-16 to 204-19) | 64 nationally on 1 Jan 2024, 25 in Paris; 33 of 64 from "Western Europe outside EU" | [S] R10 |
| Firm groupings | 13,404 (2024) vs 7,570 (2014); SELARL 59%, SCP 11.8% (30.7% in 2014), AARPI and other associations 9.8%; all SEL forms 67.1% (54.6% in 2014); pluri-professional ≈1% | [S] R10 |
| Paris practice mode (2024) | 39.1% collaborateurs (vs 21.8% elsewhere) | [S] R10 |

#### 1.2 How a foreign lawyer practises in Paris

| Route | Who | What it gives | Process / time / cost | Tag |
|---|---|---|---|---|
| Directive 98/5 home title | EU/EEA/Swiss national registered with a home bar | Direct registration with the Paris bar, **no exam**; a home-state firm's Paris branch is also registered (Art. 11) | Online at inscriptions.avocatparis.org; fees and processing time not published on page | [S] R9 |
| Assimilation (Art. 10 of 98/5) | Registered under home title | French title after **3 years' effective and regular practice** | Bar application | [S] R9 |
| Article 99 exam | EU/EEA/Swiss-qualified European nationals wanting the title early | French title without waiting 3 yrs | CNB-run aptitude exam | [S] R9 |
| **Article 100 exam** | Non-EU-qualified (incl. US) lawyers | Full avocat title (all French law, court work) | Must be on a foreign bar; non-EU nationals must show **reciprocity** for French lawyers in their state (bilateral treaty, home law, or bar practice; Cour de cassation excluded GATS/WTO as proof). 2 written papers (3 h each: civil law; one of administrative/commercial/labour/criminal), 2 orals (20-min procedure/court organisation; 15-min ethics). Pass = average ≥ 10/20. CNB decides on complete file within **2 months**; next session cited: HEDAC Nov 2026, applications due 25 Jun 2026; CNB review free; exam fee, sessions/yr, attempts and pass rates **not published** | [S] R8 |
| Art. 100 time | Application deadline 25 Jun → exam Nov ≈ 5 months; plus file review (≤ 2 months, can overlap) and oath/registration (≈1-2 months [A]) → **≈ 6-9 months** after a timely application | [D] from R8 + [A] |
| Foreign legal consultant (special list) | Lawyers from non-EU bars with a treaty link to the EU (used for UK lawyers after Brexit) | Consultation and private-document drafting only | CNB authorisation online; permanent practice needs Paris special list and oath before the Court of Appeal | [S] R9, R10, R15 |

- Most US firms' Paris partners are avocats (dual-qualified or French-trained): consistent with 695 French avocats also on US bars [S] R10, but no firm-level count found → treat "US firm Paris office practises through avocats" as **[A]** (general knowledge of the market).
- CNB Oct 2025 proposal to make ethics an eliminatory paper at 12/20 for Art. 100: seen only in a search snippet → [A]; adoption not confirmed.

#### 1.3 Firm structures, ownership and tax

| Item | Fact | Tag |
|---|---|---|
| Forms in use | SCP, SEL (SELARL, SELAS, SELAFA, SELCA, unipersonal SELARLU/SELEURL), SPE, SPFPL (holding), sociétés en participation, coopératives, sociétés de moyens; AARPI (association with limited professional liability) | [S] R10, R13 (AARPI from R10) |
| 1990 framework | Loi 90-1258 of 31 Dec 1990 (SEL, SPE, SPFPL); loi 66-879 (SCP) | [S] R12 |
| SPE (multi-professional) | Created by ordonnance 2016-394 of 31 Mar 2016 (JO 1 Apr 2016) under loi Macron 2015-990 art. 65; at least one member of each profession; capital tied to professionals practising in it; decrees 2017-794/801 of 5 May 2017 | [A] N3 (snippet); SPE's existence in 1990 law framework [S] R12 |
| 2024 reform | Ordonnance **2023-77** of 8 Feb 2023, in force **1 Sep 2024**, repeals loi 66-879 and loi 90-1258; SEL capital/governance rules "clarified"; Ordres get annual capital/voting breakdown; décret 2024-872 of 14 Aug 2024 applies it to avocats | [S] R12, R13 |
| Who may hold capital | SEL: majority of capital and votes held by professionals practising in the company; balance could be held by members of other legal professions (Cass. 2015 on pre-2011 text); loi 28 Mar 2011 widened holdings by persons exercising the profession | [A] N2 (snippet) |
| Groupings with EU lawyers | Loi 71-1130 art. 8 I allows groupings between avocats including lawyers of other EU/EEA/Swiss bars | [S] R12 |
| No outside investors | No ABS-style non-professional ownership found for French avocats | [A] (N7 says France allows "third party capital participations with restrictions", i.e. other professions, not investors) |
| Tax | SCP and AARPI: fiscally transparent (partners taxed on BNC income); SELARL/SELAS: corporate tax (IS), partners paid salary/dividends | [A] general knowledge (CNB vademecum announcing "tax status of partner pay" not yet published, R13) |

### 2. Germany

#### 2.1 Admission and numbers

| Fact | Value | Tag |
|---|---|---|
| Rechtsanwalt route | University law study → Erstes Staatsexamen → 2-year Referendariat → **Zweites Staatsexamen** (Befähigung zum Richteramt) → admission by the regional Rechtsanwaltskammer | [A] general knowledge |
| Lawyers admitted nationally | 132,569 (2005); 153,251 (2010); 163,513 (2015); 165,901 (2020); 165,776 (2024) | [S] R18 |
| 1 Jan 2026 | 173,504 chamber members; 167,547 lawyers all admission types; 138,420 individually admitted | [S] R16 |
| Berufsausübungsgesellschaften (BAG) 1 Jan 2026 | 5,462 (2025: 5,126), of which **3,544 PartGmbB**, 1,665 GmbH, 80 GmbH & Co KG | [S] R16 |
| Foreign lawyers established | 1 Jan 2024: 705 EuRAG + 583 §206 = 1,288; 2025: 716 + 664 = 1,380; 2026: **715 EuRAG + 770 §206 = 1,485** | [S] R16, R17 |
| §206 growth 2024→2026 | 770 / 583 = +32% in two years (post-Brexit UK lawyers moving to §206 is the likely driver [A]) | [D] |
| RAK Frankfurt am Main | 20,362 members at 31 Dec 2024 (20,179 a year earlier): 15,617 individually admitted RAe, 738 Syndikus-only, 3,213 dual; plus **319 foreign lawyers** (EuRAG + §§206/207) in 2024 (302 in 2023) | [S] R17 |
| Frankfurt scope | The chamber covers the OLG Frankfurt district (Hesse), not the city alone | [A] general knowledge |

#### 2.2 Foreign lawyers

| Route | Who | Scope | Process / cost / time | Tag |
|---|---|---|---|---|
| **§206 BRAO** (WTO lawyers) | Members of a profession listed in the §206 implementing regulation, from a WTO state (also Kosovo, Serbia); UK "Advocate, Barrister, Solicitor" listed; US professions listed [A] | Legal services in **home-state law and public international law** only; no German law; title of home state, "Mitglied der Rechtsanwaltskammer"; must establish in Germany; annual home-authority certificate; PII covering home and international law | Application in German to local chamber; admission fee **€250-500**, annual dues ≈ **€200-300**; no fixed processing time | [S] R20 |
| EuRAG §2 (niedergelassener europäischer Rechtsanwalt) | EU/EEA/Swiss lawyers under home title | Same activities as a German RA incl. German law (Directive 98/5) | Chamber registration | [S] R30 (directive), R19 |
| EuRAG §§11-15 integration | European lawyer with **≥3 years' effective and regular activity in German law (incl. EU law)** in Germany | Full admission as Rechtsanwalt, no aptitude test | Chamber decides | [S] R21 |
| EuRAG §16 Eignungsprüfung | EU-qualified lawyers | Full admission | 2 written papers (5 h each: civil law + one elective) and oral (15-min case presentation + ~45-min exam incl. professional rules); written papers **once a year in August**, oral 4 months later; **2 repeats** allowed; German language | [S] R21 |
| Eignungsprüfung time | August sitting → oral ≈ December → admission early following year: **≈ 5-12 months** depending on application timing | [D] from R21 |
| US lawyer to full RA | No direct route: §206 only, or the German state exams | [A] (R20 scope + general knowledge) |

#### 2.3 Firm structures and ownership

| Date | Rule | Tag |
|---|---|---|
| pre-2013 | GbR (Sozietät, unlimited liability), PartG (Partnerschaftsgesellschaft, since 1995), Rechtsanwalts-GmbH (statutory since 1999); partners limited to "sozietätsfähige" professions (lawyers, patent attorneys, tax advisers, auditors, and WTO/EU lawyers); RA-GmbH needed a lawyer majority | [A] general knowledge; joint practice of WTO, EU and German lawyers under §59a [S] R19 |
| 15/19 Jul 2013 | **PartG mbB** introduced (BGBl. I 2013, 2386): liability for professional errors limited to partnership assets with mandatory insurance | [S] date of law R23; in force 19 Jul 2013 [A] N4 |
| Tax | PartG mbB is transparent for income tax (§18(4), §15(1) no. 2 EStG); limited liability alone does not make it liable to **Gewerbesteuer**; but any commercial activity or a non-professional partner can taint the whole firm | [S] R23 |
| GmbH tax | RA-GmbH pays corporate tax and trade tax as a corporation | [A] general knowledge |
| 2020 analysis | UK LLPs with seat outside EU/EEA could no longer provide legal services in Germany after Brexit; LLPs seated in Germany risked becoming GbR (unlimited liability) | [S] R19 |
| **1 Aug 2022** | BRAO reform (law of 7 Jul 2021, BGBl. I 2363): "Berufsausübungsgesellschaften" regardless of legal form (incl. international partnerships); most need chamber **Zulassung**, except unlimited-liability partnerships of lawyers/listed professions; existing firms had to apply by **1 Nov 2022**; own firm-level PII (§59n); foreign BAG admission under **§207a** | [S] R22 |
| 1 Aug 2022 | §59c: partners may be members of any free profession (§1(2) PartGG); management/supervisory organ members must come from the core sozietätsfähige professions; pure capital investors still excluded | [A] N5 |
| 1 Jan 2026 | Non-lawyer management/supervisory members of BAGs are now counted as chamber members (§60(2) no. 3 BRAO) | [S] R16 |
| 1 Jan 2024 | MoPeG (partnership-law modernisation) in force, relevant to GbR-based firms | [A] N5 |

### 3. Belgium (Brussels)

| Fact | Value | Tag |
|---|---|---|
| Bar split | Brussels bar split in **1984** into the French-language Ordre and the Dutch-language Orde | [S] R26 |
| French-language bar (1 Jul 2026) | 3,657 lawyers on the roll + 937 trainees; **531 members of other EU bars, 136 of non-EU bars** | [S] R26 |
| Dutch-language bar (May 2016) | ≈3,000 members; ≈175 European lawyers; ≈40 non-EU lawyers | [S] R24 |
| Combined foreign lawyers (rough) | French-bar 2026 (667) + Dutch-bar 2016 (215) ≈ 880 (mixed years) | [D] |

**The lists (correction to the brief: the EU list is "E", the non-EU list is "B").**

| List | Who | May do | Cost | Tag |
|---|---|---|---|---|
| **E-list / EU-list** (liste des avocats européens) | EU lawyers under home title (98/5) | Same activities as Belgian avocats: advice on home, EU, international **and Belgian** law; may plead in Belgian courts **in conjunction with** a Tableau lawyer, who introduces them to the court; not the Cour de cassation | NOAB: registration €300; annual dues €1,750 (2016) incl. collective PII; must stay registered at home bar | [S] R24, R25 |
| E-list → Tableau | After **3 years' practice of Belgian law incl. EU law** in Belgium, or aptitude test | Title avocat/advocaat | Oath before admission | [S] R24 |
| **B-list** (associated members) | Lawyers of non-EU bars, regularly registered at home, trainee duties met, immigration status OK, equivalent PII | **Advice on any law incl. Belgian and EU law**; may **not plead** before Belgian courts, the Conseil d'État or the aliens litigation council; may practise with foreign, EU and Tableau lawyers | NOAB: registration €300; annual dues €1,325 (2016); 2024 B-list figure €2,100 [A] N6 | [S] R24, R25 |
| ABA agreement | Brussels bars (both Orders) and the American Bar Association, **6 Aug 1994**: a US lawyer must register on the B-list within 6 months of establishing; rules on cooperation and Belgian-law matters | [S] R24 |
| Non-EU to Tableau | Belgian university equivalence of the law degree + nationality derogation (Royal Decree 24 Aug 1970) → trainee list → Tableau (3-year traineeship) | [S] R24 |

**Firm structures and ownership (Flemish code; French-speaking code not checked).**

| Date | Rule | Tag |
|---|---|---|
| to 2019 | Firms are "associations" (transfer of practice, profit-sharing), "groupings" (cost sharing) or networks; may use any Belgian or foreign legal entity | [S] R27 |
| any time | Management bodies only of lawyers working in the association; a member who stops being a lawyer must resign and transfer shares | [S] R27 art. 172.5 |
| 13 Sep 2019 | Flemish lawyers may join alliances incorporated **outside** the Flemish jurisdiction whose shares are also held by non-lawyers (art. 171.5) | [S] R27 |
| current | **Multidisciplinary associations banned** in Flanders (art. 178.1, reviewed every 2 years); multidisciplinary cost-sharing groupings allowed with the bâtonnier's approval | [S] R27 |
| 1 May 2019 / 1 Jan 2020 | New Code of Companies and Associations (BV/SRL etc.) applies to new / existing companies | [A] (search snippets) |
| ownership | Belgium does not allow non-lawyer capital in law firms | [A] N7 |

**EU courts and the Commission.**
- Art. 19 CJEU Statute: a party's representative must be a lawyer **authorised to practise before a court of a Member State or EEA state** [S] R28. No Belgian admission is needed to appear before the CJEU/General Court; advising and appearing before the Commission in competition cases is not a reserved activity [A] general knowledge.
- UK-only lawyers lost this from **1 Jan 2021**; the General Court dismissed or refused UK-represented filings (*Daimler v EUIPO*, filed Jul 2021; *Natixis v Commission*, order 7 Sep 2021) [S] R28.
- Withdrawal Agreement Art. 91: UK lawyers keep acting in cases where they represented a party before 31 Dec 2020 (all stages, incl. appeals), and in Art. 87/95(3) and Art. 90 cases, treated as Member State lawyers [S] R29.
- Game consequence: an EU-competition practice in Brussels needs **EU/EEA-qualified** lawyers (e.g. Irish-roll or Belgian/French/German-qualified) from 2021 [D] from R28/R29.

### 4. EU directives

| Directive | Date | Core rule | Tag |
|---|---|---|---|
| 77/249/EEC (Services) | 22 Mar 1977 | Temporary cross-border services by lawyers under home title; court work can require working with a local lawyer | Date and title [S] R31; content [A] (article text not shown) |
| 98/5/EC (Establishment) | 16 Feb 1998; transpose by **14 Mar 2000** | Permanent practice under home title after registering with host authority (Arts 2-3); same activities as host lawyers incl. **host-state law**, subject to host procedural rules; host may require court work "in conjunction with" a local lawyer and may set rules for supreme courts (Art. 5); after **≥3 years' effective and regular** practice of host-state law (incl. EU law), admission without aptitude test (Art. 10); joint practice (Art. 11) | [S] R30 |
| 2005/36/EC (Qualifications) | 7 Sep 2005 | Host can impose adaptation period (≤3 yrs) or aptitude test; for professions needing precise knowledge of national law (lawyers) the host chooses which; test available within 6 months of the decision (Art. 14) | [S] R32 |
| Earlier 89/48/EEC | — | General diplomas directive; Art. 10 of 98/5 exempts 3-year practitioners from its test | [S] R30 |

### 5. Brexit and the Irish roll

#### 5.1 Dates

| Date | Event | Tag |
|---|---|---|
| 23 Jun 2016 | Referendum vote to leave | [S] R33 |
| 29 Mar 2017 | Article 50 notification | [S] R33 |
| 30 Jan 2020 | Withdrawal Agreement ratification completed | [S] R33 |
| 1 Feb 2020 (CET; 23:00 GMT 31 Jan 2020) | UK leaves; transition starts | [S] R33 |
| 24 Dec 2020 | TCA agreed | [S] R33 |
| 1 Jan 2021 | Transition ends; TCA applies; UK solicitors lose 98/5 rights and Art. 19 CJEU audience | [S] R33, R28 |

#### 5.2 What each bar did

| Bar | Handling | Tag |
|---|---|---|
| Paris / France | TCA lets solicitors and barristers obtain **foreign legal consultant** status; existing rights of UK lawyers and UK-law firms already established preserved; 64 non-EU consultants on special lists by 2024 | [S] R15, R10 |
| Germany | From 1 Jan 2021 UK lawyers fall under **§206 BRAO** (UK professions listed); EuRAG membership did not lapse automatically (needed revocation); UK lawyers already admitted as German RAe (integrated under §4 BRAO) keep it (Bestandsschutz), but only in Germany; fly-in services ended; post-Brexit UK lawyers limited to UK and international law, not German or EU law | [S] R19 (pre-Brexit analysis), R20; [A] that the expected law changes were made (search snippet) |
| Brussels | UK lawyers move from E-list to B-list (lose Belgian-court pleading, keep advice) | [A] — inferred from list rules R24; no bar notice opened |
| EU courts | No audience for UK-only lawyers except WA Art. 91 cases | [S] R28, R29 |
| Firms | EU offices of UK firms needed EU-qualified partners (Irish roll, local titles) | [A] general knowledge; consistent with R1 firm table |

#### 5.3 The Irish roll surge (Law Society of Ireland figures)

| Year | All admissions | E&W solicitors | NI | Scots | Tag |
|---|---|---|---|---|---|
| 2015 | 359 | 70 | 30 | — | [S] R1 |
| 2016 | 1,406 | 806 | 27 | 0 | [S] R1 |
| 2017 | 1,050 | 547 | 29 | 0 | [S] R1 |
| 2018 | 1,229 | 690 | 43 | 4 | [S] R1 |
| 2019 | 2,381 | **1,836** | 61 | 4 | [S] R1 |
| 2020 | 906 | 443 (+1 via 2003 Establishment Regs) | 33 | 1 | [S] R1 |
| 2021 | 876 | 278 (≈32%) | — | — | [A] N1 |
| 2022 | 515 | 134 | — | — | [A] N1 |
| 2023 | — | 158 | — | — | [A] N1 |

- Baseline: ≈50 E&W per year up to 2015 [S] R2. E&W 2016-2020 total **4,322**, plus 155 pending at end-2020 [S] R1. As of 25 Apr 2019, 2,772 E&W since 1 Jan 2016 = "over 14%" of a 19,688 roll; ≈700 pending [S] R2. Roll passed 20,000 names in Oct 2019 [S] R7. Law.com (Sep 2016): 457 E&W admitted in 2016 to date, 150 pending [S] R34.
- E&W share of all 2019 admissions: 1,836 / 2,381 = **77%** [D]. Peak-year multiple vs baseline: 1,836 / 50 ≈ ×37 [D].
- **Practising certificates:** total PCs 10,972 (end 2018) → 11,959 (end 2019, +987, +9%) [S] R3; 11,854 active at end 2020 [S] R1. Of solicitors admitted under the 2017 Regulations, **773 took PCs in 2020** [S] R1. Share: 773 / 4,322 ≈ 18% of 2016-20 E&W admittees [D] (approximate: the 773 includes NI/EU lawyers).
- **Firm level, names on the roll (as of 31 Dec 2020, "Top 20 Brexit transfer firms")** [S] R1: Linklaters 373; Allen & Overy 299; Eversheds Sutherland (Irish firm) 167; Freshfields 167; Latham & Watkins 164; Slaughter and May 154; DLA Piper 95 (Irish office Sep 2018); White & Case 88; Dentons 82 (Irish office Jul 2020); Herbert Smith Freehills 64; Hogan Lovells 58 (Irish office Jan 2021); Clifford Chance 57; Pinsent Masons 47 (Irish office Sep 2018); Baker McKenzie 46; Norton Rose Fulbright 45; Google UK 40; Bird & Bird 40; Bristows 38; Skadden 34; BNP Paribas 34.
- **Firm level, Irish PCs held (31 Dec 2019)** [S] R3: Allen & Overy 206 (7th largest PC holder in Ireland, **no Irish office**); Freshfields 101 (+23).
- **Procedure:** E&W solicitors apply for a **Certificate of Admission** (completed by the SRA; must reach the Law Society within 3 months of issue), then the roll, then a PC; **no QLTT** [S] R6, R4; hard-copy application [A] (snippet). Since 1 Jan 2021 the route rests on SI 741/2020 (s.44 Solicitors Act 1954) and a Mar 2021 bilateral agreement with the SRA [S] R4.
- **Fees (2020):** Roll fee **€300**; PC €2,120 (<3 yrs qualified) / €2,420 (>3 yrs) [S] R1. Gazette: PC processing fee €350 + registration ≈€2,300 for <3 yrs [S] R4. Year-1 cost to be admitted and practising: €300 + €2,120 = **€2,420** (junior) or €2,720 (senior) [D]; admitted only (no PC): €300 [D].
- **Time to admission:** not found.
- **The establishment rule:** review announced **13 Nov 2020**; from **1 Jan 2021** (SI 655/2020) a PC "entitles a solicitor to practise only in Ireland, and from an establishment in Ireland"; solicitors abroad no longer get PCs, must show (intended) practice from a physical Irish establishment and hold PII; earlier PCs had been issued with a letter saying they could not be used in Ireland without PII. Solicitors registering as REL elsewhere get a certificate of enrolment instead [S] R5, R4. The Society budgeted for fewer outside-jurisdiction PCs from 2020 [S] R3.
- Game reading: Irish-roll names with a PC + Irish office = EU-qualified lawyers usable as REL in Paris/Frankfurt/Brussels; roll names without an Irish establishment from 2021 cannot hold an Irish PC [D] from R4, R5.

### 6. Ownership by bar (data rows)

| bar | from_ym | rule | note | Tag |
|---|---|---|---|---|
| fr | 1992-01 | lawyers_only | single profession; SEL majority held by practising avocats, balance only other legal professionals | [S] R14 (profession); [A] N2 (capital) |
| fr | 2016-04 | limited_non_lawyer | SPE with other regulated professions (e.g. experts-comptables); no outside investors | [A] N3 |
| fr | 2024-09 | limited_non_lawyer | ordonnance 2023-77 recasts SEL/SPE/SPFPL; no ABS | [S] R12 |
| de | 2005-01 | limited_non_lawyer | partners only from sozietätsfähige professions (patent attorneys, tax advisers, auditors) | [A] general knowledge |
| de | 2022-08 | limited_non_lawyer | any free profession may be a partner; investors excluded; BAG admission | [S] R22; [A] N5 |
| be | 2005-01 | lawyers_only | no non-lawyer capital; MDP associations banned (Flanders) | [A] N7; [S] R27 (MDP ban, current) |
| be | 2019-09 | lawyers_only | Flemish lawyers may join foreign-incorporated alliances that have non-lawyer shareholders | [S] R27 |
| ie | 2005-01 | lawyers_only | solicitors' partnerships | [A] general knowledge |
| ie | 2019-11 | lawyers_only | LLPs for solicitors under the Legal Services Regulation Act 2015; legal partnerships / MDPs not commenced | [A] general knowledge (month uncertain) |

### 7. Closing table — presence types and admission routes for a US firm

| bar | Presence types | Local-law work by foreign-qualified | US lawyer route | UK solicitor before 1 Jan 2021 | UK solicitor from 1 Jan 2021 | Cost | Months to admission |
|---|---|---|---|---|---|---|---|
| **fr** (Paris) | full_practice via avocat partners (SEL/AARPI branch of US firm); foreign legal consultant list (advice only) | Avocats only (full); 98/5 EU lawyers may advise on French law; special-list consultants home/international law only | **Art. 100 exam** (reciprocity; 2 written + 2 oral, ≥10/20) | 98/5 home-title registration, no exam; French title after 3 yrs (or Art. 99 exam) | Foreign legal consultant (TCA); existing registrants' rights preserved; or Art. 100 / Irish roll | CNB review free; exam fee not found; Paris bar dues not found | Art. 100 ≈ 6-9 [D]; 98/5 ≈ 1-3 [A] |
| **de** (Frankfurt) | full_practice via German RAe in a PartG mbB / GmbH / admitted foreign BAG (§207a, from 2022-08); §206 licence (home + international law) | §206 lawyers: **no German or EU law**; EuRAG lawyers may advise on German law | §206 only, or German state exams (no exam route for US lawyers) | EuRAG home title; RA after 3 yrs German-law practice or Eignungsprüfung | §206 (UK and international law only); integrated RAe keep title | §206: €250-500 admission + €200-300/yr; Eignungsprüfung fee not found | §206 ≈ 1-3 [A]; Eignungsprüfung ≈ 5-12 [D] |
| **be** (Brussels) | full_practice via Tableau avocats; **B-list** (US lawyers must register within 6 months, ABA agreement 1994); E-list for EU lawyers | B-list: advice on any law incl. Belgian and EU, **no pleading**; E-list: all, pleading with Tableau lawyer | B-list (registration €300, dues €1,325 in 2016); Tableau needs Belgian degree equivalence + traineeship | E-list (home title); Tableau after 3 yrs | B-list [A]; no CJEU audience except WA Art. 91 | E-list €300 + €1,750/yr (2016); B-list €300 + €1,325/yr (2016), ≈€2,100 (2024) [A] | B-list/E-list ≈ 1-2 [A]; Tableau via 3-yr route ≥ 36 |
| **ie** (Irish roll) | Roll + PC; from 2021 PC needs an **Irish establishment** + PII | Irish-qualified: full; gives EU-lawyer status for REL in fr/de/be | QLTT route (US: eligible categories; Section 52 = California, New York, Pennsylvania, NSW, NZ) — 15 admitted in 2020 | Certificate of Admission, no QLTT (2016-2020 surge: 4,322) | Same route kept (SI 741/2020, SRA agreement Mar 2021), but PC only with an Irish office | Roll €300; PC €2,120-2,420/yr (2020) | not found (weeks); [A] 2-4 |

Tags for table 7: route descriptions and costs follow the [S] rows in sections 1-5; month figures are tagged in the cell. "Section 52" list [S] R1; QLTT eligibility for US lawyers in general [A].

### Gaps

1. Art. 100 exam fee, sessions per year, attempt limit and pass rates (CNB publishes none); Paris bar registration fees and annual dues.
2. Paris bar headcount for 2005 exactly (interpolated ≈17,700) and Paris-specific foreign-lawyer counts before 2024.
3. Exact French SEL/SPE capital-holding thresholds after the 2023-77 ordinance (Légifrance was blocked; capital rules are [A]).
4. French tax treatment by structure (transparent SCP/AARPI vs IS for SEL) not confirmed in an opened source.
5. Text of §59c BRAO after 2022 (partner circle, management majority) not opened; pre-2022 RA-GmbH lawyer-majority rule is [A].
6. Eignungsprüfung fee; §206 processing time; any §206 count for Frankfurt alone (319 is EuRAG + §206 combined).
7. Belgian ownership rule (French-speaking Order's code not checked); current Brussels list fees from the French-speaking Order; whether UK lawyers were moved to the B-list by a dated bar decision.
8. Irish roll processing time in weeks and the Certificate of Admission fee; 2021-2023 E&W numbers are snippet-only [A]; PCs held by E&W solicitors per year beyond 2020's 773.
9. Ireland LLP commencement month and status of legal partnerships / MDPs.
10. Scheduled changes 2026-2034: none found for fr/de/be/ie beyond the CNB Oct 2025 proposal on Art. 100 ethics marking (unconfirmed) and the OVB's 2-yearly MDP review.

---

## Part B: Continental markets: Paris, Frankfurt and Brussels (2005-2025)

Partner Track research dossier. All figures are tagged. **[S]** = seen in a source opened this session (key below). **[D]** = derived from [S] figures, with the arithmetic shown. **[A]** = assumed, with the basis given. Search-engine snippets that were not opened count as [A] and are marked "snippet". The dossier names firms only, never individuals.

**Conventions.**
- EUR/USD 2005 = **1.2441** (Fed H.10, given in the brief).
- For later years, EUR/USD is **1.18 (2021), 1.11 (2016) and 1.08 (2023–25)** [A: approximate annual averages from general knowledge].
- "×NY" is a multiplier against New York. "bp" = basis points of NY, so 10,000 bp = 1.00×.
- The NY large-firm market is taken as **$14bn in FY2005** [A: the game's own estimate in `docs/research/v1-market.md` §3 (range $11–17bn), which is itself D/A]. London = 0.60×NY = $8.4bn in the game.

### Source key

| Key | Source (opened this session) |
|---|---|
| M1 | Ministère de la Justice (DACS), *Statistique sur la profession d'avocat – situation au 1er janvier 2024* (PDF, 155 pp.). https://www.justice.gouv.fr/sites/default/files/2026-06/statistique_profession_avocat_2024.pdf |
| M2 | BRAK, *Mitgliederstatistik zum 01.01.2024* (PDF). https://brak.de/fileadmin/04_fuer_journalisten/statistiken/2024/2024-01-01-Mitgliederstatistik.pdf |
| M3 | LTO, "Juve veröffentlicht Umsatzzahlen: Die 100 stärksten Sozietäten Deutschlands" (24 Sep 2015, FY2014/15). https://www.lto.de/recht/kanzleien-unternehmen/k/umsatz-zahlen-wirtschaftskanzleien-juve-milliarden-umsatzzahlen |
| M4 | LTO, "Erneuter Anstieg bei Umsatz und UBT … 2024/2025" (JUVE FY2024/25). https://www.lto.de/recht/kanzleien-unternehmen/k/wirtschaftskanzleien-deutschland-anstieg-umsatz-ubt-2024-2025 |
| M5 | e-fellows.net, "11 Milliarden Euro Umsatz: Deutschlands Spitzenjuristen steigern ihre Produktivität" (JUVE FY2025/26). https://www.e-fellows.net/branchen-und-berufe/kanzlei-und-justiz/deutschlands-spitzenjuristen-steigern-produktivitaet |
| M6 | Soldan Institut, "Stundensätze deutscher Rechtsanwälte", *AnwBl* 7/2006, p. 473 (PDF). https://soldaninstitut.de/wp-content/uploads/2021/01/AnwBl07-06.pdf |
| M7 | Soldan Institut, "Strukturwandel der Anwaltschaft", *AnwBl* 8+9/2008, p. 623 (PDF). https://soldaninstitut.de/wp-content/uploads/2021/01/AnwBl._89-08.pdf |
| M8 | LTO (Aug 2013), "Anwaltsmarkt: Kanzlei-Umsatz, Großkanzlei, Einzelunternehmen" (Destatis turnover-tax statistics, 2011). https://www.lto.de/karriere/im-job/stories/detail/anwaltsmarkt-kanzlei-umsatz-grosskanzlei-einzelunternehmen |
| M9 | Insee, *Les entreprises en France*, 2013 edition, dossier "Les professions libérales réglementées" (Ésane 2010). https://insee.fr/fr/statistiques/fichier/1374299/ENTFRA13d_D3_professions_r%C3%A9glement%C3%A9es.pdf |
| M10 | Décideurs Juridiques, "Les 150 : le classement par chiffre d'affaires" (2024 edition). https://www.decideurs-juridiques.com/decideurs-100/62028-les-150-le-classement-par-chiffre-d-affaires.html |
| M11 | Le Monde du Droit (5 Jul 2021), "L'activité des professions juridiques représente 44,3 milliards d'euros de chiffre d'affaires". https://www.lemondedudroit.fr/publications/248-etudes-et-documents/76470-activite-professions-juridiques-represente-44-3-milliards-euros-chiffre-affaires-france.html |
| M12 | CBS Netherlands, table 71454ENG, "Investment climate; office rents international comparison, 2001–2013" (occupancy cost, USD/m²/yr). https://www.cbs.nl/en-gb/figures/detail/71454eng |
| M13 | Cushman & Wakefield, *Office Space Across the World 2008* (end-2007 data, PDF). https://media.hotnews.ro/media_server1/document-2008-02-13-2348053-0-raportul-office-space-across-the-world-2008.pdf |
| M14 | BNP Paribas Real Estate, *Q4 2025 Review – Office Europe* (PDF). https://www.realestate.bnpparibas.com/media/com/2026-02/2025_Q4_Review_Office_Europe.pdf |
| M15 | Law.com International (4 Oct 2006), "Milbank sets standard in Germany as newly-qualified rates hit €100k" (teaser). https://law.com/international-edition/2006/10/04/milbank-sets-standard-in-germany-as-newly-qualified-rates-hit-e100k |
| M16 | LTO (30 Nov 2016), "Milbank Tweed Hadley & McCloy: 140.000 Euro für Berufsanfänger". https://www.lto.de/recht/kanzleien-unternehmen/k/milbank-tweed-hadley-mccloy-associate-einstiegsgehalt |
| M17 | TalentRocket, "Einstiegsgehalt: Das verdient ein Jurist aktuell in Großkanzleien in Deutschland" (data as of April 2026). https://www.talentrocket.de/karrieremagazin/details/einstiegs-gehalt-das-verdient-ein-jurist-aktuell-in-grosskanzlei-in-deutschland |
| M18 | Simonnet Avocat, "Combien coûte un avocat ?" (2026; cites CA Paris, 19 Nov 2024, n° 24/00205). https://www.simonnetavocat.fr/combien-coute-un-avocat/ |
| M19 | Swim.legal, "Classement des meilleurs cabinets d'avocats d'affaires en France (2025-2026)" (commercial blog). https://www.swim.legal/blog/classement-avocat-affaires-france-2025 |
| M20 | Barreau de Bruxelles (French-speaking Order), "Le barreau de Bruxelles" (figures at 1 Jul 2026). https://barreaubruxelles.be/en/le-barreau-de-bruxelles |
| M21 | Tax Foundation, "OECD Corporate Income Tax Rates, 1981–2013". https://taxfoundation.org/oecd-corporate-income-tax-rates-1981-2013/ |
| M22 | Tax Foundation, "Corporate Tax Rates in Europe, 2024". https://taxfoundation.org/data/all/eu/corporate-tax-rates-europe-2024/ |
| M23 | Law.com/Legal Week (21 Sep 2005), "US firms outperforming UK rivals in Paris" (teaser). https://law.com/international-edition/2005/09/21/us-firms-outperforming-uk-rivals-in-paris |
| M24 | Yahoo/Reuters (2 Mar 2024), "Court says EU must pay a fraction of legal fees sought by Qualcomm". https://sg.news.yahoo.com/court-says-eu-must-pay-161207500.html |
| M25 | ROSE & PARTNER blog, "Stundensätze im Wirtschaftsrecht" (10 Dec 2015, citing JUVE). https://www.rosepartner.de/blog/stundensaetze-im-wirtschaftsrecht.html |
| G1 | The game's own research: `docs/research/v1-market.md` (NY $14bn, Am Law 100 FY2005 $51.2bn, $730k per lawyer) and `docs/research/london-and-us-cities.md` (NY partner rates 2012 $755.68, 2021 median $955, 2023 $975; Midtown Class A asking rent Q4 2005 $60.17/sf). These are cited as the game's baseline, not re-verified. |

---

### 1. Legal market size

#### 1.1 Whole legal-services market (all lawyers)

| Country | Figure | Year | Tag |
|---|---|---|---|
| Germany, net turnover of the legal-advice market (Destatis turnover-tax statistics) | **€18.988bn** (+4.0% y/y) | 2011 | [S] M8 |
| — of which firms with turnover above €250k (11,734 firms, 23.2% of firms) | €15.365bn (81%) | 2011 | [S] M8 |
| Germany, same basis | ≈€17.6bn | 2007 | [A] snippet of a Destatis-based article, not opened |
| Germany, 2005 | ≈€16.5bn | 2005 | [A] backcast from 2007 at ≈3%/yr. M7 [S] reports a "slight market recovery" in 2005–06 |
| France, "activités juridiques" (Ésane): 52,600 firms × average turnover €374k | **≈€19.7bn** | 2010 | [D] M9 |
| — "autres juristes" (essentially avocats, excluding notaries): 47,900 × €289k | **≈€13.8bn** | 2010 | [D] M9 |
| — volume growth of "autres juristes" | +6.4%/yr | 1995–2010 | [S] M9 |
| France, avocats | ≈€11bn (">€10bn"; 69% from businesses, 27% from individuals, 4% from administrations) | 2005 | [A] snippet. Consistent with M9: €13.8bn ÷ 1.064^5 ≈ €10.1bn real |
| France, avocats | **€16.8bn** (notaries €12.3bn; in-house €3.2bn) | c. 2018–19 | [S] M11 (year not stated; the article compares with 2018 GDP) |
| Belgium | not found | — | — |
| Netherlands | not found (no direct figure opened) | — | — |

#### 1.2 Large-firm / business-law segment

**Germany: the JUVE revenue rankings** (German revenue of firms active in Germany, including US and UK firms' German offices)

| Fiscal year | Universe | Revenue | Lawyers | Revenue per lawyer | Tag |
|---|---|---|---|---|---|
| 2006/07 | Top 50 | not found | **6,360** | — | [S] M7 (citing JUVE Rechtsmarkt 10/2007) |
| 2005/06 | Top 50 | **≈€2.7bn** (range €2.3–3.1bn) | ≈6,300 | ≈€420k [A] | [D/A] 6,360 × €0.42m. The per-lawyer figure is backcast from 2014/15's top-100 €481k and top-10 €612k |
| 2013/14 | Top 50 | ≈€4.1bn | — | — | [S] M3 (a correction note dates this figure to 2013/14) |
| 2014/15 | Top 100 | **€5.2bn** | 10,800 | €481k [D] | [S] M3 |
| 2014/15 | Top 10 | ≈€1.95bn | — | €612k | [S] M3 |
| 2024/25 | Top 100 | **€10.4bn** (+8.1%) | +2.7% | €663k | [S] M4 |
| 2025/26 | Top 100 | **>€11bn** (+5.4%) | 16,727.5 FTE | €712k | [S] M5 |
| 2025/26 | Top 10 | ≈€3.6bn | — | — | [S] M5 |

Largest firms by German revenue:
- **FY2024/25** [S, M4]: Freshfields €573.3m; CMS Hasche Sigle €425.9m; Hengeler Mueller €381m; Hogan Lovells €360m; Noerr €330.4m; Gleiss Lutz €288.8m; Linklaters €280m; Latham €252m; Luther €249.3m.
- **FY2025/26** [S, M5]: Freshfields €597.4m; CMS €445m; Hengeler €409m; Kirkland €122.5m (+55%).
- 18 firms reach ≥€1m per lawyer, nearly all of them US firms, plus Hengeler and Linklaters [S, M5].

**France: the Décideurs 150 ranking** (French revenue)

| Year | Revenue | Lawyers | Tag |
|---|---|---|---|
| 2023 | €5.6bn | — | [S] M10 |
| 2024 | **€5.9bn** | ≈13,249 (sum of 149 rows) | [S] M10 / [D] |
| 2024 revenue per lawyer | ≈€445k | | [D] 5.9bn ÷ 13,249 |

The 2024 top 10 includes accounting-network firms: Fidal €284m; EY Avocats €248m; Bredin Prat €220m (€991k per lawyer); Gide €210m (€574k); CMS FL €200m; Deloitte Avocats €198m; Hogan Lovells €166m (€870k); A&O Shearman €155m (€824k); Clifford Chance €148m (€684k); KPMG Avocats €148m [S, M10].
- About 12,000 business lawyers in Paris; the top 5 Paris offices of international firms exceed €1.5bn combined [S, M19 (commercial blog; estimates)].
- 2005: US firms' Paris partners billed almost €600k more per partner than UK firms' Paris partners [S, M23]. The levels themselves were €2.22m vs €1.65m [A, snippet].
- No 2005 French ranking total was found.

#### 1.3 City large-firm markets as multiples of New York

| City | 2005 estimate | Arithmetic | ×NY 2005 | Tag |
|---|---|---|---|---|
| New York | $14.0bn | game baseline | 1.00 | [A] G1 |
| London | $8.4bn | game | 0.60 | game |
| **Paris** | **≈€2.0bn ≈ $2.5bn** (range €1.3–2.8bn) | Route A: France's large-firm share of €11bn avocats turnover at ≈30% [A; 2024 Décideurs €5.9bn ÷ ≈€17–18bn avocats ≈ 33%] = €3.3bn, × 85% Paris [A] = €2.8bn. Route B: France/Germany ratio 2024 = 5.9 ÷ 10.4 = 0.57 [D], × German 2005 top-100 ≈€2.7bn = €1.5bn, × 85% = €1.3bn. Central = midpoint ≈ €2.0bn × 1.2441 | **0.18** (range 0.12–0.25) | [D/A] |
| **Germany (all hubs)** | ≈€2.7bn ≈ $3.4bn | §1.2 | 0.24 | [D/A] |
| **Frankfurt** | **≈€0.95bn ≈ $1.2bn** | €2.7bn × 35% Frankfurt share [A: Frankfurt is the main hub for finance and capital markets, and the US and UK firms' German head offices concentrate there; Munich ≈25%, Düsseldorf ≈20%, Hamburg ≈10%, Berlin and others ≈10% (all [A])] | **0.085** (range 0.06–0.11) | [D/A] |
| **Brussels** | **≈€0.5bn ≈ $0.6bn** | [A]: about 8,300 Brussels bar members (§5), of whom roughly 1,000–1,500 work in business or EU firms, at ≈€400k per lawyer | **0.045** (range 0.03–0.06) | [A] |
| Amsterdam (context) | not found | — | ≈0.07 [A] | [A] |

**Growth to 2025.**
- German large-firm revenue (top 100) grew from ≈€3.2bn (2005/06, top 100 [A: top-50 €2.7bn plus ≈€0.5bn for places 51–100, by analogy with M3]) to €10.4bn (2024/25) [S]. That is ≈3.25× in EUR, or about ≈2.8× in USD (FX 1.24 → 1.08).
- The Am Law 100 grew from $51.2bn (FY2005) [G1] to about $160bn+ (FY2024) [A]: ≈3.1×.
- The ×NY multipliers are therefore roughly stable, 2005 → 2025 [D/A]. Suggested path:

| Year | Paris ×NY | Frankfurt ×NY | Brussels ×NY | Basis |
|---|---|---|---|---|
| 2005 | 0.18 | 0.085 | 0.045 | above |
| 2009 | 0.17 | 0.08 | 0.045 | [A]: the 2009 dip hit NY capital markets as hard as Europe; Brussels is counter-cyclical (competition, state aid) |
| 2015 | 0.16 | 0.08 | 0.045 | [D/A]: Germany top 100 €5.2bn (2014/15) ≈ 1.6× 2005 in EUR, while EUR/USD fell to ≈1.11 |
| 2025 | 0.17 | 0.085 | 0.05 | [D/A]: Germany ≈3.25× in EUR; France €5.9bn (2024) |

#### 1.4 Practice mix by city (1.0 = an even/typical mix; all [A] unless noted)

Basis:
- Brussels hosts the European Commission (DG COMP) and the EU courts' audience. The ICC International Court of Arbitration sits in Paris. The ECB, Deutsche Börse and Germany's largest banks are in Frankfurt. All three are general knowledge, so [A].
- M18/M19 [S] confirm the M&A, arbitration and litigation emphasis of Paris business firms.

| Practice | Paris | Frankfurt | Brussels |
|---|---|---|---|
| M&A | 1.3 | 1.2 | 0.4 |
| Private equity | 1.2 | 1.1 | 0.2 |
| Banking/finance | 1.0 | **1.7** | 0.3 |
| Capital markets | 0.9 | **1.6** | 0.2 |
| Restructuring | 1.0 | 1.0 | 0.3 |
| Litigation | 1.0 | 0.8 | 0.6 |
| Int'l arbitration | **1.8** (ICC seat) | 0.8 | 0.6 |
| Competition/antitrust | 1.0 | 0.9 | **4.0** |
| Regulatory (EU/public) | 0.8 | 1.0 (BaFin is in Bonn and Frankfurt) | **3.5** |
| Tax | 1.1 | 1.0 | 0.6 |
| Real estate | 1.0 | 1.2 | 0.4 |
| Employment | 0.9 | 0.9 | 0.5 |
| IP | 0.9 | 0.7 (Düsseldorf and Munich lead patents) | 0.6 |
| Energy | 1.0 | 0.9 | 1.2 (EU energy and state aid) |

Brussels row sum ≈ 13.4 vs 14 for an even mix. The other demand lives in the Belgian domestic market.

---

### 2. Hourly rates

| City / year | Partner | Associate | Tag |
|---|---|---|---|
| Germany, "TOP50" firms, 2002 / 2003 / 2004 (Handelsblatt client survey) | €346 / €370 / **€400** | €240 / €225 / **€265** | [S] M6 (footnote 4 gives the 2002–03 values) |
| Germany, mid-size firms in hubs (Düsseldorf, Frankfurt, Munich, Hamburg, Berlin, Stuttgart), 2005 (JUVE) | €277–306 | €200–220 | [S] M6 |
| Germany, JUVE client survey 2005 (150 replies) | €287 | €212 | [S] M6 |
| Germany, specialised commercial firms (JUVE, c. 2015) | €328 | €255 | [S] M25 (blog citing JUVE) |
| Paris, CA Paris court-validated grid of a large business firm (firm's 2021 rates) | associé €500–650 (accepted €549) | junior €250–270; mid €270–340; senior €340–390; counsel €420–450 | [S] M18 |
| Paris, international firms' partners, 2025–26 | €700–1,500 (French independents €500–900) | — | [S] M19 (blog); M18: €800–1,200+ |
| Brussels, EU General Court taxing costs in competition cases | ≈€300/h treated as "appropriate" (T-414/08 etc. orders, c. 2010–11) | — | [A] snippet, not opened. Court-taxed rates understate market rates |
| Brussels, Qualcomm costs order (2024) | €12.0m claimed; €0.79m awarded; rates "not justified" (no figure) | — | [S] M24 |
| New York | 2005 ≈$550 [A]; 2012 average $755.68; 2021 median $955; 2023 $975 | — | G1 |

**Rate-card multipliers.** The game's London is 1.0×NY.

| City | 2005 | 2025 | Arithmetic | Tag |
|---|---|---|---|---|
| Frankfurt | **0.85× (8,500 bp)** | **0.85×** | 2005: TOP50 partner €400 × 1.2441 = $498 ÷ NY ≈$550 [A] = 0.91; associate €265 = $330. Frankfurt sits above the national average, but survey rates are discounted, so 0.85. 2025: elite German partners ≈€800–1,000 [A] ≈ $860–1,080 vs NY ≈$1,000–1,100 [A] → ≈0.85 | [D/A] |
| Paris | **0.80× (8,000 bp)** | **0.85×** | 2021 validated associé €500–650 × 1.18 = $590–767 vs NY median $955 = 0.62–0.80 (a mid-tier grid). International firms' partners at €700–1,500 × 1.08 = $756–1,620 vs NY 2023 $975 → ≈0.8–1.0 (top end) | [D/A] |
| Brussels | **0.80× (8,000 bp)** for EU competition; 0.55× for Belgian domestic work | 0.80× / 0.55× | No market survey found. US and UK firms' Brussels competition partners are assumed to bill near Paris levels [A]. Belgian domestic rates resemble the German mid-size level (≈€250–350 in 2005) [A] | [A] |

---

### 3. Salaries and leverage

#### 3.1 First-year associates at top firms

| Year | Frankfurt (Berufseinsteiger) | Paris (collaborateur, 1st year) | Brussels | NY 1st-year | Tag |
|---|---|---|---|---|---|
| 2005 | German elite firms ≈€80–85k; US/UK firms ≈€85–90k | US/UK firms ≈€60–70k; French elite ≈€45–55k | US/UK firms ≈€60–70k | $125k | [A] (no 2005 source found) |
| 2006 | **Milbank €100k + bonus** ("new benchmark" in a pay war) | — | — | $145k (Apr 2006) | [S] M15; NY from G1 |
| 2016 | **Milbank €140k** (from €125k); **A&O €120k** | — | — | $180k | [S] M16 |
| 2021 | — | — | Wilson Sonsini raised Brussels juniors from €130k to the US scale (+$50k) | $202.5k [A] | [S] headline / [A] snippet for the €130k |
| 2026 (Apr) | **Skadden €180k; Kirkland €178k; CC €155k; Hengeler, Gleiss Lutz, Linklaters €150k**; average of 46 large firms **€138.5k** (range €80–180k) | anglo-saxon firms €90–110k; French firms €75–90k (Michael Page 2026, snippet); rétrocession €8–11k/month at large firms | 1-yr junior at a global firm €7.3–8.0k/month (listing snippet) | $225k | [S] M17; Paris/Brussels [A] snippet |

**As bp of NY.**

| Year | Frankfurt top (US firms) | Frankfurt German elite | Paris US/UK firms | Brussels US/UK firms | Arithmetic |
|---|---|---|---|---|---|
| 2005 | 0.88 (8,800 bp) | 0.83 | 0.56 | 0.56 | €88k / €83k / €65k × 1.2441 = $109k / $103k / $81k ÷ $125k [A inputs] |
| 2006–07 | 0.78 | 0.70 [A] | 0.55 [A] | 0.55 [A] | €100k × 1.256 [A: 2006 FX] = $126k ÷ $160k (2007 step) [D from S] |
| 2016 | 0.86 | 0.74 | 0.55 [A] | 0.60 [A] | €140k / €120k × 1.11 = $155k / $133k ÷ $180k [D] |
| 2018 | 0.80 [A] | 0.70 [A] | 0.50 [A] | 0.60 [A] | NY $190k |
| 2023–26 | **0.86** | **0.72** | **0.48** | **0.55** | €180k / €150k / €100k / €115k × 1.08 = $194k / $162k / $108k / $124k ÷ $225k [D from S; Paris/Brussels inputs A] |

Notes:
- In 2005 Paris collaborateurs were mostly self-employed (*collaborateurs libéraux*) paid by **rétrocession d'honoraires**, which is gross before their own social charges. Paris bar members: 39.1% collaborateurs and 0.6% salariés in 2024 [S, M1].
- German Berufseinsteiger are employees.

#### 3.2 Leverage (associates per partner)

| Measure | Value | Tag |
|---|---|---|
| Paris bar, collaborateurs ÷ associés | 12,787 ÷ 9,711 = **1.32** (2024); 10,109 ÷ 6,567 = 1.54 (2014) | [D] M1 |
| Paris associés grew faster than collaborateurs, 2014–24 | +47.9% vs +26.5% | [S] M1 |
| Elite Paris / Frankfurt business firms | ≈2.5–3.5 associates per partner (all partners); NY elite ≈3–4 per all partners, 5–6 per equity partner | [A] |
| German top 100 revenue per lawyer vs Am Law 100 | €481k × 1.11 = $534k (2014/15) vs Am Law 100 FY2005 $730k [G1]: German big-firm productivity ≈0.6–0.7× NY at like dates | [D/A] |
| Paris elite revenue per lawyer, 2024 | Bredin Prat €991k; Hogan Lovells €870k; A&O Shearman €824k; CC €684k; Gide €574k | [S] M10 |

---

### 4. Office rents

#### 4.1 Same-basis comparisons

**CBS (M12), January 2005, total occupancy cost (USD/m²/yr)** [S]
- Paris 1,038; Frankfurt 676; Brussels 583; NY Midtown 565; London West End 2,062; Amsterdam 481.
- August 2005: Paris 964; Frankfurt 684; Brussels 531; Midtown 578; WE 1,923.

**Cushman & Wakefield, end-2007 prime rent on a common net-internal-area basis (€/m²/yr) (M13)** [S]
- Paris CBD 964.71 (headline €820/m²/yr); London City 948.66; London WE 1,897.32; NY Midtown 732.85 ($84.98/sf).
- Frankfurt CBD 444.00 (€37.00/m²/month); Munich 430.59 (€30.50/month); Hamburg 276 (€23/month); Düsseldorf 270 (€22.50/month).
- Brussels Quartier Léopold 345.88 (headline €280/m²/yr); Amsterdam Zuidas 441.18.

**BNP Paribas RE, Q4 2025 prime rents (€/m²/yr) (M14)** [S]
- Paris (central) 1,250; London 2,091; Munich 696; Frankfurt 648 (≈€54/m²/month); Düsseldorf 552; Hamburg 456; Brussels 400; Amsterdam 590.
- These values were read off a map figure (text extraction). Treat the city–value pairing as [S] with moderate confidence.

#### 4.2 Ratios [D]

| City | 2005 vs NY Midtown (M12) | 2005 vs London WE (M12) | 2007 vs NY Midtown (M13) | 2007 vs London City (M13) | 2025 vs London (M14) |
|---|---|---|---|---|---|
| Paris | 1,038 ÷ 565 = **1.84** | 0.50 | 964.71 ÷ 732.85 = 1.32 | 1.02 | 1,250 ÷ 2,091 = 0.60 |
| Frankfurt | 1.20 | 0.33 | 0.61 | 0.47 | 0.31 |
| Brussels | 1.03 | 0.28 | 0.47 | 0.36 | 0.19 |

The 2005 CBS occupancy costs include taxes and service charges, which are high in Paris and Brussels. On rent alone, the 2007 C&W ratios are the better guide.

#### 4.3 Dollars per lawyer seat per month

Assumption: **25 m² per lawyer**, including support staff, circulation and meeting rooms [A, as briefed]. Formula: €/m²/yr × 25 ÷ 12 × FX.

| City | 2005 (CBS occupancy, USD) | 2007 (C&W prime, €→$ at 1.37 [A]) | 2025 (BNP prime, €→$ at 1.08 [A]) |
|---|---|---|---|
| Paris | 1,038 × 25 ÷ 12 = **$2,163** | 964.71 × 25 ÷ 12 × 1.37 = $2,753 | 1,250 × 25 ÷ 12 × 1.08 = **$2,813** |
| Frankfurt | $1,408 | $1,267 | $1,458 |
| Brussels | $1,215 | $987 | $900 |
| NY Midtown | $1,177 | $2,091 | — |
| London WE / City | $4,296 (WE) | $5,414 (WE) / $2,707 (City) | $4,705 (prime) |

**Scaled to the game's London $5,000** (2005 dollars):
- If the game's London rent is a West End-like prime: Paris ≈ $2,500 (0.50×), Frankfurt ≈ $1,650 (0.33×), Brussels ≈ $1,400 (0.28×).
- If it is City-based: use the 2007 C&W City ratios instead. Paris ≈ $5,000 (1.0×), Frankfurt ≈ $2,350 (0.47×), Brussels ≈ $1,800 (0.36×).
- **Recommended** [A]: Paris 0.65×, Frankfurt 0.40×, Brussels 0.32× London. That gives **$3,250 / $2,000 / $1,600** per seat-month in 2005 dollars.
- Path to 2025, relative to London: Paris ≈ flat; Frankfurt drifts to ≈0.35×; Brussels to ≈0.22× (M14 ratios).

---

### 5. Lawyer counts

| Body | Count | Year | Tag |
|---|---|---|---|
| France, all avocats | 60,223 → **75,681** | 1 Jan 2014 → 1 Jan 2024 | [S] M1 |
| Paris bar | 24,949 (2014); 29,018 (2019); 29,865 (2020); 31,834 (2023); **32,729** (2024; 43.2% of France) | | [S] M1 |
| Paris bar | ≈18,500 (40.3% of France) | 2006 | [A] snippet of the 2006 Justice statistics |
| Paris bar by status, 2024 | individual 10,021; associés 9,711; collaborateurs 12,787; salariés 210 | | [S] M1 |
| Germany, admitted Rechtsanwälte / all chamber members | **165,776 / 172,514** | 1 Jan 2024 | [S] M2 |
| Germany, lawyers | "almost 147,000" | c. 2008 | [S] M7 |
| Germany, lawyers | ≈138,000 | 2005 | [A] BRAK series, general knowledge |
| RAK Frankfurt (OLG district, mostly Hesse) | **19,673** admitted (20,179 members; 402 professional companies) | 1 Jan 2024 | [S] M2 |
| Other German chambers, 2024 (admitted) | München 22,470; Berlin 14,809; Düsseldorf 13,066; Köln 12,910; Hamburg 11,229 | | [S] M2 |
| German large firms | Top 50: 6,360 (2006/07); top 100: 10,800 (2014/15); 16,727.5 FTE (2025/26) | | [S] M7, M3, M5 |
| Frankfurt large-firm lawyers | ≈2,200 (2005) → ≈5,000 (2025) | | [A] 35% of the German large-firm headcount |
| Brussels, French-speaking Order | 3,657 lawyers + 937 trainees + 531 EU-bar + 136 non-EU members = **5,261** | 1 Jul 2026 | [S] M20 / [D] |
| Brussels, Dutch-speaking Order | ≈3,000 | 2016 | [A] snippet (NOAB vademecum) |
| Brussels, both Orders | ≈8,300 | 2025 | [D/A] |
| Brussels business/EU-law firms | ≈1,500 lawyers | | [A] |
| Paris business lawyers | ≈12,000; Décideurs 150 firms ≈13,249 lawyers (France) | 2024–25 | [S] M19 / [D] M10 |

For scale [D]: Paris bar 32,729 vs Manhattan offices-of-lawyers employment of 74,232 (2005, all staff; G1). The two are not comparable bases.

---

### 6. Tax: combined statutory corporate rate (central and local)

| Year | France | Germany | Belgium | Netherlands | US | Tag |
|---|---|---|---|---|---|---|
| 2005 | 35.0% | 38.9% | 34.0% | 31.5% | 39.3% | [S] M21 |
| 2008–13 | 34.4% | 30.2% (2008 reform) | 34.0% | 25.5% → 25.0% | ≈39.2% | [S] M21 |
| 2018 / 2020 / 2021 | 34.4% / 32.0% / 28.4% | ≈29.9% | 29.6% / 25% / 25% | — | — | [A] snippet (Tax Foundation) |
| 2024 | **25.8%** | **29.9%** | **25.0%** | 25.8% | — | [S] M22 |

Firm-level tax on a transparent partnership's branch [A]:
- **France:** an AARPI or SCP is fiscally transparent, so partners pay income tax on BNC profits. A SELARL or SELAS pays IS unless it elects otherwise. A US LLP's Paris office is usually treated as transparent, and partners are taxed in France on French-source profit.
- **Germany:** a lawyers' partnership (GbR, PartG or PartGmbB) is transparent for income tax. Freelance lawyers owe no Gewerbesteuer (trade tax), unless the partnership is "infected" by commercial activity or by non-professional partners. Since 2022 a partnership may opt into corporate tax (KöMoG).
- **Belgium:** most firms practise through companies (BV/SRL) subject to corporate tax (25%). A foreign transparent LLP's branch may face non-resident corporate tax depending on classification, which was not verified.

**Game suggestion** [A]:
- Treat Paris and Frankfurt branch profit as pass-through, with no firm-level tax.
- Model Brussels with an optional 25% branch-level tax, only if the game models entity choice.

---

### Gaps

1. **No 2005 French business-law total.** The Décideurs/Juristes Associés 2005 rankings were not found. Paris 2005 (€1.3–2.8bn) is triangulated.
2. **No JUVE 2005/06 revenue total.** Only the 2006/07 top-50 headcount (6,360) was found. Revenue is derived from an assumed €420k per lawyer.
3. **No city split of the German large-firm market.** Frankfurt's 35% share is assumed. JUVE's regional rankings were not reached.
4. **Brussels market size, rates and salaries are almost entirely [A].** No Belgian legal-turnover statistic was found. There is no survey of EU-competition partner rates, and the General Court's ≈€300 taxed rate is a snippet.
5. **Belgium and Netherlands legal-services turnover:** not found (Eurostat M69.1 was not reached).
6. **Paris 2005 salaries and rates:** none found. The 2005 collaborateur pay is [A]. The Paris rate evidence is a 2021 court-validated grid and 2025–26 commercial blogs.
7. **NY 2005 partner rate** ($550) is [A]. The game's research has no 2005 NY rate survey either.
8. **Paris bar 2005 count:** only the 2006 snippet (≈18,500). Brussels Dutch-speaking Order: only a 2016 figure (≈3,000).
9. **2005 prime rents in euros** for Paris, Frankfurt and Brussels were not found. The 2005 figures are CBS USD occupancy costs (rent + taxes + charges). Euro prime rents are end-2007 (C&W) and Q4 2025 (BNP, read from a map).
10. **Tax treatment of a US LLP's branch** in each country is [A] and needs a specialist check if the game models it beyond "pass-through".
11. **Practice-mix multipliers (§1.4)** are entirely [A]. No deal-count or practice-revenue split by city was opened.

---

## Part C: Europe (EU) demand drivers, 2005-2025

Research compiled 2026-12-01 for Partner Track's `eu` region. Tags: **[S]** seen in a source opened this session (key below); **[D]** derived from [S] figures (arithmetic shown); **[A]** assumed or general knowledge not confirmed this session (basis given). Institutional and firm-level facts only.

### Sources opened this session

| Key | Source |
|---|---|
| D1 | European Commission, DG COMP, "Merger cases statistics, 21 September 1990 to 31 October 2026" (PDF), https://competition-policy.ec.europa.eu/document/download/4b083559-e36c-44c2-a604-f581abd6b42c_en?filename=Merger_cases_statistics.pdf |
| D2 | European Commission, "Cartel statistics", last change 25 Nov 2026 (PDF), https://competition-policy.ec.europa.eu/document/download/b19175c3-c693-410b-b669-27d4360d359c_en?filename=cartels_cases_statistics.pdf |
| D3 | EC "Cartel statistics" snapshot, last change 20 Apr 2021 (hosted by Konkurrensverket), https://www.konkurrensverket.se/contentassets/39c14b07e9144364b56925d16dfb4619/statistics.pdf |
| D4 | EC "Cartels cases statistics" web page (cases and press releases by year), https://competition-policy.ec.europa.eu/cartels/statistics_en |
| D5 | Aventis Advisors, "M&A in Europe" deck, 2025 update (Mergermarket data as of Jan 2025), https://aventis-advisors.com/wp-content/uploads/2025/01/MA-in-Europe_Deck_2025-update.pdf |
| D6 | PwC, "IPO Watch Europe: Review of the year 2008", https://www.pwc.com/cz/en/ipo-watch-europe/assets/pdf/2008_summary.pdf |
| D7 | PwC, "IPO Watch Europe Survey Q4 2011", https://www.presseportal.ch/fr/download/document/597b5c9d4500006b3c788c36-pwc-ipo-watch-q4-11.pdf |
| D8 | PwC, "IPO Watch Europe 2014" (Feb 2015), https://www.pwc.co.uk/assets/pdf/ipo-watch-feb-2015.pdf |
| D9 | PwC, "IPO Watch Europe 2021", https://www.pwc.dk/da/publikationer/2022/ipo-watch-europe-annual-review-2021.pdf |
| D10 | PwC, "IPO Watch Europe Q4 2023", https://www.pwc.co.uk/risk/assets/pdf/ipo/ipo-watch-europe-q4-2023.pdf |
| D11 | PwC, "IPO Watch EMEA 2025 Annual Review" (data to 30 Nov 2025), https://www.pwc.co.uk/risk/assets/pdf/ipo/ipo-watch-emea-q4-2025.pdf |
| D12 | AFME/SIFMA, "European High Yield & Leveraged Loan Report Q1 2017", https://www.sifma.org/wp-content/uploads/2017/08/Europe-HYLL-Quarterly-2017-05-31-AFME-SIFMA.pdf |
| D13 | AFME, "European High Yield & Leveraged Loan Report" Q4 2018 edition (file named "...2012-q3.pdf" but contains 2018 data), https://www.sifma.org/wp-content/uploads/2017/05/afme-european-high-yield-and-leveraged-loan-report-2012-q3.pdf |
| D14 | Destatis, long-term series "Insolvencies" (as at 13 Mar 2026), https://www.destatis.de/EN/Themes/Economic-Sectors-Enterprises/Enterprises/Business-Notifications-Insolvencies/Tables/lrins01.html |
| D15 | Altares, "Défaillances et sauvegardes d'entreprises en France, Bilan 2025", https://www.altares.com/wp-content/uploads/bilan-annuel-2025-defaillances-entrerpises-france-altares.pdf |
| D16 | Altares, "Etude défaillances 2020 T4 et bilan", https://veille-md.din.developpement-durable.gouv.fr/IMG/pdf/altares_etude_defaillance_2020_t4_et_bilan-1.pdf |
| D17 | Statbel, bankruptcies by year, Belgium (bestat view), https://bestat.statbel.fgov.be/bestat/api/views/a73c5f38-823c-4a7c-9286-3c5c282cdeae/result/HTML |
| D18 | Deloitte, "Deleveraging Europe", June 2021, https://www.deloitte.com/content/dam/Deloitte/cy/Documents/financial-services/CY_FAS_deleveraging-europe-june-2021_NoExp.pdf |
| D19 | ICC, "ICC Dispute Resolution Statistics 2020" page, https://iccwbo.org/news-publications/arbitration-adr-rules-and-tools/icc-dispute-resolution-statistics-2020/ |
| D20 | ICC, "ICC releases preliminary 2025 dispute resolution statistics", https://iccwbo.org/news-publications/news/icc-releases-preliminary-2025-dispute-resolution-statistics/ |
| D21 | CMS, "ICC Dispute Resolution Statistics 2025: key takeaways", https://cms.law/en/aut/legal-updates/icc-dispute-resolution-statistics-2025-key-takeaways-for-arbitration-users |
| D22 | TechCrunch, "The EU's 10 biggest antitrust actions on tech" (21 Sep 2024), https://techcrunch.com/2024/09/21/the-eus-10-biggest-antitrust-actions-on-tech |
| D23 | RTÉ/Reuters factbox, "European regulators crack down on Big Tech" (23 Apr 2025), https://www.rte.ie/news/business/2025/0423/1509053-european-regulators-crack-down-on-big-tech |
| D24 | Wikipedia, "Euro area crisis", https://en.wikipedia.org/wiki/Euro_area_crisis |
| D25 | PwC, "IPO Watch Europe 2013", https://pwc.co.uk/assets/pdf/ipo-watch-europe-2013.pdf |

Search-result snippets from pages I could not open (403 or paywall) are tagged [A] with "snippet" as the basis.

---

### 1. European M&A

**Deal count, European targets (Mergermarket via D5).** Each year's total checks against D5's domestic plus cross-border split, except 2022 (split sums to 16,826 against a headline of 16,693). Coverage widens over time: D5 calls it "4x over two decades". **Counts therefore overstate the growth in legal demand, so drive `ma` by value.**

| Year | Deals [S D5] | Index 2005=1 [D] | Cross-border share [S D5] | Value, Europe target, US$bn [A] | Value index [D from A] |
|---|---|---|---|---|---|
| 2005 | 5,280 | 1.00 | 40% | ~1,150 | 1.00 |
| 2006 | 5,982 | 1.13 | 39% | ~1,500 | 1.30 |
| 2007 | 6,495 | 1.23 | 42% | ~1,900 (snippet: Dealogic "record ... $2 trillion") | 1.65 |
| 2008 | 5,440 | 1.03 | 42% | ~1,150 | 1.00 |
| 2009 | 3,697 | 0.70 | 39% | ~600 | 0.52 |
| 2010 | 6,516 | 1.23 | 39% | ~650 | 0.57 |
| 2011 | 7,699 | 1.46 | 38% | ~750 | 0.65 |
| 2012 | 8,652 | 1.64 | 36% | ~650 | 0.57 |
| 2013 | 8,529 | 1.62 | 41% | ~700 | 0.61 |
| 2014 | 10,203 | 1.93 | 37% | ~950 | 0.83 |
| 2015 | 10,468 | 1.98 | 41% | ~1,050 | 0.91 |
| 2016 | 11,594 | 2.20 | 42% | ~950 | 0.83 |
| 2017 | 11,874 | 2.25 | 43% | ~1,050 | 0.91 |
| 2018 | 13,203 | 2.50 | 41% | ~1,150 | 1.00 |
| 2019 | 13,868 | 2.63 | 41% | ~850 | 0.74 |
| 2020 | 12,028 | 2.28 | 40% | ~800 | 0.70 |
| 2021 | 16,280 | 3.08 | 45% | ~1,250 | 1.09 |
| 2022 | 16,693 | 3.16 | 47% | ~900 | 0.78 |
| 2023 | 17,090 | 3.24 | 42% | ~650 | 0.57 |
| 2024 | 18,563 | 3.52 | 42% | ~700 (snippet: Deloitte/Mergermarket "+19% to US$633bn") | 0.61 |
| 2025 | not found | — | — | ~850 | 0.74 |

Median deal value (D5) fell from €35.0m (2004) to €10.0m at the low [S]. The coverage shift shows here too. Use the value index, or the counts deflated by about 6% a year [D: 3.52^(1/19)=1.068], for demand.

### 2. European capital markets

**IPOs on European exchanges (PwC IPO Watch).**

| Year | IPOs | Proceeds €bn | Tag | Index (2005-07 avg = 65.9) [D] |
|---|---|---|---|---|
| 2005 | 598 (ex investment cos) | ~51.6 | [S D6 chart; label alignment uncertain] | 0.78 |
| 2006 | 672 (ex inv. cos) | ~65.7 | [S D6 chart; alignment uncertain] | 1.00 |
| 2007 | 819 (771 in D7) | 80.5 | [S D6 "€80,473m"; D7 80,449] | 1.22 |
| 2008 | 337 (295 in D7) | 14.0 | [S D6 "€13,957m"] | 0.21 |
| 2009 | 126 | 7.1 | [S D7] | 0.11 |
| 2010 | 381 | 26.3 | [S D7] | 0.40 |
| 2011 | 430 | 26.5 | [S D7] | 0.40 |
| 2012 | — | 8.7 | [S D10 "since 2012 (€8.7bn)"] | 0.13 |
| 2013 | 279 | 26.5 | [S D8] | 0.40 |
| 2014 | 375 | 49.5 | [S D8] | 0.75 |
| 2015 | — | ~49 | [A, PwC recollection] | 0.74 |
| 2016 | — | ~21 | [A] | 0.32 |
| 2017 | — | ~44 | [A] | 0.67 |
| 2018 | — | ~27 | [A] | 0.41 |
| 2019 | — | 22.2 | [S D10] | 0.34 |
| 2020 | 135 | 20.3 | [S D9, D10] | 0.31 |
| 2021 | 422 | 75.0 | [S D9] | 1.14 |
| 2022 | — | 15.6 | [S D10] | 0.24 |
| 2023 | — | 10.2 ("lowest in over ten years") | [S D10] | 0.15 |
| 2024 | — | ~14.6 | [D: 10.2 × EMEA US$ 31.7/22.2 (D11); proxy, EMEA includes the Middle East] | 0.22 |
| 2025 | — | ~12 | [A: snippet H1 €4.0bn + Q4 €5.5bn + Q3 est.]; EMEA US$22.6bn [S D11] | 0.18 |

D25: 2013 proceeds are "a third of those raised in 2007" [S]. European further offers (€bn) [S D10]: 2019 80.5, 2020 134.5, 2021 147.7, 2022 73.6, 2023 79.9. **Equity capital markets work holds up better than IPOs alone (FO 2020 ≈ 1.7× 2019 [D]).**

**European high-yield bond issuance (Dealogic via AFME), €bn.** Editions revise their figures; the later edition is preferred.

| Year | €bn | Tag | Index (2013-14 avg 117.5 = 1) [D] |
|---|---|---|---|
| 2005-2008 | ~25 / ~30 / ~30 / ~5 | [A: pre-2009 European HY was small; 2008 shut] | 0.21 / 0.26 / 0.26 / 0.04 |
| 2009-2011 | ~30 / ~50 / ~45 | [A] | 0.26 / 0.43 / 0.38 |
| 2012 | 80.5 | [S D12] | 0.69 |
| 2013 | 122.5 | [S D12] | 1.04 |
| 2014 | 112.4 (D12: 125.3) | [S D13] | 0.96 |
| 2015 | 97.8 (D12: 116.9) | [S D13] | 0.83 |
| 2016 | 82.1 (D12: 99.3) | [S D13] | 0.70 |
| 2017 | 127.9 | [S D13] | 1.09 |
| 2018 | 74.9 | [S D13] | 0.64 |
| 2019 / 2020 | ~90 / ~85 | [A] | 0.77 / 0.72 |
| 2021 | >159 (record) | [A snippet: AFME "2024 €159bn ... second highest, just below 2021"] | ≥1.35 |
| 2022 / 2023 / 2024 | 45 / 66 / 159 | [A snippet, AFME] | 0.38 / 0.56 / 1.35 |
| 2025 | not found (~150 [A]) | [A] | ~1.28 |

### 3. EU merger control and antitrust

**3a. Merger control, all from D1 [S] (calendar years; 2026 runs to October only).** The simplified share is simplified-procedure clearances divided by all Art 6(1)(b) clearances [D].

| Year | Notified | Index 2005=1 [D] | Phase II opened (6(1)(c)) | Prohibitions (8(3)) | Simplified | Simplified share [D] |
|---|---|---|---|---|---|---|
| 1990-2004 | 11, 64, 59, 59, 95, 110, 131, 168, 224, 276, 330, 335, 277, 211, 247 | — | 0,6,4,4,6,7,6,11,11,20,18,21,7,9,8 | 0,1,0,0,1,2,3,1,2,1,2,5,0,0,1 | 0 until 2000; 41, 141, 103, 110, 138 (2000-04) | 2004: 63% |
| 2005 | 318 | 1.00 | 10 | 0 | 169 | 61% |
| 2006 | 356 | 1.12 | 13 | 0 | 211 | 65% |
| 2007 | 402 | 1.26 | 15 | 1 | 238 | 65% |
| 2008 | 348 | 1.09 | 10 | 0 | 190 | 62% |
| 2009 | 259 | 0.81 | 5 | 0 | 143 | 64% |
| 2010 | 274 | 0.86 | 4 | 0 | 143 | 57% |
| 2011 | 309 | 0.97 | 8 | 1 | 191 | 64% |
| 2012 | 283 | 0.89 | 10 | 1 | 171 | 67% |
| 2013 | 277 | 0.87 | 6 | 2 | 166 | 66% |
| 2014 | 303 | 0.95 | 8 | 0 | 207 | 74% |
| 2015 | 337 | 1.06 | 11 | 0 | 222 | 75% |
| 2016 | 362 | 1.14 | 8 | 1 | 246 | 75% |
| 2017 | 380 | 1.19 | 7 | 2 | 280 | 79% |
| 2018 | 414 (record) | 1.30 | 12 | 0 | 302 | 83% |
| 2019 | 382 | 1.20 | 8 | 3 | 283 | 83% |
| 2020 | 361 | 1.14 | 8 | 0 | 278 | 83% |
| 2021 | 405 | 1.27 | 7 | 0 | 309 | 80% |
| 2022 | 371 | 1.17 | 8 | 2 | 291 | 82% |
| 2023 | 356 | 1.12 | 5 | 1 | 271 | 85% |
| 2024 | 392 | 1.23 | 3 | 0 | 351 | 90% |
| 2025 | 384 | 1.21 | 4 | 0 | 325 | 91% |
| 2026 (Jan-Oct) | 330 | — | 3 | 0 | 284 | — |

Totals 1990-Oct 2026 [S D1]: 10,200 notifications, 311 Phase II openings, 33 prohibitions, 5,804 simplified clearances.

**The lag.** Notifications trough in 2009 (0.81) while deal count troughs in 2009 and value in 2009-10. Notifications recover only in 2011 and fall again in 2012-13, when value stays low. Notifications also swing less than value: 2007 to 2009 they fall 36% [D: 259/402], against about 68% for value [A]. **Model: `eu_competition` merger part ≈ 0.5 + 0.5 × (12-month-lagged `ma` value index), clamped to [0.8, 1.35].** Fitted by eye to D1; it gives 2009 ≈ 0.83 and 2013 ≈ 0.80 [D from A value index]. A rising simplified share (61% to 91%) means less legal work per notification. Phase II openings (10-15 in 2005-07, 3-5 in 2023-25 [S]) carry the heavy work, and they have fallen.

**3b. Cartel fines (Art 101), € (not adjusted for court judgments).**

| Period | Fines €m | Decisions | Undertakings | Tag |
|---|---|---|---|---|
| 1990-94 | 537 | 10 | 185 | [S D2] |
| 1995-99 | 293 | 9 | 45 | [S D2] |
| 2000-04 | 3,458 | 29 | 156 | [S D2] |
| 2005-09 | 9,356 | 33 | 199 | [S D2] |
| 2010-14 | 7,917 | 31 | 180 | [S D2] |
| 2015-19 | 8,241 (D3 2021 snapshot: 8,308) | 26 | 106 | [S D2] |
| 2020-24 | 2,361 (+15.9 obstruction) | 20 | 55 | [S D2] |
| 2025-Nov 2026 | 1,331 | 5 | 29 | [S D2] |

Annual fines, €m: 2005 ≈682, 2006 ≈1,846, 2007 ≈3,333, 2008 ≈2,187, 2009 ≈1,622, 2010 ≈2,845 [D: sums of the per-case fines listed on D4; 2005-09 sums to 9,670, against 9,356 official]; 2011-2014 together ≈5,072 [D: 7,917 − 2,845], split about 600 / 1,700 / 1,500 / 1,300 [A; the 2012 TV-tubes fine of 1,410 is S D2]; 2015 ≈423 [D: 8,241 − (3,592+1,945+801+1,485)]; 2016 ≈3,592 [S D4]; 2017 1,946, 2018 801, 2019 1,485, 2020 288 [S D3]; 2021 ≈1,746 [D: 2,361 − 288 − 189 − 89 − 49]; 2022 189, 2023 89, 2024 49 (1 decision), 2025 859 (4 decisions) [S D2]. Decisions per year 2022-26: 2, 4, 1, 4, 1 [S D2].
Five-year average index (2005-09 = 1.00) [D]: 2010-14 0.85; 2015-19 0.88; 2020-24 0.25. **Cartel enforcement collapsed after 2019; abuse-of-dominance and digital regulation took its place.**

**3c. Landmark big-tech abuse decisions (firm-level, Art 102 unless stated).**

| Date | Undertaking / matter | Amount | Tag |
|---|---|---|---|
| Mar 2004 | Microsoft (Windows licensing) | €497m | [S D22] |
| Feb 2008 | Microsoft non-compliance penalty | €899m (later €860m) | [S D22] |
| May 2009 | Intel (rebates) | €1.06bn (annulled; €376m re-imposed 2023) | [S D22] |
| Mar 2013 | Microsoft (browser-choice commitments) | €561m | [A snippet] |
| Jun 2017 | Google Shopping | €2.42bn (upheld Sep 2024) | [S D22, D23] |
| Jan 2018 | Qualcomm | €997m (overturned Jun 2022) | [S D22] |
| Jul 2018 | Google Android | €4.34bn (→ €4.125bn Sep 2022) | [S D22] |
| Mar 2019 | Google AdSense | €1.49bn (annulled Sep 2024) | [S D22] |
| Mar 2024 | Apple (music-streaming anti-steering) | €1.84bn | [S D22, D23] |
| Nov 2024 | Meta (Facebook Marketplace) | €797.72m | [S D23] |
| 23 Apr 2025 | Apple €500m, Meta €200m: first **DMA** non-compliance fines | €700m | [S D23] |
| Sep 2025 | Google adtech | €2.95bn | [A snippet] |
| Aug 2016 | Apple / Ireland state aid (recovery, not a fine) | €13.1bn (upheld Sep 2024) | [S D22] |

**New regulatory work streams.**
- **DMA:** in force 1 Nov 2022, applicable 2 May 2023 [A]. Six gatekeepers and 22 core platform services designated in Sep 2023 (6 Sep) [S D23 for the month; A for the day]. Appeals in Nov 2023 [S D23]. First fines in Apr 2025 [S D23].
- **FSR (Reg. 2022/2560):** applicable 12 Jul 2023; mandatory M&A and public-procurement notifications from 12 Oct 2023 [A]. This is a second filing on large deals, roughly doubling the paperwork on in-scope M&A.
- **DSA:** proceedings from 2023-24 [S D23 mentions a May 2024 investigation].

### 4. The euro crisis, 2010-2013

| Date | Event | Tag |
|---|---|---|
| Sep-Oct 2008 | Bank rescues (Fortis, Dexia, Hypo Real Estate; Irish guarantee 30 Sep 2008) | [A] |
| 23 Apr / 2 May 2010 | Greece requests aid; €110bn three-year loan agreed (austerity announced 1 May) | [S D24] |
| 9 May / 7 Jun 2010 | EFSF agreed / incorporated (€440bn) | [A] (D24 says only "early 2010") |
| 29 Nov 2010 | Ireland: €67.5bn external, €85bn including own resources | [S D24] |
| May 2011 | Portugal: €78bn EU-IMF programme | [S D24] |
| Jul-Oct 2011 | Contagion to Italy and Spain; second Greek package framework | [A] |
| Feb-Mar 2012 | Greece: second programme €130bn; PSI swap of ~€206bn of bonds, 53.5% nominal write-off (~€107bn); the largest sovereign restructuring | [S D24] |
| 9 Jun / 20 Jul 2012 | Spain: up to €100bn bank-recapitalisation facility (MoU July) | [A] |
| 26 Jul 2012 | ECB "whatever it takes" | [A] |
| 6 Sep 2012 | ECB announces OMT | [S D24] |
| 8 Oct 2012 | ESM inaugurated | [A] (D24 dates the ESM's creation to late 2010) |
| 16-25 Mar 2013 | Cyprus: €10bn programme, bail-in of uninsured deposits | [A] |
| Aug 2015 | Greece: third programme (€86bn); exit Aug 2018 | [A] |
| 7 Jun 2017 | Banco Popular: first SRB resolution | [A] |

**Effect on legal demand.** Sovereign and bank rescue work peaks from 2010 to 2013. Bank restructuring and asset-quality work follow: the ECB AQR in 2014, then NPL sales.
**European NPL and non-core loan portfolio sales (Deloitte, €bn) [S D18]:** 2014 100.0; 2015 106.9; 2016 108.1; 2017 157.6; 2018 203.6 (peak); 2019 119.2; 2020 77.8 (103 deals); 2021 99.3 (pipeline at Mar 2021). Index 2014=1.00 [D]: 1.07, 1.08, 1.58, 2.04, 1.19, 0.78, 0.99. Europe's NPL stock peaked around €1.2tn in 2015 [S D18].

**Corporate insolvencies.**

| Year | Germany (business insolvencies) [S D14] | DE idx 2005=1 [D] | France défaillances, '000 | FR tag | Belgium faillites | BE tag |
|---|---|---|---|---|---|---|
| 2005 | 36,843 | 1.00 | ~49 | [A] | ~7,900 | [A] |
| 2006 | 34,137 | 0.93 | ~48 | [A] | 7,617 | [A snippet, Statbel] |
| 2007 | 29,160 | 0.79 | ~51 | [A] | ~7,700 | [A] |
| 2008 | 29,291 | 0.80 | ~57 | [A] | ~8,500 | [A] |
| 2009 | 32,687 | 0.89 | 63.7 | [S D15 chart] | ~9,400 | [A] |
| 2010 | 31,998 | 0.87 | ~61 | [A] | ~9,600 | [A] |
| 2011 | 30,099 | 0.82 | ~60 | [A] | ~10,200 | [A] |
| 2012 | 28,297 | 0.77 | ~61 | [A] | 10,587 | [A snippet] |
| 2013 | 25,995 | 0.71 | 64.0 (peak) | [S D15] | 11,740 (peak) | [A snippet] |
| 2014 | 24,085 | 0.65 | ~63 | [A] | 10,736 | [A snippet] |
| 2015 | 23,101 | 0.63 | 63.4 | [S D15] | 9,762 | [S D17] |
| 2016 | 21,518 | 0.58 | 58.2 | [S D15] | 9,170 | [S D17] |
| 2017 | 20,093 | 0.55 | ~55.2 | [A snippet] | 9,968 | [S D17] |
| 2018 | 19,302 | 0.52 | ~54 | [A] | 9,878 | [S D17] |
| 2019 | 18,749 | 0.51 | ~52 | [S D16 "2019 (52 000)"] | 10,598 | [S D17] |
| 2020 | 15,841 | 0.43 | 32.2 | [S D16] | 7,203 | [S D17] |
| 2021 | 13,993 | 0.38 | 28.5 | [S D15] | 6,533 | [S D17] |
| 2022 | 14,590 | 0.40 | ~42 | [A] | 9,265 | [S D17] |
| 2023 | 17,814 | 0.48 | 58.0 | [S D15] | 10,243 | [S D17] |
| 2024 | 21,812 | 0.59 | 68.0 | [S D15] | 11,067 | [S D17] |
| 2025 | 24,064 | 0.65 | ~70.0 (record; Q4 19,024) | [S D15] | 11,685 | [S D17] |

FR index (2005 ≈ 49k [A]) [D]: 2009 1.30, 2013 1.31, 2016 1.19, 2020 0.66, 2021 0.58, 2024 1.39, 2025 1.43. German counts fall for structural reasons (2005 = 36.8k after the 1999 InsO reform's backlog). **For big-firm restructuring work, weight France, NPLs and the crisis timeline above Germany's raw count.**

### 5. Banking and financial regulation (dated work streams)

| Date | Change | Tag |
|---|---|---|
| Nov 2007 | MiFID I applies | [A] |
| 2010-2011 | ESAs (EBA, ESMA, EIOPA) set up, 1 Jan 2011 | [A] |
| 1 Jan 2014 | CRR/CRD IV (Basel III) applies | [A] |
| 15 May 2014 | BRRD adopted; applies 1 Jan 2015; bail-in from 1 Jan 2016 | [A] |
| Oct 2014 / 4 Nov 2014 | ECB comprehensive assessment results / SSM goes live (about 120-130 significant banks) | [A] |
| 1 Jan 2016 | SRM / SRB fully operational | [A] |
| 23 Jun 2016 / 29 Mar 2017 | Brexit vote / Article 50 | [A] |
| 2017-2020 | Brexit relocations: by Dec 2021, 97 of 222 tracked FS firms had moved or planned to move some UK operations to the EU; ~7,500 staff and >£1.2tn of assets by Sep 2020 (~£1.3tn by Mar 2021); destinations Dublin 36, Luxembourg 29, Frankfurt 23, Paris 21 firms | [A snippet: EY Brexit Tracker press releases, not opened] |
| 3 Jan 2018 | MiFID II / MiFIR apply | [A] |
| 25 May 2018 | GDPR applies; data and privacy work stream begins | [A] |
| 31 Jan 2020 / 1 Jan 2021 | UK exits / passporting ends | [A] |
| 17 Jan 2025 | DORA applies | [A] |

### 6. Arbitration (ICC, seat Paris)

| Year | ICC new cases | Tag |
|---|---|---|
| 2005-2015 | 521, 593, 599, 663, 817, 793, 796, 759, 767, 791, 801 | [A: recollection of ICC annual reports; 2009 is a step-change] |
| 2016 | 966 | [A] (D19: 2020 was "the highest ... since 2016") |
| 2017-2019 | 810, 842, 869 | [A] |
| 2020 | 946 (929 ICC Rules + 17 Appointing Authority) | [S D19] |
| 2021 / 2022 | 853 / 710 | [A] |
| 2023 | 890 | [A snippet, HSF] |
| 2024 | 831 ICC Rules (841 incl. appointing authority); 1,789 pending | [A snippet, ICC/HSF] |
| 2025 | 894 (881 + 13); 1,869 pending (record); "top three years" | [S D20, D21] |

Index (2005=1) [D from A]: 2009 1.57, 2016 1.85, 2020 1.82, 2025 1.72. Seats: France ranked first among the top 10 jurisdictions in 2025 [S D20]; 53.1% of 2025 ICC arbitrations were seated in Europe [S D21]. Paris share of ICC seats ≈ 10-15% of cases (about 100-120 a year) [A]; exact figure not found.

### 7. Restructuring law

| Date | Law | Effect | Tag |
|---|---|---|---|
| 26 Jul 2005 / 1 Jan 2006 | France: loi de sauvegarde (procédure de sauvegarde) | Debtor-in-possession pre-insolvency route | [A] |
| 2010-11 (in force Mar 2011) | France: sauvegarde financière accélérée | Fast financial-creditor plans | [A] |
| 1 Jul 2014 | France: ordonnance 2014 (sauvegarde accélérée, cram-down tools) | | [A] |
| 1 Mar 2012 | Germany: ESUG (Schutzschirm, debt-to-equity swaps in plans) | Rise in plan-based German restructurings | [A] |
| 20 Jun 2019 | EU Restructuring Directive 2019/1023; transposition by 17 Jul 2021 (extendable to 2022) | | [A] |
| 1 Jan 2021 | Germany: StaRUG (preventive restructuring framework) | New out-of-court and court-light work | [A] |
| 1 Oct 2021 | France: ordonnance 15 Sep 2021 (classes of affected parties, cross-class cram-down) | | [A] |
| 2020-2021 | Covid moratoria (DE filing suspension; FR state-guaranteed loans, PGE) | Insolvencies suppressed (DE 0.38, FR 0.58 in 2021) [S D14, D15] | [A] |

Altares notes that 14% of Q4 2025 proceedings were sauvegardes [S D15, partially read].

---

### 8. Proposed `eu` region points

**Interpretation.** The first table holds **multipliers on the global indices**, as the UK example does (1.00 = moves with the global index). The second table holds **absolute levels** for the three new series (2005 = 1.00). Each point holds until the next one (step) or is interpolated, as the engine's other region points work. Values are proposals; bases are tagged.

#### 8a. Multipliers on existing indices

| ym | ma | lending | issuance | real_estate | cycle | Basis |
|---|---|---|---|---|---|---|
| 2005-01 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | base |
| 2006-07 | 1.05 | 1.00 | 1.05 | 1.05 | 1.00 | EU deal count +13% 2006 [S D5]; IPO peak 2006-07 [S D6] |
| 2008-10 | 1.00 | 0.90 | 0.90 | 0.92 | 0.97 | bank rescues [A]; IPO −83% 2008 [S D6] |
| 2010-05 | 0.95 | 0.88 | 0.90 | 0.92 | 0.95 | Greek programme [S D24] |
| 2011-07 | 0.88 | 0.82 | 0.80 | 0.88 | 0.90 | contagion [A]; IPO Q4 2011 −83% y/y [S D7] |
| 2012-03 | 0.85 | 0.80 | 0.75 | 0.85 | 0.88 | PSI [S D24]; 2012 IPO €8.7bn [S D10] |
| 2012-09 | 0.90 | 0.85 | 0.90 | 0.88 | 0.92 | OMT [S D24]; HY €122.5bn 2013 [S D12] |
| 2014-11 | 1.00 | 0.92 | 1.05 | 0.95 | 0.96 | SSM [A]; 2014 IPO €49.5bn [S D8] |
| 2015-03 | 1.00 | 0.97 | 1.05 | 1.05 | 0.98 | ECB QE [A]; NPL sales €107bn [S D18] |
| 2016-07 | 1.00 | 0.97 | 0.95 | 1.00 | 0.98 | Brexit-vote uncertainty [A] |
| 2017-06 | 1.05 | 1.00 | 1.05 | 1.05 | 1.00 | HY €127.9bn [S D13]; notifications 2018 record [S D1] |
| 2020-03 | 0.95 | 1.00 | 0.95 | 0.95 | 0.95 | deeper EU 2020 recession [A] |
| 2021-06 | 1.05 | 1.00 | 1.10 | 1.00 | 1.00 | 2021 IPO €75bn, 3.7× 2020 [D D9] |
| 2022-03 | 0.95 | 0.95 | 0.80 | 0.95 | 0.92 | energy shock [A]; IPO €15.6bn [S D10] |
| 2023-06 | 0.95 | 0.95 | 0.80 | 0.85 | 0.92 | IPO €10.2bn, decade low [S D10]; German real-estate downturn [A] |
| 2024-06 | 0.95 | 0.97 | 0.90 | 0.90 | 0.94 | HY €159bn [A snippet]; ECB cuts [A] |
| 2025-06 | 1.00 | 1.00 | 0.90 | 0.92 | 0.94 | EMEA IPO US$22.6bn [S D11] |

#### 8b. New series, absolute level (2005 = 1.00)

`eu_competition` = 0.65 × merger part (lagged; 3a) + 0.35 × antitrust part (cartel 5-year index plus abuse cases), plus +0.10 for DMA from 2023-05 and +0.08 for FSR from 2023-10 [A weights].

| ym | eu_competition | Basis |
|---|---|---|
| 2005-01 | 1.00 | base: 318 notifications, cartel fines 2005-09 = 1.00 [S D1, D2] |
| 2006-07 | 1.10 | notifications 1.12 [D D1] |
| 2007-07 | 1.25 | notifications 1.26; record cartel fines 2007 ≈€3.3bn [D D4] |
| 2008-07 | 1.15 | notifications 1.09; Carglass €1.19bn [S D2]; Microsoft penalty [S D22] |
| 2009-07 | 0.90 | notifications 0.81, Phase II 5 [S D1]; Intel €1.06bn [S D22] |
| 2010-07 | 0.88 | notifications 0.86, Phase II 4 [S D1]; cartel fines ≈€2.8bn [D] |
| 2011-07 | 0.93 | notifications 0.97 [D] |
| 2012-07 | 0.92 | notifications 0.89; TV tubes €1.41bn [S D2] |
| 2013-07 | 0.90 | notifications 0.87 [D] |
| 2014-07 | 0.95 | notifications 0.95 [D] |
| 2015-07 | 1.02 | notifications 1.06, Phase II 11 [S D1] |
| 2016-07 | 1.12 | notifications 1.14; trucks cartel [S D2] |
| 2017-07 | 1.20 | notifications 1.19; Google Shopping €2.42bn [S D22] |
| 2018-07 | 1.28 | notifications 1.30 (record), Phase II 12 [S D1]; Android €4.34bn [S D22] |
| 2019-07 | 1.22 | notifications 1.20; 3 prohibitions [S D1]; AdSense [S D22] |
| 2020-07 | 1.10 | notifications 1.14; cartel collapse (2020-24 index 0.25) [D D2] |
| 2021-07 | 1.15 | notifications 1.27 [D] |
| 2022-11 | 1.12 | notifications 1.17; DMA in force [A] |
| 2023-05 | 1.22 | DMA applies (+0.10) [A]; notifications 1.12 [D] |
| 2023-10 | 1.30 | FSR notifications (+0.08) [A] |
| 2024-07 | 1.35 | notifications 1.23; Apple €1.84bn, Meta €0.8bn [S D22, D23] |
| 2025-07 | 1.38 | notifications 1.21; DMA fines [S D23]; cartel fines €0.86bn [S D2] |

`eu_restructuring` = a blend of FR défaillances, DE insolvencies (weight 0.2), NPL sales (2014-21) and large-cap distress [A weights].

| ym | eu_restructuring | Basis |
|---|---|---|
| 2005-01 | 1.00 | base (DE 36.8k [S D14]; FR ~49k [A]) |
| 2006-01 | 0.95 | sauvegarde in force [A]; DE 0.93 [D] |
| 2007-07 | 0.80 | benign credit; DE 0.79 [D] |
| 2008-10 | 1.05 | Lehman shock [A] |
| 2009-06 | 1.50 | FR 1.30, DE 0.89 [D]; large-cap distress peak [A] |
| 2010-07 | 1.35 | FR ~1.24 [A] |
| 2011-10 | 1.40 | sovereign contagion [A] |
| 2012-06 | 1.60 | ESUG (Mar 2012) [A]; BE rising [A] |
| 2013-06 | 1.60 | FR 64.0k peak [S D15]; BE peak 11,740 [A] |
| 2014-07 | 1.50 | NPL sales €100bn [S D18]; FR ordonnance 2014 [A] |
| 2015-07 | 1.40 | NPL €107bn [S D18]; FR 63.4k [S D15] |
| 2016-07 | 1.30 | FR 58.2k [S D15]; DE 0.58 [D] |
| 2017-07 | 1.35 | NPL €157.6bn [S D18] |
| 2018-07 | 1.35 | NPL €203.6bn peak [S D18] |
| 2019-07 | 1.10 | NPL €119bn; FR ~52k [S D16, D18] |
| 2020-04 | 1.20 | Covid: pipeline work up, filings suppressed (FR 32.2k, DE 0.43) [S D14, D16] |
| 2021-01 | 1.10 | StaRUG [A]; FR 28.5k trough [S D15] |
| 2021-10 | 1.05 | FR 2021 ordonnance (directive) [A] |
| 2022-07 | 1.05 | DE 0.40 [D]; BE 9,265 [S D17] |
| 2023-07 | 1.25 | FR 58.0k, DE 0.48 [S D14, D15] |
| 2024-07 | 1.40 | FR 68.0k, DE 0.59, BE 11,067 [S D14, D15, D17] |
| 2025-07 | 1.50 | FR ~70k record, DE 24.1k (0.65), BE 11,685 [S D14, D15, D17] |

`eu_sovereign` (sovereign debt, bank rescue and resolution, programme work). The 2005 base is small, so the multiples are large [A design].

| ym | eu_sovereign | Basis |
|---|---|---|
| 2005-01 | 1.00 | base [A] |
| 2008-10 | 2.00 | bank rescues and guarantees [A] |
| 2010-05 | 3.00 | Greece €110bn; EFSF [S D24; A] |
| 2010-11 | 3.50 | Ireland €85bn [S D24] |
| 2011-05 | 3.80 | Portugal €78bn [S D24] |
| 2011-10 | 4.20 | Italy/Spain contagion; PSI negotiations [A] |
| 2012-03 | 5.00 | Greek PSI, ~€206bn exchanged [S D24] |
| 2012-07 | 4.80 | Spain €100bn bank facility; "whatever it takes" [A] |
| 2012-09 | 4.00 | OMT [S D24]; ESM [A] |
| 2013-03 | 4.00 | Cyprus bail-in [A] |
| 2013-12 | 3.00 | Ireland/Spain programme exits [A] |
| 2014-11 | 2.60 | AQR/SSM; BRRD [A] |
| 2015-07 | 3.00 | Greek third programme [A] |
| 2016-07 | 2.20 | SRM live; Italian banks [A] |
| 2017-06 | 2.30 | Banco Popular resolution; Veneto banks [A] |
| 2018-08 | 1.60 | Greece exits programme [A] |
| 2019-12 | 1.30 | quiet [A] |
| 2020-04 | 1.80 | Covid state aid, guarantee schemes, NGEU (Jul 2020) [A] |
| 2021-07 | 1.50 | [A] |
| 2022-09 | 1.50 | energy-utility rescues (DE, FR) [A] |
| 2023-03 | 1.70 | Credit Suisse (Switzerland, Europe region) [A] |
| 2024-07 | 1.20 | [A] |
| 2025-07 | 1.20 | [A] |

---

### Gaps

- European M&A **value** by year (Mergermarket, LSEG, IMAA): not opened (paywalled or 403). The value column is [A]; deal counts are [S] but drift with coverage.
- PwC Europe IPO proceeds for 2015-2018, 2024 and 2025 in €: not found; 2005-06 read from a chart with uncertain label alignment.
- European HY issuance for 2005-2011 and 2019-2025: only snippets or [A]. Investment-grade corporate issuance: not found.
- Annual cartel fines 2011-2014: only the 5-year total is [S]. Archived EC statistics (web.archive.org) were blocked.
- ICC new cases 2005-2019 and 2021-2024: not confirmed ([A]); Paris seat share not found.
- France défaillances for 2005-2008, 2010-2012, 2014 and 2017-2018, and Belgium for 2005-2014: [A] or snippets only. Banque de France series not opened.
- Euro-crisis dates other than those on D24 (EFSF, Spain MoU, "whatever it takes", Cyprus, ESM): [A].
- Regulatory dates (SSM, SRM, BRRD, MiFID II, GDPR, DMA applicability, FSR, ESUG, StaRUG, sauvegarde, Directive 2019/1023): all [A]. These are well known but were not confirmed this session.
- Brexit relocation counts: EY snippets only (pages not opened).
- NPL sales for 2021-2025: only the 2021 pipeline figure (€99.3bn).
- Weights for `eu_competition` and `eu_restructuring`, and the scale of `eu_sovereign`: design assumptions ([A]); calibrate against balance targets.

---

## Part D: European rivals (France, Germany, Benelux) and the UK and US firms' Paris, Frankfurt and Brussels offices

Compiled 2026-12-01 for Partner Track's real-rival roster. The section covers firms only and names no individuals (ADR PT-0013). It records no misconduct.

**Tags.** **[S]** means seen in a source I opened this session (key below). **[D]** means derived from [S] figures, with the arithmetic shown. **[A]** means assumed, with the basis given. A fact read only in a search-result snippet, with the page itself not opened or paywalled, is tagged [A] with the note "snippet". "not found" means I looked and found nothing.

**FX (EUR to USD, annual averages, given in the brief):** 2005 1.2441, 2007 1.3705, 2009 1.3935, 2012 1.2859, 2015 1.1095, 2018 1.1810, 2021 1.1830, 2024 1.0824.

**Scope of the figures.** French figures are the **French offices only** (Décideurs and its predecessors rank by revenue in France). German figures are **German offices only** (JUVE). Dutch figures are firm net revenue as Advocatie reports it, with lawyer counts for Dutch offices. Gide's figures are therefore France-only unless marked global.

### Sources opened

| Key | Source (URL) |
|---|---|
| F1 | LTO, "Erneuter Anstieg bei Umsatz und UBT" (JUVE 2024/25): https://www.lto.de/recht/kanzleien-unternehmen/k/wirtschaftskanzleien-deutschland-anstieg-umsatz-ubt-2024-2025 |
| F2 | Décideurs, "Les 150 : le classement par chiffre d'affaires" (FY2024 vs FY2023): https://www.decideurs-juridiques.com/decideurs-100/62028-les-150-le-classement-par-chiffre-d-affaires.html |
| F3 | Décideurs 100, 2014 edition (FY2013 vs FY2012), PDF: https://simonassocies.com/wp-content/uploads/2017/08/2015_18_Décideurs_Classement-Décideurs-100-des-cabinets-davocats.pdf |
| F4 | "Classement des 50 cabinets d'avocats d'affaires français" (FY2015 vs FY2014), PDF: https://simonassocies.com/wp-content/uploads/2017/08/2017_62_Classement-des-50-cabinets-davoats-daffaires-français.pdf |
| F5 | Wikipedia (en), Hengeler Mueller: https://en.wikipedia.org/wiki/Hengeler_Mueller |
| F6 | Wikipedia (de), Hengeler Mueller: https://de.wikipedia.org/wiki/Hengeler_Mueller |
| F7 | LTO, JUVE ranking 2021/22: https://www.lto.de/recht/kanzleien-unternehmen/k/wirtschaftskanzleien-juve-umsatz-ranking-2022 |
| F8 | LTO, JUVE ranking 2016/17: https://www.lto.de/recht/kanzleien-unternehmen/k/Umsatz-wirtschaftskanzleien-Ranking-2017-juve |
| F9 | LTO, JUVE ranking 2018/19: https://www.lto.de/recht/kanzleien-unternehmen/k/umsatz-wirtschaftskanzleien-geschaeftsjahr-2018-2019-freshfields-cms-juve-verlag/print.html |
| F10 | LTO, JUVE ranking 2015/16: https://www.lto.de/recht/kanzleien-unternehmen/k/umsatz-wirtschaftskanzleien-juve-rekordbilanz-top-100 |
| F11 | Law.com, "CMS Hasche Sigle becomes largest German law firm by revenue" (2010/11): https://law.com/international-edition/2011/10/05/top-50-german-law-firms-post-8-hike-in-fees-in-2010-11-but-eurozone-fears-dampen-mood |
| F12 | Wikipedia (de), Gleiss Lutz: https://de.wikipedia.org/wiki/Gleiss_Lutz |
| F13 | Wikipedia (en), Gleiss Lutz: https://en.wikipedia.org/wiki/Gleiss_Lutz |
| F14 | Wikipedia (de), Noerr: https://de.wikipedia.org/wiki/Noerr |
| F15 | Wikipedia (de), CMS Hasche Sigle / CMS: https://de.wikipedia.org/wiki/CMS_Hasche_Sigle |
| F16 | Noerr press release, 10 Mar 2025 (FY2024): https://www.noerr.com/en/press/2025_03_10_noerr_umsatz |
| F17 | LTO, Noerr FY2016: https://www.lto.de/recht/kanzleien-unternehmen/k/noerr-umsatz-geschaeftsjahr-2016-stagnation/print.html |
| F18 | Law.com reprint, "Inside Germany's Most Profitable Law Firm" (26 Sep 2025): https://hengeler-news.com/en/articles/inside-germanys-most-profitable-law-firm-ma-powerhouse-hengeler-mueller |
| F19 | Advocatie, "De Stand 2025" Top 50 (lawyers at 1 Jan 2025 and 2024), PDF: https://www.advocatie.nl/content/uploads//015-028_AD01_De-stand-2025-1.pdf |
| F20 | Accountant.nl, Top 50 2016: https://www.accountant.nl/nieuws/2016/3/de-brauw-blackstone-westbroek-wederom-de-grootste/ |
| F21 | Accountant.nl, Top 50 2009: https://www.accountant.nl/nieuws/2009/3/nautadutilh-prolongeert-koppositie-in-top-50-advocatenkantoren/ |
| F22 | De Brauw, 2024 annual report notice: https://www.debrauw.com/articles/de-brauw-blackstone-westbroek-publishes-2024-annual-report |
| F25 | Advocatie, revenue 2020 vs 2019: https://www.advocatie.nl/?p=70799 |
| F26 | Advocatie, revenue 2014: https://www.advocatie.nl/?p=40207 |
| F27 | Law.com, Dutch firms' 2007 results: https://www.law.com/international-edition/2008/05/15/futures-bright-for-dutch-firms-as-firms-post-solid-07-results/ |
| F28 | Law.com, Houthoff and Loyens 2008: https://law.com/international-edition/2009/05/21/houthoff-buruma-and-loyens-come-out-on-top-in-netherlands-with-increased-2008-revenue-rises |
| F29 | Wikipedia (en), Law firms of the Netherlands: https://en.wikipedia.org/wiki/Law_firms_of_the_Netherlands |
| F30 | Wikipedia (en), Loyens & Loeff: https://en.wikipedia.org/wiki/Loyens_%26_Loeff |
| F31 | Wikipedia (en), NautaDutilh: https://en.wikipedia.org/wiki/NautaDutilh |
| F32 | Wikipedia (en), Houthoff: https://en.wikipedia.org/wiki/Houthoff |
| F33 | GAR 100 (2024), Liedekerke profile: https://globalarbitrationreview.com/survey/gar-100/2024/organization-profile/liedekerke-wolters-waelbroeck-kirkpatrick |
| F34 | Eubelius, "About": https://eubelius.com/en/about-eubelius |
| F35 | Wikipedia (fr), Gide Loyrette Nouel: https://fr.wikipedia.org/wiki/Gide_Loyrette_Nouel |
| F36 | Wikipedia (en), Bredin Prat: https://en.wikipedia.org/wiki/Bredin_Prat |
| F37 | Chambers, Corporate/M&A: High-end Capability, France (current table, 2026 page): https://chambers.com/legal-rankings/corporate-ma-high-end-capability-france-121:1151:86:1 |
| F38 | Chambers, Corporate/M&A: High-end Capability, Germany: https://chambers.com/legal-rankings/corporate-ma-high-end-capability-germany-122:1151:92:1?l=de |
| F39 | Chambers, Banking & Finance, Germany: https://chambers.com/legal-rankings/banking-finance-germany-122:6:92:1?l=de |
| F40 | Chambers, Competition: EU, Belgium (Global guide): https://chambers.com/legal-rankings/competition-eu-belgium-2:2926:32:1 |
| F41 | Kirkland press release, Paris launch (13 Mar 2019): https://www.kirkland.com/news/press-release/2019/03/kirkland-opens-paris-office |
| F42 | Law.com, "Cuts, closures and lockstep reform... magic circle in Germany" (15 May 2017): https://law.com/2017/05/15/cuts-closures-and-lockstep-reform-whats-next-for-the-magic-circle-in-germany |
| F43 | Law.com, "Fried Frank becomes latest US firm to launch in Brussels" (5 Jan 2022): https://law.com/international-edition/2022/01/05/fried-frank-becomes-latest-us-firm-to-launch-in-brussels-378-185747 |
| F44 | Law.com, "US firms continue fast growth in Frankfurt" (19 Nov 2024): https://law.com/americanlawyer/2024/11/19/us-firms-continue-fast-growth-in-frankfurt |
| F45 | Wikipedia (en), A&O Shearman: https://en.wikipedia.org/wiki/A%26O_Shearman |
| F46 | Wikipedia (en), Herbert Smith Freehills Kramer: https://en.wikipedia.org/wiki/Herbert_Smith_Freehills_Kramer |
| F47 | Wikipedia (en), Hogan Lovells: https://en.wikipedia.org/wiki/Hogan_Lovells |
| F48 | Wikipedia (en), Taylor Wessing: https://en.wikipedia.org/wiki/Taylor_Wessing |
| F49 | Law.com, "Clifford Chance reviews Germany practices" (4 Dec 2014): https://www.law.com/international-edition/2014/12/04/clifford-chance-reviews-germany-practices-with-up-to-nine-partners-facing-exit/ |
| F50 | Law.com, "The Germany problem" (13 Jul 2015): https://law.com/international-edition/2015/07/13/the-germany-problem-why-some-international-law-firms-are-slimming-down-in-the-country |
| F51 | Law.com, Benelux firms' financials (9 Aug 2024): https://law.com/international-edition/2024/08/09/benelux-firms-loyens-loeff-and-de-brauw-report-strong-financials |
| F52 | Leaders League, "Europe: a mature market..." (Sep 2016, 2015 data): https://www.leadersleague.com/en/news/europe-a-mature-market-where-international-firms-are-advancing |

Five more pages I opened gave nothing usable: The Lawyer (403), Statista (403), JUVE's own 100 pages (no firm-level table outside the paywall), and the WiWo blog (closed). The Luther press-release PDF also returned 403.

---

### 1. Recommended roster: 14 firms to model

These firms matter most to a top-tier US firm competing in Paris, Frankfurt and Brussels. Ranks come from F37 to F40 and from sizes in the tables below.

| # | key | Why model it |
|---|---|---|
| 1 | `bredin_prat` | Chambers France high-end M&A Band 1 [S F37]; highest-revenue independent elite firm in France in 2024 [S F2] |
| 2 | `darrois` | France M&A Band 1 [S F37]; the most productive French firm by revenue per lawyer [S F3] |
| 3 | `gide` | Largest French full-service elite firm; France M&A Band 2 [S F37]; Brussels office [S F35] |
| 4 | `de_pardieu` | Top-20 French firm, banking and real estate [S F2] |
| 5 | `august_debouzy` | Top-20 French firm, independent, full-service [S F2] |
| 6 | `cms_francis_lefebvre` | France's leading tax firm, 5th in France by revenue [S F2] |
| 7 | `hengeler_mueller` | Germany corporate/M&A and banking Band 1 [S F38, F39]; Germany's most productive firm [S F18] |
| 8 | `gleiss_lutz` | Germany M&A Band 2 [S F38]; antitrust heritage and a Brussels office [S F12] |
| 9 | `noerr` | Largest independent German firm by revenue after CMS [S F1, F16] |
| 10 | `cms_hasche_sigle` | Largest firm in Germany by revenue among the German-rooted firms [S F1] |
| 11 | `de_brauw` | Largest Dutch firm [S F19]; best-friend of Bredin Prat and Hengeler [S F36] |
| 12 | `loyens_loeff` | Highest-revenue Benelux firm; law and tax; Brussels and Luxembourg [S F25, F30] |
| 13 | `nautadutilh` | Benelux top 4; Brussels and Luxembourg offices [S F31] |
| 14 | `stibbe` | Benelux top 5; strong in Brussels; part of the Herbert Smith alliance until 2011 [S F29] |

**Optional second tier:** `jeantet`, `lpa_law`, `houthoff`, `liedekerke`, `eubelius`, `luther`, `heuking`.

**Not modelled as an elite rival:** **Fidal** is a mass-market firm: 1,144 lawyers and €572k revenue per partner in 2024 [S F2], about 497 partners (284.42 / 0.572274 = 497) [D]. Use it as background or volume competition only. Hogan Lovells Germany is not a separate firm.

---

### 2. Summary tables by country (FY2005 baseline)

Comp model: only Hengeler's lockstep is sourced (F5). Every other comp model is [A], from general market knowledge, and should be checked before use.

#### France (HQ paris for all)

| key | Name in 2005 | Offices (2005 / now) | Comp | Main practices | FY2005 rev (€m / $m) | Lawyers 2005 | Partners | PEP |
|---|---|---|---|---|---|---|---|---|
| `bredin_prat` | Bredin Prat | 1-2 [A] / 2, Paris and Brussels [S F36] | lockstep [A] | corporate_ma, private_equity, antitrust, commercial_litigation, tax | ~66 / ~82 [A: back-cast from FY2012 €87m [S F3] at 4%/yr: 87/1.04^7 = 66.1; ×1.2441 = 82.2] | ~95 [A: FY2012 118 [S F3], back-cast] | 41 (2013) [S F3]; ~52 (2024): 220/4.2308 = 52 [D F2] | not published; revenue per partner 2024 €4.23m [S F2] |
| `darrois` | Darrois Villey Maillot Brochier | 1 / 1 [A] | lockstep [A, low confidence] | corporate_ma, commercial_litigation, antitrust | ~40 / ~50 [A: FY2012 €50m [S F3]; flat 2012-13; back-cast about 3%/yr] | ~45 [A] | 21 (2013) [S F3]; 28 (2024): 103/3.6786 = 28 [D F2] | not published; revenue per partner 2024 €3.68m [S F2] |
| `gide` | Gide Loyrette Nouel | ~18 [A] / 11 (Paris and 10 abroad) [S F35] | merit-modified lockstep [A] | corporate_ma, banking_finance, capital_markets, commercial_litigation, international_arbitration, real_estate, antitrust | France ~125 / ~156 [A: FY2012 France €134.5m [S F3]; flat-to-down in 2009-13 per [A snippet, LB 2017: "flat revenues much the same as five years ago"]] | France ~330 [A: FY2012 327 [S F3]] | 69.5 (2013, France) [S F3]; ~91 (2024): 210/2.3077 = 91 [D F2] | not published |
| `de_pardieu` | De Pardieu Brocas Maffei | 1 / 1 [A] | merit [A] | banking_finance, real_estate, corporate_ma, restructuring | ~35 / ~44 [A: FY2012 €46.67m [S F3], back-cast] | ~85 [A] | 31.5 (2013) [S F3]; 39 (2024): 98.4/2.5231 = 39 [D F2] | not found |
| `august_debouzy` | August & Debouzy | 1 / 1 [A] | merit [A] | corporate_ma, ip, employment, technology_privacy, commercial_litigation | ~30 / ~37 [A: FY2012 €38m [S F3], back-cast] | ~90 [A] | 25 (2013) [S F3]; 37 (2024): 94/2.5405 = 37 [D F2] | not found |
| `cms_francis_lefebvre` | CMS Bureau Francis Lefebvre (renamed CMS Francis Lefebvre by 2024 [S F2 vs F3]) | Paris, plus a few regional and North African offices [A] | merit [A] | tax, corporate_ma, employment, real_estate | ~145 / ~180 [A: FY2012 €159.7m [S F3], back-cast] | ~350 [A: FY2012 370 [S F3]] | 98 (2013) [S F3]; 112 (2024): 200.25/1.7879 = 112 [D F2] | not found |
| `jeantet` (opt.) | Jeantet et Associés | several, CEE added 2015 [A snippet] | merit [A] | corporate_ma, international_arbitration, commercial_litigation | not found | not found | 25 (2013) [S F3]; 35 (2024) [D F2: 51/1.4571] | not found |
| `lpa_law` (opt.) | Lefèvre Pelletier & Associés (later LPA-CGR, now LPA Law [S F2]) | Paris and several abroad [A] | merit [A] | real_estate, banking_finance, tax | not found | not found | 25.5 (2013) [S F3]; 36 (2024) [D F2: 48.63/1.3508] | not found |
| `fidal` (flag) | Fidal | ~90 French offices [A] | salaried and merit [A] | tax, employment, corporate_ma (mid-market) | ~290 [A: FY2012 €317.7m [S F3]] | ~1,200 [A] | 321 (2013) [S F3] | n/a |

#### Germany

| key | Name in 2005 | HQ | Offices (2005 / now) | Comp | Main practices | FY2005 rev (€m / $m) | Lawyers 2005 | Partners | PEP |
|---|---|---|---|---|---|---|---|---|---|
| `hengeler_mueller` | Hengeler Mueller | berlin per the infobox [S F5]; Düsseldorf and Frankfurt are the historic centres [S F5]. Model it as **frankfurt** [A] | 5 (Munich added 2006 as the 6th [S F5]) / 6 [S F5] | **lockstep** [S F5] | corporate_ma, banking_finance, capital_markets, restructuring, antitrust, commercial_litigation | ~150 / ~187 [A: back-cast from 2016/17 €232m [S F8] at 4%/yr: 232/1.04^11 = 150.7; ×1.2441 = 187.5] | ~200 [A: 120 in 1998 [S F5], 248 in 2016/17 [S F8]] | 93 (2025) [S F6]; 95 equity (2025) [S F18] | not published; revenue per lawyer $1.165m (2025) [S F18] |
| `gleiss_lutz` | Gleiss Lutz | **stuttgart** [S F12] | ~7 [A] (a Prague office existed earlier [S F13]) / 8 [S F12] | lockstep [A] | antitrust, corporate_ma, commercial_litigation, employment, real_estate | ~110 / ~137 [A: undated snippet "€104m, 7th" in The Lawyer, about mid-2000s] | ~250 [A] | 92 (2025/26) [S F12] | not found |
| `noerr` | Nörr Stiefenhofer Lutz (renamed Noerr in 2010 [S F14]) | **munich** [S F14] | 12 [D: offices opened by 2005 per F14: Munich, Frankfurt, Dresden, Berlin, Düsseldorf, Budapest, Prague, Warsaw, Moscow, Bucharest, Bratislava, NY rep] / 10 [S F14] | merit [A] | corporate_ma, restructuring, banking_finance, antitrust, commercial_litigation, tax | ~140 / ~174 [A: back-cast from 2015 €207m [S F17]] | ~400 [A] | not published | not found |
| `cms_hasche_sigle` | CMS Hasche Sigle (German member of the CMS EEIG, founded 1999 [S F15]) | **stuttgart** [A] (big offices also in Frankfurt, Hamburg and Munich) | ~8 German [A] | merit [A] | corporate_ma, employment, real_estate, ip, energy, tax, commercial_litigation | ~180 [A: 2010/11 €212m [S F11], back-cast] | ~450 [A: 546 in 2016/17 [S F8]] | not found | not found |
| `luther` (opt.) | Luther | essen or cologne [A] | ~10 [A] | merit [A] | corporate_ma, employment, real_estate, energy | not found | not found | not found | not found |
| `heuking` (opt.) | Heuking Kühn Lüer Wojtek | **düsseldorf** [A] | ~8 [A] | merit [A] | corporate_ma, employment, real_estate, ip | not found | not found | not found | not found |
| `goerg` (opt.) | GÖRG | cologne [A] | ~5 [A] | merit [A] | restructuring, corporate_ma, real_estate | not found | not found | not found | not found |
| `flick_gocke` (opt.) | Flick Gocke Schaumburg | bonn [A] | ~6 [A] | merit [A] | tax | not found | not found | not found | not found |
| (part of TW) | Taylor Wessing (German side; the merger formed TW in 2002 [S F48]) | munich / hamburg / düsseldorf [A] | n/a | merit [A] | ip, corporate_ma, technology_privacy | not found | not found | not found | not found |

#### Benelux

| key | Name in 2005 | HQ | Offices (now) | Comp | Main practices | FY2005 rev (€m / $m) | Lawyers 2005 | Partners | PEP |
|---|---|---|---|---|---|---|---|---|---|
| `de_brauw` | De Brauw Blackstone Westbroek | **amsterdam** [S F29] | 4: Amsterdam, Brussels, London, Singapore [S F22] (a Shanghai office is also listed [S F29]) | lockstep [A] | corporate_ma, capital_markets, banking_finance, commercial_litigation, antitrust, financial_regulation | ~117 / ~146 [A: FY2006 €129m [S F27]; FY2005 assumed about 10% lower: 129/1.10 = 117; ×1.2441 = 146] | ~250 [A: 255 in 2008 [S F21]] | ~60 [S F29, undated] | not found |
| `loyens_loeff` | Loyens & Loeff (N.V., formed 2000 [S F30]) | **rotterdam** [S F30] | 11 in 10 countries [S F30] | merit [A] | tax, corporate_ma, real_estate, banking_finance, financial_regulation | ~220 [A: FY2014 €291.21m [S F26], back-cast at about 3%/yr] | ~210 Dutch [A: 212 in 2008 [S F21]] | not found | not found |
| `nautadutilh` | NautaDutilh | **amsterdam** / rotterdam [S F31] | 6: Amsterdam, Brussels, London, Luxembourg, New York, Rotterdam [S F31] | lockstep [A] | corporate_ma, banking_finance, capital_markets, commercial_litigation, real_estate | ~150 [A: FY2014 €159.86m [S F26]; it fell in 2008 [A snippet F28 caption]] | ~280 [A: 289 in 2009 [S F21]] | not found | not found |
| `stibbe` | Stibbe | amsterdam / **brussels** [A] (founded 1911 [S F29]) | Amsterdam, Brussels, Luxembourg, London, NY [A] | lockstep [A] | corporate_ma, antitrust, banking_finance, real_estate, commercial_litigation | ~80 [A: FY2014 €91.33m [S F26]] | not found | not found | not found |
| `houthoff` (opt.) | Houthoff Buruma (renamed Houthoff between 2016 and 2020: "Houthoff Buruma" in F20 (2016), "Houthoff" in F25 (2020)) [D] | **amsterdam** | 7: Amsterdam, Rotterdam, Brussels, London, New York, Houston, Singapore [S F32] | merit [A] | corporate_ma, commercial_litigation, real_estate, energy | ~92 [A: FY2007 €102m [S F28], back-cast] | ~260 [A: 263 in 2008 [S F21]] | not found | not found |
| `liedekerke` (opt.) | Liedekerke Wolters Waelbroeck Kirkpatrick (founded 1965 [S F33]) | **brussels** | Brussels, London (2007), Kinshasa (2015), Kigali (2019) [S F33] | merit [A] | commercial_litigation, international_arbitration, corporate_ma, antitrust | not found | ~100 [A] | not found | not found |
| `eubelius` (opt.) | Eubelius (founded 1994 [S F34]) | **brussels** | 3: Brussels, Kortrijk, Antwerp [S F34] | merit [A] | corporate_ma, antitrust, employment, real_estate, ip | not found | ~100 [A] | 25 partners, 22 counsel [S F34] | not found |

---

### 3. Paths: revenue (€m) and lawyers, FY2007 to FY2024

USD is shown where a fiscal-year match exists, at the brief's rates [D]. Germany's JUVE fiscal years are split (2016/17 and so on); I map a year ending mid-year to the brief year it mostly covers [A]. Where the source year differs from the brief year, I show the nearest sourced year and mark it ≈.

#### France (French offices; Décideurs or predecessor; sources F3, F4, F2)

| key | FY2007 | FY2009 | FY2012 | FY2015 | FY2018 | FY2021 | FY2024 |
|---|---|---|---|---|---|---|---|
| `bredin_prat` | not found | not found | 87.0 / 118 lawyers [S F3] = $111.9m [D] | 110.0 / 153 [S F4] = $122.0m [D] | not found | not found | 220.0 / 222 [S F2] = $238.1m [D] (2023: 198 / 217 [S F2]) |
| `darrois` | not found | not found | 50.0 / 52.5 [S F3] = $64.3m [D] | 56.0 / 60 [S F4] = $62.1m [D] | not found | not found | 103.0 / 84 [S F2] = $111.5m [D] (2023: 101 / 84) |
| `gide` (France) | not found | not found | 134.5 / 327 [S F3] = $173.0m [D] | 143.5 / 389 [S F4] = $159.2m [D]; global 2016 ≈ €190m, 503 lawyers, 104 partners [A snippet, Legal Business Euro Elite 2017] | not found | not found | 210.0 / 366 [S F2] = $227.3m [D] (2023: 194.6 / 375) |
| `de_pardieu` | not found | not found | 46.67 / 100.5 [S F3] | 62.92 / 124 [S F4] | not found | not found | 98.4 / 162 [S F2] = $106.5m [D] |
| `august_debouzy` | not found | not found | 38.0 / 101 [S F3] | 49.2 / 121 [S F4] | not found | not found | 94.0 / 150 [S F2] = $101.7m [D] |
| `cms_francis_lefebvre` | not found | not found | 159.7 / 370 [S F3] | 171.6 / 400 [S F4] | not found | not found | 200.25 / 440 [S F2] = $216.8m [D] |
| `jeantet` | not found | not found | 32.4 / 84 [S F3] | 43.87 / 101 [S F4] | not found | not found | 51.0 / 125 [S F2] |
| `lpa_law` | not found | not found | 24.8 / 86.5 [S F3] | 34.7 / 85 [S F4] | not found | not found | 48.63 / 124 [S F2] |
| `fidal` | not found | not found | 317.7 / 1,222 [S F3] | 346.1 / 1,264 [S F4] | not found | not found | 284.42 / 1,144 [S F2] |

#### Germany (German offices; JUVE through LTO and others)

| key | ≈FY2007 | ≈FY2009 | ≈FY2012 | ≈FY2015 | ≈FY2018 | ≈FY2021 | ≈FY2024 |
|---|---|---|---|---|---|---|---|
| `hengeler_mueller` | not found | not found | not found | revenue per lawyer €954.5k (2015 data) [S F52]; revenue not found | 2016/17: 232 / 248 lawyers [S F8]; 2018/19: 249 / 278 [S F9] = $294.1m [D] | 2021/22: 304.7, revenue per lawyer €946k, so about 322 lawyers (304.7/0.946) [S F7, D] = $360.5m [D] | 2023/24: 355.4 [S F5]; 2024/25: 381 [S F1, F6] = $412.4m [D], which matches the $412m and 354 lawyers in [S F18] |
| `gleiss_lutz` | not found | not found | not found | not found | 2016/17: 190 [S F8] | not found | 288.8 [S F1, given as 2024/25] **conflicts with** 318.9 ("2025", Germany) [S F12, F13]. 318.9/288.8 = 1.104, which matches the 10.4% growth in a snippet, so 288.8 is probably 2023/24 [D]. Lawyers about 400 [S F12] |
| `noerr` (firm-wide unless DE) | not found | not found | not found | 2015: 207 / 517 (DE 190 / 420) [S F17] = $229.7m [D] | 2016: 207 / 485 [S F17]; 2018 not found | 2021/22: 277.3, revenue per lawyer €699k, so about 397 lawyers [S F7, D] = $328.0m [D] | 2023: 333.1 global, 317.8 DE; 2024: 330.4 global, 322.7 DE, 540 professionals [S F16] = $357.6m [D]; 2025: 328.4 [S F14] |
| `cms_hasche_sigle` | not found | 2010/11: 212 [S F11] | not found | not found | 2016/17: 295 / 546 [S F8]; 2018/19: 323 / 549 [S F9] = $381.5m [D] | 2021/22: 400.5 [S F7] = $473.8m [D] | 2024/25: 425.9 [S F1] = $461.0m [D] |
| `heuking` | not found | not found | not found | 2015/16: 131.6 [S F10] | 2016/17: 133.4 [S F8] | not found | not found |
| `luther` | not found | not found | not found | not found | not found | not found | 2024/25: 249.3 [S F1] |

#### Benelux (firm net revenue; lawyers in Dutch offices)

| key | FY2007 | FY2009 | FY2012 | FY2015 | FY2018 | FY2021 | FY2024 |
|---|---|---|---|---|---|---|---|
| `de_brauw` | 149 [S F27] = $204.2m [D]; 2008 flat at 149 [A snippet, Advocatie] | 2009: 273 lawyers [S F21]; revenue not found | not found | 2014: 147.53 [S F26]; 2016: 301 lawyers [S F20] | not found | 2019: 167.69; 2020: 200.56 [S F25]; 298 lawyers (2020) [S F29] | 2024: 212.8 [S F22] = $230.3m [D]; lawyers 317 (1 Jan 2024), 338 (1 Jan 2025) [S F19]; 2023: about 192.7 (+9%) [A snippet; growth "nearly 9%" S F51] |
| `loyens_loeff` | not found (grew in 2008 [S F28]) | 241 lawyers [S F21] | not found | 2014: 291.21 [S F26]; 230 lawyers (2016) [S F20] | not found | 2019: 343.90; 2020: 342.54 [S F25]; 2022: 365 [S F30] | 2023: about 405 (+11%) [A snippet; growth "close to 11%" S F51]; 2024 not found; lawyers 273 (2024), 271 (2025) [S F19]; 497 firm-wide [S F30] |
| `nautadutilh` | not found (fell in 2008 [A snippet, F28 caption]) | 289 lawyers incl. 18 abroad [S F21] | not found | 2014: 159.86 [S F26]; 260 lawyers (2016) [S F20] | not found | 2019: 175.23; 2020: 178.29 [S F25] | lawyers 254 (2024), 233 (2025) [S F19]; revenue not found |
| `stibbe` | not found | not found | not found | 2014: 91.33 [S F26] | not found | 2019: 101.21; 2020: 105.60 [S F25]; 193 lawyers [S F29] | lawyers 219 (2024), 218 (2025) [S F19]; revenue not found |
| `houthoff` | 102 (revised from 106.4) [S F28] = $139.8m [D] | 2008: 112.7; 268 lawyers (2009) [S F21, F28] | 106.1 [S F32] = $136.4m [D] | 2014: 108.63 [S F26]; 231 lawyers (2016) [S F20] | not found | 2019: 122.19; 2020: 121.36 [S F25] | lawyers 270 (2024), 249 (2025) [S F19] |
| `liedekerke` | not found | not found | not found | not found | not found | not found | more than 130 lawyers [S F33]; revenue not found |
| `eubelius` | not found | not found | not found | not found | not found | not found | about 147+ lawyers: 25 partners + 22 counsel + more than 100 associates [D F34] |

#### UK and US firms' Paris, Frankfurt and Brussels offices

**Paris** (Décideurs; revenue in €m / lawyers; FY2013 from [S F3], FY2024 from [S F2]; "e" marks Décideurs' own estimate):

| Firm | FY2013 Paris | FY2024 Paris |
|---|---|---|
| Clifford Chance | 103.1 / 186 | 147.72e / 216 |
| Linklaters | 93 / 179 | 145e / 214 |
| Freshfields | 89e / 140 | 105.73e / 125 |
| Allen & Overy (A&O Shearman from 2024) | 84.9e / 148 | 155 / 188 |
| White & Case | 114.4 / 163 | not in the 2024 list [S F2] |
| Latham & Watkins | 63 / 83.5 | 135e / 122 |
| Hogan Lovells | 61.7 / 125 | 166.08e / 191 |
| Cleary Gottlieb | 58e / 92 | 89.86e / 92 |
| Skadden | 12e / 23 | 42.48e / 35 |
| Baker McKenzie | 85 / 144 | 131.66e / 166 |
| Jones Day | 45e / 106 | 82.4e / 146 |
| Weil | 42e / 64 | 98.64e / 79 |
| Willkie | 40.6 / 60 | 88.74e / 88 |
| Shearman & Sterling | 37e / 54 | (merged into A&O Shearman) |
| Herbert Smith (HSF) | 44.2 / 105 | not in the top 40 |
| Kirkland | not present (opened 2019 [S F41]) | not in the 2024 list [S F2] |
| DLA Piper | not found | not in the 2024 list [S F2] |

**Frankfurt and Germany.** German revenue in €m [S]:
- Freshfields: 334 (2010/11, F11); 368 with 450 lawyers (2016/17, F8); 442 with 508 lawyers (2018/19, F9); 467.3 (2021/22, F7); 573.3 (2024/25, F1).
- Clifford Chance: 178.4 (2015/16, F10); 175.6 (2016/17, F8). About 300 lawyers in Düsseldorf, Frankfurt and Munich today [A snippet, firm site].
- Linklaters: 191.3 (2015/16, F10); 213 (2018/19, F9); 280 (2024/25, F1).
- Hogan Lovells: 219 (2018/19, F9); 360 (2024/25, F1).
- White & Case: 138 (2016/17, F8).
- Latham: 252 (2024/25, F1).

Frankfurt-only lawyer counts: **not found**. In aggregate, NLJ 500 firms' Frankfurt headcount rose from 1,014 (2019) to 1,217 (2023) [S F44].

**Brussels.** Office lawyer counts were **not found**.

#### Band 1 tables (current Chambers; the pages show no edition year, but the page logo is 2026 [S])

- **France, Corporate/M&A, high-end:** Band 1 is Bredin Prat, Cleary Gottlieb and Darrois. Band 2 is A&O Shearman, BDGS, Clifford Chance, Freshfields, Gide and Weil [S F37].
- **Germany, Corporate/M&A, high-end:** Band 1 is Freshfields, Hengeler Mueller and Linklaters. Band 2 is Clifford Chance, Gleiss Lutz, Latham and Sullivan & Cromwell [S F38].
- **Germany, Banking & Finance:** Band 1 is Freshfields, Hengeler Mueller, Latham and Milbank. Band 2 is A&O Shearman, Clifford Chance and Linklaters [S F39].
- **EU competition (Belgium, Global guide):** Band 1 is Cleary Gottlieb, Freshfields and Latham. Band 2 is Clifford Chance, Skadden, Slaughter and May and White & Case. Band 3 includes Linklaters, HSF Kramer and Van Bael & Bellis [S F40].
- **Historical bands for 2005-2015:** not found. As a 2014 snapshot, the most productive Paris firms were Darrois, Latham, Bredin Prat and White & Case [S F3] [A: use as a proxy].

---

### 4. Events, 2005 to 2025 (firm-level, dated)

| Date | Firm | Event | Tag |
|---|---|---|---|
| 2005 | Kirkland & Ellis | Opens in Munich, its first continental European office | [A snippet] |
| 2005 (Apr-May) | Clifford Chance | Closes its Berlin office | [A snippet, Law Gazette and Legal Week 2004] |
| 2005 | Noerr | Opens a New York representative office | [S F14] |
| 2006 | Hengeler Mueller | Opens Munich, its 6th office | [S F5, F6] |
| 2007 | Noerr | Opens Kyiv | [S F14] |
| 2007 | Liedekerke | Opens London | [S F33] |
| 2007 | Linklaters | Spins out its Cologne office, 7 years after the 2000 Oppenhoff merger | [A snippet] |
| 2008 | CMS | Opens its first joint office (Russia) | [S F15] |
| 2010 | Gide | Announces closure of five international offices after a global review. The Lawyer lists Abu Dhabi, Dubai, Riyadh, Prague and Belgrade | [A snippet] |
| 2010-05-01 | Hogan Lovells | Hogan & Hartson and Lovells combine (agreed 15 Dec 2009) | [S F47] |
| 2010 | Noerr | Opens London; becomes an LLP; renamed from Nörr Stiefenhofer Lutz to Noerr | [S F14] |
| 2011 | Noerr | Opens in Alicante | [S F14] |
| 2011-12-31 | Herbert Smith, Gleiss Lutz, Stibbe | Alliance (since 2002) ends after Gleiss and Stibbe decline to merge (Nov 2011) | [S F29, F12] |
| 2012-10-01 | Herbert Smith Freehills | Formed by merger | [S F46] |
| 2012 | Taylor Wessing | Austrian firm e\|n\|w\|c joins (May) | [S F48] |
| 2013 | Hengeler Mueller | Converts to a PartG mbB | [S F5] |
| 2013 | Noerr | Kyiv office becomes independent | [S F14] |
| 2014 | Noerr | Opens Brussels | [S F14] |
| 2014-12 | Clifford Chance | Reviews its German practices; up to 9 partners face exit | [S F49] |
| 2015 | Gide | Hands its Hungary and Ukraine offices to Jeantet; later spins out Hong Kong and Vietnam | [A snippet, The Lawyer profile] |
| 2015-01 | Liedekerke | Opens a Kinshasa subsidiary | [S F33] |
| 2015 | Orrick | Cuts back its German presence substantially | [S F50] |
| 2015 | Taylor Wessing | Dutch firm Deterink merges in | [S F48] |
| 2015-11 | HSF | Announces a third German office (Düsseldorf) | [S F46] |
| 2015-12 | Freshfields | Closes Cologne; partners move to Düsseldorf | [A snippet, The Lawyer] |
| 2016 / 2017-05-01 | CMS (UK) | Cameron McKenna merges with Nabarro and Olswang. F15 dates it 2016; the effective date of 1 May 2017 is [A] | [S F15] / [A] |
| 2017-05 | Freshfields | Plans to cut German partner numbers by 20% | [S F42] |
| 2017 | Noerr | Opens Hamburg | [S F14] |
| 2018-10 / 2019-03-13 | Kirkland & Ellis | Announces Paris, then opens it as its 3rd European and 15th worldwide office | [S F41] |
| 2019-06 | Liedekerke | Opens a Kigali subsidiary | [S F33] |
| 2020-12-31 | Noerr | Converts to a PartG mbB after Brexit | [S F14] |
| 2021 | Kirkland, Reed Smith, Simpson Thacher | Launch in Brussels | [S F43] |
| 2021-11 | Gleiss Lutz | Opens London | [S F12] |
| 2022-01 | Fried Frank | Launches in Brussels, its 2nd EU office after Frankfurt | [S F43] |
| 2022-01 | Noerr | Moscow office taken over by its local team | [S F14] |
| 2022 | Hengeler Mueller | Introduces a salary-partner tier | [S F18] |
| 2023-03 | Gowling WLG | Launches in Frankfurt | [A snippet] |
| 2024-05-01 | A&O Shearman | Allen & Overy and Shearman & Sterling combine (announced 21 May 2023) | [S F45] |
| 2024 | Noerr | Exits Eastern Europe: Bratislava, Bucharest and Prague go to Kinstellar; Budapest and Warsaw go to buyouts | [S F14] |
| 2024 (by) | LPA-CGR | Renamed LPA Law | [S F2] |
| 2025-05-01 or 06-01 | HSF Kramer | Merger with Kramer Levin; Wikipedia gives both dates | [S F46, conflict] |
| 2025 | Gleiss Lutz | Its European Network (with Gide, Chiomenti and Cuatrecasas) is folded into its wider network | [S F13] |
| 2026 (beyond window) | Taylor Wessing | UK, NL and BE leave the verein and join Winston & Strawn as "Winston Taylor"; the German side stays Taylor Wessing | [S F48] |
| 2026-07-01 (beyond window) | Hogan Lovells | Combines with Cadwalader | [S F47] |

---

### Gaps

1. **Revenue for French firms before FY2012:** not found for FY2005, FY2007 and FY2009 (Décideurs and Le Magazine des Affaires archives were not reachable). The FY2005 values are back-casts [A]. The next step is the Décideurs 100 PDFs for 2008-2011 or Option Droit & Affaires.
2. **German firms' revenue for 2005-2014:** JUVE's tables and the Statista series (Hengeler and Noerr, 2009/10 onward) are paywalled. Missing: Hengeler 2005-2015, Gleiss Lutz 2005-2015, 2018 and 2021, CMS Hasche Sigle before 2010, and all years for Görg, Flick Gocke, Taylor Wessing DE and Luther before 2024. Lawyer counts for Gleiss, Noerr and CMS before 2015 are also missing.
3. **Gleiss Lutz 2024/25:** the €288.8m [S F1] and €318.9m [S F12] figures conflict. Check JUVE.
4. **Benelux revenue:** missing for 2005, 2009 and 2012 (except Houthoff), for 2018, and for 2024 (except De Brauw). Stibbe is NL plus BE, but its scope is unconfirmed. No Belgian firm revenue (Liedekerke, Eubelius) was found.
5. **PEP:** not published by any continental firm studied. Revenue per partner (Décideurs) is the only proxy.
6. **Comp models:** only Hengeler's lockstep is sourced. All others are [A].
7. **Frankfurt and Brussels office sizes** for UK and US firms: not found. Paris counts exist for FY2013 and FY2024 only. White & Case, Kirkland and DLA Piper are missing from the 2024 Paris list.
8. **Opening years:** Latham, Paul Hastings and Dentons openings in Paris and Frankfurt were not confirmed. Kirkland Frankfurt was not confirmed. Brussels openings for US firms other than the 2021-22 wave were not found.
9. **Historical Chambers bands (2005-2015)** were not found. The current bands only are sourced.
10. **Gide's global figures and offices in 2005** are [A]. The 2016 global figure of €190m with 503 lawyers comes from a snippet.

---

