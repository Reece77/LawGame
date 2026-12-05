# PT-M25: The Big Four and ALSPs

**Goal:** law firms stop being the only competitors. The Big Four's legal arms are large in Europe, Asia-Pacific and the Gulf, strong in tax, employment, immigration and routine corporate work, but barred from most US practice. They also may not act for their own audit clients. Alternative legal service providers (ALSPs) and offshore processing centres take the work technology exposed (PT-M14): document review, contracts, compliance and managed services. Clients build their own in-house teams and keep work back. The firm can fight, partner (outsourcing review to an ALSP) or build its own low-cost centre.

**Outline:** `docs/v3-outline.md` (phase 2) · **ADRs:** PT-0008 (rivals pinned to history), PT-0013, PT-0022, PT-M14's tasks and exposure, new **PT-0027** if a rival kind needs one · **Depends on:** `pt-m23a-done` for building; sub-task 1 may start at once · **Lane:** B, beside PT-M24 (A) and PT-M26 (C). Does not write to `Reece77/sim-core`.

## Lane

- **Owns:** `ptk/sim/competitors/` (new rival kinds: Big Four legal arms, ALSPs, offshore centres; clients' in-house teams), their data and history, the audit-independence rule, the outsourcing and own-centre actions, a `centre` strategy in its own balance module, the market screen's new rivals, RNG ids **310-319**.
- **Must not edit:** law-firm rivals' existing keys (PT-M27's), PT-M14's task exposure (read it), another lane's systems.

## Sub-tasks (commit after each)

1. **Research dossier and frame check** `docs/research/big-four-and-alsps.md`: the Big Four's legal networks by country and year (headcount, revenue where published, what each could practise), the US barrier and Arizona's 2025 licence for a Big Four firm; auditor-independence rules on legal services to audit clients (the SEC's and the EU's); the ALSP market's size and growth to 2025, its leading providers, and which tasks they took; offshore centres and law firms' own centres (Belfast, Manchester, India); in-house teams' growth and their share of legal spend. Firm-level facts only. **Frame check:** list every hook the frame lacks. If any is missing, stop and report before building.
2. **Big Four legal arms:** rival firms of a new kind, pinned to history to 2025 where history is known, with their practices, regions and rates; barred where the rules bar them; never acting for an audit client (the audit relationship is client data).
3. **ALSPs and offshore centres:** they bid for PT-M14's exposed tasks at their cost and win by price and capacity; the firm may outsource a matter's exposed tasks to one (cheaper, slower to start, with a quality risk) or build its own centre (capital cost, a lower cost per hour, and a centre in a cheaper city).
4. **In-house teams:** clients' teams grow by sector and era and keep a share of work back; a firm with secondments (spec ideas) or panel status loses less.
5. **Strategy and readings:** a `centre` strategy (steady building its own low-cost centre in 2011); read T1-T21 on seeds 1-40.
6. **Screens:** the market screen shows the new competitors and their shares; the Matter screen offers outsourcing; e2e: outsource a review to an ALSP and open an own centre.

## Acceptance criteria

- [ ] No Big Four arm practises where the dated rules bar it, nor acts for an audit client (property tests).
- [ ] The Big Four's and ALSPs' shares of the work they compete for stay inside the dossier's band to 2025 (printed; proposed as T23 for the product manager's approval).
- [ ] Outsourcing and an own centre each cut the cost of exposed work, at the dossier's size, and neither is dominant: `centre` is best on no more than 60% of seeds (printed and gated).
- [ ] Law-firm rivals still hold T11 to 2025 (seeds 1-40).
- [ ] T1-T21 hold on seeds 1-40 under CLAUDE.md §12; T12 by PT-M23a's gate.
- [ ] `make check`, `make e2e`, the nightly and `determinism` green; `Milestone-Tag: pt-m25-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
