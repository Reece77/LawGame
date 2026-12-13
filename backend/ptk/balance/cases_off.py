"""PT-M30a switched off, for the identity check (the brief: "with merit off, results are
identical").

`off` drops balance.yaml's `cases` section: every hook PT-M30a added is then an exact no-op, so a
game plays exactly as on `main` before PT-M30a (tests/fixtures/pt_m30a_off_hashes.json: the
state cache as recorded there, `main` at 7a5fa1f). A later milestone that changes results on
purpose re-records it with PT-M30a off (`off_hashes`), with its reason in CHANGELOG.md.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Final

from ptk.balance.game import start_game
from ptk.sim.data_models import Balance, GameData

OFF_FILE: Final = (
    Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "pt_m30a_off_hashes.json"
)


def off(data: GameData, balance: Balance) -> tuple[GameData, Balance]:
    return data, balance.model_copy(update={"cases": None})


def off_hashes(job: tuple[str, int], turns: int | None = None) -> list[str]:
    """As `state_cache.run_hashes`, with PT-M30a off."""
    from ptk.balance import state_cache as m30
    from ptk.balance.report import SCENARIO
    from ptk.balance.seats import fill_seats

    name, seed = job
    turns = m30.TURNS if turns is None else turns
    data, balance = off(*m30.loaded())
    game = start_game(data, balance, seed, SCENARIO)
    script = m30.strategy(name)
    digester = m30.Digester()
    out: list[str] = []
    while game.state.turn < turns and not game.state.ended:
        if name != "do_nothing":
            fill_seats(game)
        script(game)
        game.turn()
        out.append(m30.month_digest(digester, game))
    return out


def off_recorded() -> dict[str, list[str]]:
    recorded: dict[str, list[str]] = json.loads(Path(OFF_FILE).read_text())
    return recorded
