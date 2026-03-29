import { useMemo, useState } from "react";

import { EmptyState } from "./components/shared/EmptyState";
import { Button } from "./components/shared/Button";
import { Spinner } from "./components/shared/Spinner";
import { AccountCard } from "./components/accounts/AccountCard";
import { AccountForm } from "./components/accounts/AccountForm";
import { BudgetCard } from "./components/budgets/BudgetCard";
import { BudgetForm } from "./components/budgets/BudgetForm";
import { BudgetBar } from "./components/dashboard/BudgetBar";
import { NetWorthCard } from "./components/dashboard/NetWorthCard";
import { RecentTransactions } from "./components/dashboard/RecentTransactions";
import { SpendingChart } from "./components/dashboard/SpendingChart";
import { TrendChart } from "./components/dashboard/TrendChart";
import { TransactionForm } from "./components/transactions/TransactionForm";
import { TransactionList } from "./components/transactions/TransactionList";
import { useAccounts } from "./hooks/useAccounts";
import { useBudgets } from "./hooks/useBudgets";
import { useDashboard } from "./hooks/useDashboard";
import { useTransactions } from "./hooks/useTransactions";

type View = "accounts" | "budgets" | "dashboard" | "transactions";

function App() {
  const [view, setView] = useState<View>("dashboard");
  const today = useMemo(() => new Date(), []);
  const { dashboard, error, isLoading } = useDashboard({
    year: today.getFullYear(),
    month: today.getMonth() + 1,
  });
  const accountsState = useAccounts();
  const budgetsState = useBudgets({
    year: today.getFullYear(),
    month: today.getMonth() + 1,
  });
  const transactionsState = useTransactions({
    year: today.getFullYear(),
    month: today.getMonth() + 1,
    limit: 50,
  });

  async function handleTransactionCreate(input: Parameters<typeof transactionsState.addTransaction>[0]) {
    await transactionsState.addTransaction(input);
  }

  async function handleTransactionDelete(transactionId: number) {
    await transactionsState.removeTransaction(transactionId);
  }

  async function handleBudgetCreate(input: Parameters<typeof budgetsState.addBudget>[0]) {
    await budgetsState.addBudget(input);
  }

  async function handleBudgetDelete(budgetId: number) {
    await budgetsState.removeBudget(budgetId);
  }

  async function handleAccountCreate(input: Parameters<typeof accountsState.addAccount>[0]) {
    await accountsState.addAccount(input);
  }

  async function handleAccountDelete(accountId: number) {
    await accountsState.removeAccount(accountId);
  }

  return (
    <main className="shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Personal Finance Dashboard</p>
          <h1>FinFlow</h1>
          <p className="hero-copy">
            Track balances, see where money is going, and keep monthly budgets visible
            without digging through spreadsheets.
          </p>
        </div>
        <nav className="hero-nav">
          <Button
            type="button"
            variant={view === "dashboard" ? "primary" : "ghost"}
            onClick={() => setView("dashboard")}
          >
            Dashboard
          </Button>
          <Button
            type="button"
            variant={view === "transactions" ? "primary" : "ghost"}
            onClick={() => setView("transactions")}
          >
            Transactions
          </Button>
          <Button
            type="button"
            variant={view === "budgets" ? "primary" : "ghost"}
            onClick={() => setView("budgets")}
          >
            Budgets
          </Button>
          <Button
            type="button"
            variant={view === "accounts" ? "primary" : "ghost"}
            onClick={() => setView("accounts")}
          >
            Accounts
          </Button>
        </nav>
      </section>

      {view === "dashboard" && isLoading ? (
        <div className="state-panel">
          <Spinner label="Loading dashboard" />
        </div>
      ) : null}

      {view === "dashboard" && !isLoading && error ? (
        <div className="state-panel">
          <EmptyState
            title="Dashboard unavailable"
            message={error}
          />
        </div>
      ) : null}

      {view === "dashboard" && !isLoading && !error && dashboard ? (
        <section className="dashboard-grid">
          <div className="dashboard-main">
            <NetWorthCard summary={dashboard.summary} />
            <div className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Where money went</p>
                  <h2>Spending by Category</h2>
                </div>
              </div>
              {dashboard.spending_by_category.length > 0 ? (
                <SpendingChart data={dashboard.spending_by_category} />
              ) : (
                <EmptyState
                  title="No spending this month"
                  message="Expenses will appear here once transactions are recorded."
                />
              )}
            </div>
            <div className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Momentum</p>
                  <h2>Six-Month Trend</h2>
                </div>
              </div>
              <TrendChart data={dashboard.monthly_trend} />
            </div>
          </div>

          <aside className="dashboard-sidebar">
            <div className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Budget health</p>
                  <h2>Monthly Budgets</h2>
                </div>
              </div>
              {dashboard.budget_progress.length > 0 ? (
                <div className="budget-list">
                  {dashboard.budget_progress.map((budget) => (
                    <BudgetBar key={budget.category} budget={budget} />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No budgets configured"
                  message="Create category budgets to track progress against spending."
                />
              )}
            </div>

            <div className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Latest activity</p>
                  <h2>Recent Transactions</h2>
                </div>
              </div>
              {dashboard.recent_transactions.length > 0 ? (
                <RecentTransactions transactions={dashboard.recent_transactions} />
              ) : (
                <EmptyState
                  title="No recent transactions"
                  message="Recent income, expenses, and transfers will appear here."
                />
              )}
            </div>
          </aside>
        </section>
      ) : null}

      {view === "transactions" ? (
        <section className="dashboard-grid">
          <div className="dashboard-main">
            <section className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">New activity</p>
                  <h2>Add Transaction</h2>
                </div>
              </div>
              {accountsState.isLoading ? (
                <Spinner label="Loading accounts" />
              ) : accountsState.accounts.length === 0 ? (
                <EmptyState
                  title="Accounts are required first"
                  message="Create at least one account before recording transactions."
                />
              ) : (
                <TransactionForm
                  accounts={accountsState.accounts}
                  isSubmitting={false}
                  onSubmit={handleTransactionCreate}
                />
              )}
              {accountsState.error ? <p className="form-error">{accountsState.error}</p> : null}
            </section>
          </div>

          <aside className="dashboard-sidebar">
            <section className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Ledger</p>
                  <h2>Recent Transactions</h2>
                </div>
              </div>
              {transactionsState.isLoading ? (
                <Spinner label="Loading transactions" />
              ) : transactionsState.error ? (
                <EmptyState
                  title="Transactions unavailable"
                  message={transactionsState.error}
                />
              ) : transactionsState.transactions.length > 0 ? (
                <TransactionList
                  transactions={transactionsState.transactions}
                  onDelete={handleTransactionDelete}
                  isDeleting={false}
                />
              ) : (
                <EmptyState
                  title="No transactions yet"
                  message="Create your first income, expense, or transfer to populate the ledger."
                />
              )}
            </section>
          </aside>
        </section>
      ) : null}

      {view === "budgets" ? (
        <section className="dashboard-grid">
          <div className="dashboard-main">
            <section className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Plan ahead</p>
                  <h2>Create Budget</h2>
                </div>
              </div>
              <BudgetForm
                isSubmitting={false}
                defaultYear={today.getFullYear()}
                defaultMonth={today.getMonth() + 1}
                onSubmit={handleBudgetCreate}
              />
              {budgetsState.error ? <p className="form-error">{budgetsState.error}</p> : null}
            </section>
          </div>

          <aside className="dashboard-sidebar">
            <section className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Current plan</p>
                  <h2>Monthly Budgets</h2>
                </div>
              </div>
              {budgetsState.isLoading ? (
                <Spinner label="Loading budgets" />
              ) : budgetsState.error ? (
                <EmptyState title="Budgets unavailable" message={budgetsState.error} />
              ) : budgetsState.budgets.length > 0 ? (
                <div className="budget-list">
                  {budgetsState.budgets.map((budget) => (
                    <BudgetCard
                      key={budget.id}
                      budget={budget}
                      onDelete={handleBudgetDelete}
                      isDeleting={false}
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No budgets yet"
                  message="Create monthly category targets to keep spending in view."
                />
              )}
            </section>
          </aside>
        </section>
      ) : null}

      {view === "accounts" ? (
        <section className="dashboard-grid">
          <div className="dashboard-main">
            <section className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Foundation</p>
                  <h2>Add Account</h2>
                </div>
              </div>
              <AccountForm
                isSubmitting={false}
                onSubmit={handleAccountCreate}
              />
              {accountsState.error ? <p className="form-error">{accountsState.error}</p> : null}
            </section>
          </div>

          <aside className="dashboard-sidebar">
            <section className="dashboard-card">
              <div className="card-header">
                <div>
                  <p className="card-kicker">Active accounts</p>
                  <h2>Portfolio</h2>
                </div>
              </div>
              {accountsState.isLoading ? (
                <Spinner label="Loading accounts" />
              ) : accountsState.error ? (
                <EmptyState title="Accounts unavailable" message={accountsState.error} />
              ) : accountsState.accounts.length > 0 ? (
                <div className="budget-list">
                  {accountsState.accounts.map((account) => (
                    <AccountCard
                      key={account.id}
                      account={account}
                      onDelete={handleAccountDelete}
                      isDeleting={false}
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No accounts yet"
                  message="Create checking, savings, or credit accounts to start tracking balances."
                />
              )}
            </section>
          </aside>
        </section>
      ) : null}
    </main>
  );
}

export default App;
