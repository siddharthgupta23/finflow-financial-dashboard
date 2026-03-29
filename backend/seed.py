"""Seed FinFlow with realistic demo data.

The demo dataset is deterministic enough for screenshots and manual QA while
still resembling a believable month of personal finance activity.
"""

from __future__ import annotations

import os
from datetime import date

from app import create_app, db
from app.models import Account, AccountType, Budget, Category, Transaction, TransactionType


def main() -> None:
    """Populate MySQL with a clean demo dataset for local development."""

    os.environ.setdefault(
        "DATABASE_URL",
        "mysql+pymysql://root:123456789@localhost:3306/finflow?charset=utf8mb4",
    )
    app = create_app("development")

    with app.app_context():
        _reset_demo_data()
        accounts = _create_accounts()
        _create_budgets()
        _create_transactions(accounts)
        db.session.commit()
        print("Seed complete: FinFlow demo data loaded into finflow.")


def _reset_demo_data() -> None:
    """Clear tables in dependency order so rerunning the seed stays idempotent."""

    db.session.query(Transaction).delete()
    db.session.query(Budget).delete()
    db.session.query(Account).delete()
    db.session.commit()


def _create_accounts() -> dict[str, Account]:
    """Create a representative mix of liquid cash, debt, and long-term accounts."""

    accounts = {
        "checking": Account(
            name="Main Checking",
            account_type=AccountType.CHECKING,
            balance_cents=352640,
            currency="USD",
        ),
        "savings": Account(
            name="Emergency Savings",
            account_type=AccountType.SAVINGS,
            balance_cents=1245000,
            currency="USD",
        ),
        "credit": Account(
            name="Travel Rewards Card",
            account_type=AccountType.CREDIT,
            balance_cents=-84210,
            currency="USD",
        ),
        "investment": Account(
            name="Index Fund Portfolio",
            account_type=AccountType.INVESTMENT,
            balance_cents=865430,
            currency="USD",
        ),
    }
    db.session.add_all(accounts.values())
    db.session.flush()
    return accounts


def _create_budgets() -> None:
    """Seed monthly budgets that align with common personal finance categories."""

    budgets = [
        Budget(category=Category.HOUSING, amount_cents=180000, year=2026, month=3),
        Budget(category=Category.FOOD, amount_cents=50000, year=2026, month=3),
        Budget(category=Category.TRANSPORT, amount_cents=22000, year=2026, month=3),
        Budget(category=Category.UTILITIES, amount_cents=28000, year=2026, month=3),
        Budget(category=Category.ENTERTAINMENT, amount_cents=15000, year=2026, month=3),
        Budget(category=Category.SHOPPING, amount_cents=18000, year=2026, month=3),
        Budget(category=Category.HEALTH, amount_cents=12000, year=2026, month=3),
        Budget(category=Category.SAVINGS, amount_cents=40000, year=2026, month=3),
    ]
    db.session.add_all(budgets)


def _create_transactions(accounts: dict[str, Account]) -> None:
    """Create a realistic recent activity feed spanning income, expenses, and transfers."""

    transactions = [
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.INCOME,
            category=Category.INCOME,
            description="Monthly salary",
            amount_cents=425000,
            transaction_date=date(2026, 3, 1),
            merchant="Acme Corp Payroll",
            notes="Primary paycheck",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.HOUSING,
            description="Apartment rent",
            amount_cents=165000,
            transaction_date=date(2026, 3, 2),
            merchant="Oak Street Properties",
            notes="March rent",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.UTILITIES,
            description="Electric and water bill",
            amount_cents=18450,
            transaction_date=date(2026, 3, 4),
            merchant="City Utilities",
            notes="Auto-paid",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.FOOD,
            description="Weekly groceries",
            amount_cents=12780,
            transaction_date=date(2026, 3, 6),
            merchant="Fresh Market",
            notes="Stocked up for the week",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.TRANSPORT,
            description="Gas station fill-up",
            amount_cents=4620,
            transaction_date=date(2026, 3, 8),
            merchant="Shell",
            notes="Commute fuel",
        ),
        Transaction(
            account_id=accounts["credit"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.ENTERTAINMENT,
            description="Concert tickets",
            amount_cents=8900,
            transaction_date=date(2026, 3, 10),
            merchant="TicketHub",
            notes="Weekend show",
        ),
        Transaction(
            account_id=accounts["credit"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.SHOPPING,
            description="Home office supplies",
            amount_cents=6420,
            transaction_date=date(2026, 3, 11),
            merchant="Amazon",
            notes="Desk accessories",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transfer_account_id=accounts["savings"].id,
            transaction_type=TransactionType.TRANSFER,
            category=Category.TRANSFER,
            description="Monthly savings transfer",
            amount_cents=40000,
            transaction_date=date(2026, 3, 12),
            merchant="Internal Transfer",
            notes="Automated savings move",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.HEALTH,
            description="Pharmacy refill",
            amount_cents=2850,
            transaction_date=date(2026, 3, 15),
            merchant="CVS Pharmacy",
            notes="Allergy medication",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.FOOD,
            description="Dinner with friends",
            amount_cents=6840,
            transaction_date=date(2026, 3, 18),
            merchant="Pasta House",
            notes="Birthday dinner",
        ),
        Transaction(
            account_id=accounts["investment"].id,
            transaction_type=TransactionType.INCOME,
            category=Category.INCOME,
            description="Quarterly dividend",
            amount_cents=12750,
            transaction_date=date(2026, 3, 20),
            merchant="Index Fund",
            notes="Reinvested dividends",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.EDUCATION,
            description="TypeScript course subscription",
            amount_cents=3900,
            transaction_date=date(2026, 3, 22),
            merchant="Frontend Academy",
            notes="Professional development",
        ),
        Transaction(
            account_id=accounts["checking"].id,
            transaction_type=TransactionType.EXPENSE,
            category=Category.OTHER,
            description="Pet supplies",
            amount_cents=2540,
            transaction_date=date(2026, 3, 24),
            merchant="PetCo",
            notes="Food and toys",
        ),
    ]
    db.session.add_all(transactions)


if __name__ == "__main__":
    main()
