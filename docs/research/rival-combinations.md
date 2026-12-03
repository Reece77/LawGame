# Large law firm combinations, 2005-2025: how many crossed regions (PT-M23 item 3)

**Purpose.** From January 2026 rivals merge in free play (`ptk/sim/rivals/mergers.py`). PT-M22 found that a free-play target could come from any region with no control over how often. This note sets the share of free-play mergers whose target sits in another of the game's regions (`balance.yaml mergers.rival.free_cross_region_bp`) from the combinations of 2005-2025.

**Tags:** S = sourced in `docs/research/law-firm-mergers.md` (its reference in brackets); A = general knowledge, from memory, not re-verified in this session; D = derived here.

## Scope

- **Combinations of the kind free play makes:** a large firm (the game's modelled population: the AmLaw 100 and Global 200-type firms, the Magic Circle and the regional champions) combining with another firm of about 100 lawyers or more, as a merger, a verein or a full absorption. Small acquisitions (about 80% of all US deals, `law-firm-mergers.md` s1 note 8) are out: free play's target is at most half the buyer's size but is a modelled rival, not a boutique.
- **Regions are the game's** (`regions.yaml`): the US, the UK, France, Germany, the Benelux, Hong Kong, the PRC, Singapore, Japan, Australia, the UAE, Saudi Arabia and Qatar. A combination is cross-region when the two firms' headquarters sit in different regions. Canada is not modelled, so combinations with a Canadian firm are left out (Norton Rose + Ogilvy Renault 2011 and + Macleod Dixon 2012; Gowling Lafleur Henderson + Wragge Lawrence Graham 2016). Dentons 2013 counts, through Salans (Paris).
- Bingham McCutchen's partners joining Morgan Lewis (2014) was a mass lateral hire, not a combination (S [29]), and is left out.

## The combinations

| Year | Combination | Regions | Cross-region | Tag |
| --- | --- | --- | --- | --- |
| 2005 | DLA + Piper Rudnick Gray Cary (DLA Piper) | UK + US | yes | A |
| 2005 | Kirkpatrick & Lockhart + Nicholson Graham | US + UK | yes | A |
| 2006 | Thelen Reid & Priest + Brown Raysman | US + US | no | A |
| 2007 | Kirkpatrick & Lockhart Nicholson Graham + Preston Gates (K&L Gates) | US + US | no | S [20] |
| 2007 | Dewey Ballantine + LeBoeuf Lamb (Dewey & LeBoeuf) | US + US | no | S [19] |
| 2007 | Reed Smith + Richards Butler | US + UK | yes | S [21] |
| 2007 | Locke Liddell & Sapp + Lord Bissell & Brook (Locke Lord) | US + US | no | A |
| 2008 | Mayer Brown + Johnson Stokes & Master | US + HK | yes | A |
| 2010 | Hogan & Hartson + Lovells (Hogan Lovells) | US + UK | yes | S [22] |
| 2010 | Sonnenschein + Denton Wilde Sapte (SNR Denton) | US + UK | yes | A |
| 2010 | Norton Rose + Deacons (Australia) | UK + AU | yes | A |
| 2011 | Squire Sanders + Hammonds | US + UK | yes | A |
| 2011 | Edwards Angell Palmer & Dodge + Wildman Harrold | US + US | no | A |
| 2012 | Herbert Smith + Freehills | UK + AU | yes | S [27] |
| 2012 | King & Wood + Mallesons (KWM) | PRC + AU | yes | S [33] |
| 2012 | Ashurst + Blake Dawson | UK + AU | yes | S [32] |
| 2012 | Bryan Cave + Holme Roberts & Owen | US + US | no | A |
| 2012 | Pinsent Masons + McGrigors | UK + UK | no | A |
| 2013 | SNR Denton + Salans + Fraser Milner Casgrain (Dentons) | US/UK + FR (+ CA) | yes | S [25] |
| 2013 | Norton Rose + Fulbright & Jaworski | UK + US | yes | S [24] |
| 2013 | K&L Gates + Middletons | US + AU | yes | A |
| 2013 | SJ Berwin joins KWM | UK + PRC/AU | yes | S [33] |
| 2014 | Squire Sanders + Patton Boggs | US + US | no | S [28] |
| 2014 | Wragge & Co + Lawrence Graham | UK + UK | no | A |
| 2015 | Dentons + Dacheng | US/UK + PRC | yes | S [26] |
| 2015 | Dentons + McKenna Long & Aldridge | US + US | no | A |
| 2015 | Locke Lord + Edwards Wildman | US + US | no | A |
| 2016 | Blank Rome + Dickstein Shapiro | US + US | no | A |
| 2017 | CMS Cameron McKenna + Nabarro + Olswang | UK + UK | no | S [34] |
| 2017 | Arnold & Porter + Kaye Scholer | US + US | no | A |
| 2017 | Eversheds + Sutherland Asbill & Brennan | UK + US | yes | A |
| 2017 | Womble Carlyle + Bond Dickinson (Womble Bond Dickinson) | US + UK | yes | A |
| 2018 | Bryan Cave + Berwin Leighton Paisner (BCLP) | US + UK | yes | S [35] |
| 2020 | Troutman Sanders + Pepper Hamilton | US + US | no | S [12] |
| 2020 | Faegre Baker Daniels + Drinker Biddle | US + US | no | A |
| 2021 | Holland & Knight + Thompson & Knight | US + US | no | A |
| 2024 | Allen & Overy + Shearman & Sterling | UK + US | yes | S [30] |
| 2025 | Troutman Pepper + Locke Lord | US + US | no | A |
| 2025 | Herbert Smith Freehills + Kramer Levin | UK/AU + US | yes | S [31] |
| 2025 | McDermott Will & Emery + Schulte Roth & Zabel | US + US | no | A |

## Reading

- **40 combinations: 21 across regions, 19 within one** (D). Share across regions: **52.5%** (D).
- By decade: 2005-2014, 15 of 24 across (63%); 2015-2025, 6 of 16 (38%) (D). The transatlantic and Australian waves of 2010-2013 drive the first decade; the US domestic wave (2015-2025) the second.
- **The count is incomplete on the domestic side** (A). Trackers give roughly 1-5 US combinations of two 100+ lawyer firms a year (`law-firm-mergers.md` s1 note 8), so 2005-2025 had more domestic deals of that size than the 16 US + US rows above; most of the missing ones are between mid-size firms below the game's modelled population. Counting every US 100+/100+ deal at 3 a year would put the share near a quarter (D: 21 / (21 + 63 + 4) = 24%). Counting only combinations with a Global 200-type firm on at least one side, as above, gives about half.

## Decision for the game

`mergers.rival.free_cross_region_bp: 5000` (D, rounded from 52.5%): free play's buyers are the modelled large firms (`free_personalities`, weighted by revenue), so the list above, which keeps a large firm on at least one side, is the comparable population. The reading is printed by the balance run's long runs as `PT-M23.cross_region` (every free-play merger 2026-2034 over every `<strategy>-30y` run, pooled, with its binomial interval).
