"""Account endpoint tests."""

from __future__ import annotations

from datetime import date

from app import db
from app.models import Account, AccountType, Category, Transaction, TransactionType, _now


def test_create_account_returns_serialized_account(client):
    response = client.post(
        "/api/accounts",
        json={
            "name": "Primary Checking",
            "account_type": "checking",
            "balance": "1200.50",
            "currency": "usd",
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["data"]["name"] == "Primary Checking"
    assert payload["data"]["account_type"] == "checking"
    assert payload["data"]["balance"] == "1200.50"
    assert payload["data"]["currency"] == "USD"
    assert payload["meta"] == {}


def test_create_account_rejects_invalid_balance_precision(client):
    response = client.post(
        "/api/accounts",
        json={
            "name": "Travel Fund",
            "account_type": "savings",
            "balance": "12.345",
            "currency": "USD",
        },
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload["error"]["code"] == "VALIDATION_ERROR"
    assert "at most 2 decimal places" in payload["error"]["message"]


def test_delete_account_soft_deletes_record(client):
    account = Account(
        name="Brokerage",
        account_type=AccountType.INVESTMENT,
        balance_cents=500000,
        currency="USD",
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(account)
    db.session.commit()

    response = client.delete(f"/api/accounts/{account.id}")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["data"]["is_active"] is False

    stored_account = db.session.get(Account, account.id)
    assert stored_account is not None
    assert stored_account.is_active is False


def test_delete_account_with_transactions_returns_conflict(client):
    account = Account(
        name="Bills",
        account_type=AccountType.CHECKING,
        balance_cents=25000,
        currency="USD",
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(account)
    db.session.commit()

    transaction = Transaction(
        account_id=account.id,
        transaction_type=TransactionType.EXPENSE,
        category=Category.FOOD,
        description="Groceries",
        amount_cents=1500,
        transaction_date=date(2026, 3, 29),
        notes="",
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(transaction)
    db.session.commit()

    response = client.delete(f"/api/accounts/{account.id}")

    assert response.status_code == 409
    payload = response.get_json()
    assert payload["error"]["code"] == "ACCOUNT_HAS_TRANSACTIONS"
