import type { DashboardSummary } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";

interface NetWorthCardProps {
  summary: DashboardSummary;
}

export function NetWorthCard({ summary }: NetWorthCardProps) {
  const netFlowValue = Number(summary.net_flow);

  return (
    <section className="dashboard-card">
      <div className="card-header">
        <div>
          <p className="card-kicker">Snapshot</p>
          <h2>Net Worth Overview</h2>
        </div>
      </div>

      <div className="metric-grid">
        <article className="metric-card">
          <p className="metric-label">Total Balance</p>
          <p className="metric-value">{formatCurrency(summary.total_balance)}</p>
          <p className="metric-footnote">
            Across all active accounts and credit balances.
          </p>
        </article>

        <article className="metric-card">
          <p className="metric-label">Net Flow</p>
          <p className={`metric-value ${netFlowValue >= 0 ? "positive" : "negative"}`}>
            {formatCurrency(summary.net_flow)}
          </p>
          <p className="metric-footnote">
            Income minus expenses for the selected month.
          </p>
        </article>

        <article className="metric-card">
          <p className="metric-label">Income</p>
          <p className="metric-value positive">{formatCurrency(summary.total_income)}</p>
          <p className="metric-footnote">Tracked inflows during this period.</p>
        </article>

        <article className="metric-card">
          <p className="metric-label">Expenses</p>
          <p className="metric-value negative">{formatCurrency(summary.total_expenses)}</p>
          <p className="metric-footnote">
            {summary.budgets_used} of {summary.budgets_total} budgets active this month.
          </p>
        </article>
      </div>
    </section>
  );
}
