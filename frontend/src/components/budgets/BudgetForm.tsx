import { useState } from "react";

import type { CreateBudgetInput } from "../../types";
import { BUDGET_CATEGORIES } from "../../types";
import { Button } from "../shared/Button";

interface BudgetFormProps {
  isSubmitting: boolean;
  onSubmit: (input: CreateBudgetInput) => Promise<void>;
  defaultYear: number;
  defaultMonth: number;
}

interface FormState {
  category: CreateBudgetInput["category"];
  amount: string;
  year: string;
  month: string;
}

export function BudgetForm({
  isSubmitting,
  onSubmit,
  defaultYear,
  defaultMonth,
}: BudgetFormProps) {
  const [form, setForm] = useState<FormState>({
    category: "food",
    amount: "",
    year: String(defaultYear),
    month: String(defaultMonth),
  });
  const [formError, setFormError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    if (!form.amount.trim()) {
      setFormError("Enter a budget amount before saving.");
      return;
    }

    try {
      await onSubmit({
        category: form.category,
        amount: form.amount,
        year: Number(form.year),
        month: Number(form.month),
      });
      setForm((current) => ({ ...current, amount: "" }));
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Failed to create budget.");
    }
  }

  return (
    <form className="entry-form" onSubmit={handleSubmit}>
      <div className="entry-grid">
        <label className="field">
          <span>Category</span>
          <select
            value={form.category}
            onChange={(event) =>
              setForm((current) => ({
                ...current,
                category: event.target.value as CreateBudgetInput["category"],
              }))
            }
          >
            {BUDGET_CATEGORIES.map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>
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
          <span>Month</span>
          <input
            type="number"
            min="1"
            max="12"
            value={form.month}
            onChange={(event) => setForm((current) => ({ ...current, month: event.target.value }))}
          />
        </label>

        <label className="field">
          <span>Year</span>
          <input
            type="number"
            min="2000"
            max="2100"
            value={form.year}
            onChange={(event) => setForm((current) => ({ ...current, year: event.target.value }))}
          />
        </label>
      </div>

      <div className="form-actions">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Saving..." : "Add Budget"}
        </Button>
      </div>

      {formError ? <p className="form-error">{formError}</p> : null}
    </form>
  );
}
