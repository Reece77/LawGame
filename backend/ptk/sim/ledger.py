"""Double-entry ledger (ADR-0003, ADR PT-0003, ADR PT-0021). Debits are positive, credits
negative; every entry sums to 0 in each currency.

Ported from tst/sim/ledger.py @ 02fba2aa; changed: Partner Track's chart of accounts;
reporting dimensions are practice and office; client money (C-prefixed accounts) is a
separate book and can never appear in a firm entry.

PT-M19a (ADR PT-0019): the books are declared with sim-core's types (`simcore.kernel.ledger`):
`CHART` holds the firm's book (""), the founder's personal book ("9") and the client-money book
("C"), with the `bill_paid` bridge a paid bill crosses from client money to the firm.

PT-M19 (ADR PT-0021; PT-M19a's cuts 1-2): entries and lines are sim-core's types. PT's
`LedgerEntry` and `LedgerLine` are sim-core's with PT's constructor words: an entry's firm is
its `entity_id` (`firm_id` reads it), a line's practice and office are its `dims`, and a line
in a currency other than US dollars also carries its **reporting value** (US dollars at the
month's average rate, the dim "reporting"). Balances are keyed `(firm, account, currency)`;
the key `(firm, account, FOREIGN)` holds the reporting value of an account's lines in other
currencies, so `reported` gives any account's total in US dollars at historical rates (what the
engine reads) and the currency keys are the books themselves (what translation reads). A
US-only firm has no FOREIGN keys and every balance is its pre-PT-M19 value.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Final

from simcore.kernel.ledger import Book, BookBridge, Chart
from simcore.kernel.ledger import LedgerEntry as CoreEntry
from simcore.kernel.ledger import LedgerLine as CoreLine
from simcore.kernel.money import Cents

from ptk.sim.errors import UnbalancedEntryError

type AccountCode = str
type CurrencyCode = str
# (firm_id, account, currency) -> balance in the currency's minor units; currency FOREIGN: the
# reporting value of the account's lines in other currencies (ADR PT-0021).
type BalanceKey = tuple[int, AccountCode, CurrencyCode]
type LedgerBalances = Mapping[BalanceKey, Cents]

REPORTING: Final = "USD"  # the reporting currency (ADR PT-0021)
FOREIGN: Final = "*"  # the balance key holding foreign lines' reporting value

PERSONAL_DIGIT: Final = "9"  # the founder's personal book (TST 32.2)
CLIENT_PREFIX: Final = "C"  # the client-money book (ADR PT-0003 section 7)

# Account codes the engine posts to. All must exist in data/accounts.yaml (checked by tests).
CASH: Final = "1000_cash"
WIP: Final = "1100_unbilled_wip"
RECEIVABLES: Final = "1200_receivables"
PARTNERS_CAPITAL: Final = "3000_partners_capital"
UNDISTRIBUTED_PROFIT: Final = "3100_undistributed_profit"
DRAWINGS: Final = "3200_drawings"
FEES: Final = "4000_fees"
GENERAL_ADMIN: Final = "6900_general_admin"
# PT-M1b: payroll and operating costs (ADR PT-0003 section 1).
SALARIES: Final = "5000_associate_salaries"
BONUSES: Final = "5010_bonuses"
INCOME_PARTNER_SALARIES: Final = "5020_income_partner_salaries"
STAFF_SALARIES: Final = "5100_staff_salaries"
BENEFITS: Final = "5200_benefits"
RENT: Final = "6000_rent"
RECRUITING: Final = "6200_recruiting"
# PT-M3b: the revenue chain (ADR PT-0003 section 2).
WIP_PROVISION: Final = "1110_wip_provision"
BAD_DEBT_PROVISION: Final = "1210_bad_debt_provision"
DEFERRED_FEES: Final = "2200_deferred_fees"
SUCCESS_FEES: Final = "4100_success_fees"
WRITE_OFFS: Final = "6700_write_offs"
# PT-M12: litigation funding of contingency cases (ADR PT-0018).
FUNDER_ADVANCES: Final = "2800_funder_advances"
FUNDED_FEES: Final = "4400_funded_fees"
FUNDING_COSTS: Final = "6750_funding_costs"
# PT-M4: the partnership (ADR PT-0003 sections 5-6; spec 8.4).
REVOLVER: Final = "2300_revolver"
PARTNER_CURRENT: Final = "2700_partner_current_accounts"
INTEREST: Final = "6800_interest"
PROFESSIONAL_FEES: Final = "6600_professional_fees"
# PT-M17: retired partners' annuities (spec 8.4) and bar politics (TST 32.5's lobbying).
ANNUITIES: Final = "2600_retired_partner_annuities"
LOBBYING: Final = "6950_lobbying"
# PT-M11: offices (spec 8.8): fit-out, leases, right-of-use assets, amortisation, insurance.
PPE: Final = "1500_ppe"
RIGHT_OF_USE: Final = "1510_right_of_use"
LEASES: Final = "2500_leases"
DEPRECIATION: Final = "6050_depreciation"
INSURANCE: Final = "6300_insurance"
# PT-M19 (ADR PT-0021): the firm's position with its own offices abroad, and the translation
# reserve in partners' equity (shown on consolidation; no entry posts to it).
HEAD_OFFICE: Final = "3800_head_office"
LOCAL_TAX: Final = "6980_local_tax"  # PT-M19 (ADR PT-0022 5): a jurisdiction's tax on profit
TRANSLATION_RESERVE: Final = "3900_translation_reserve"
# PT-M15: risk (spec 11.3-11.4): claims paid by the firm, client-account shortfalls, fines.
CLAIMS: Final = "6310_claims"
TRUST_SHORTFALLS: Final = "6320_trust_shortfalls"
FINES: Final = "6970_fines"
# The client-money book's accounts (never in a firm entry).
CLIENT_BANK: Final = "C1000_client_bank"
OWED_TO_CLIENTS: Final = "C2000_owed_to_clients"
# The three books (ADR PT-0003 section 7) and the one declared way money crosses between them.
FIRM_BOOK: Final = Book("firm", "")
PERSONAL_BOOK: Final = Book("personal", PERSONAL_DIGIT, "person")
CLIENT_BOOK: Final = Book("client_money", CLIENT_PREFIX, "third_party")
BILL_PAID: Final = "bill_paid"  # money on account pays a bill: out of client money, into cash
CHART: Final = Chart(
    books=(FIRM_BOOK, PERSONAL_BOOK, CLIENT_BOOK),
    bridges=(
        BookBridge(
            BILL_PAID,
            from_book=CLIENT_BOOK.code,
            to_book=FIRM_BOOK.code,
            from_account=CLIENT_BANK,
            from_contra=OWED_TO_CLIENTS,
            to_account=CASH,
            to_contra=RECEIVABLES,
        ),
    ),
)
# PT-M24 (ADR PT-0026): outside capital
SHARE_CAPITAL: Final = "3300_share_capital"
OUTSIDE_EQUITY: Final = "3400_outside_equity"
SHAREHOLDER_SALARIES: Final = "5030_shareholder_salaries"
MANAGEMENT_FEE: Final = "6985_management_fee"
OUTSIDE_SHARE: Final = "6990_outside_share"
# PT-M26 (ADR PT-0028): litigation finance as a business
ARM_INVESTMENTS: Final = "1520_arm_investments"
MONETISATION: Final = "2810_monetisation_advances"
FUNDING_INCOME: Final = "4500_funding_income"
FUNDING_LOSSES: Final = "6760_funding_losses"
MONETISATION_INTEREST: Final = "6810_monetisation_interest"

ENGINE_ACCOUNTS: Final = (
    CASH,
    WIP,
    RECEIVABLES,
    PARTNERS_CAPITAL,
    UNDISTRIBUTED_PROFIT,
    DRAWINGS,
    FEES,
    GENERAL_ADMIN,
    SALARIES,
    BONUSES,
    INCOME_PARTNER_SALARIES,
    STAFF_SALARIES,
    BENEFITS,
    RENT,
    RECRUITING,
    WIP_PROVISION,
    BAD_DEBT_PROVISION,
    DEFERRED_FEES,
    SUCCESS_FEES,
    WRITE_OFFS,
    FUNDER_ADVANCES,
    FUNDED_FEES,
    FUNDING_COSTS,
    REVOLVER,
    PARTNER_CURRENT,
    INTEREST,
    PROFESSIONAL_FEES,
    ANNUITIES,
    LOBBYING,
    PPE,
    RIGHT_OF_USE,
    LEASES,
    DEPRECIATION,
    INSURANCE,
    CLAIMS,
    TRUST_SHORTFALLS,
    FINES,
    HEAD_OFFICE,
    TRANSLATION_RESERVE,
    LOCAL_TAX,
    SHARE_CAPITAL,
    OUTSIDE_EQUITY,
    SHAREHOLDER_SALARIES,
    MANAGEMENT_FEE,
    OUTSIDE_SHARE,
    ARM_INVESTMENTS,
    MONETISATION,
    FUNDING_INCOME,
    FUNDING_LOSSES,
    MONETISATION_INTEREST,
)


_OFFICE: Final = "office_id"
_PRACTICE: Final = "practice"
_REPORTED: Final = "reporting"


class LedgerLine(CoreLine):
    """sim-core's line with PT's words: `practice` and `office_id` are its dims; a line in
    another currency carries its reporting value (`reporting`, US dollars) as a dim too."""

    __slots__ = ()

    def __init__(
        self,
        account: AccountCode,
        amount: Cents,
        practice: str | None = None,
        office_id: int | None = None,
        currency: CurrencyCode = REPORTING,
        reporting: Cents | None = None,
    ) -> None:
        dims: list[tuple[str, str | int]] = []
        if office_id is not None:
            dims.append((_OFFICE, office_id))
        if practice is not None:
            dims.append((_PRACTICE, practice))
        if currency != REPORTING:
            if reporting is None or isinstance(reporting, bool) or not isinstance(reporting, int):
                raise UnbalancedEntryError(
                    f"{account}: a {currency} line needs its reporting value in cents"
                )
            dims.append((_REPORTED, reporting))
        CoreLine.__init__(self, account, amount, currency, tuple(dims))

    def _dim(self, name: str) -> str | int | None:
        for key, value in self.dims:
            if key == name:
                return value
        return None

    @property
    def practice(self) -> str | None:
        value = self._dim(_PRACTICE)
        return None if value is None else str(value)

    @property
    def office_id(self) -> int | None:
        value = self._dim(_OFFICE)
        return None if value is None else int(value)

    @property
    def reporting(self) -> Cents:
        """The line in US dollars: its amount, or the reporting value it was posted at."""
        return reporting_value(self)


def line_practice(line: CoreLine) -> str | None:
    """A line's practice dimension (None: firm-wide)."""
    for key, value in line.dims:
        if key == _PRACTICE:
            return str(value)
    return None


def line_office(line: CoreLine) -> int | None:
    """A line's office dimension (None: the home office, firm-wide)."""
    for key, value in line.dims:
        if key == _OFFICE:
            return int(value)
    return None


def reporting_value(line: CoreLine) -> Cents:
    """A line in US dollars: its amount, or the reporting value it was posted at."""
    if line.currency == REPORTING:
        return line.amount
    for key, value in line.dims:
        if key == _REPORTED and isinstance(value, int):
            return value
    raise UnbalancedEntryError(f"{line.account}: a {line.currency} line has no reporting value")


class LedgerEntry(CoreEntry):
    """sim-core's entry with PT's words: the firm is its `entity_id`. A firm entry is in the
    firm's book: a line of the personal or client-money book is refused (ADR PT-0003 7)."""

    __slots__ = ()

    def __init__(
        self, turn: int, firm_id: int, memo: str, lines: tuple[CoreLine, ...], book: str = ""
    ) -> None:
        CoreEntry.__init__(self, turn, firm_id, memo, lines, book)

    def __post_init__(self) -> None:
        for line in self.lines:
            if isinstance(line.amount, bool) or not isinstance(line.amount, int):
                raise UnbalancedEntryError(
                    f"entry {self.memo!r}: amount for {line.account} must be int cents"
                )
            if CHART.book_of(line.account) is not FIRM_BOOK:
                # The founder's personal book and the client-money book are separate books
                # (ADR PT-0003 section 7): never in a firm entry.
                raise UnbalancedEntryError(
                    f"entry {self.memo!r}: {line.account} belongs to a separate book, not a firm's"
                )
        CoreEntry.__post_init__(self)

    @property
    def firm_id(self) -> int:
        return self.entity_id

    @classmethod
    def transfer(  # type: ignore[override]
        cls,
        *,
        turn: int,
        firm_id: int,
        memo: str,
        debit: AccountCode,
        credit: AccountCode,
        amount: Cents,
    ) -> LedgerEntry:
        """A two-line entry moving `amount` from the credit account to the debit account."""
        return cls(
            turn=turn,
            firm_id=firm_id,
            memo=memo,
            lines=(LedgerLine(debit, amount), LedgerLine(credit, -amount)),
        )


def apply_entries(
    balances: LedgerBalances, entries: Iterable[CoreEntry]
) -> dict[BalanceKey, Cents]:
    """Return a new balance mapping with the entries posted. The input is not modified."""
    result = dict(balances)
    for entry in entries:
        firm = entry.entity_id
        for line in entry.lines:
            key = (firm, line.account, line.currency)
            result[key] = result.get(key, 0) + line.amount
            if line.currency != REPORTING:
                fkey = (firm, line.account, FOREIGN)
                result[fkey] = result.get(fkey, 0) + reporting_value(line)
    return result


def reported(balances: LedgerBalances, firm_id: int, account: AccountCode) -> Cents:
    """An account's balance in US dollars at historical rates: its dollar lines plus the
    reporting value of its lines in other currencies (what the engine reads)."""
    return balances.get((firm_id, account, REPORTING), 0) + balances.get(
        (firm_id, account, FOREIGN), 0
    )


def account_balance(balances: LedgerBalances, firm_id: int, account: AccountCode) -> Cents:
    return reported(balances, firm_id, account)


def books(balances: LedgerBalances) -> dict[BalanceKey, Cents]:
    """The balances by currency alone (the FOREIGN totals left out): the books translation
    reads."""
    return {k: v for k, v in balances.items() if k[2] != FOREIGN}


def reported_items(
    balances: LedgerBalances, firm_id: int | None = None
) -> dict[tuple[int, AccountCode], Cents]:
    """Every (firm, account) balance in US dollars at historical rates (`reported`)."""
    out: dict[tuple[int, AccountCode], Cents] = {}
    for (firm, account, currency), amount in balances.items():
        if firm_id is not None and firm != firm_id:
            continue
        if currency in (REPORTING, FOREIGN):
            out[(firm, account)] = out.get((firm, account), 0) + amount
    return out
