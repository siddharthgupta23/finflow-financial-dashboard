import type { Transaction } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";
import { Button } from "../shared/Button";
import { CategoryBadge } from "./CategoryBadge";

interface TransactionListProps {
  transactions: Transaction[];
  onDelete: (transactionId: number) => Promise<void>;
  isDeleting: boolean;
}

export function TransactionList({
  transactions,
  onDelete,
  isDeleting,
}: TransactionListProps) {
  return (
    <div className="transaction-table">
      {transactions.map((transaction) => (
        <article key={transaction.id} className="transaction-row-card">
          <div className="transaction-row-main">
            <div>
              <div className="transaction-inline">
                <p className="transaction-title">{transaction.description}</p>
                <CategoryBadge category={transaction.category} />
              </div>
              <p className="transaction-copy">
                {transaction.merchant || "No merchant"}
                {" • "}
                {transaction.transaction_type}
                {" • "}
                {formatDate(transaction.transaction_date)}
              </p>
            </div>
            <div className="transaction-actions">
              <p className="transaction-amount">
                {formatCurrency(transaction.amount)}
              </p>
              <Button
                type="button"
                variant="ghost"
                disabled={isDeleting}
                onClick={() => void onDelete(transaction.id)}
              >
                Remove
              </Button>
            </div>
          </div>
        </article>
      ))}
    </div>
  );
}
