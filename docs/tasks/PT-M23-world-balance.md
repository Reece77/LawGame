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

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
