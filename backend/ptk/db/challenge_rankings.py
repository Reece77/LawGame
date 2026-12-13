"""PT-M29 sub-task 4: the challenge rankings kept per save directory (design note Part C).

One row per finished challenge game (save, challenge, start, difficulty, result, month, score),
in `rankings.json` beside the saves and outside any save, so deleting a save keeps its row. Each
challenge keeps its `challenges.rankings_kept` best rows: successes by score, then the earlier
month; failures after every success, latest first. A save's row is written once: replaying a
finished game's turn (it cannot) or recording again changes nothing.

Not PT-M16's league tables (`ptk/sim/rankings/`): those are the world's lists inside a save.
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

log = logging.getLogger(__name__)

RANKINGS_FILE: Final = "rankings.json"
VERSION: Final = 1  # tunable-exempt: the file's format

type Result = Literal["success", "failure"]


@dataclass(frozen=True, slots=True)
class ChallengeRow:
    save: str  # the save's slug
    firm_name: str
    challenge: str  # a scenarios.yaml challenge id
    start: str  # the scenario id
    difficulty: str
    result: Result
    year: int  # the month the challenge was judged
    month: int
    score: int  # 0 for a failure


def _order(row: ChallengeRow) -> tuple[int, int, int, int, str]:
    if row.result == "success":
        return (0, -row.score, row.year, row.month, row.save)
    return (1, -row.year, -row.month, 0, row.save)


def read_rankings(save_dir: Path) -> list[ChallengeRow]:
    """Every kept row, by challenge, best first. A missing or unreadable file is no rows (it is
    the player's own file beside the saves; a broken one is logged and rewritten on the next
    record)."""
    path = save_dir / RANKINGS_FILE
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        rows = [ChallengeRow(**r) for r in raw["rows"]]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        log.warning("ignoring unreadable %s: %s", path, exc)
        return []
    return sorted(rows, key=lambda r: (r.challenge, *_order(r)))


def kept(rows: list[ChallengeRow], keep: int) -> list[ChallengeRow]:
    """Each challenge's `keep` best rows, by challenge, best first."""
    out: list[ChallengeRow] = []
    for challenge in sorted({r.challenge for r in rows}):
        mine = sorted((r for r in rows if r.challenge == challenge), key=_order)
        out += mine[:keep]
    return out


def record(save_dir: Path, row: ChallengeRow, keep: int) -> bool:
    """Add a finished game's row (once per save and challenge) and keep each challenge's best
    `keep`; written atomically. True when the row was new."""
    rows = read_rankings(save_dir)
    if any(r.save == row.save and r.challenge == row.challenge for r in rows):
        return False
    rows = kept([*rows, row], keep)
    save_dir.mkdir(parents=True, exist_ok=True)
    body = json.dumps({"version": VERSION, "rows": [asdict(r) for r in rows]}, indent=2)
    fd, tmp = tempfile.mkstemp(dir=save_dir, prefix=".rankings-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "\n")
        os.replace(tmp, save_dir / RANKINGS_FILE)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return True
