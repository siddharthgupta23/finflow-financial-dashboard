"""Transaction API endpoints.

Balance mutations live next to transaction writes so account integrity is kept
inside one database commit instead of being spread across handlers.
"""

from __future__ import annotations

from datetime import date
from http import HTTPStatus

from flask import Blueprint, request
from pydantic import ValidationError

from app import db
from app.api import error, parse_request, success, validation_error
from app.models import Account, AccountType, Transaction, TransactionType
from app.schemas import (
    TransactionCreateSchema,
    TransactionQuerySchema,
    money_to_cents,
    serialize_transaction,
)

transactions_bp = Blueprint("transactions", __name__, url_prefix="/api/transactions")


@transactions_bp.get("")
def list_transactions():
    try:
        query = TransactionQuerySchema.model_validate(request.args.to_dict())
    except ValidationError as exc:
        return validation_error(exc)

    statement = db.session.query(Transaction).filter(Transaction.is_active.is_(True))
    if query.account_id is not None:
        statement = statement.filter(Transaction.account_id == query.account_id)
    if query.category is not None:
        statement = statement.filter(Transaction.category == query.category)
    if query.transaction_type is not None:
        statement = statement.filter(Transaction.transaction_type == query.transaction_type)
    if query.month is not None:
        statement = statement.filter(db.extract("month", Transaction.transaction_date) == query.month)
    if query.year is not None:
        statement = statement.filter(db.extract("year", Transaction.transaction_date) == query.year)

    transactions = (
        statement.order_by(Transaction.transaction_date.desc(), Transaction.created_at.desc())
        .limit(query.limit)
        .all()
    )
    return success([serialize_transaction(transaction) for transaction in transactions])


@transactions_bp.post("")
def create_transaction():
    try:
        payload = parse_request(TransactionCreateSchema)
    except ValidationError as exc:
        return validation_error(exc)

    account = _get_active_account(payload.account_id)
    if account is None:
        return error("ACCOUNT_NOT_FOUND", "Account not found.", HTTPStatus.NOT_FOUND)

    transfer_account = None
    if payload.transfer_account_id is not None:
        transfer_account = _get_active_account(payload.transfer_account_id)
        if transfer_account is None:
            return error("TRANSFER_ACCOUNT_NOT_FOUND", "Transfer account not found.", HTTPStatus.NOT_FOUND)
        if transfer_account.id == account.id:
            return error(
                "INVALID_TRANSFER_ACCOUNT",
                "Transfer account must be different from the source account.",
                HTTPStatus.BAD_REQUEST,
            )

    amount_cents = money_to_cents(payload.amount)
    delta = _calculate_balance_delta(payload.transaction_type, amount_cents)
    if _would_overdraw(account, delta):
        return error(
            "INSUFFICIENT_FUNDS",
            "This transaction would overdraw the account.",
            HTTPStatus.UNPROCESSABLE_ENTITY,
        )

    transaction = Transaction(
        account_id=payload.account_id,
        transfer_account_id=payload.transfer_account_id,
        transaction_type=payload.transaction_type,
        category=payload.category,
        description=payload.description,
        amount_cents=amount_cents,
        transaction_date=payload.transaction_date,
        merchant=payload.merchant,
        notes=payload.notes or "",
    )

    account.balance_cents += delta
    db.session.add(transaction)
    db.session.commit()

    return success(serialize_transaction(transaction), status_code=HTTPStatus.CREATED)


@transactions_bp.get("/<int:transaction_id>")
def get_transaction(transaction_id: int):
    transaction = _get_active_transaction(transaction_id)
    if transaction is None:
        return error("TRANSACTION_NOT_FOUND", "Transaction not found.", HTTPStatus.NOT_FOUND)

    return success(serialize_transaction(transaction))


@transactions_bp.delete("/<int:transaction_id>")
def delete_transaction(transaction_id: int):
    transaction = _get_active_transaction(transaction_id)
    if transaction is None:
        return error("TRANSACTION_NOT_FOUND", "Transaction not found.", HTTPStatus.NOT_FOUND)

    account = _get_active_account(transaction.account_id)
    if account is None:
        return error("ACCOUNT_NOT_FOUND", "Account not found.", HTTPStatus.NOT_FOUND)

    account.balance_cents -= _calculate_balance_delta(
        transaction.transaction_type,
        transaction.amount_cents,
    )
    transaction.is_active = False
    db.session.commit()

    return success(serialize_transaction(transaction))


def _get_active_account(account_id: int) -> Account | None:
    """Read only active accounts so soft-deleted records stay hidden from normal flows."""

    return (
        db.session.query(Account)
        .filter(Account.id == account_id, Account.is_active.is_(True))
        .one_or_none()
    )


def _get_active_transaction(transaction_id: int) -> Transaction | None:
    """Read only active transactions so soft deletes behave like user-facing deletes."""

    return (
        db.session.query(Transaction)
        .filter(Transaction.id == transaction_id, Transaction.is_active.is_(True))
        .one_or_none()
    )


def _calculate_balance_delta(transaction_type: TransactionType, amount_cents: int) -> int:
    """Map transaction types to a single signed balance delta for create/delete symmetry."""

    if transaction_type == TransactionType.INCOME:
        return amount_cents
    if transaction_type == TransactionType.EXPENSE:
        return -amount_cents
    return 0


def _would_overdraw(account: Account, delta: int) -> bool:
    """Only checking and savings accounts reject transactions that would go below zero."""

    protected_types = {AccountType.CHECKING, AccountType.SAVINGS}
    return account.account_type in protected_types and account.balance_cents + delta < 0
