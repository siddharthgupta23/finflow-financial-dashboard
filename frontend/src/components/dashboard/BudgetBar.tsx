import type { DashboardBudgetProgress } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";

interface BudgetBarProps {
  budget: DashboardBudgetProgress;
}

export function BudgetBar({ budget }: BudgetBarProps) {
  const percent = Math.min(budget.percent_used, 100);

  return (
    <article className="budget-item">
      <div className="budget-meta">
        <div>
          <p className="budget-category">{budget.category}</p>
          <p className="budget-copy">
            {formatCurrency(budget.spent)} spent of {formatCurrency(budget.amount)}
          </p>
        </div>
        <strong>{budget.percent_used}%</strong>
      </div>

      <div className="budget-track" aria-hidden="true">
        <div className="budget-fill" style={{ width: `${percent}%` }} />
      </div>

      <p className="budget-copy">
        {formatCurrency(budget.remaining)} remaining this month.
      </p>
    </article>
  );
}
