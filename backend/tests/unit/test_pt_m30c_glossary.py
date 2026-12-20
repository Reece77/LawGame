"""PT-M30c sub-task 2: the glossary (data/glossary.yaml) loads, each entry's own words are found by
its patterns, and the API serves it read-only. Help text names no hidden value (CLAUDE.md 10)."""

from __future__ import annotations

import re

from fastapi.testclient import TestClient

from ptk.api.app import create_app
from ptk.glossary import load_glossary
from tests.conftest import DATA_DIR

# The brief's examples: each must have an entry.
REQUIRED = {"pep", "wip", "realisation", "leverage", "lockstep", "points", "abs", "difc"}
HIDDEN_WORDS = ("hidden", "true value", "true merit", "potential ability", "secret")


def test_the_glossary_loads_and_each_term_is_found_by_its_own_patterns() -> None:
    terms = load_glossary(DATA_DIR)
    assert set(terms) >= REQUIRED
    names = [t.term.lower() for t in terms.values()]
    assert len(names) == len(set(names)), "one entry per term"
    for key, t in terms.items():
        assert any(re.search(p, t.term) for p in t.match), (key, t.term)
        assert not any(w in t.text.lower() for w in HIDDEN_WORDS), key


def test_the_api_serves_the_glossary() -> None:
    body = TestClient(create_app()).get("/api/glossary").json()
    assert [t["id"] for t in body] == list(load_glossary(DATA_DIR))
    assert set(body[0]) == {"id", "term", "text", "match"}
