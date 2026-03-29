"""Dashboard endpoint tests."""

from __future__ import annotations

from datetime import date

from app import db
from app.models import Account, AccountType, Budget, Category, Transaction, TransactionType, _now


def test_dashboard_summary_returns_aggregated_financial_data(client):
    checking = _create_account("Checking", AccountType.CHECKING, 120000)
    savings = _create_account("Savings", AccountType.SAVINGS, 80000)
    _create_budget(Category.FOOD, 40000, 2026, 3)
    _create_budget(Category.UTILITIES, 20000, 2026, 3)
    _create_transaction(checking.id, TransactionType.INCOME, Category.INCOME, 50000, date(2026, 3, 5))
    _create_transaction(checking.id, TransactionType.EXPENSE, Category.FOOD, 15000, date(2026, 3, 10))
    _create_transaction(savings.id, TransactionType.EXPENSE, Category.UTILITIES, 5000, date(2026, 3, 12))

    response = client.get("/api/dashboard/summary?year=2026&month=3")

    assert response.status_code == 200
    payload = response.get_json()["data"]
    assert payload["summary"]["total_balance"] == "2000.00"
    assert payload["summary"]["total_income"] == "500.00"
    assert payload["summary"]["total_expenses"] == "200.00"
    assert payload["summary"]["net_flow"] == "300.00"
    assert payload["summary"]["budgets_total"] == 2
    assert payload["spending_by_category"] == [
        {"category": "food", "amount": "150.00"},
        {"category": "utilities", "amount": "50.00"},
    ]
    assert payload["budget_progress"][0]["category"] == "food"
    assert payload["recent_transactions"][0]["amount"] == "50.00"
    assert len(payload["monthly_trend"]) == 6


def test_dashboard_summary_rejects_invalid_month(client):
    response = client.get("/api/dashboard/summary?year=2026&month=13")

    assert response.status_code == 400
    payload = response.get_json()
    assert payload["error"]["code"] == "VALIDATION_ERROR"


def test_dashboard_summary_returns_zeroed_empty_state(client):
    response = client.get("/api/dashboard/summary?year=2026&month=3")

    assert response.status_code == 200
    payload = response.get_json()["data"]
    assert payload["summary"] == {
        "total_balance": "0.00",
        "total_income": "0.00",
        "total_expenses": "0.00",
        "net_flow": "0.00",
        "budgets_used": 0,
        "budgets_total": 0,
    }
    assert payload["spending_by_category"] == []
    assert payload["budget_progress"] == []
    assert payload["recent_transactions"] == []


def _create_account(name: str, account_type: AccountType, balance_cents: int) -> Account:
    account = Account(
        name=name,
        account_type=account_type,
        balance_cents=balance_cents,
        currency="USD",
        is_active=True,
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(account)
    db.session.commit()
    return account


def _create_budget(category: Category, amount_cents: int, year: int, month: int) -> Budget:
    budget = Budget(
        category=category,
        amount_cents=amount_cents,
        year=year,
        month=month,
        is_active=True,
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(budget)
    db.session.commit()
    return budget


def _create_transaction(
    account_id: int,
    transaction_type: TransactionType,
    category: Category,
    amount_cents: int,
    transaction_date: date,
) -> Transaction:
    transaction = Transaction(
        account_id=account_id,
        transaction_type=transaction_type,
        category=category,
        description=f"{category.value} transaction",
        amount_cents=amount_cents,
        transaction_date=transaction_date,
        notes="",
        is_active=True,
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(transaction)
    db.session.commit()
    return transaction
