"""PT-M30c sub-task 4: the screen that resolves each inbox item, as a route under `/game/{slug}/`
(`""` is the Overview). Read-only presentation: it reads an item's link and template and
changes nothing.

An item linked to one person, matter, client, rival or trial opens that page. Otherwise the
item's template names its screen: every template in `data/inbox_templates.yaml` has one, so an
item never links nowhere (tests/unit/test_pt_m30c_inbox_links.py fails on a template without).
"""

from __future__ import annotations

from typing import Final

# Exact templates first (where a prefix below would choose wrongly), then prefixes.
_EXACT: Final[dict[str, str]] = {
    "rates_rose": "finance",
    "bill_disputed": "finance",
    "padding_found": "finance",
    "profit_allocated": "partnership",
    "stage_reached": "org",
    "firm_dissolved": "history",
    "partners_dissolve": "partnership",
    "partners_meeting": "partnership",
    "adviser_opinion": "founder",
    "press_moment": "press",
    "claim_made": "press",
    "claim_kept": "press",
    "claim_broken": "press",
    "case_opened": "risk",
    "case_closed": "risk",
    "padding_reviewed": "risk",
    "fee_suit": "risk",
    "trust_shortfall_found": "risk",
    "matter_refused": "offices",  # a jurisdiction's rules refused the work
    "outsourcing_error": "matters",
    "practice_entered": "practices",
    "talk_held": "conversations",
    "trial_listed": "trials",
    "insolvent": "finance",
    "pitch": "inbox",  # answered on its card in the inbox
    "world_news": "market",
}
_PREFIXES: Final[tuple[tuple[str, str], ...]] = (
    ("candidates_", "recruitment"),
    ("summer_", "recruitment"),
    ("offer_", "recruitment"),
    ("campus_", "recruitment"),
    ("class_", "recruitment"),
    ("resigned", "people"),
    ("laid_off", "people"),
    ("employee_", "people"),
    ("tag_", "people"),
    ("retained", "people"),
    ("bonuses_", "people"),
    ("matter_", "matters"),
    ("settlement_", "matters"),
    ("deadline_", "matters"),
    ("waiver_", "matters"),
    ("counter_", "matters"),
    ("expert_", "matters"),
    ("case_", "matters"),
    ("pro_bono_", "matters"),
    ("introduction_", "clients"),
    ("client_", "clients"),
    ("rfp_", "market"),
    ("rival_", "market"),
    ("covenant_", "finance"),
    ("revolver_", "finance"),
    ("cfo_", "finance"),
    ("vote_", "partnership"),
    ("partner_", "partnership"),
    ("told_", "partnership"),
    ("moved_", "partnership"),
    ("lateral_", "partnership"),
    ("mp_", "partnership"),
    ("election_", "partnership"),
    ("seat_", "org"),
    ("short_time_", "org"),
    ("pitch_", "org"),
    ("exco_", "org"),
    ("foundation_", "founder"),
    ("bar_office_", "founder"),
    ("annuity_", "founder"),
    ("succession_", "founder"),
    ("family_", "family"),
    ("tables_", "rankings"),
    ("league_", "rankings"),
    ("places_", "rankings"),
    ("directory_", "rankings"),
    ("submission_", "rankings"),
    ("area_", "automation"),
    ("auto_", "automation"),
    ("automation_", "automation"),
    ("ai_", "technology"),
    ("product_", "technology"),
    ("office_", "offices"),
    ("bar_", "offices"),
    ("training_", "offices"),
    ("trainee", "offices"),
    ("claim_", "risk"),
    ("policy_", "risk"),
    ("inquiry_", "risk"),
    ("arbitration_", "risk"),
    ("capital_", "capital"),
    ("merger_", "mergers"),
    ("verein_", "mergers"),
    ("portfolio_", "finance"),
    ("paccar_", "finance"),
    ("facility_", "finance"),
    ("alumni_", "alumni"),
    ("government_", "alumni"),
    ("bench_", "alumni"),
    ("secondee_", "alumni"),
)
# A link kind's screen, for a template this table does not know (none today).
_KINDS: Final[dict[str, str]] = {
    "person": "people",
    "finance": "finance",
    "candidate": "recruitment",
    "search": "recruitment",
    "matter": "matters",
    "client": "clients",
    "rfp": "market",
    "rival": "market",
    "partnership": "partnership",
    "org": "org",
    "pitch": "inbox",
    "rankings": "rankings",
    "press": "press",
    "automation": "automation",
    "event": "inbox",
    "tech": "technology",
    "offices": "offices",
    "risk": "risk",
    "mergers": "mergers",
    "alumni": "alumni",
    "trial": "trials",
}
# Kinds whose id names a page of its own.
_DETAIL: Final[dict[str, str]] = {
    "person": "people",
    "matter": "matters",
    "client": "clients",
    "rival": "market/rivals",
    "trial": "trials",
}


def template_screen(template: str) -> str | None:
    """The screen a template's news belongs to, or None for a template this table lacks."""
    if template in _EXACT:
        return _EXACT[template]
    return next((screen for prefix, screen in _PREFIXES if template.startswith(prefix)), None)


def item_screen(link_kind: str | None, link_id: int | None, template: str) -> str:
    """The route (under `/game/{slug}/`) of the screen that resolves an inbox item."""
    if link_kind in _DETAIL and link_id is not None:
        return f"{_DETAIL[link_kind]}/{link_id}"
    if link_kind == "automation" and template == "automation_digest" and link_id is not None:
        return f"automation?month={link_id}"
    if link_kind == "finance" and template.startswith("capital_"):
        return "capital"
    by_template = template_screen(template)
    if by_template is not None:
        return by_template
    return _KINDS.get(link_kind or "", "")


# PT-M30f (issue 70, A-22, C-5): the inbox's filter: a screen's first word -> its topic.
_TOPICS: Final[dict[str, str]] = {
    "people": "People",
    "recruitment": "People",
    "alumni": "People",
    "founder": "You and your family",
    "family": "You and your family",
    "conversations": "You and your family",
    "matters": "Matters and trials",
    "trials": "Matters and trials",
    "practices": "Matters and trials",
    "clients": "Clients and market",
    "market": "Clients and market",
    "rankings": "Clients and market",
    "press": "Clients and market",
    "finance": "Money",
    "capital": "Money",
    "partnership": "Partnership",
    "org": "Running the firm",
    "automation": "Running the firm",
    "technology": "Running the firm",
    "offices": "Running the firm",
    "mergers": "Running the firm",
    "risk": "Risk",
}
OTHER: Final = "Events and pitches"


def item_topic(link_kind: str | None, template: str) -> str:
    """The inbox filter an item belongs to: its template's screen's topic."""
    if link_kind in ("event", "pitch"):
        return OTHER
    screen = template_screen(template) or _KINDS.get(link_kind or "", "")
    return _TOPICS.get(screen, OTHER)
