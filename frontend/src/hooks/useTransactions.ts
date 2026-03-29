import { useEffect, useState } from "react";

import {
  createTransaction,
  deleteTransaction,
  listTransactions,
} from "../api/transactions";
import { ApiRequestError } from "../api/client";
import type {
  CreateTransactionInput,
  Transaction,
  TransactionQueryParams,
} from "../types";

interface UseTransactionsResult {
  transactions: Transaction[];
  isLoading: boolean;
  error: string | null;
  filters: TransactionQueryParams;
  setFilters: (nextFilters: TransactionQueryParams) => void;
  refresh: () => Promise<void>;
  addTransaction: (input: CreateTransactionInput) => Promise<Transaction>;
  removeTransaction: (transactionId: number) => Promise<Transaction>;
}

export function useTransactions(
  initialFilters: TransactionQueryParams = {},
): UseTransactionsResult {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [filters, setFilters] = useState<TransactionQueryParams>(initialFilters);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void refresh();
  }, [filters.account_id, filters.category, filters.limit, filters.month, filters.transaction_type, filters.year]);

  async function refresh(): Promise<void> {
    setIsLoading(true);
    setError(null);

    try {
      const nextTransactions = await listTransactions(filters);
      setTransactions(nextTransactions);
    } catch (caughtError) {
      setError(getErrorMessage(caughtError));
    } finally {
      setIsLoading(false);
    }
  }

  async function addTransaction(
    input: CreateTransactionInput,
  ): Promise<Transaction> {
    setError(null);

    try {
      const created = await createTransaction(input);
      const matchesAccount =
        filters.account_id === undefined || created.account_id === filters.account_id;
      const matchesCategory =
        filters.category === undefined || created.category === filters.category;
      const matchesType =
        filters.transaction_type === undefined ||
        created.transaction_type === filters.transaction_type;
      const matchesMonth =
        filters.month === undefined ||
        new Date(created.transaction_date).getMonth() + 1 === filters.month;
      const matchesYear =
        filters.year === undefined ||
        new Date(created.transaction_date).getFullYear() === filters.year;

      if (matchesAccount && matchesCategory && matchesType && matchesMonth && matchesYear) {
        setTransactions((current) => [created, ...current]);
      }

      return created;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  async function removeTransaction(transactionId: number): Promise<Transaction> {
    setError(null);

    try {
      const removed = await deleteTransaction(transactionId);
      setTransactions((current) =>
        current.filter((transaction) => transaction.id !== transactionId),
      );
      return removed;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  return {
    transactions,
    isLoading,
    error,
    filters,
    setFilters,
    refresh,
    addTransaction,
    removeTransaction,
  };
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiRequestError) {
    return error.message;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "Something went wrong while loading transactions.";
}
