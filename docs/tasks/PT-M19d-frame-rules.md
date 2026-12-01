# PT-M19d: Frame rules, the hooks the regions need

**Goal:** PT-M19c made regions data. The three region dossiers (PT-M20 to PT-M22, "Decisions made" in each brief) then found rules the frame still **cannot express**: it checks local rules only when an office opens, it has no notion of a matter's governing law, it gives each city one jurisdiction, and it has no way to lead a case through a local advocate. This milestone adds those hooks once, generically, so that each region lane writes only data and its own rules provider. With every hook at its default, the US and London behave exactly as now.

**Sources:** PT-M20's frame list (F9-F11, F13, F17, F21, F22), PT-M21's ("Rules the providers cannot enforce" and "Demand"), PT-M22's decision 2 · **ADRs:** PT-0022 (amend) · **Depends on:** `pt-m19c-done` · **Lane:** runs alone. PT-M20 to PT-M22 close their dossiers' gaps meanwhile and resume from sub-task 2 at `pt-m19d-done`. Does not write to `Reece77/sim-core` (a Tech Startup Tycoon session is adopting it). Partner Track pins v0.4.0 from PT-M19e (ADR PT-0023), which merged first: events are `ptk/sim/firmevents/` on `simcore.events`, and hiring and org run on `simcore.hiring` and `simcore.org`.

## The hooks

1. **Rules apply while an office runs, not only when it opens.** A monthly check of each open office against its jurisdiction's dated rules (a provider can order a presence to convert, shrink or close, with notice months), and the presence conditions enforced: `licence` (cost and months to grant), `local_partner_bp`, `foreign_cap` (the hire or transfer that would break it is refused) and `local_law_allowed`. Examples it must allow: Saudi associations converting by their deadline; UK-only solicitors losing EU rights in January 2021.
2. **A matter's governing law.** Each matter records whether it is under local law, US law, English law or another jurisdiction's, drawn at intake from the practice and the client. A provider's `may_take(state, office, matter)` and `may_staff(state, office, person, matter)` are consulted at intake and staffing, with the state, office and matter in hand. Examples: no PRC-law work by a foreign firm; Singapore's permitted areas; Japanese-law work only by a bengoshi the office employs; EU competition work needs a Brussels presence.
3. **More than one jurisdiction in a city.** A city lists its jurisdictions; an office chooses one when it opens (Dubai: the DIFC or onshore; Abu Dhabi: the ADGM or onshore; Doha: the QFC or onshore). Local courts and arbitral seats belong to jurisdictions, not cities.
4. **Who may appear and lead, by provider.** Admission routes per jurisdiction (registration as a foreign lawyer, an aptitude test, the bar exam), the registered-foreign-lawyer rule as data for any jurisdiction (not England and Wales's alone), and dated rights (an admission's right can end on a date for a person without another admission). Courts open to a group of jurisdictions, dated (the EU courts).
5. **A local advocate.** When no one in the firm may appear in a court, the firm may still lead the case by instructing a local advocate, charged to the case at the jurisdiction's rate, with a small effect on the case set in `balance.yaml`. A provider can make it mandatory (onshore Gulf courts).
6. **Demand by region.** Seeded paths after 2025 for regional multipliers (PT-0015), a series per city where a region's cities differ (Hong Kong's listings against Sydney's resources), and region-only drivers for a practice (EU competition, sovereign work) without a new global practice.

## Acceptance criteria

- [ ] With every hook at its default, golden snapshots and the state cache are **unchanged and never re-recorded**; every existing test passes unweakened; the US-only check is unchanged.
- [ ] A fixture region, added as data and a stub provider, shows each hook working: an office ordered to convert by a dated rule; a foreign-cap hire refused; local-law work refused at intake; a two-jurisdiction city whose office picks one; a case led through a mandatory local advocate; a dated right that ends; a regional series seeded after 2025 (tests).
- [ ] PT-M19c's literal guard stays green; ADR PT-0022 amended; `docs/data-dictionary.md` updated; each region brief gets a line naming the hooks it should use.
- [ ] T12: median of five at most 200 ms in December 2025 and at most 250 ms in December 2034.
- [ ] `make check`, `make e2e` and the nightly green; `Milestone-Tag: pt-m19d-done`.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
