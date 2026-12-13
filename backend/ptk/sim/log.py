"""Log items produced by turns and actions. The player firm's templated items become inbox
items when persisted.

Ported from tst/sim/log.py @ 02fba2aa; changed: link kinds.
PT-M19e (sim-core 0.4, SC-0016; PT-M19a's cut 4): the log item and `inbox_item` are
sim-core's (`entity_id` for the firm); PT keeps its `LinkKind` literal, which the persist step
checks where it writes inbox rows (`ptk.db.inbox`)."""

from __future__ import annotations

from typing import Literal, get_args

from simcore.kernel.log import LogItem, ParamValue, inbox_item

type LinkKind = Literal[
    "person",
    "finance",
    "candidate",  # PT-M1b: the Recruitment screen's candidate
    "search",  # PT-M1b
    "matter",  # PT-M3a: a named matter
    "client",  # PT-M3a
    "rfp",  # PT-M5: the Market screen's RFP
    "rival",  # PT-M5: a rival firm's page
    "partnership",  # PT-M4: the Partnership screen
    "org",  # PT-M8: the Org screen's Leadership panel
    "pitch",  # PT-M8: a seat holder's pitch (answered in the inbox)
    "rankings",  # PT-M16: the Rankings screen
    "press",  # PT-M16: the Press screen's moment (answered there)
    "automation",  # PT-M9: the Automation screen (a proposal, or a month's digest)
    "event",  # PT-M9: an event an area's owner answered
    "tech",  # PT-M14: the Technology screen
    "offices",  # PT-M11: the Offices screen (an office)
    "risk",  # PT-M15: the Risk screen (a claim, a case, an inquiry, the policy)
    "mergers",  # PT-M13: the Mergers screen (a deal)
    "alumni",  # PT-M30: the Alumni screen (an alum, a post, an appointment, a secondment)
    "trial",  # PT-M30a: the Trial screen (a matter's trial week)
]  # appended by each milestone that links a new screen
LINK_KINDS: frozenset[str] = frozenset(get_args(LinkKind.__value__))

__all__ = ["LINK_KINDS", "LinkKind", "LogItem", "ParamValue", "inbox_item"]
