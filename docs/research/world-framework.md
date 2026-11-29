# The world framework: research dossier (PT-M19 sub-task 1)

**Status:** compiled 2026-11-28 for PT-M19 (`currencies.yaml`, `fx_history.yaml`, `jurisdictions.yaml`, the seeded FX paths in `macro_seed`, ADRs PT-0021 and PT-0022). Research only; the data files cite this file's sections (for example "s1.2", "s3").

**Tags:** **[S]** seen in the cited source this session; **[D]** derived from [S] figures with the arithmetic shown; **[A]** assumed, with the basis given. "not found" means not found this session, never zero. Rates are quoted the way the Federal Reserve's H.10 release quotes them (sterling, the euro and the Australian dollar as US dollars per unit; every other currency as units per US dollar).

**Read this first: known weaknesses.**
- The monthly series are the Federal Reserve's H.10 monthly averages of daily noon buying rates, read from FRED's table pages. The Bank of England's series differ in the third decimal at most (the PT-M11 dossier, part A s5); the game uses the Fed's throughout so every currency comes from one source.
- H.10 has no series for the dirham, the Saudi riyal or the Qatari riyal. Those three are hard pegs with no recorded move in 2005-2025; their rows are the peg rates (s1.3).
- The month's **closing** rate is not in the monthly tables. The game takes each month's closing rate as the next month's average [A] (s2.3); the difference is a few tenths of a per cent in a normal month.
- Presence types and tax are at framework level only: each region's detail is PT-M20 to PT-M22's research.

---

## Source key

- **FRED-H10:** Board of Governors of the Federal Reserve System, H.10 Foreign Exchange Rates, monthly averages, as published on FRED (St. Louis Fed): [EXUSUK](https://fred.stlouisfed.org/data/EXUSUK) (US$/£), [EXUSEU](https://fred.stlouisfed.org/data/EXUSEU) (US$/€), [EXSZUS](https://fred.stlouisfed.org/data/EXSZUS) (CHF/US$), [EXJPUS](https://fred.stlouisfed.org/data/exjpus) (¥/US$), [EXCHUS](https://fred.stlouisfed.org/data/EXCHUS) (CNY/US$), [EXUSAL](https://fred.stlouisfed.org/data/EXUSAL) (US$/A$), [EXSIUS](https://fred.stlouisfed.org/data/EXSIUS) (S$/US$), [EXHKUS](https://fred.stlouisfed.org/data/EXHKUS) (HK$/US$).
- **PT-M11:** `docs/research/london-and-us-cities.md` part A s5 (sterling's annual averages, Fed series) and s6 (the UK rules).
- **UAE:** The National, "The UAE dirham has been officially pegged at 3.6725 to the US dollar since 1997" (2024-11-22); the Central Bank of the UAE's monthly FX tables (centralbank.ae).
- **Standards:** IAS 21 *The Effects of Changes in Foreign Exchange Rates*; US GAAP ASC 830 *Foreign Currency Matters*; the Limited Liability Partnerships Act 2000; the US Internal Revenue Code §§ 701, 901-904.

---

## 1. Monthly exchange rates, 2005-2025

### 1.1 The series (FRED-H10) [S]

All 252 months of each series are in `backend/data/fx_history.yaml`, copied from the FRED tables above (sterling, euro, franc, yen, yuan, Australian, Singapore and Hong Kong dollars). The game stores every rate as **US dollars per unit** (`usd_per_unit`), so the five series H.10 quotes the other way are inverted on load, exactly, as rationals (s2.1).

Checks against the PT-M11 dossier's annual sterling averages: the mean of 2008's twelve monthly averages is 1.8522 against 1.8545 there; 2016's is 1.3561 against 1.3555 [D]. The small gaps are averaging daily rates versus averaging monthly averages.

### 1.2 Range, volatility and the shocks [D]

Annualised volatility is the standard deviation of monthly log changes in US dollars per unit, times √12, over January 2005 to December 2025.

| Currency | Range (H.10 quote) | Volatility | Jul 2008 → Mar 2009 | May → Oct 2016 | Dec 2021 → Sep 2022 |
| --- | --- | --- | --- | --- | --- |
| GBP | 1.1320-2.0701 $/£ | 7.3% | 1.9888 → 1.4170, **-28.8%** | 1.4524 → 1.2330, **-15.1%** | 1.3303 → 1.1320, **-14.9%** |
| EUR | 0.9853-1.5759 $/€ | 7.1% | -17.2% | -2.6% | -12.4% |
| CHF | 0.7800-1.3110 CHF/$ | 7.5% | -11.0% | -1.0% | -5.4% |
| JPY | 76.64-157.86 ¥/$ | 7.9% | +9.2% (the yen rose) | +4.8% | -20.6% |
| CNY | 6.0509-8.2765 CNY/$ | 3.1% | 0.0% (re-pegged at 6.83, Jul 2008 to Jun 2010) | -3.0% | -9.3% |
| AUD | 0.6218-1.0781 $/A$ | 9.2% | -30.7% | +4.1% | -6.8% |
| SGD | 1.2089-1.6981 S$/$ | 4.1% | -11.1% | -1.1% | -3.6% |
| HKD | 7.7497-7.8498 HK$/$ | 0.5% | +0.6% | +0.1% | -0.6% |

Columns 4-6 are the change in the currency's US-dollar value over the window (negative: the currency fell against the dollar).

### 1.3 The dollar pegs and their bands

| Currency | Peg | Band | Since | Source |
| --- | --- | --- | --- | --- |
| HKD | 7.80 HK$/$ (Linked Exchange Rate System) | 7.75-7.85, the convertibility undertakings on both sides | 18 May 2005 (a one-sided 7.80 undertaking before) | FRED-H10 [S]: every month 2005-2025 lies in 7.7497-7.8498 |
| AED | 3.6725 AED/$ | none published; the central bank holds the rate | November 1997 | UAE [S] |
| SAR | 3.75 SAR/$ | none published | 1986 | [A] widely reported; the Saudi Central Bank has defended it through 2008, 2015-16 and 2020 |
| QAR | 3.64 QAR/$ | none published | 2001 (Emiri decree) | [A] widely reported |
| CNY | managed: a reference rate with a daily band (±0.3% from July 2005, ±0.5% 2007, ±1% 2012, ±2% 2014) | not a peg in 2005-2025 except the de facto 6.83 hold of July 2008 to June 2010 | 21 July 2005 (the end of the 8.2765 peg) | FRED-H10 [S] for the levels; the band steps [A] from the PBoC's announcements as widely reported |

For the game [A]: the Gulf pegs are held exactly at their rate; the Hong Kong dollar moves inside 7.75-7.85; the yuan is not pegged after 2025 (a low-volatility float, s2.2).

---

## 2. How the game uses the rates

### 2.1 Units [D]

A rate is held as an exact rational, **US dollars per unit** of the currency (the H.10 quote, inverted where H.10 quotes units per dollar). Money in each currency is integer minor units: two decimals for every currency here except the yen, which has none (ISO 4217).

### 2.2 After 2025: the seeded paths [A]

PT-0015 already seeds the world after December 2025 from the save. Each floating currency's log value against the dollar follows an AR(1) around its December 2025 level with the s1.2 volatility (sterling 7.3%, euro 7.1%, franc 7.5%, yen 7.9%, Australian dollar 9.2%, Singapore dollar 4.1%, yuan 3.1%), mean-reverting slowly (a half-life of about three years [A]: purchasing-power arguments pull real rates back over years, not months). The pegs hold (AED, SAR, QAR exactly; HKD inside its band). A seeded recession (PT-0015) moves sterling, the euro and the Australian dollar down and the yen and franc up for its first year, in proportion to 2008's moves (s1.2) scaled by the recession's depth [A].

### 2.3 Average and closing rates [S, A]

IAS 21 (para. 39-40) and ASC 830 translate a foreign operation's income and expenses at the rates on the dates of the transactions (an average rate for the period is allowed when rates do not move much), and its assets and liabilities at the closing rate; the difference goes to other comprehensive income and accumulates in equity (the translation reserve, or cumulative translation adjustment) [S, standards]. The game posts each month's income and expenses at the month's average (the H.10 monthly average) and translates the month-end balance sheet at the month's closing rate, taken as the next month's average [A].

---

## 3. How international law firms report

- **US firms** are partnerships (LLPs or general partnerships) that report revenue and profit per equity partner in **US dollars**. Their foreign offices are branches, or local entities in a verein or a network; their foreign results reach the firm's dollar accounts at the month's rates [S·general, the AmLaw 100 methodology publishes in dollars].
- **UK firms** are LLPs under the Limited Liability Partnerships Act 2000 and publish accounts in **sterling**; for US league tables their figures are converted at the fiscal year's average rate (the PT-M11 dossier, part A s5).
- **Translation, not hedging, moves a firm's dollar PEP.** A US firm with a share *s* of its profit earned in sterling sees its dollar PEP move by about *s* × the change in the pound, all else equal [D]: profit in pounds × the rate. Its London costs (salaries, rent) are also in pounds, so a fall in sterling cuts dollar revenue and dollar costs together and moves dollar profit by the profit share, not the revenue share. Hedging is out of this milestone (a later one).

**The size T19 will use (for the product manager's approval)** [D]: with London's share of profit *s*, sterling's falls give PEP changes of about *s* × -28.8% (July 2008 to March 2009) and *s* × -15.1% (May to October 2016). A firm with 40% of its profit in London: about -11.5% and -6.0% of dollar PEP from the currency alone.

---

## 4. Foreign-firm presence types (framework level)

The frame needs five presence types; PT-M20 to PT-M22 attach each city's rules to them.

| Type | What the firm may do | Where it is the rule (2005-2025) [A, the region milestones will source each] |
| --- | --- | --- |
| **Representative office** | Liaison and advice on home and international law; no local law, no local court work; usually a cap on foreign staff | PRC (foreign law firm representative offices, regulations of 2001-2002) |
| **Association** | A formal tie to a local firm, which does the local-law work; fees shared under the rules | Saudi Arabia before its 2010s-2020s liberalisation; Japan's joint enterprises before 2005 |
| **Joint venture** | A joint law venture with a local firm, local-law work through the local partner | Singapore (joint law ventures), the Shanghai free-trade zone's joint operations (2014) |
| **Licensed foreign firm** | A licence to practise in permitted areas, local law sometimes through locally qualified employees | Singapore's qualifying foreign law practices (from 2008), Japan's registered foreign lawyers (gaiben), the DIFC, ADGM and the QFC |
| **Full practice** | Practise local law through locally admitted lawyers, as a local firm | England and Wales (foreign firms may practise through solicitors and registered foreign lawyers; PT-M11 s6), the US states, Australia, Hong Kong (registered foreign firms, local law through Hong Kong solicitors) |

Conditions the frame must carry for each type [A]: whether a licence is needed and how long it takes; a minimum share of local partners (or a cap on foreign ones); which practices are open; whether local-law work is allowed; and from when (rules change on dates: ownership already does, ADR PT-0010).

The **United States** and **England and Wales** are this milestone's two jurisdictions, both full practice for a US firm: a US firm practises English law in London through English-qualified solicitors (PT-M11's admissions and training contracts), as in v2.

---

## 5. Tax on a partnership's foreign profits (framework level)

- **US partnerships are transparent** (IRC § 701): the firm pays no federal income tax; partners pay on their shares, wherever earned, with a credit for foreign tax (IRC §§ 901-904) [S, statute]. Some cities tax the firm itself (New York City's unincorporated business tax, 4% [A]).
- **UK LLPs are transparent** for income tax (LLP Act 2000 s 10); the partners pay; a foreign firm's London branch profits are taxable in the UK, attributed to its partners [S, statute].
- **For the game** [A]: the firm-level tax is a jurisdiction's rate on the profit of the offices in it (0% for the US and England and Wales, as in v2, where partners' own tax is outside the firm's books); a jurisdiction with an entity-level tax on a branch (some of PT-M20 to PT-M22's) gives it a rate. Double-tax relief is assumed complete (partners' personal tax is not modelled).

---

## Gaps

- The Bank of England's own monthly series was not read; the Fed's is used throughout (s1.1).
- The Saudi and Qatari pegs' dates and rates are [A] from wide reporting, not a central bank page read this session.
- Month-end (closing) rates were not found in monthly form; the next month's average stands in (s2.3).
- Presence types' city-by-city rules and dates are PT-M20 to PT-M22's.
