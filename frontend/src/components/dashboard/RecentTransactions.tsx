import type { Transaction } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";

interface RecentTransactionsProps {
  transactions: Transaction[];
}

export function RecentTransactions({ transactions }: RecentTransactionsProps) {
  return (
    <div className="transaction-list">
      {transactions.map((transaction) => (
        <article key={transaction.id} className="transaction-item">
          <div className="transaction-row">
            <div>
              <p className="transaction-title">{transaction.description}</p>
              <p className="transaction-copy">
                {transaction.category}
                {transaction.merchant ? ` • ${transaction.merchant}` : ""}
              </p>
            </div>
            <div className="transaction-meta">
              <p className="transaction-amount">
                {formatCurrency(transaction.amount)}
              </p>
              <p className="transaction-date">{formatDate(transaction.transaction_date)}</p>
            </div>
          </div>
        </article>
      ))}
    </div>
  );
}
