"""A matter's governing law (PT-M19d; ADR PT-0022 13).

Each matter records the law it is under: local law (`LOCAL_LAW`, the law of its office's
jurisdiction) or another jurisdiction's (a jurisdictions.yaml key: US law, English law ...). It
is drawn at intake from the practice and the client: the office's jurisdiction lists other-law
shares by practice (`laws`), a large client's shares are scaled by `geo.law_large_factor`
(cross-border work), and the remainder is local law. Stream `governing_law` (161), keyed
(client id, n): the client's n-th named matter drawn this month. A jurisdiction with no shares
for the practice draws nothing: every matter of the US and England and Wales is under local
law, as before.
"""

from __future__ import annotations

from ptk.sim.data_models import Balance, GameData
from ptk.sim.geo.jurisdictions import BP, LOCAL_LAW, JurisdictionDef
from ptk.sim.matters.models import Client, Matter
from ptk.sim.streams import RngFactory


def law_weights(
    jurisdiction: JurisdictionDef, practice: str, client: Client, balance: Balance
) -> list[tuple[str, float]]:
    """(law, share in bp) for the other laws, by key; empty: all local law."""
    shares = jurisdiction.law_shares(practice)
    if not shares:
        return []
    k = balance.geo.law_large_factor if client.size_class == "large" else 1.0
    out = [(law, bp * k) for law, bp in sorted(shares.items())]
    total = sum(w for _, w in out)
    if total > BP:  # scaled past the whole: the shares fill it in proportion
        out = [(law, w * BP / total) for law, w in out]
    return out


def draw_law(
    rng: RngFactory,
    turn: int,
    n: int,
    matter: Matter,
    client: Client,
    jurisdiction: JurisdictionDef | None,
    data: GameData,
    balance: Balance,
) -> str:
    """The matter's governing law (stream governing_law, keyed (client id, n); no draw where
    the jurisdiction gives no other-law shares)."""
    if jurisdiction is None:
        return LOCAL_LAW
    weights = law_weights(jurisdiction, matter.practice, client, balance)
    if not weights:
        return LOCAL_LAW
    u = float(rng.stream(turn, "governing_law", client.id, n).random()) * BP
    acc = 0.0
    for law, w in weights:
        acc += w
        if u < acc:
            return law
    return LOCAL_LAW
