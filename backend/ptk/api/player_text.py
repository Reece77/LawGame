"""PT-M30f (issue 70, A-9, A-15, A-23, B-11, C-7): the last pass over text a player reads.

The simulation writes some sentences with a practice's key, a count it cannot agree with ("1
years guaranteed"), a person's id or a client's name twice, and thousands of such lines sit in
saves already played. Rewriting them where they are shown fixes old saves too and changes no
simulated value: display only, on text the player was going to see anyway.

`clean` is idempotent and leaves text it does not recognise alone. A screen that shows engine
text passes it through here (tests/unit/test_pt_m30f_player_text.py runs every inbox template
with a count of one and raw keys; e2e/m30f.spec.ts reads every screen).
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Final

from ptk import loader
from ptk.sim.state import GameState

_MILESTONE = re.compile(r"\s*\(PT-M\d+[a-z]?\)|,\s*PT-M\d+[a-z]?(?=\))|PT-M\d+[a-z]?'s")
# a snake_case word on its own: never part of a path, an address or a longer token
_RAW_KEY = re.compile(r"(?<![\w/@.{])[a-z]+(?:_[a-z0-9]+)+(?![\w/@}])")
_IRREGULAR: Final = {
    "people": "person",
    "bonuses": "bonus",
    "pitches": "pitch",
    "searches": "search",
    "bodies": "body",
}
_NOUNS: Final = (
    "years|months|weeks|days|hours|points|seats|offices|lawyers|partners|associates|candidates|"
    "clients|matters|cases|instructions|contracts|trainees|solicitors|referees|relationships|"
    "offers|proposals|decisions|votes|approaches|firms|rivals|hires|staff members|events|items|"
    "errors|deadlines|people|bonuses|pitches|searches"
)
_VERBS: Final = {
    "are": "is",
    "have": "has",
    "were": "was",
    "arrive": "arrives",
    "join": "joins",
    "begin": "begins",
    "leave": "leaves",
    "want": "wants",
}
_ONE = re.compile(
    r"(?<![\d.,$£€/-])(?<!band )(?<!stage )(?<!Stage )\b1 ((?:(?!of\b|and\b)[a-z][a-z'-]* ){0,3}?)"
    rf"({_NOUNS})\b(?: ({'|'.join(_VERBS)})\b)?"
)
_ONE_OF = re.compile(r"\b(1 of (?:its|their|your|the|our)(?: [a-z'-]+){1,3}) (are|have|were)\b")
_NOBODY_LEADS = re.compile(r"[Nn]obody leads on -\. The top: nobody yet\.")
_SUBMITTED = re.compile(r"The firm submitted (with|without) a March submission")
_CLINIC = re.compile(r"(^|[.!?] )?\bClinic Director\b")
_MONEY = re.compile(r"[$£€][\d,]{4,}\.00\b")  # a salary to the cent
_NO_CUT = re.compile(r"\bcut its rates 0%")
# event words that claim what the engine does not know (B-11, B-12): the stored words are part of
# the state, so they are corrected here
_WORDS: Final = (
    (re.compile(r"^A quiet month on the street$"), "Out of the headlines"),
    (
        re.compile(
            r"The legal press has little to say this month, and neither do your rivals\. "
            r"A good month"
        ),
        "The legal press has little to say about the firm this month. A good month",
    ),
    (
        re.compile(r"For once nothing is on fire at (.+?)\. The associates have noticed"),
        r"No decision is waiting on your desk this month. The associates at \1 have noticed",
    ),
    (
        re.compile(r"Bring in a jury consultant and run a mock trial"),
        "Bring in a trial consultant and run a mock hearing",
    ),
)
_TWICE = re.compile(r"\b([A-Z][^:]{3,60}?)(?= )([^:]{1,60}? )\1: ")
_ID = re.compile(r"\b(person|matter|client) (\d+)\b")


@lru_cache(maxsize=1)
def _labels() -> dict[str, str]:
    data = loader.game_data()
    out = {p.key: p.label for p in data.practices}
    out.update({r.key: r.label for r in data.roles if "_" in r.key and r.key not in out})
    return out


def _word(match: re.Match[str]) -> str:
    key = match.group(0)
    return _labels().get(key, key.replace("_", " "))


def _singular(match: re.Match[str]) -> str:
    middle, noun, verb = match.groups()
    one = _IRREGULAR.get(noun, "approach" if noun == "approaches" else noun.removesuffix("s"))
    return f"1 {middle}{one}" + (f" {_VERBS[verb]}" if verb else "")


def clean(text: str) -> str:
    """The text as a player should read it (module docstring)."""
    if not text:
        return text
    text = _MILESTONE.sub(lambda m: "the" if m.group(0).endswith("'s") else "", text)
    text = _RAW_KEY.sub(_word, text)
    text = _ONE.sub(_singular, text)
    text = _ONE_OF.sub(lambda m: f"{m.group(1)} {_VERBS[m.group(2)]}", text)
    text = _NOBODY_LEADS.sub("No firm is ranked yet.", text)
    text = _SUBMITTED.sub(
        lambda m: "The firm made " + ("a" if m.group(1) == "with" else "no") + " March submission",
        text,
    )
    text = _CLINIC.sub(
        lambda m: (
            "the clinic's director" if m.group(1) is None else f"{m.group(1)}The clinic's director"
        ),
        text,
    )
    text = _MONEY.sub(lambda m: m.group(0).removesuffix(".00"), text)
    for said, meant in _WORDS:
        text = said.sub(meant, text)
    return _NO_CUT.sub("trimmed its rates", text)


def clean_title(text: str) -> str:
    """`clean`, and a client's name said once: "Setback for X as X: Buyout ends badly" reads
    "Setback for X as Buyout ends badly"."""
    return _TWICE.sub(lambda m: m.group(1) + m.group(2), clean(text))


def name_ids(text: str, state: GameState) -> str:
    """A refusal's "person 40" as the name the player knows them by; an id the player's firm
    does not know reads "that person"."""

    def named(match: re.Match[str]) -> str:
        kind, number = match.group(1), int(match.group(2))
        if kind == "person":
            person = next((p for p in state.people if p.id == number), None)
            if person is None or state.reveal(state.player.id, number) is None:
                return "that person"
            return f"{person.first_name} {person.last_name}"
        if kind == "matter":
            matter = state.market.matter(number)
            known = matter is not None and matter.firm_id == state.player.id
            return matter.name if matter is not None and known else "that matter"
        return next((c.name for c in state.market.clients if c.id == number), "that client")

    return _ID.sub(named, text)
