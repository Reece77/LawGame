"""The conversations' optional LLM layer (PT-M28; ADR PT-0029 5; TST ADR-0023): outside the sim.

The LLM sees only a conversation's public preview (`ptk.sim.talks.service.Preview`, checked with
`check_public`): the counterpart's facts, the prompts, the answers' moves and their shown
reactions. It may do two things, and both are checked here before anything is used:

- **classify** a free-text answer into moves: only names from the kind's closed set survive, at
  most `max_moves`; the engine checks them again, and anything else becomes `neutral`;
- **reply** in the other side's words for a reaction the engine already decided: a reply with a
  number, an amount, a percentage, a claimed outcome, a word that attaches blame or a private
  matter to anyone (ADR PT-0013), or too many words is refused, and the template's reply is used.

Without an LLM (the template adapter), the player picks moves and the template replies.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

from simcore.kernel.hidden import check_public
from simcore.talks.models import TalkView
from simcore_llm.base import ConversationPrompt, LLMAdapter, Usage, classify_schema
from simcore_llm.settings import add_spend, load_settings, month_spend

from ptk.sim.talks.service import Preview

MAX_REPLY_WORDS: Final = 60  # tunable-exempt: TST's talks.max_reply_words
MAX_MESSAGE_CHARS: Final = 600  # tunable-exempt: TST's talks.max_message_chars
SYSTEM: Final = (
    "You voice the other side of a conversation at a law firm in a management game. Use only "
    "the facts given. Never state a number, an amount, a percentage or an outcome; never say "
    "anyone did wrong."
)
TEMPLATE_REPLIES: Final[dict[str, str]] = {
    "strong": "That is what we hoped to hear. Go on.",
    "warm": "That helps. Tell us more.",
    "level": "We note that.",
    "cool": "That is not quite what we were looking for.",
    "cold": "That does not reassure us at all.",
}
# Words a reply may never contain (ADR PT-0013: no misconduct, blame, scandal, private life,
# health or death attached to anyone; the rule applies to every counterpart, real or not).
FORBIDDEN: Final = (
    "misconduct",
    "malpractice",
    "negligent",
    "negligence",
    "scandal",
    "fraud",
    "disciplined",
    "disbarred",
    "affair",
    "divorce",
    "illness",
    "died",
    "death",
    "blame",
    "incompetent",
    "dishonest",
    "liar",
    "corrupt",
    "bribe",
)
CLAIMS: Final = (
    "you win",
    "you have won",
    "you've won",
    "we accept",
    "we agree",
    "deal is done",
    "it's a deal",
    "you are hired",
    "i will stay",
    "i'll stay",
    "we will merge",
)
NUMBERISH: Final = re.compile(r"[0-9$£€¥%]|\b(?:percent|million|billion|thousand)\b", re.I)
FORBIDDEN_RE: Final = re.compile(r"\b(" + "|".join(FORBIDDEN) + r")\b", re.I)


def public_text(p: Preview) -> str:
    """The prompt's user text: the preview's public fields only."""
    check_public(p, where="conversation prompt")
    view = p.view
    lines = [f"Conversation: {p.title}", f"With: {p.counterpart}", *p.facts]
    if isinstance(view, TalkView):
        lines += [f"Q{q.n}: {q.text}" for q in view.prompts]
        answers = [(a.n, a.moves) for a in view.answers]
    else:
        lines += [f"Q{q.n}: {q.text}" for q in view.items]
        answers = [(a.n, a.moves) for a in view.answers]
    for (n, moves), r in zip(answers, p.reactions, strict=False):
        lines.append(f"A{n}: moves {[m.kind for m in moves]}, reaction {r}")
    return "\n".join(lines)


def check_reply(text: str) -> str | None:
    """Why a reply is refused, or None when it may be shown."""
    if not text.strip():
        return "empty"
    if len(text.split()) > MAX_REPLY_WORDS:
        return "too long"
    if NUMBERISH.search(text):
        return "a number or amount"
    if FORBIDDEN_RE.search(text):
        return "a forbidden word"
    low = text.lower()
    if any(c in low for c in CLAIMS):
        return "a claimed outcome"
    return None


def classify(
    adapter: LLMAdapter,
    p: Preview,
    answer: str,
    max_moves: int,
    on_usage: Callable[[Usage | None], None] | None = None,
) -> tuple[str, ...]:
    """The moves a free-text answer makes, from the kind's closed set only (empty when the LLM
    is off, fails or proposes nothing valid). `on_usage` receives the call's tokens (spend)."""
    prompt = ConversationPrompt(
        kind="classify",
        system=SYSTEM,
        user=public_text(p) + "\nThe player answers: " + answer[:MAX_MESSAGE_CHARS],
        fallback={"moves": []},
        schema=classify_schema(p.moves),
    )
    done = adapter.generate_conversation(prompt)
    if on_usage is not None:
        on_usage(done.usage)
    out: Any = done.content
    if isinstance(out, str):
        try:
            out = json.loads(out)
        except ValueError:
            return ()
    if not isinstance(out, dict) or not isinstance(out.get("moves"), list):
        return ()
    found: list[str] = []
    for item in out["moves"]:
        move = item.get("move") if isinstance(item, dict) else None
        if isinstance(move, str) and move in p.moves and move not in found:
            found.append(move)
    return tuple(found[:max_moves])


def reply(adapter: LLMAdapter, p: Preview) -> tuple[str, str]:
    """The other side's words for the last answer's shown reaction: (text, source)."""
    band = p.reactions[-1] if p.reactions else "level"
    fallback = TEMPLATE_REPLIES[band]
    prompt = ConversationPrompt(
        kind="reply",
        system=SYSTEM,
        user=public_text(p) + f"\nReply in one or two sentences; the reaction is {band}.",
        fallback=fallback,
    )
    completion = adapter.generate_conversation(prompt)
    text = completion.content if isinstance(completion.content, str) else None
    if text is None or check_reply(text) is not None:
        return fallback, "template"
    return text.strip(), adapter.name


def classify_within_budget(
    save_dir: Path, adapter: LLMAdapter, p: Preview, answer: str, max_moves: int
) -> tuple[tuple[str, ...], str]:
    """`classify` under the save's LLM settings (TST ADR-0023's conversation cap): template mode,
    or a month whose spend has reached the monthly budget or the conversations' own cap, gives
    no moves and no call ("templates"; the player picks moves from the buttons). A call's cost
    is added to the month's spend. Returns the moves and the adapter that answered."""
    settings = load_settings(save_dir)
    spend = month_spend(save_dir)
    cap = settings.conversation_budget_cents
    cap = settings.monthly_budget_cents if cap is None else cap
    if (
        settings.conversation_mode == "template"
        or spend.cents >= settings.monthly_budget_cents
        or spend.conversation_cents >= cap
    ):
        return (), "templates"

    def spent(usage: Usage | None) -> None:
        cents = 0.0
        if usage is not None:
            cents = settings.cost_cents(usage.model, usage.input_tokens, usage.output_tokens)
        add_spend(save_dir, cents, calls=1, conversation_cents=cents, conversation_calls=1)

    return classify(adapter, p, answer, max_moves, on_usage=spent), adapter.name
