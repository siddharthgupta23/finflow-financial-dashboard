import { useState } from "react";

import type { AccountType, CreateAccountInput } from "../../types";
import { Button } from "../shared/Button";

interface AccountFormProps {
  isSubmitting: boolean;
  onSubmit: (input: CreateAccountInput) => Promise<void>;
}

interface FormState {
  name: string;
  account_type: AccountType;
  balance: string;
  currency: string;
}

const DEFAULT_STATE: FormState = {
  name: "",
  account_type: "checking",
  balance: "0.00",
  currency: "USD",
};

export function AccountForm({ isSubmitting, onSubmit }: AccountFormProps) {
  const [form, setForm] = useState<FormState>(DEFAULT_STATE);
  const [formError, setFormError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    if (!form.name.trim()) {
      setFormError("Enter an account name before saving.");
      return;
    }

    try {
      await onSubmit({
        name: form.name,
        account_type: form.account_type,
        balance: form.balance,
        currency: form.currency.toUpperCase(),
      });
      setForm(DEFAULT_STATE);
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Failed to create account.");
    }
  }

  return (
    <form className="entry-form" onSubmit={handleSubmit}>
      <div className="entry-grid">
        <label className="field">
          <span>Name</span>
          <input
            value={form.name}
            onChange={(event) => setForm((current) => ({ ...current, name: event.target.value }))}
            placeholder="Main Checking"
          />
        </label>

        <label className="field">
          <span>Type</span>
          <select
            value={form.account_type}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                account_type: event.target.value as AccountType,
              }))
            }
          >
            <option value="checking">Checking</option>
            <option value="savings">Savings</option>
            <option value="credit">Credit</option>
            <option value="cash">Cash</option>
            <option value="investment">Investment</option>
          </select>
        </label>

        <label className="field">
          <span>Starting Balance</span>
          <input
            value={form.balance}
            onChange={(event) => setForm((current) => ({ ...current, balance: event.target.value }))}
            placeholder="0.00"
          />
        </label>

        <label className="field">
          <span>Currency</span>
          <input
            value={form.currency}
            maxLength={3}
            onChange={(event) =>
              setForm((current) => ({ ...current, currency: event.target.value.toUpperCase() }))
            }
            placeholder="USD"
          />
        </label>
      </div>

      <div className="form-actions">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Saving..." : "Add Account"}
        </Button>
      </div>

      {formError ? <p className="form-error">{formError}</p> : null}
    </form>
  );
}
