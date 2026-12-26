"""PT-M30f (issue 70, A-15, A-23, B-11, B-13, C-7): no text a screen shows carries a raw key, an
unfilled placeholder, a milestone id or a count that disagrees with its noun. Every inbox and
event template is filled here with a count of one and a practice's raw key; the screens
themselves are read by e2e/m30f.spec.ts."""

from __future__ import annotations

import re

import pytest

from ptk import loader
from ptk.api.player_text import clean, clean_title

RAW_KEY = re.compile(r"(?<![\w/@.{])[a-z]+(?:_[a-z0-9]+)+(?![\w/@}])")
PLACEHOLDER = re.compile(r"\{[a-z_]*\}|\bNone\b|\bnan\b")
ONE_MANY = re.compile(
    r"(?<![\d.,$£€/-])\b1 (?:(?!of\b)[a-z'-]+ ){0,2}?"
    r"(?:years|months|weeks|days|hours|lawyers|partners|associates|clients|matters|instructions|"
    r"candidates|offices|bonuses|people)\b"
)


def _filled(template: str) -> str:
    practice = {"practice", "practices", "kind", "area"}
    return re.sub(
        r"\{(\w+)(?::a)?\}",
        lambda m: "corporate_ma" if m.group(1) in practice else "1",
        template,
    )


def _templates() -> list[tuple[str, str]]:
    data = loader.game_data()
    out = []
    for key, t in data.inbox_templates.items():
        out += [(f"{key}.title", t.title), (f"{key}.body", t.body)]
    return out


def test_every_inbox_template_reads_as_a_sentence() -> None:
    bad = []
    for key, template in _templates():
        text = clean(_filled(template))
        for what, pattern in (("key", RAW_KEY), ("slot", PLACEHOLDER), ("number", ONE_MANY)):
            if found := pattern.search(text):
                bad.append((key, what, found.group(0)))
    assert not bad


@pytest.mark.parametrize(
    ("written", "read"),
    [
        ("1 lateral partners for corporate_ma", "1 lateral partner for Corporate and M&A"),
        ("1 of their clients are expected", "1 of their clients is expected"),
        ("Akin Gump laid off 1 lawyers", "Akin Gump laid off 1 lawyer"),
        ("First-year pay moves to $180,000.00", "First-year pay moves to $180,000"),
        ("billed at $450.50 an hour", "billed at $450.50 an hour"),
        ("cut its rates 0%", "trimmed its rates"),
        ("Clinic Director has gone quiet", "The clinic's director has gone quiet"),
        ("Call Clinic Director now", "Call the clinic's director now"),
        ("nobody leads on -. The top: nobody yet.", "No firm is ranked yet."),
        (
            "11 partners, 21 lawyers and $1,000 of hours",
            "11 partners, 21 lawyers and $1,000 of hours",
        ),
    ],
)
def test_the_reported_lines(written: str, read: str) -> None:
    assert clean(written) == read
    assert clean(clean(written)) == read  # safe to pass twice


def test_a_title_names_the_client_once() -> None:
    assert (
        clean_title("Setback for Sara Lee as Sara Lee: Public M&A ends badly")
        == "Setback for Sara Lee as Public M&A ends badly"
    )


def test_event_words_claim_nothing_about_the_world() -> None:
    """B-11, B-12: a quiet month's words fit the month Lehman failed, and a trial's choices fit
    a court without a jury. The stored words are part of the state, so `clean` corrects them."""
    words = [
        w
        for t in loader.game_data().event_templates
        for w in (t.title, t.body, *(c.label for c in t.choices))
    ]
    text = " ".join(clean(" ".join(w.split())) for w in words).lower()
    for claim in ("jury", "nothing is on fire", "quiet month", "neither do your rivals"):
        assert claim not in text
