"""Transaction endpoint tests."""

from __future__ import annotations

from datetime import date

from app import db
from app.models import Account, AccountType, Transaction, _now


def test_create_expense_transaction_updates_balance_atomically(client):
    account = _create_account("Checking", AccountType.CHECKING, 10000)

    response = client.post(
        "/api/transactions",
        json={
            "account_id": account.id,
            "transaction_type": "expense",
            "category": "food",
            "description": "Weekly groceries",
            "amount": "12.34",
            "transaction_date": "2026-03-29",
            "merchant": "Fresh Mart",
            "notes": "family dinner",
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["data"]["amount"] == "12.34"
    assert payload["data"]["transaction_type"] == "expense"

    stored_account = db.session.get(Account, account.id)
    assert stored_account.balance_cents == 8766


def test_create_transaction_rejects_invalid_transfer_payload(client):
    account = _create_account("Checking", AccountType.CHECKING, 10000)

    response = client.post(
        "/api/transactions",
        json={
            "account_id": account.id,
            "transaction_type": "transfer",
            "category": "food",
            "description": "Move to savings",
            "amount": "10.00",
            "transaction_date": "2026-03-29",
        },
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload["error"]["code"] == "VALIDATION_ERROR"
    assert "transfer category" in payload["error"]["message"]


def test_create_transaction_returns_insufficient_funds_for_checking(client):
    account = _create_account("Bills", AccountType.CHECKING, 500)

    response = client.post(
        "/api/transactions",
        json={
            "account_id": account.id,
            "transaction_type": "expense",
            "category": "utilities",
            "description": "Electric bill",
            "amount": "9.00",
            "transaction_date": "2026-03-29",
        },
    )

    assert response.status_code == 422
    payload = response.get_json()
    assert payload["error"]["code"] == "INSUFFICIENT_FUNDS"

    stored_account = db.session.get(Account, account.id)
    assert stored_account.balance_cents == 500
    assert db.session.query(Transaction).count() == 0


def test_delete_transaction_reverses_balance_delta(client):
    account = _create_account("Salary", AccountType.SAVINGS, 10000)
    response = client.post(
        "/api/transactions",
        json={
            "account_id": account.id,
            "transaction_type": "income",
            "category": "income",
            "description": "Freelance payment",
            "amount": "25.00",
            "transaction_date": "2026-03-29",
        },
    )
    transaction_id = response.get_json()["data"]["id"]

    delete_response = client.delete(f"/api/transactions/{transaction_id}")

    assert delete_response.status_code == 200
    payload = delete_response.get_json()
    assert payload["data"]["is_active"] is False

    stored_account = db.session.get(Account, account.id)
    assert stored_account.balance_cents == 10000


def _create_account(name: str, account_type: AccountType, balance_cents: int) -> Account:
    """Seed accounts in tests with explicit balances to keep scenarios easy to read."""

    account = Account(
        name=name,
        account_type=account_type,
        balance_cents=balance_cents,
        currency="USD",
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(account)
    db.session.commit()
    return account
