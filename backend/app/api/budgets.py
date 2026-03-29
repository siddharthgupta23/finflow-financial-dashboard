"""Budget API endpoints.

Budgets stay soft-deletable so historical reporting can preserve prior planning
periods without exposing inactive entries in normal UI flows.
"""

from __future__ import annotations

from http import HTTPStatus

from flask import Blueprint, request
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app import db
from app.api import error, parse_request, success, validation_error
from app.models import Budget
from app.schemas import (
    BudgetCreateSchema,
    BudgetUpdateSchema,
    money_to_cents,
    serialize_budget,
)

budgets_bp = Blueprint("budgets", __name__, url_prefix="/api/budgets")


@budgets_bp.get("")
def list_budgets():
    statement = db.session.query(Budget).filter(Budget.is_active.is_(True))
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    if year is not None:
        statement = statement.filter(Budget.year == year)
    if month is not None:
        statement = statement.filter(Budget.month == month)

    budgets = statement.order_by(Budget.year.desc(), Budget.month.desc(), Budget.category.asc()).all()
    return success([serialize_budget(budget) for budget in budgets])


@budgets_bp.post("")
def create_budget():
    try:
        payload = parse_request(BudgetCreateSchema)
    except ValidationError as exc:
        return validation_error(exc)

    budget = Budget(
        category=payload.category,
        amount_cents=money_to_cents(payload.amount),
        year=payload.year,
        month=payload.month,
    )
    db.session.add(budget)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error(
            "DUPLICATE_BUDGET",
            "A budget already exists for that category, year, and month.",
            HTTPStatus.CONFLICT,
        )

    return success(serialize_budget(budget), status_code=HTTPStatus.CREATED)


@budgets_bp.get("/<int:budget_id>")
def get_budget(budget_id: int):
    budget = _get_active_budget(budget_id)
    if budget is None:
        return error("BUDGET_NOT_FOUND", "Budget not found.", HTTPStatus.NOT_FOUND)

    return success(serialize_budget(budget))


@budgets_bp.patch("/<int:budget_id>")
def update_budget(budget_id: int):
    budget = _get_active_budget(budget_id)
    if budget is None:
        return error("BUDGET_NOT_FOUND", "Budget not found.", HTTPStatus.NOT_FOUND)

    try:
        payload = parse_request(BudgetUpdateSchema)
    except ValidationError as exc:
        return validation_error(exc)

    updates = payload.model_dump(exclude_none=True)
    if not updates:
        return error("VALIDATION_ERROR", "At least one field must be provided.", HTTPStatus.BAD_REQUEST)

    if "amount" in updates:
        budget.amount_cents = money_to_cents(updates["amount"])

    db.session.commit()
    return success(serialize_budget(budget))


@budgets_bp.delete("/<int:budget_id>")
def delete_budget(budget_id: int):
    budget = _get_active_budget(budget_id)
    if budget is None:
        return error("BUDGET_NOT_FOUND", "Budget not found.", HTTPStatus.NOT_FOUND)

    budget.is_active = False
    db.session.commit()
    return success(serialize_budget(budget))


def _get_active_budget(budget_id: int) -> Budget | None:
    """Hide inactive rows so soft deletes look like removals to the API consumer."""

    return (
        db.session.query(Budget)
        .filter(Budget.id == budget_id, Budget.is_active.is_(True))
        .one_or_none()
    )
