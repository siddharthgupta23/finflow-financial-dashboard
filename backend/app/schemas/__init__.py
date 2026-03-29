"""Pydantic schemas for FinFlow.

These models validate request payloads before any database access happens, which
keeps business rules consistent across route handlers and tests.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models import AccountType, Category, TransactionType

CENT_QUANTIZER = Decimal("0.01")


def money_to_cents(value: str) -> int:
    """Convert a money string to integer cents so JSON never relies on floats."""

    normalized = value.strip()
    if not normalized:
        raise ValueError("Money value is required.")

    try:
        decimal_value = Decimal(normalized)
    except InvalidOperation as exc:
        raise ValueError("Money value must be a valid decimal string.") from exc

    if decimal_value < 0:
        raise ValueError("Money value must be non-negative.")

    quantized = decimal_value.quantize(CENT_QUANTIZER, rounding=ROUND_HALF_UP)
    if quantized != decimal_value:
        raise ValueError("Money value must have at most 2 decimal places.")

    return int(quantized * 100)


def cents_to_money(value: int) -> str:
    """Serialize cents as a fixed two-decimal string for the frontend."""

    return f"{Decimal(value) / Decimal('100'):.2f}"


class APIModel(BaseModel):
    """Shared schema settings keep ORM serialization predictable."""

    model_config = ConfigDict(from_attributes=True, use_enum_values=True, str_strip_whitespace=True)


class AccountCreateSchema(APIModel):
    name: str = Field(min_length=1, max_length=120)
    account_type: AccountType
    balance: str = Field(default="0.00")
    currency: str = Field(default="USD", min_length=3, max_length=3)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        if not value.isalpha():
            raise ValueError("Currency must contain only letters.")
        return value.upper()

    @field_validator("balance")
    @classmethod
    def validate_balance(cls, value: str) -> str:
        money_to_cents(value)
        return value


class AccountUpdateSchema(APIModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    currency: str | None = Field(default=None, min_length=3, max_length=3)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value.isalpha():
            raise ValueError("Currency must contain only letters.")
        return value.upper()


class AccountResponseSchema(APIModel):
    id: int
    name: str
    account_type: str
    balance: str
    currency: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class TransactionCreateSchema(APIModel):
    account_id: int = Field(gt=0)
    transfer_account_id: int | None = Field(default=None, gt=0)
    transaction_type: TransactionType
    category: Category
    description: str = Field(min_length=1, max_length=5000)
    amount: str
    transaction_date: date
    merchant: str | None = Field(default=None, max_length=120)
    notes: str | None = Field(default="", max_length=10000)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: str) -> str:
        cents = money_to_cents(value)
        if cents <= 0:
            raise ValueError("Amount must be greater than zero.")
        return value

    @model_validator(mode="after")
    def validate_transfer_rules(self) -> "TransactionCreateSchema":
        if self.transaction_type == TransactionType.TRANSFER:
            if self.category != Category.TRANSFER:
                raise ValueError("Transfer transactions must use the transfer category.")
            if self.transfer_account_id is None:
                raise ValueError("Transfer transactions require transfer_account_id.")

        if self.transaction_type != TransactionType.TRANSFER and self.transfer_account_id is not None:
            raise ValueError("transfer_account_id is only allowed for transfer transactions.")

        if self.transaction_type == TransactionType.INCOME and self.category == Category.TRANSFER:
            raise ValueError("Income transactions cannot use the transfer category.")

        return self


class TransactionQuerySchema(APIModel):
    account_id: int | None = Field(default=None, gt=0)
    category: Category | None = None
    transaction_type: TransactionType | None = None
    month: int | None = Field(default=None, ge=1, le=12)
    year: int | None = Field(default=None, ge=2000, le=2100)
    limit: int = Field(default=50, ge=1, le=200)


class TransactionResponseSchema(APIModel):
    id: int
    account_id: int
    transfer_account_id: int | None
    transaction_type: str
    category: str
    description: str
    amount: str
    transaction_date: date
    merchant: str | None
    notes: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class BudgetCreateSchema(APIModel):
    category: Category
    amount: str
    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: str) -> str:
        cents = money_to_cents(value)
        if cents <= 0:
            raise ValueError("Amount must be greater than zero.")
        return value

    @field_validator("category")
    @classmethod
    def validate_budget_category(cls, value: Category) -> Category:
        if value in {Category.INCOME, Category.TRANSFER}:
            raise ValueError("Budgets cannot be created for income or transfer categories.")
        return value


class BudgetUpdateSchema(APIModel):
    amount: str | None = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cents = money_to_cents(value)
        if cents <= 0:
            raise ValueError("Amount must be greater than zero.")
        return value


class BudgetResponseSchema(APIModel):
    id: int
    category: str
    amount: str
    year: int
    month: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class DashboardSummarySchema(APIModel):
    total_balance: str
    total_income: str
    total_expenses: str
    net_flow: str
    budgets_used: int
    budgets_total: int


class DashboardCategorySpendSchema(APIModel):
    category: str
    amount: str


class DashboardBudgetProgressSchema(APIModel):
    category: str
    amount: str
    spent: str
    remaining: str
    percent_used: int


class DashboardTrendPointSchema(APIModel):
    label: str
    income: str
    expenses: str


class DashboardResponseSchema(APIModel):
    summary: DashboardSummarySchema
    spending_by_category: list[DashboardCategorySpendSchema]
    budget_progress: list[DashboardBudgetProgressSchema]
    monthly_trend: list[DashboardTrendPointSchema]
    recent_transactions: list[TransactionResponseSchema]


class AICategorizeRequestSchema(APIModel):
    description: str = Field(min_length=1, max_length=5000)
    merchant: str | None = Field(default=None, max_length=120)
    amount: str | None = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cents = money_to_cents(value)
        if cents <= 0:
            raise ValueError("Amount must be greater than zero.")
        return value


class AICategorizeResponseSchema(APIModel):
    category: str
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


def serialize_account(account: Any) -> dict[str, Any]:
    """Centralize account JSON shaping so API responses stay consistent."""

    payload = AccountResponseSchema.model_validate(
        {
            "id": account.id,
            "name": account.name,
            "account_type": account.account_type.value,
            "balance": cents_to_money(account.balance_cents),
            "currency": account.currency,
            "is_active": account.is_active,
            "created_at": account.created_at,
            "updated_at": account.updated_at,
        }
    )
    return payload.model_dump()


def serialize_transaction(transaction: Any) -> dict[str, Any]:
    """Serialize transaction amounts as strings so the frontend avoids float math."""

    payload = TransactionResponseSchema.model_validate(
        {
            "id": transaction.id,
            "account_id": transaction.account_id,
            "transfer_account_id": transaction.transfer_account_id,
            "transaction_type": transaction.transaction_type.value,
            "category": transaction.category.value,
            "description": transaction.description,
            "amount": cents_to_money(transaction.amount_cents),
            "transaction_date": transaction.transaction_date,
            "merchant": transaction.merchant,
            "notes": transaction.notes,
            "is_active": transaction.is_active,
            "created_at": transaction.created_at,
            "updated_at": transaction.updated_at,
        }
    )
    return payload.model_dump()


def serialize_budget(budget: Any) -> dict[str, Any]:
    """Serialize budget money with fixed precision for stable UI rendering."""

    payload = BudgetResponseSchema.model_validate(
        {
            "id": budget.id,
            "category": budget.category.value,
            "amount": cents_to_money(budget.amount_cents),
            "year": budget.year,
            "month": budget.month,
            "is_active": budget.is_active,
            "created_at": budget.created_at,
            "updated_at": budget.updated_at,
        }
    )
    return payload.model_dump()


__all__ = [
    "AICategorizeRequestSchema",
    "AICategorizeResponseSchema",
    "APIModel",
    "AccountCreateSchema",
    "AccountResponseSchema",
    "AccountUpdateSchema",
    "BudgetCreateSchema",
    "BudgetResponseSchema",
    "BudgetUpdateSchema",
    "DashboardBudgetProgressSchema",
    "DashboardCategorySpendSchema",
    "DashboardResponseSchema",
    "DashboardSummarySchema",
    "DashboardTrendPointSchema",
    "TransactionCreateSchema",
    "TransactionQuerySchema",
    "TransactionResponseSchema",
    "cents_to_money",
    "money_to_cents",
    "serialize_account",
    "serialize_budget",
    "serialize_transaction",
]
