"""PT-M30c sub-task 4: every inbox item links to the screen that resolves it. Every template in
data/inbox_templates.yaml has a screen, every link kind has one, and each is a route the front end
serves (frontend/src/App.tsx)."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from ptk.api.inbox_links import item_screen, template_screen
from ptk.sim.log import LINK_KINDS
from tests.conftest import DATA_DIR

APP = Path(__file__).resolve().parents[3] / "frontend" / "src" / "App.tsx"


def _routes() -> set[str]:
    """The game's routes in App.tsx, with `:param` segments as a wildcard."""
    paths = re.findall(r'<Route path="([a-z/:A-Za-z-]+)"', APP.read_text(encoding="utf-8"))
    return {p for p in paths if not p.startswith("/")} | {""}


def _served(screen: str, routes: set[str]) -> bool:
    path = screen.split("?")[0]
    for route in routes:
        parts, want = route.split("/"), path.split("/")
        if len(parts) == len(want) and all(
            p.startswith(":") or p == w for p, w in zip(parts, want, strict=True)
        ):
            return True
    return path == "" or path in routes


def _templates() -> list[str]:
    with (DATA_DIR / "inbox_templates.yaml").open(encoding="utf-8") as fh:
        return list(yaml.safe_load(fh)["templates"])


def test_every_template_names_a_screen_the_front_end_serves() -> None:
    routes = _routes() | {"inbox"}
    missing = [t for t in _templates() if template_screen(t) is None]
    assert not missing, missing
    for template in _templates():
        screen = item_screen(None, None, template)
        assert screen and _served(screen, routes), (template, screen)


def test_every_link_kind_names_a_screen_and_detail_links_open_their_page() -> None:
    routes = _routes() | {"inbox"}
    for kind in LINK_KINDS:
        screen = item_screen(kind, 7, "no_such_template")
        assert screen and _served(screen, routes), (kind, screen)
    assert item_screen("matter", 12, "settlement_offer") == "matters/12"
    assert item_screen("person", 3, "resigned") == "people/3"
    assert item_screen("rival", 4, "rival_approach") == "market/rivals/4"
    assert item_screen("trial", 9, "trial_listed") == "trials/9"
    assert item_screen("finance", None, "capital_offer") == "capital"
    assert item_screen("automation", 40, "automation_digest") == "automation?month=40"
    assert item_screen(None, None, "family_married") == "family"
    assert item_screen(None, None, "election_won") == "partnership"
