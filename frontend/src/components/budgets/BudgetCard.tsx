import type { Budget } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";
import { Button } from "../shared/Button";

interface BudgetCardProps {
  budget: Budget;
  onDelete: (budgetId: number) => Promise<void>;
  isDeleting: boolean;
}

export function BudgetCard({ budget, onDelete, isDeleting }: BudgetCardProps) {
  return (
    <article className="budget-summary-card">
      <div className="budget-meta">
        <div>
          <p className="budget-category">{budget.category}</p>
          <p className="budget-copy">
            {budget.month.toString().padStart(2, "0")}/{budget.year}
          </p>
        </div>
        <strong>{formatCurrency(budget.amount)}</strong>
      </div>

      <div className="budget-card-actions">
        <Button
          type="button"
          variant="ghost"
          disabled={isDeleting}
          onClick={() => void onDelete(budget.id)}
        >
          Remove
        </Button>
      </div>
    </article>
  );
}
