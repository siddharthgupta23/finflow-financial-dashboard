"""Budget endpoint tests."""

from __future__ import annotations

from app import db
from app.models import Budget, Category, _now


def test_create_budget_returns_serialized_budget(client):
    response = client.post(
        "/api/budgets",
        json={
            "category": "food",
            "amount": "350.00",
            "year": 2026,
            "month": 3,
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["data"]["category"] == "food"
    assert payload["data"]["amount"] == "350.00"
    assert payload["data"]["year"] == 2026
    assert payload["data"]["month"] == 3


def test_create_budget_rejects_invalid_category(client):
    response = client.post(
        "/api/budgets",
        json={
            "category": "income",
            "amount": "100.00",
            "year": 2026,
            "month": 3,
        },
    )

    assert response.status_code == 400
    payload = response.get_json()
    assert payload["error"]["code"] == "VALIDATION_ERROR"
    assert "Budgets cannot be created" in payload["error"]["message"]


def test_duplicate_budget_returns_conflict(client):
    first = Budget(
        category=Category.FOOD,
        amount_cents=25000,
        year=2026,
        month=3,
        is_active=True,
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(first)
    db.session.commit()

    response = client.post(
        "/api/budgets",
        json={
            "category": "food",
            "amount": "300.00",
            "year": 2026,
            "month": 3,
        },
    )

    assert response.status_code == 409
    payload = response.get_json()
    assert payload["error"]["code"] == "DUPLICATE_BUDGET"


def test_delete_budget_soft_deletes_record(client):
    budget = Budget(
        category=Category.UTILITIES,
        amount_cents=18000,
        year=2026,
        month=4,
        is_active=True,
        created_at=_now(),
        updated_at=_now(),
    )
    db.session.add(budget)
    db.session.commit()

    response = client.delete(f"/api/budgets/{budget.id}")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["data"]["is_active"] is False

    stored_budget = db.session.get(Budget, budget.id)
    assert stored_budget.is_active is False
