"""PT-M19's acceptance check that a US-only firm's results do not move (brief: "cash, revenue,
PEP and every balance match the pre-PT-M19 build month by month, on seeds 1-3, comparing values
rather than hashes").

`record(seed)` plays the `steady` strategy (which never opens an office) for the standard
campaign in memory and returns each month's values: the player's cash, revenue, trailing
profit and PEP, and every firm's ledger balance by account in US dollars. The fixture
`tests/fixtures/us_only_values.json.gz` was recorded on the build before PT-M19's ledger change
(`uv run python -m ptk.balance.us_only --write`); `tests/balance/test_us_only.py` replays and
compares it month by month, naming the first value that differs.
"""

from __future__ import annotations

import argparse
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Final

from ptk.balance.game import PLAYER, Game, start_game
from ptk.balance.state_cache import loaded, strategy

SEEDS: Final = (1, 2, 3)
STRATEGY: Final = "steady"
FIXTURE: Final = (
    Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "us_only_values.json.gz"
)
SCALARS: Final = ("turn", "cash", "revenue", "revenue_12m", "profit_12m", "pep")

type MonthValues = dict[str, object]


def usd_balances(game: Game) -> dict[str, int]:
    """Every firm's balance by account in US dollars, keyed "firm:account" (zero rows left out).
    Before PT-M19 every balance was in dollars; after it a US-only firm's are too."""
    out: dict[str, int] = {}
    for key, amount in game.balances.items():
        firm, account = key[0], key[1]
        currency = key[2]
        if currency != "USD":
            raise AssertionError(f"a US-only run holds {currency} on {firm}:{account}")
        if amount:
            out[f"{firm}:{account}"] = out.get(f"{firm}:{account}", 0) + amount
    return dict(sorted(out.items()))


def record(seed: int) -> list[MonthValues]:
    data, balance = loaded()
    game = start_game(data, balance, seed)
    script = strategy(STRATEGY)
    months: list[MonthValues] = []
    for _ in range(balance.campaign.standard_turns):
        if game.state.ended:
            break
        script(game)
        game.turn()
        if game.state.geo.firm_offices(PLAYER):
            raise AssertionError(f"seed {seed}: the {STRATEGY} strategy opened an office")
        m = game.months[-1]
        months.append(
            {
                "turn": m.turn,
                "cash": m.cash_cents,
                "revenue": m.revenue_cents,
                "revenue_12m": m.revenue_12m_cents,
                "profit_12m": m.profit_12m_cents,
                "pep": m.pep_cents,
                "balances": usd_balances(game),
            }
        )
    return months


def _balances(month: MonthValues) -> dict[str, int]:
    value = month["balances"]
    assert isinstance(value, dict)
    return value


def pack(runs: dict[str, list[MonthValues]]) -> bytes:
    """The fixture: per seed the scalars by month, the balance keys once and each month's
    balances as the change from the month before (gzipped JSON)."""
    out: dict[str, object] = {}
    for seed, months in runs.items():
        books = [_balances(m) for m in months]
        keys = sorted({k for b in books for k in b})
        rows = [[b.get(k, 0) for k in keys] for b in books]
        deltas = [rows[0]] + [
            [b - a for a, b in zip(rows[i - 1], rows[i], strict=True)] for i in range(1, len(rows))
        ]
        out[seed] = {
            "keys": keys,
            "scalars": [[m[f] for f in SCALARS] for m in months],
            "deltas": deltas,
        }
    return gzip.compress(json.dumps(out, separators=(",", ":")).encode(), 9, mtime=0)


def unpack(blob: bytes) -> dict[str, list[MonthValues]]:
    raw = json.loads(gzip.decompress(blob))
    runs: dict[str, list[MonthValues]] = {}
    for seed, run in raw.items():
        keys, months = run["keys"], []
        row = [0] * len(keys)
        for scalars, delta in zip(run["scalars"], run["deltas"], strict=True):
            row = [a + d for a, d in zip(row, delta, strict=True)]
            month: MonthValues = dict(zip(SCALARS, scalars, strict=True))
            month["balances"] = {k: v for k, v in zip(keys, row, strict=True) if v}
            months.append(month)
        runs[seed] = months
    return runs


def first_difference(want: list[MonthValues], got: list[MonthValues]) -> str | None:
    for i, (w, g) in enumerate(zip(want, got, strict=False)):
        for key in w:
            if w[key] != g.get(key):
                if key == "balances":
                    wb, gb = w[key], g[key]
                    assert isinstance(wb, dict) and isinstance(gb, dict)
                    diffs = sorted(k for k in set(wb) | set(gb) if wb.get(k) != gb.get(k))
                    return f"month {i} ({w['turn']}): balances differ at {diffs[:5]}"
                return f"month {i} ({w['turn']}): {key} {w[key]} != {g.get(key)}"
    if len(want) != len(got):
        return f"months played: {len(want)} recorded, {len(got)} now"
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="record the fixture")
    args = parser.parse_args()
    with ProcessPoolExecutor() as pool:
        runs = dict(zip(map(str, SEEDS), pool.map(record, SEEDS), strict=True))
    if args.write:
        FIXTURE.write_bytes(pack(runs))
    else:
        want = unpack(FIXTURE.read_bytes())
        for seed in map(str, SEEDS):
            diff = first_difference(want[seed], runs[seed])
            print(f"seed {seed}: {diff or 'unchanged'}")


if __name__ == "__main__":
    main()
