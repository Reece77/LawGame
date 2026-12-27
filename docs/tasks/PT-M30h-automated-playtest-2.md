# PT-M30h: Automated playtest 2

**Goal:** measure whether PT-M30e and PT-M30f fixed what the first automated playtest found. PT-M30d scored the game 5 of 10 ("would you start a new game tomorrow"), with partner retention the first thing to fix and delegation scored 1. This replays the same four sessions on the same seeds and saves, through PT-M30d's harness, and scores them again.

**Source:** `docs/playtest/2026-12-automated.md` and its harness (`docs/playtest/harness/`) · **Depends on:** `pt-m30f-done` · **Lane:** G, beside PT-M30g (alone in the simulation). Writes only under `docs/playtest/`; changes no game code, test, balance key or golden snapshot. Does not write to `Reece77/sim-core`.

## Sub-tasks (commit after each)

1. **Replay** sessions A-D with PT-M30d's harness on current `main` (seed 42; `pt-2008`; a copy of `pt-2008`; `pt-2022`), updating the harness only where screens moved.
2. **Score again,** with the same sheet and anchors; for every area, the old score, the new one and the evidence.
3. **Check every finding:** each of PT-M30d's bug-log and confusion items marked fixed, partly fixed or still present, with a screenshot for the Majors.
4. **The report** `docs/playtest/2026-12-automated-2.md`: the comparison, new findings with owners (PT-M31, PT-M32 or a new design item), and the ten worst problems still left.

## Acceptance criteria

- [ ] All four sessions replayed to their stopping points, with screenshots.
- [ ] Every area has an old and a new score with evidence; every old finding has a status.
- [ ] The diff touches `docs/playtest/` only.
- [ ] Merge with `Milestone-Tag: pt-m30h-done` once `check` and `e2e` are green.
