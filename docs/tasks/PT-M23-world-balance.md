# PT-M23: World balance

**Goal:** close v3's phase 1 with a world that plays as well as the US did at the end of v2. A firm that opens abroad can win the work its city is known for, real clients sit in their home cities, rivals combine across regions only as often as real firms did, London earns its keep in the 2010s, and each region's strategy is a believable path rather than a trap. The misses carried from v2 are fixed or brought back, and the first global targets are set.

**Outline:** `docs/v3-outline.md` (phase 1b) · **Rules:** CLAUDE.md §12 · **ADRs:** PT-0012, PT-0014, PT-0015, PT-0021, PT-0022 · **Depends on:** PT-M20 (`pt-m20-done`) and PT-M21 (`pt-m21-done`); PT-M22 has merged · **Lane:** runs alone. It owns every system and key the earlier milestones passed on under §12 rule 6, the frame included (`ptk/sim/geo/`). It does not write to `Reece77/sim-core` unless a `sim-core` change is unavoidable; then it stops and asks, because Tech Startup Tycoon's sessions share that repository.

## The work list

Each item is fixed, or brought back with a table. Sources are the region briefs' "Decisions made" and "Follow-ups".

1. **Foreign offices get their city's work** (PT-M20 and PT-M22). Panel reviews offer a client's sector's top three practices, not the city's mix, so a new office abroad gets specialist work only through lifted partners' clients. Brussels drew no competition matter to 2015 on seeds 1-5, and Dubai's litigators none in 72 months before the client split. Make intake draw on the office city's practice mix.
2. **Real clients have home cities** (`make_city_clients`). A region's real clients are now made in every city of the region, which is why Europe and the Gulf were split into one region per country. Give each real client a home city; keep the country regions unless a merge back is cleaner, and say which.
3. **Cross-region rival mergers** (PT-M22). After 2025, free-play merger targets come from any region (a US rival absorbed Hadef & Partners on seed 1). Set the cross-border share from a dossier on 2005-2025 combinations.
4. **London's viability in the 2010s** (PT-M19). London's office was loss-making before the 2016 referendum on 14 of 33 seeds.
5. **Stable ids for real judges** (PT-M22). New courts renumber real judges, so every region moves the state hash. Key them so a new court changes nothing else.
6. **Region strategies.** `europe`, `asia` and `gulf` are each a believable path. The `gulf` strategy dissolves on seed 3 and Dubai loses money on seed 2; Brussels earns little under `europe`.
7. **A hook for local-headquarters rules** (PT-M22). Saudi Arabia's regional-headquarters rule (government work only for firms with a Riyadh office, from 2024) was folded into demand. Add a generic provider hook, if the cost is small, or leave it and say why.
8. **v2's carried misses:** T3.lawyers, T4.steady, T6.partners, T13 (with PT-M20's decomposition), T14 and PT-M14.fixed_fees, plus every non-strict expected failure owned by PT-M23.
9. **Global targets.** Propose for the product manager's approval, each with a dossier source: **T20**, global reach costs PEP (a firm with most of its revenue outside the US earns less PEP than a US-focused firm of the same revenue, in real firms' band); **T21**, the share of the top 100 global firms' revenue earned outside the US in 2015 and 2025, against the dossier. Read T1-T21 on seeds 1-40.
10. **Speed and CI.** Add a timing case for a firm with offices in all four regions. Keep `check`, `e2e`, the nightly and `determinism` inside their limits.

## Acceptance criteria

- [ ] A new office opened with a lifted partner in its city's leading practice draws a matter in that practice within 24 months on at least 80% of seeds (Brussels in competition, Dubai in litigation, Hong Kong in capital markets; printed per city).
- [ ] Every real client lives in its home city (test); no client draws demand in another country's city.
- [ ] Cross-region rival mergers after 2025 run at the dossier's share (printed).
- [ ] London's office is profitable in 2014-2015 on at least 70% of seeds where the firm opened it before 2012 (printed; the threshold is the product manager's proposal, to be checked against the dossier first).
- [ ] A new court leaves every real judge's id unchanged (test).
- [ ] Each region strategy survives to 2025 on at least 75% of seeds, and its first foreign office is profitable by its fifth year on at least 60% (printed and gated).
- [ ] T1-T21 pass on seeds 1-40, or have a known-miss row Reece approved after the session brought the table; no expected failure owned by PT-M23 remains.
- [ ] T12: median of five at most 200 ms in December 2025 and at most 250 ms in December 2034, including the four-region case; every CI workflow inside its limit.
- [ ] The US-only check (fixture firms through December 2025) still passes; golden snapshots are regenerated once, with the reasons in `CHANGELOG.md`.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m23-done`.

## Manual check (Reece)

Start a fresh game, open London in 2009 and Hong Kong in 2011, and play to 2020; read the Offices screen and the firm's PEP through 2016.

## Decisions made

1. **A foreign office's work (item 1).** Big-matter RFPs draw their practice from the client's own wallets: a city client's in its city's demand, a home client's in its sector mix (`rivals/rfp.client_mix`). Panel reviews keep the sector practices (with city wallets the firm lost its anchor client as incumbent: Brussels fell to 28%). The balance scripts pitch one local RFP a month in each office city, staffed with that city's lawyers first (`moves.pitch_rfps(local_n=1)`). A lifted team brings its book (`geo.lift_book_share` 0.6 -> 1.0, `lift_portability` [0.55, 0.9] -> [0.8, 1.0]); the clients that follow arrive at a relationship of `geo.lift_relationship` [70, 90] and leave the lifted-from rival's panel. Brussels' antitrust mix 4.0 -> 12.0 (cities.yaml; [A]: EU competition is Brussels' leading practice, europe.md part B s1.4 and s2 price it as the city's premium work, and no market survey sizes it). Readings, seeds 1-40, share of seeds read (office opened and alive 24 months): baseline Brussels 14/40, Dubai 20/40, Hong Kong 37/40; final Brussels 32/36 (89%), Dubai 30/36 (83%), Hong Kong 36/36 (100%). `lift_months` 3 was tried and read worse; kept at 6.
2. **Real clients' home cities (item 2).** `RealClientDef.city` (default the region's hub): ADNOC, Etisalat, ADIA, Mubadala, NBAD and First Gulf Bank in Abu Dhabi, Baosteel in Shanghai. The country regions stay as they are (no merge back).
3. **Cross-region rival mergers (item 3).** `mergers.rival.free_cross_region_bp: 5000` from docs/research/rival-combinations.md (21 of 40 large combinations 2005-2025 crossed regions, 52.5%). Read on 12 steady long runs: 13 of 21 free-play mergers crossed (62%, within the binomial interval); printed by the balance run as `PT-M23.cross_region`.
4. **Real judges' ids (item 5).** Real judges are keyed by their judges.yaml row from `REAL_JUDGE_BASE` (100,000; successors odd), so a court added anywhere leaves them unchanged; generated judges must stay below the base (`bench` raises).
5. **A local-headquarters hook (item 7).** `RulesProvider.needs_office`: Saudi Arabia's provider refuses government and real clients' work to a firm with no Riyadh office from January 2024 (the RHQ programme); intake skips them (`presence.absent_refusal`). Other providers return None.
6. **Global targets (item 9; the product manager, 2026-12-03).** Dossier: docs/research/global-targets.md. **T20**: in December 2015, among the modelled firms of $1-3bn revenue (the player included), the median PEP of firms headquartered outside the US over US firms' is 0.45-0.80 (sourced 0.59-0.73 by the split used); December 2025 printed, guarded positive. **T21**: the non-US-headquartered share of the top 100's revenue is 15-30% in December 2015 and 2025 (sourced 19-24%). Both are measured by headquarters, because neither the sources nor the game split a firm's revenue by country.
7. **London's threshold (item 4; the product manager, 2026-12-03).** 70% kept: the dossier (Legal Business' Global London reports) has US firms' London offices growing and profitable by 2014-2015 and nothing supports a lower bar. A firm dissolved before 2016 counts as a miss.
8. **Rivals' economics (the product manager, 2026-12-03).** Reading T20 showed UK rivals' 2015 PEP a third to a half of the real one and most of them loss-making by 2025: costs grew 3.5% a year in dollars while their dollar revenue followed sterling, and every pinned firm's costs outgrew its path's revenue per lawyer. Now (a) a rival's costs, and its free-play rates, move with its home currency's dollar rate (`economy.fx_change`); (b) while a rival follows history its cost per lawyer moves with its path's revenue per lawyer, so it keeps its 2005 margin (`economy.path_rpl_change`); (c) growth admits `rivals.growth_equity_factor` 0.4 of the personality's equity share (2005-2015 the dossier's firms added 0-0.16 equity partners a new lawyer). Seed 1, December 2015, game against the Global 100: Kirkland PEP $3.66M ($3.61M), Latham $2.92M ($2.91M), Linklaters $1.99M ($2.15M), Clifford Chance $1.49M ($1.88M), Sullivan & Cromwell $2.86M ($3.87M); equity partners within about 15% of G1's.
9. **History's double counts.** A&O Shearman and Hogan Lovells counted the absorbed firm's people twice (the outside merger added its lawyers, then the absorption added 70% of them again; A&O Shearman ran at 45% utilisation and lost $5bn a year). The absorption now runs first and the outside merger tops up to the path; A&O Shearman's `lawyers_added` 3100 -> 0. A rename or outside merger may move a firm's headquarters (`HistoryEventDef.hq`): A&O Shearman to London.
10. **Office scripts keep their partners (items 4 and 6).** On london-lift seed 4 all three lifted partners were poached within 20 months and the office then lost money every year. A sensible player counters an approach to an office partner whose book covers the offer: at the offer, with a seat and a year's guarantee more (`moves.keep_office_partners`); not again while an earlier counter's guarantee runs (stacked counters at 120% of the offer locked in guaranteed pay that dissolved 26 of 39 london-lift firms). London's trainees are offered only while the office is busy.

## Follow-ups

(The session records follow-ups here.)
