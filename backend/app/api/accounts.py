"""Account API endpoints.

These handlers keep account responses predictable and enforce soft deletes so
historical transaction data can remain auditable.
"""

from __future__ import annotations

from http import HTTPStatus

from flask import Blueprint
from pydantic import ValidationError

from app import db
from app.api import error, parse_request, success, validation_error
from app.models import Account
from app.schemas import (
    AccountCreateSchema,
    AccountUpdateSchema,
    money_to_cents,
    serialize_account,
)

accounts_bp = Blueprint("accounts", __name__, url_prefix="/api/accounts")


@accounts_bp.get("")
def list_accounts():
    accounts = (
        db.session.query(Account)
        .filter(Account.is_active.is_(True))
        .order_by(Account.created_at.desc())
        .all()
    )
    return success([serialize_account(account) for account in accounts])


@accounts_bp.post("")
def create_account():
    try:
        payload = parse_request(AccountCreateSchema)
    except ValidationError as exc:
        return validation_error(exc)

    account = Account(
        name=payload.name,
        account_type=payload.account_type,
        balance_cents=money_to_cents(payload.balance),
        currency=payload.currency,
    )
    db.session.add(account)
    db.session.commit()

    return success(serialize_account(account), status_code=HTTPStatus.CREATED)


@accounts_bp.get("/<int:account_id>")
def get_account(account_id: int):
    account = _get_active_account(account_id)
    if account is None:
        return error("ACCOUNT_NOT_FOUND", "Account not found.", HTTPStatus.NOT_FOUND)

    return success(serialize_account(account))


@accounts_bp.patch("/<int:account_id>")
def update_account(account_id: int):
    account = _get_active_account(account_id)
    if account is None:
        return error("ACCOUNT_NOT_FOUND", "Account not found.", HTTPStatus.NOT_FOUND)

    try:
        payload = parse_request(AccountUpdateSchema)
    except ValidationError as exc:
        return validation_error(exc)

    updates = payload.model_dump(exclude_none=True)
    if not updates:
        return error("VALIDATION_ERROR", "At least one field must be provided.", HTTPStatus.BAD_REQUEST)

    if "name" in updates:
        account.name = updates["name"]
    if "currency" in updates:
        account.currency = updates["currency"]

    db.session.commit()
    return success(serialize_account(account))


@accounts_bp.delete("/<int:account_id>")
def delete_account(account_id: int):
    account = _get_active_account(account_id)
    if account is None:
        return error("ACCOUNT_NOT_FOUND", "Account not found.", HTTPStatus.NOT_FOUND)

    has_active_transactions = any(transaction.is_active for transaction in account.transactions)
    if has_active_transactions:
        return error(
            "ACCOUNT_HAS_TRANSACTIONS",
            "Accounts with active transactions cannot be deactivated.",
            HTTPStatus.CONFLICT,
        )

    account.is_active = False
    db.session.commit()
    return success(serialize_account(account))


def _get_active_account(account_id: int) -> Account | None:
    """Hide inactive records from normal reads so soft deletes behave like deletes."""

    return (
        db.session.query(Account)
        .filter(Account.id == account_id, Account.is_active.is_(True))
        .one_or_none()
    )
