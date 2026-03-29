"""Dashboard summary endpoint.

The dashboard groups spending, budgets, and recent activity into one response
so the frontend can render the main finance view with a single request.
"""

from __future__ import annotations

from calendar import month_abbr
from collections import defaultdict
from datetime import date
from http import HTTPStatus

from flask import Blueprint, request

from app import db
from app.api import error, success
from app.models import Account, Budget, Transaction, TransactionType
from app.schemas import cents_to_money, serialize_transaction

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.get("/summary")
def get_dashboard_summary():
    period = _resolve_period(request.args.get("year"), request.args.get("month"))
    if period is None:
        return error("VALIDATION_ERROR", "month must be between 1 and 12.", HTTPStatus.BAD_REQUEST)

    year, month = period
    period_start = date(year, month, 1)
    period_end = _period_end(year, month)

    transactions = (
        db.session.query(Transaction)
        .filter(
            Transaction.is_active.is_(True),
            Transaction.transaction_date >= period_start,
            Transaction.transaction_date <= period_end,
        )
        .order_by(Transaction.transaction_date.desc(), Transaction.created_at.desc())
        .all()
    )
    budgets = (
        db.session.query(Budget)
        .filter(
            Budget.is_active.is_(True),
            Budget.year == year,
            Budget.month == month,
        )
        .order_by(Budget.category.asc())
        .all()
    )

    payload = {
        "summary": _build_summary(transactions, budgets),
        "spending_by_category": _build_spending_by_category(transactions),
        "budget_progress": _build_budget_progress(transactions, budgets),
        "monthly_trend": _build_monthly_trend(year, month),
        "recent_transactions": [serialize_transaction(transaction) for transaction in transactions[:5]],
    }
    return success(payload)


def _resolve_period(year_value: str | None, month_value: str | None) -> tuple[int, int] | None:
    """Validate the requested month/year pair and default to the current UTC month."""

    today = date.today()
    try:
        year = today.year if year_value is None else int(year_value)
        month = today.month if month_value is None else int(month_value)
    except ValueError:
        return None
    if month < 1 or month > 12:
        return None
    return year, month


def _period_end(year: int, month: int) -> date:
    """Compute the last day of the requested month without database-specific helpers."""

    if month == 12:
        return date(year, 12, 31)
    return date(year, month + 1, 1).fromordinal(date(year, month + 1, 1).toordinal() - 1)


def _build_summary(transactions: list[Transaction], budgets: list[Budget]) -> dict[str, int | str]:
    """Combine money totals into the compact summary cards used by the dashboard."""

    total_balance_cents = (
        db.session.query(db.func.coalesce(db.func.sum(Account.balance_cents), 0))
        .filter(Account.is_active.is_(True))
        .scalar()
        or 0
    )
    income_cents = sum(
        transaction.amount_cents
        for transaction in transactions
        if transaction.transaction_type == TransactionType.INCOME
    )
    expense_cents = sum(
        transaction.amount_cents
        for transaction in transactions
        if transaction.transaction_type == TransactionType.EXPENSE
    )

    return {
        "total_balance": cents_to_money(total_balance_cents),
        "total_income": cents_to_money(income_cents),
        "total_expenses": cents_to_money(expense_cents),
        "net_flow": cents_to_money(income_cents - expense_cents),
        "budgets_used": len([budget for budget in budgets if budget.is_active]),
        "budgets_total": len(budgets),
    }


def _build_spending_by_category(transactions: list[Transaction]) -> list[dict[str, str]]:
    """Group only expense transactions so charts reflect actual spending categories."""

    grouped: dict[str, int] = defaultdict(int)
    for transaction in transactions:
        if transaction.transaction_type == TransactionType.EXPENSE:
            grouped[transaction.category.value] += transaction.amount_cents

    return [
        {"category": category, "amount": cents_to_money(amount_cents)}
        for category, amount_cents in sorted(grouped.items())
    ]


def _build_budget_progress(
    transactions: list[Transaction],
    budgets: list[Budget],
) -> list[dict[str, int | str]]:
    """Pair budget targets with same-period expenses to drive progress bars."""

    spent_by_category: dict[str, int] = defaultdict(int)
    for transaction in transactions:
        if transaction.transaction_type == TransactionType.EXPENSE:
            spent_by_category[transaction.category.value] += transaction.amount_cents

    progress = []
    for budget in budgets:
        spent_cents = spent_by_category.get(budget.category.value, 0)
        remaining_cents = max(budget.amount_cents - spent_cents, 0)
        percent_used = 0 if budget.amount_cents == 0 else round((spent_cents / budget.amount_cents) * 100)
        progress.append(
            {
                "category": budget.category.value,
                "amount": cents_to_money(budget.amount_cents),
                "spent": cents_to_money(spent_cents),
                "remaining": cents_to_money(remaining_cents),
                "percent_used": percent_used,
            }
        )

    return progress


def _build_monthly_trend(year: int, month: int) -> list[dict[str, str]]:
    """Return a six-month trend ending at the requested period for chart rendering."""

    months = _last_six_months(year, month)
    trends = []
    for trend_year, trend_month in months:
        start = date(trend_year, trend_month, 1)
        end = _period_end(trend_year, trend_month)
        month_transactions = (
            db.session.query(Transaction)
            .filter(
                Transaction.is_active.is_(True),
                Transaction.transaction_date >= start,
                Transaction.transaction_date <= end,
            )
            .all()
        )
        income_cents = sum(
            transaction.amount_cents
            for transaction in month_transactions
            if transaction.transaction_type == TransactionType.INCOME
        )
        expense_cents = sum(
            transaction.amount_cents
            for transaction in month_transactions
            if transaction.transaction_type == TransactionType.EXPENSE
        )
        trends.append(
            {
                "label": f"{month_abbr[trend_month]} {str(trend_year)[-2:]}",
                "income": cents_to_money(income_cents),
                "expenses": cents_to_money(expense_cents),
            }
        )

    return trends


def _last_six_months(year: int, month: int) -> list[tuple[int, int]]:
    """Build a small rolling window without relying on vendor-specific SQL date math."""

    months = []
    current_year = year
    current_month = month
    for _ in range(6):
        months.append((current_year, current_month))
        current_month -= 1
        if current_month == 0:
            current_month = 12
            current_year -= 1
    months.reverse()
    return months
