# PT-M21: Asia-Pacific

**Goal:** the firm can open in Hong Kong, Singapore, Tokyo, Beijing and Shanghai, and Sydney, each under rules that differ more than anywhere else in the game. China never lets a foreign firm practise PRC law: it may hold representative offices, and from 2014 an association with a Chinese firm in Shanghai's free-trade zone. Singapore licenses qualifying foreign firms to practise some Singapore law. Japan admits foreign lawyers as gaikokuho-jimu-bengoshi, who may employ Japanese lawyers. Hong Kong is open, with its dollar pegged to the US dollar. Australia is open, and its large firms combined with international firms in 2010-2012. The capital-markets cycle in Hong Kong and China drives much of the region's demand.

**Outline:** `docs/v3-outline.md` (phase 1) · **Spec:** §10.4, §18 · **ADRs:** PT-0008, PT-0010, PT-0013, PT-0014, PT-0015, PT-0021, PT-0022 · **Depends on:** PT-M19 (`pt-m19-done`) for the research dossier (sub-task 1); PT-M19c and PT-M19d (`pt-m19d-done`: regions as data, then the frame's rule hooks) for everything after it · **Lane:** B, beside PT-M20 (A) and PT-M22 (C)

## Lane

- **Owns:** Asia-Pacific's rows in `jurisdictions.yaml`, `cities.yaml`, `bar_rules.yaml` and `currencies.yaml` (HKD, SGD, JPY, CNY and AUD are PT-M19's: add nothing it has); rules providers for the PRC, Singapore and Japan (`ptk/sim/geo/rules/asia_pacific.py`); the region's real rivals in `firms.yaml` and their history (including Australia's 2010-2012 combinations); the region's notables; its demand series in `macro_history.yaml` and their seeded paths, added as new series only; an `asia` strategy in its own balance module; RNG ids **180-189**; ADR **PT-0024** if needed.
- **Owns (added by PT-M19c, ADR PT-0022 7-11):** Asia-Pacific's rows in `regions.yaml` (one region or more: countries, hub, macro series, names pool, schools); their names pools in `names.yaml`, real clients under their region key in `clients.yaml regional_clients`, school tiers in `schools.yaml` (`region`), local courts and arbitral seats in `courts.yaml` (named by the jurisdiction's `court` and `arbitration`), local pay scales in `bar_rules.yaml scales` (named by the jurisdiction's `scale`), any registration bars (`registration_of`, `registration_from`) and each jurisdiction's `career_path`. `bar_rules.yaml london_scale` is now `scales.london`, and `clients.yaml uk_clients` is now `regional_clients.uk`. The frame-literal guard (`tests/unit/test_frame_literals.py`) must stay green: no region, city, country, scale, currency or court key as logic.
- **Hooks to use (added by PT-M19d, ADR PT-0022 12-18):** governing law (`jurisdictions.yaml laws`: the foreign-law share of each office's work) with `asia_pacific.py`'s `may_take` (no PRC-law work by a foreign firm; Singapore's permitted areas, or `practices` where a presence row can say it) and `may_staff` (Japanese-law work only by a bengoshi the office employs); `licence` (Singapore's QFLP: cost and months), `foreign_cap` and `local_partner_bp` (enforced on hires, transfers and intake; Hong Kong's 1:1 ratio in the provider if a cap cannot say it); dated rows with `notice_months` for changes to an open office (the provider's `orders` for anything the data's conversion cannot say); the registration bars' own `registration_cost_cents`; city series (`cities.yaml macro`: Hong Kong's listings against Sydney's resources) and their seeded paths in `balance.yaml macro.seeded.regional.series`; providers registered by an import line in `ptk/sim/geo/rules/__init__.py`.
- **Must not edit:** the frame, another region's rows, existing practices' keys or existing macro series (as PT-M20's brief).
- **Shared files:** as PT-M20's brief.

## Out of scope

India (closed to foreign firms until its 2023 rules; a v4 candidate), Korea, and listing in Australia (PT-M24).

## Sub-tasks (commit after each)

1. **Research dossier** `docs/research/asia-pacific.md` (sources, S/D/A): the rules for foreign firms, 2005-2034 (PRC representative offices under the 2001-2002 regulations, the limits on foreign lawyers, the Shanghai free-trade-zone joint operations and associations from 2014; Singapore's qualifying foreign law practice licences from 2009 and joint law ventures; Japan's gaiben rules and the 2005 change allowing them to employ bengoshi; Hong Kong's registered foreign firms and associations with local firms; Australia's open market); market size by practice and city in 2005; rates, salaries and leverage against New York; the capital-markets cycle (Hong Kong listings, the 2015 China market fall, the 2021 restrictions on tech listings), Japan's outbound M&A, Singapore's arbitration (SIAC); the real rivals by city with Chambers bands and revenue where published, and Australia's combinations (King & Wood Mallesons, Herbert Smith Freehills, Ashurst, Norton Rose Fulbright, the Allens-Linklaters alliance). **ADR PT-0013:** firm-level facts only.
2. **Data and providers:** the five jurisdictions on the frame; the PRC's provider refuses PRC-law work by a foreign firm always, and its association only from the dossier's date and in Shanghai's zone; Singapore's licences open the permitted areas of Singapore law; Japan's gaiben may employ bengoshi, who do the Japanese-law work.
3. **Demand:** new driver series for the region (Hong Kong and China capital markets, Japan outbound M&A, Singapore arbitration and funds, Australian resources) from the dossier to 2025, seeded after; the region's clients' wallets.
4. **Rivals:** the region's real rivals at real scale, pinned to history to 2025, with Australia's combinations as history events; T11 holds for them.
5. **Strategy and readings:** an `asia` strategy (steady opening Hong Kong in 2007 and Singapore in 2010); read T1-T19 on seeds 1-40 with it in the field.
6. **Screens:** the five cities with presence types and their limits shown ("no PRC-law work"); e2e: open a Beijing representative office and see PRC-law matters refused; open Singapore with a licence.

## Acceptance criteria

- [ ] No foreign firm ever does PRC-law work, in any month to 2034 (property test over 30-year runs); the Shanghai association exists only from its dated start (test).
- [ ] Singapore licences open only their permitted areas; Japan's gaiben rules hold (tests).
- [ ] The HKD peg holds within its band to 2034 (PT-M19's test, extended to the region's offices' books).
- [ ] The region's capital-markets cycle shows in Hong Kong's demand (2007's peak, 2008, 2015, 2021) against the dossier (printed on seeds 1-40).
- [ ] The region's real rivals hold T11's ±15% to 2025 (seeds 1-40).
- [ ] T1-T19 hold on seeds 1-40 under CLAUDE.md §12; no hidden value reaches the API or a prompt; no real person is attached to misconduct (tests).
- [ ] T12: median of five at most 200 ms in December 2025 and at most 250 ms in December 2034, including a case with a Hong Kong office.
- [ ] `make check`, `make e2e` and the nightly green; `Milestone-Tag: pt-m21-done`.

## Manual check (Reece)

From `pt-2008`, open Hong Kong in 2009 and Beijing in 2011, and win capital-markets work through 2015.

## Decisions made

(The session records its decisions here.)

## Follow-ups

(The session records follow-ups here.)
