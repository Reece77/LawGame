"""What there is to talk about, and a conversation's opening facts (ADR PT-0029 2).

Each kind has one subject: an RFP the firm pitched, an open lateral candidate, an equity partner
in December, a merger deal in talks, an open `client_walkout` event, or an open approach to a
partner. `opening` checks the subject, words the prompts from displayed facts and reads the
speaker's factor and the other side's personality factors (hidden: they stay in the engine).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from simcore.kernel.hidden import hidden_field
from simcore.talks.models import Prompt
from simcore.talks.opening import skill_factor, trait_factors

from ptk.sim.data_models import Balance, GameData
from ptk.sim.errors import InvalidActionError
from ptk.sim.partnership.common import ym
from ptk.sim.risk.common import name
from ptk.sim.state import GameState
from ptk.sim.talks.kinds import KINDS, LABELS

WALKOUT: Final = "client_walkout"  # the critical event a client crisis answers
DECEMBER: Final = 12  # tunable-exempt: the firm's year ends in December (ADR PT-0002)
MERGER_PARTIES: Final = 3  # tunable-exempt: the other firm's leadership in the room (note C.4)

# The prompts' words, by kind: (topic, title, text), from displayed facts only.
PROMPTS: Final[dict[str, tuple[tuple[str, str, str], ...]]] = {
    "pitch": (
        ("needs", "What you bring", "What would your team bring to {client}'s {practices} work?"),
        ("price", "Fees", "How do you see fees on this work?"),
        ("team", "The team", "Who would {client} deal with day to day?"),
    ),
    "lateral": (
        ("platform", "The platform", "Why should {name} bring a practice to this firm?"),
        ("book", "The book", "How much of {name}'s work would follow a move?"),
        ("terms", "Terms", "{name} asks {ask} a year. Where do you stand?"),
    ),
    "pay_talk": (
        ("round", "The round", "{name} asks how this year's round was decided."),
        ("contribution", "The year", "{name} sets out the year's work and the clients won."),
        ("future", "Next year", "{name} asks where they stand for next year."),
    ),
    "client_crisis": (
        ("grievance", "What went wrong", "{client} says the service has fallen short."),
        ("remedy", "What now", "{client} asks what the firm will do about it."),
        ("future", "From here", "{client} asks why it should keep its work with the firm."),
    ),
    "rainmaker": (
        ("offer", "The offer", "{name} has an offer from {suitor} worth {offer} a year."),
        ("stay", "Staying", "{name} asks what the firm can offer to stay."),
        ("decision", "The decision", "{name} says a decision is due soon."),
    ),
}
MERGER_ITEMS: Final = (
    ("pep", "Profits", "How would profits per equity partner change for our partners?"),
    ("name", "The name", "Whose name goes on the door?"),
    ("leadership", "Leadership", "Who would lead the combined firm?"),
    ("comp", "Pay", "Which pay system would the combined partnership use?"),
    ("rates", "Rates", "Would our clients see higher rates?"),
    ("clients", "Clients", "How would conflicts with our clients be handled?"),
)


@dataclass(frozen=True, slots=True)
class Opening:
    """A conversation's subject as the engine opens it. `title`, `counterpart`, `facts`,
    `prompts` and `flags` are public; `skill` and `traits` are the engine's."""

    kind: str
    subject_id: int
    title: str
    counterpart: str
    counterpart_ids: tuple[int, ...]  # people named (for the real-people rules)
    facts: tuple[str, ...]
    prompts: tuple[Prompt, ...]
    flags: tuple[str, ...]
    skill: float = hidden_field()
    traits: tuple[tuple[str, float], ...] = hidden_field(default=())


def _money(cents: int) -> str:
    return f"${round(cents / 100):,}"


def _prompts(kind: str, words: dict[str, str]) -> tuple[Prompt, ...]:
    return tuple(
        Prompt(i, topic, title, text.format(**words))
        for i, (topic, title, text) in enumerate(PROMPTS[kind])
    )


def _speaker(state: GameState, person_id: int | None, balance: Balance) -> float:
    cfg = balance.talks
    if person_id is None:
        return 1.0
    skills = state.person(person_id).skills.as_dict()
    return skill_factor(skills, cfg.skill_weights, cfg.engine.skill)


def _traits(
    state: GameState, kind: str, person_id: int, balance: Balance
) -> tuple[tuple[str, float], ...]:
    cfg = balance.talks.engine
    personality = state.person(person_id).personality.as_dict()
    return trait_factors(personality, cfg.kinds[kind].trait_weights, cfg.trait_band)


def _mp(state: GameState) -> int | None:
    fp = state.partnership.of(state.player.id)
    if fp is not None and fp.mp_id is not None:
        return fp.mp_id
    return state.founder_of(state.player.id)


def opening(
    state: GameState, kind: str, subject_id: int, balance: Balance, data: GameData
) -> Opening:
    """The conversation on this subject, or InvalidActionError if it cannot be held now."""
    if kind not in KINDS or kind == "merger":
        raise InvalidActionError(f"no conversation kind {kind!r} with one counterpart")
    firm = state.player.id
    if kind == "pitch":
        rfp = state.rivals.rfp(subject_id)
        if (
            rfp is None
            or rfp.status != "open"
            or not rfp.player_invited
            or rfp.pitch is None
            or state.turn >= rfp.award_turn
        ):
            raise InvalidActionError(f"no pitched RFP {subject_id} still open")
        client = state.market.client(rfp.client_id)
        rel = state.market.relationship(client.id, firm)
        practices = ", ".join(data.practice(p).label for p in rfp.practices)
        flags = ("big_matter",) if rfp.kind == "matter" else ()
        if rel is not None and rel.score > 0:
            flags = (*flags, "relationship")
        facts = (
            f"{client.name}: {'a big matter' if rfp.kind == 'matter' else 'a panel review'}",
            f"Practices: {practices}",
            f"Relationship score: {round(rel.score) if rel else 0}",
        )
        return Opening(
            kind,
            subject_id,
            f"{LABELS[kind]}: {client.name}",
            f"{client.name}'s general counsel",
            (),
            facts,
            _prompts(kind, {"client": client.name, "practices": practices}),
            flags,
            skill=_speaker(state, rfp.pitch.team[0], balance),
        )
    fp = state.partnership.of(firm)
    if fp is None:
        raise InvalidActionError("the firm has no partnership")
    if kind == "lateral":
        cand = fp.lateral(subject_id)
        if cand is None or cand.status != "open":
            raise InvalidActionError(f"no open lateral candidate {subject_id}")
        who = name(state.person(subject_id))
        return Opening(
            kind,
            subject_id,
            f"{LABELS[kind]}: {who}",
            who,
            (subject_id,),
            (
                f"Asks {_money(cand.ask_cents)} a year",
                f"Guarantee asked: {cand.guarantee_ask_years} years",
            ),
            _prompts(kind, {"name": who, "ask": _money(cand.ask_cents)}),
            ("diligence",) if cand.diligence else (),
            skill=_speaker(state, _mp(state), balance),
            traits=_traits(state, kind, subject_id, balance),
        )
    if kind == "pay_talk":
        p = fp.partner(subject_id)
        if ym(state)[1] != DECEMBER:
            raise InvalidActionError("pay talks are held in December, before the allocation")
        if p is None or not p.equity or subject_id == fp.mp_id:
            raise InvalidActionError(
                f"person {subject_id} is not an equity partner to talk pay with"
            )
        who = name(state.person(subject_id))
        return Opening(
            kind,
            subject_id,
            f"{LABELS[kind]}: {who}",
            who,
            (subject_id,),
            (f"Points: {p.points:g}", f"Last allocation: {_money(p.comp_last_cents)}"),
            _prompts(kind, {"name": who}),
            (),
            skill=_speaker(state, _mp(state), balance),
            traits=_traits(state, kind, subject_id, balance),
        )
    if kind == "rainmaker":
        a = fp.approach(subject_id)
        if a is None or a.status != "open" or state.turn > a.respond_by_turn:
            raise InvalidActionError(f"no open approach {subject_id}")
        who = name(state.person(a.person_id))
        return Opening(
            kind,
            subject_id,
            f"{LABELS[kind]}: {who}",
            who,
            (a.person_id,),
            (f"{a.suitor_name} offers {_money(a.offer_comp_cents)} a year",),
            _prompts(
                kind, {"name": who, "suitor": a.suitor_name, "offer": _money(a.offer_comp_cents)}
            ),
            (),
            skill=_speaker(state, _mp(state), balance),
            traits=_traits(state, kind, a.person_id, balance),
        )
    # client_crisis
    event = next((e for e in state.events.events if e.id == subject_id), None)
    if (
        event is None
        or event.entity_id != firm
        or event.trigger != WALKOUT
        or not event.is_open
        or event.party_id is None
    ):
        raise InvalidActionError(f"no open client walkout {subject_id}")
    client = state.market.client(event.party_id)
    rel = state.market.relationship(client.id, firm)
    return Opening(
        kind,
        subject_id,
        f"{LABELS[kind]}: {client.name}",
        f"{client.name}'s general counsel",
        (),
        (f"Relationship score: {round(rel.score) if rel else 0}",),
        _prompts(kind, {"client": client.name}),
        (),
        skill=_speaker(state, _mp(state), balance),
    )


def available(state: GameState, balance: Balance, data: GameData) -> tuple[tuple[str, int], ...]:
    """Every (kind, subject) the player could hold a conversation on now, not yet held."""
    firm = state.player.id
    out: list[tuple[str, int]] = []
    out += [("pitch", r.id) for r in state.rivals.rfps]
    fp = state.partnership.of(firm)
    if fp is not None:
        out += [("lateral", c.person_id) for c in fp.laterals]
        out += [("pay_talk", p.person_id) for p in fp.partners]
        out += [("rainmaker", a.id) for a in fp.approaches]
    out += [("client_crisis", e.id) for e in state.events.events if e.trigger == WALKOUT]
    out += [("merger", d.id) for d in state.mergers.deals]
    from ptk.sim.talks.meeting import merger_opening
    from ptk.sim.talks.service import held_already

    ok: list[tuple[str, int]] = []
    for kind, sid in out:
        try:
            if kind == "merger":
                merger_opening(state, sid, balance, data)
            else:
                opening(state, kind, sid, balance, data)
        except InvalidActionError:
            continue
        if not held_already(state, kind, sid):
            ok.append((kind, sid))
    return tuple(ok)
