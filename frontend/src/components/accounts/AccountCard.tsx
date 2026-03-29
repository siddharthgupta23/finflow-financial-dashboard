import type { Account } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";
import { Button } from "../shared/Button";

interface AccountCardProps {
  account: Account;
  onDelete: (accountId: number) => Promise<void>;
  isDeleting: boolean;
}

export function AccountCard({ account, onDelete, isDeleting }: AccountCardProps) {
  return (
    <article className="account-card">
      <div className="budget-meta">
        <div>
          <p className="budget-category">{account.name}</p>
          <p className="budget-copy">
            {account.account_type} account • {account.currency}
          </p>
        </div>
        <strong>{formatCurrency(account.balance, account.currency)}</strong>
      </div>

      <div className="budget-card-actions">
        <Button
          type="button"
          variant="ghost"
          disabled={isDeleting}
          onClick={() => void onDelete(account.id)}
        >
          Remove
        </Button>
      </div>
    </article>
  );
}
