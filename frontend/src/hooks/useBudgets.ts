import { useEffect, useState } from "react";

import {
  createBudget,
  deleteBudget,
  listBudgets,
  updateBudget,
} from "../api/budgets";
import { ApiRequestError } from "../api/client";
import type {
  Budget,
  CreateBudgetInput,
  UpdateBudgetInput,
} from "../types";

interface BudgetFilters {
  year?: number;
  month?: number;
}

interface UseBudgetsResult {
  budgets: Budget[];
  isLoading: boolean;
  error: string | null;
  filters: BudgetFilters;
  setFilters: (nextFilters: BudgetFilters) => void;
  refresh: () => Promise<void>;
  addBudget: (input: CreateBudgetInput) => Promise<Budget>;
  editBudget: (budgetId: number, input: UpdateBudgetInput) => Promise<Budget>;
  removeBudget: (budgetId: number) => Promise<Budget>;
}

export function useBudgets(initialFilters: BudgetFilters = {}): UseBudgetsResult {
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [filters, setFilters] = useState<BudgetFilters>(initialFilters);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void refresh();
  }, [filters.month, filters.year]);

  async function refresh(): Promise<void> {
    setIsLoading(true);
    setError(null);

    try {
      const nextBudgets = await listBudgets(filters);
      setBudgets(nextBudgets);
    } catch (caughtError) {
      setError(getErrorMessage(caughtError));
    } finally {
      setIsLoading(false);
    }
  }

  async function addBudget(input: CreateBudgetInput): Promise<Budget> {
    setError(null);

    try {
      const created = await createBudget(input);
      const matchesYear = filters.year === undefined || created.year === filters.year;
      const matchesMonth = filters.month === undefined || created.month === filters.month;
      if (matchesYear && matchesMonth) {
        setBudgets((current) => [...current, created]);
      }
      return created;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  async function editBudget(
    budgetId: number,
    input: UpdateBudgetInput,
  ): Promise<Budget> {
    setError(null);

    try {
      const updated = await updateBudget(budgetId, input);
      setBudgets((current) =>
        current.map((budget) => (budget.id === budgetId ? updated : budget)),
      );
      return updated;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  async function removeBudget(budgetId: number): Promise<Budget> {
    setError(null);

    try {
      const removed = await deleteBudget(budgetId);
      setBudgets((current) => current.filter((budget) => budget.id !== budgetId));
      return removed;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  return {
    budgets,
    isLoading,
    error,
    filters,
    setFilters,
    refresh,
    addBudget,
    editBudget,
    removeBudget,
  };
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiRequestError) {
    return error.message;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "Something went wrong while loading budgets.";
}
