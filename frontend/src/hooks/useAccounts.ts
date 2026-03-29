import { useEffect, useState } from "react";

import {
  createAccount,
  deleteAccount,
  listAccounts,
  updateAccount,
} from "../api/accounts";
import { ApiRequestError } from "../api/client";
import type {
  Account,
  CreateAccountInput,
  UpdateAccountInput,
} from "../types";

interface UseAccountsResult {
  accounts: Account[];
  isLoading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
  addAccount: (input: CreateAccountInput) => Promise<Account>;
  editAccount: (accountId: number, input: UpdateAccountInput) => Promise<Account>;
  removeAccount: (accountId: number) => Promise<Account>;
}

export function useAccounts(): UseAccountsResult {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void refresh();
  }, []);

  async function refresh(): Promise<void> {
    setIsLoading(true);
    setError(null);

    try {
      const nextAccounts = await listAccounts();
      setAccounts(nextAccounts);
    } catch (caughtError) {
      setError(getErrorMessage(caughtError));
    } finally {
      setIsLoading(false);
    }
  }

  async function addAccount(input: CreateAccountInput): Promise<Account> {
    setError(null);

    try {
      const created = await createAccount(input);
      setAccounts((current) => [created, ...current]);
      return created;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  async function editAccount(
    accountId: number,
    input: UpdateAccountInput,
  ): Promise<Account> {
    setError(null);

    try {
      const updated = await updateAccount(accountId, input);
      setAccounts((current) =>
        current.map((account) => (account.id === accountId ? updated : account)),
      );
      return updated;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  async function removeAccount(accountId: number): Promise<Account> {
    setError(null);

    try {
      const removed = await deleteAccount(accountId);
      setAccounts((current) => current.filter((account) => account.id !== accountId));
      return removed;
    } catch (caughtError) {
      const message = getErrorMessage(caughtError);
      setError(message);
      throw caughtError;
    }
  }

  return {
    accounts,
    isLoading,
    error,
    refresh,
    addAccount,
    editAccount,
    removeAccount,
  };
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiRequestError) {
    return error.message;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "Something went wrong while loading accounts.";
}
