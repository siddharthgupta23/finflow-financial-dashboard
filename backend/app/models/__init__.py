"""Database models for FinFlow.

The core models keep money in integer cents and timestamps in UTC so both the
MySQL production database and the SQLite test database behave consistently.
"""

from __future__ import annotations

from datetime import UTC, datetime, date
from decimal import Decimal
from enum import Enum

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates

from app import db

VALID_CATEGORIES = (
    "housing",
    "food",
    "transport",
    "utilities",
    "health",
    "entertainment",
    "shopping",
    "education",
    "income",
    "transfer",
    "savings",
    "other",
)


def _now() -> datetime:
    """Return timezone-aware UTC timestamps for durable ordering across environments."""

    return datetime.now(UTC)


class AccountType(str, Enum):
    CHECKING = "checking"
    SAVINGS = "savings"
    CREDIT = "credit"
    CASH = "cash"
    INVESTMENT = "investment"


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"


class Category(str, Enum):
    HOUSING = "housing"
    FOOD = "food"
    TRANSPORT = "transport"
    UTILITIES = "utilities"
    HEALTH = "health"
    ENTERTAINMENT = "entertainment"
    SHOPPING = "shopping"
    EDUCATION = "education"
    INCOME = "income"
    TRANSFER = "transfer"
    SAVINGS = "savings"
    OTHER = "other"


class Account(db.Model):
    __tablename__ = "accounts"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(120), nullable=False)
    account_type = db.Column(db.Enum(AccountType), nullable=False)
    balance_cents = db.Column(db.Integer, nullable=False, default=0)
    currency = db.Column(db.String(3), nullable=False, default="USD")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=_now,
        onupdate=_now,
    )

    transactions = db.relationship(
        "Transaction",
        back_populates="account",
        lazy="selectin",
        foreign_keys="Transaction.account_id",
    )
    outgoing_transfers = db.relationship(
        "Transaction",
        back_populates="transfer_account",
        lazy="selectin",
        foreign_keys="Transaction.transfer_account_id",
    )

    @validates("currency")
    def _normalize_currency(self, _key: str, value: str) -> str:
        return value.upper()

    def balance_decimal(self) -> str:
        """Expose cents as a normalized decimal string for API serialization."""

        return f"{Decimal(self.balance_cents) / Decimal('100'):.2f}"


class Transaction(db.Model):
    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount_cents >= 0", name="ck_transactions_amount_non_negative"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    account_id = db.Column(db.Integer, db.ForeignKey("accounts.id"), nullable=False, index=True)
    transfer_account_id = db.Column(
        db.Integer,
        db.ForeignKey("accounts.id"),
        nullable=True,
        index=True,
    )
    transaction_type = db.Column(db.Enum(TransactionType), nullable=False)
    category = db.Column(db.Enum(Category), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    amount_cents = db.Column(db.Integer, nullable=False)
    transaction_date = db.Column(db.Date, nullable=False, default=date.today)
    merchant = db.Column(db.String(120), nullable=True)
    notes = db.Column(db.Text, nullable=False, default="")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=_now,
        onupdate=_now,
    )

    account = db.relationship(
        "Account",
        back_populates="transactions",
        foreign_keys=[account_id],
    )
    transfer_account = db.relationship(
        "Account",
        back_populates="outgoing_transfers",
        foreign_keys=[transfer_account_id],
    )

    def amount_decimal(self) -> str:
        """Expose cents as a two-decimal string to avoid float drift in JSON."""

        return f"{Decimal(self.amount_cents) / Decimal('100'):.2f}"


class Budget(db.Model):
    __tablename__ = "budgets"
    __table_args__ = (
        UniqueConstraint("category", "year", "month", name="uq_budgets_category_year_month"),
        CheckConstraint("month >= 1 AND month <= 12", name="ck_budgets_month_range"),
        CheckConstraint("amount_cents >= 0", name="ck_budgets_amount_non_negative"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    category = db.Column(db.Enum(Category), nullable=False, index=True)
    amount_cents = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False, index=True)
    month = db.Column(db.Integer, nullable=False, index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_now)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=_now,
        onupdate=_now,
    )

    def amount_decimal(self) -> str:
        """Keep API money formatting deterministic across Python and TypeScript."""

        return f"{Decimal(self.amount_cents) / Decimal('100'):.2f}"


__all__ = [
    "Account",
    "AccountType",
    "Budget",
    "Category",
    "Transaction",
    "TransactionType",
    "VALID_CATEGORIES",
    "_now",
]
