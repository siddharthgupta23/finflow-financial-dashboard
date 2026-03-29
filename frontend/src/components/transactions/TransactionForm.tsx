import { useMemo, useState } from "react";

import { categorizeTransaction } from "../../api/ai";
import type {
  Account,
  Category,
  CreateTransactionInput,
  TransactionType,
} from "../../types";
import { CATEGORIES } from "../../types";
import { Button } from "../shared/Button";

interface TransactionFormProps {
  accounts: Account[];
  isSubmitting: boolean;
  onSubmit: (input: CreateTransactionInput) => Promise<void>;
}

interface FormState {
  account_id: string;
  transfer_account_id: string;
  transaction_type: TransactionType;
  category: Category;
  description: string;
  amount: string;
  transaction_date: string;
  merchant: string;
  notes: string;
}

const DEFAULT_STATE: FormState = {
  account_id: "",
  transfer_account_id: "",
  transaction_type: "expense",
  category: "food",
  description: "",
  amount: "",
  transaction_date: new Date().toISOString().slice(0, 10),
  merchant: "",
  notes: "",
};

export function TransactionForm({
  accounts,
  isSubmitting,
  onSubmit,
}: TransactionFormProps) {
  const [form, setForm] = useState<FormState>(DEFAULT_STATE);
  const [formError, setFormError] = useState<string | null>(null);
  const [aiHint, setAiHint] = useState<string | null>(null);
  const [isCategorizing, setIsCategorizing] = useState(false);

  const filteredCategories = useMemo(() => {
    if (form.transaction_type === "transfer") {
      return ["transfer"] satisfies Category[];
    }
    return CATEGORIES.filter((category) => category !== "transfer");
  }, [form.transaction_type]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    if (!form.account_id) {
      setFormError("Choose an account before saving the transaction.");
      return;
    }

    if (form.transaction_type === "transfer" && !form.transfer_account_id) {
      setFormError("Transfers require a destination account.");
      return;
    }

    try {
      await onSubmit({
        account_id: Number(form.account_id),
        transfer_account_id:
          form.transaction_type === "transfer" && form.transfer_account_id
            ? Number(form.transfer_account_id)
            : null,
        transaction_type: form.transaction_type,
        category: form.transaction_type === "transfer" ? "transfer" : form.category,
        description: form.description,
        amount: form.amount,
        transaction_date: form.transaction_date,
        merchant: form.merchant,
        notes: form.notes,
      });
      setForm(DEFAULT_STATE);
      setAiHint(null);
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Failed to save transaction.");
    }
  }

  async function handleCategorize() {
    if (!form.description.trim()) {
      setFormError("Add a description before asking AI to categorize.");
      return;
    }

    setIsCategorizing(true);
    setFormError(null);

    try {
      const result = await categorizeTransaction({
        description: form.description,
        merchant: form.merchant || undefined,
        amount: form.amount || undefined,
      });
      setForm((current) => ({
        ...current,
        category: result.category === "transfer" ? "other" : result.category,
      }));
      setAiHint(`${result.reasoning} (${Math.round(result.confidence * 100)}% confidence)`);
    } catch (error) {
      setFormError(
        error instanceof Error ? error.message : "Could not categorize transaction.",
      );
    } finally {
      setIsCategorizing(false);
    }
  }

  return (
    <form className="entry-form" onSubmit={handleSubmit}>
      <div className="entry-grid">
        <label className="field">
          <span>Account</span>
          <select
            value={form.account_id}
            onChange={(event) => setForm((current) => ({ ...current, account_id: event.target.value }))}
          >
            <option value="">Select account</option>
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span>Type</span>
          <select
            value={form.transaction_type}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                transaction_type: event.target.value as TransactionType,
                category: event.target.value === "transfer" ? "transfer" : "food",
              }))
            }
          >
            <option value="expense">Expense</option>
            <option value="income">Income</option>
            <option value="transfer">Transfer</option>
          </select>
        </label>

        {form.transaction_type === "transfer" ? (
          <label className="field">
            <span>Transfer to</span>
            <select
              value={form.transfer_account_id}
              onChange={(event) =>
                setForm((current) => ({ ...current, transfer_account_id: event.target.value }))
              }
            >
              <option value="">Select destination</option>
              {accounts
                .filter((account) => String(account.id) !== form.account_id)
                .map((account) => (
                  <option key={account.id} value={account.id}>
                    {account.name}
                  </option>
                ))}
            </select>
          </label>
        ) : null}

        <label className="field">
          <span>Category</span>
          <select
            value={form.transaction_type === "transfer" ? "transfer" : form.category}
            onChange={(event) =>
              setForm((current) => ({ ...current, category: event.target.value as Category }))
            }
            disabled={form.transaction_type === "transfer"}
          >
            {filteredCategories.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>
        </label>

        <label className="field field-wide">
          <span>Description</span>
          <input
            value={form.description}
            onChange={(event) =>
              setForm((current) => ({ ...current, description: event.target.value }))
            }
            placeholder="Groceries, payroll, rent..."
          />
        </label>

        <label className="field">
          <span>Amount</span>
          <input
            value={form.amount}
            onChange={(event) => setForm((current) => ({ ...current, amount: event.target.value }))}
            placeholder="0.00"
          />
        </label>

        <label className="field">
          <span>Date</span>
          <input
            type="date"
            value={form.transaction_date}
            onChange={(event) =>
              setForm((current) => ({ ...current, transaction_date: event.target.value }))
            }
          />
        </label>

        <label className="field">
          <span>Merchant</span>
          <input
            value={form.merchant}
            onChange={(event) =>
              setForm((current) => ({ ...current, merchant: event.target.value }))
            }
            placeholder="Optional"
          />
        </label>

        <label className="field field-wide">
          <span>Notes</span>
          <textarea
            rows={3}
            value={form.notes}
            onChange={(event) => setForm((current) => ({ ...current, notes: event.target.value }))}
            placeholder="Optional notes"
          />
        </label>
      </div>

      <div className="form-actions">
        <Button
          type="button"
          variant="secondary"
          disabled={isCategorizing}
          onClick={() => void handleCategorize()}
        >
          {isCategorizing ? "Categorizing..." : "Suggest Category"}
        </Button>
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Saving..." : "Add Transaction"}
        </Button>
      </div>

      {aiHint ? <p className="form-hint">{aiHint}</p> : null}
      {formError ? <p className="form-error">{formError}</p> : null}
    </form>
  );
}
