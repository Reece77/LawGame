"""PT-M30's sub-state (ADR PT-0031): careers after the firm.

Alumni (every generated lawyer who leaves the player's firm, with where they went and their
regard for the firm), their referrals, government posts (the revolving door), appointments to
the bench and the founder's offer of one, secondments to clients, and the alumni programme.
Empty while PT-M30 is off (`balance.careers` absent) or before anyone leaves.

ADR PT-0013: no record here ever names a person flagged `real`; the careers step draws only
generated people, and a test asserts it over 30-year runs.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Final, Literal

from simcore.kernel.hidden import hidden_field

# Where an alum went (the dossier's destinations, A bands (a)-(b)).
type Destination = Literal[
    "firm",  # another law firm off the books (a static panel firm, or unnamed)
    "rival",  # a rival firm on the books
    "in_house",  # a company's legal team (a client of the universe)
    "government",  # a government post or regulator
    "public",  # public interest, nonprofit or academia
    "bench",  # appointed a judge
    "out",  # left the law
    "retired",
]
DESTINATIONS: Final[tuple[Destination, ...]] = (
    "firm",
    "rival",
    "in_house",
    "government",
    "public",
    "bench",
    "out",
    "retired",
)
type Group = Literal["associate", "partner"]
type PostStatus = Literal["notice", "serving", "returned", "out"]
type OfferStatus = Literal["open", "accepted", "declined", "lapsed", "done"]
type SecondmentStatus = Literal["out", "back", "joined"]


@dataclass(frozen=True, slots=True)
class Alum:
    """A lawyer who left the firm, and their regard for it (`affinity`, 0-100)."""

    person_id: int
    firm_id: int  # the firm they left
    left_turn: int
    level: str  # their level when they left
    group: Group
    reason: str  # the employment's end reason
    destination: Destination
    where: str = ""  # a static firm's name, an agency's or a court's label
    client_id: int | None = None  # in-house at this client company
    rival_id: int | None = None  # at this rival firm
    affinity: float = 50.0
    to_client: bool = False  # in-house at one of the firm's clients when they left (T25)
    referrals: int = 0
    last_referral_turn: int | None = None


@dataclass(frozen=True, slots=True)
class Referral:
    """Work an alum sent: a new client relationship or a practice introduced."""

    turn: int
    person_id: int  # the alum
    client_id: int
    practice: str
    new_client: bool


@dataclass(frozen=True, slots=True)
class GovPost:
    """A partner's government post (the revolving door, ADR PT-0031 3)."""

    person_id: int
    firm_id: int
    agency: str  # careers.yaml agencies key
    country: str
    noticed_turn: int  # the month they gave notice
    end_turn: int  # the month the post ends
    returns: bool = hidden_field(default=False)  # engine-only: back to the firm afterwards
    status: PostStatus = "notice"
    start_turn: int | None = None  # their first month in the post
    returned_turn: int | None = None


@dataclass(frozen=True, slots=True)
class Appointment:
    """A firm lawyer appointed a judge (ADR PT-0031 4): the `Judge` they became."""

    person_id: int
    firm_id: int
    court: str
    judge_id: int
    turn: int  # the month it was announced
    sits_turn: int  # their first month on the bench (after their notice)
    founder: bool = False


@dataclass(frozen=True, slots=True)
class BenchOffer:
    """An appointment offered to the player's founder, answered by the player."""

    id: int
    person_id: int
    firm_id: int
    court: str
    made_turn: int
    expires_turn: int  # the last month it can be accepted
    status: OfferStatus = "open"


@dataclass(frozen=True, slots=True)
class Secondment:
    """An associate seconded to a client (ADR PT-0031 5)."""

    id: int
    person_id: int
    firm_id: int
    client_id: int
    start_turn: int
    end_turn: int  # their first month back
    status: SecondmentStatus = "out"


@dataclass(frozen=True, slots=True)
class Programme:
    """The firm's alumni programme (A s2; cost by tier, balance `careers.programme`)."""

    firm_id: int
    start_turn: int
    end_turn: int | None = None  # the month it stopped

    @property
    def running(self) -> bool:
        return self.end_turn is None


@dataclass(frozen=True, slots=True)
class CareersState:
    alumni: tuple[Alum, ...] = ()  # by person id
    referrals: tuple[Referral, ...] = ()  # by (turn, person id, client id)
    posts: tuple[GovPost, ...] = ()  # by (noticed turn, person id)
    appointments: tuple[Appointment, ...] = ()  # by judge id
    offers: tuple[BenchOffer, ...] = ()  # by id
    secondments: tuple[Secondment, ...] = ()  # by id
    programmes: tuple[Programme, ...] = ()  # by (firm id, start turn)

    def alum(self, person_id: int) -> Alum | None:
        return _alum_index(self.alumni).get(person_id)

    def programme(self, firm_id: int) -> Programme | None:
        return next((p for p in self.programmes if p.firm_id == firm_id and p.running), None)

    def seconded_ids(self) -> frozenset[int]:
        """People out on secondment this month, or serving notice to join the client: they do
        no billable work for the firm."""
        return frozenset(s.person_id for s in self.secondments if s.status in ("out", "joined"))

    def secondment(self, secondment_id: int) -> Secondment | None:
        return next((s for s in self.secondments if s.id == secondment_id), None)

    def offer(self, offer_id: int) -> BenchOffer | None:
        return next((o for o in self.offers if o.id == offer_id), None)

    def post(self, person_id: int) -> GovPost | None:
        """The person's latest government post."""
        return next((p for p in reversed(self.posts) if p.person_id == person_id), None)

    def at_client(self, client_id: int) -> tuple[Alum, ...]:
        return _client_index(self.alumni).get(client_id, ())

    def at_rival(self, rival_id: int) -> tuple[Alum, ...]:
        return _rival_index(self.alumni).get(rival_id, ())


EMPTY_CAREERS: Final = CareersState()

# Indexes memoised on the alumni tuple's identity (it is immutable; RFPs and approaches ask).
type _ByKey = dict[int, tuple[Alum, ...]]
_INDEX: list[tuple[tuple[Alum, ...], dict[int, Alum], _ByKey, _ByKey]] = []


def _indexes(alumni: tuple[Alum, ...]) -> tuple[dict[int, Alum], _ByKey, _ByKey]:
    if _INDEX and _INDEX[0][0] is alumni:
        return _INDEX[0][1], _INDEX[0][2], _INDEX[0][3]
    by_person = {a.person_id: a for a in alumni}
    clients: dict[int, list[Alum]] = {}
    rivals: dict[int, list[Alum]] = {}
    for a in alumni:
        if a.destination == "in_house" and a.client_id is not None:
            clients.setdefault(a.client_id, []).append(a)
        if a.destination == "rival" and a.rival_id is not None:
            rivals.setdefault(a.rival_id, []).append(a)
    c = {k: tuple(v) for k, v in clients.items()}
    r = {k: tuple(v) for k, v in rivals.items()}
    _INDEX[:] = [(alumni, by_person, c, r)]
    return by_person, c, r


def _alum_index(alumni: tuple[Alum, ...]) -> dict[int, Alum]:
    return _indexes(alumni)[0]


def _client_index(alumni: tuple[Alum, ...]) -> _ByKey:
    return _indexes(alumni)[1]


def _rival_index(alumni: tuple[Alum, ...]) -> _ByKey:
    return _indexes(alumni)[2]


def with_alum(cs: CareersState, alum: Alum) -> CareersState:
    rest = [a for a in cs.alumni if a.person_id != alum.person_id]
    return replace(cs, alumni=tuple(sorted([*rest, alum], key=lambda a: a.person_id)))


def with_alumni(cs: CareersState, changed: dict[int, Alum]) -> CareersState:
    if not changed:
        return cs
    return replace(cs, alumni=tuple(changed.get(a.person_id, a) for a in cs.alumni))


def with_post(cs: CareersState, post: GovPost) -> CareersState:
    rest = [
        p for p in cs.posts if (p.noticed_turn, p.person_id) != (post.noticed_turn, post.person_id)
    ]
    key = lambda p: (p.noticed_turn, p.person_id)  # noqa: E731
    return replace(cs, posts=tuple(sorted([*rest, post], key=key)))


def with_offer(cs: CareersState, offer: BenchOffer) -> CareersState:
    rest = [o for o in cs.offers if o.id != offer.id]
    return replace(cs, offers=tuple(sorted([*rest, offer], key=lambda o: o.id)))


def with_secondment(cs: CareersState, s: Secondment) -> CareersState:
    rest = [x for x in cs.secondments if x.id != s.id]
    return replace(cs, secondments=tuple(sorted([*rest, s], key=lambda x: x.id)))


def next_id(items: tuple[BenchOffer, ...] | tuple[Secondment, ...]) -> int:
    return max((x.id for x in items), default=0) + 1
