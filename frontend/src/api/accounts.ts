import { apiRequest, jsonBody } from "./client";
import type {
  Account,
  CreateAccountInput,
  UpdateAccountInput,
} from "../types";

const BASE_PATH = "/api/accounts";

export function listAccounts(): Promise<Account[]> {
  return apiRequest<Account[]>(BASE_PATH);
}

export function getAccount(accountId: number): Promise<Account> {
  return apiRequest<Account>(`${BASE_PATH}/${accountId}`);
}

export function createAccount(input: CreateAccountInput): Promise<Account> {
  return apiRequest<Account>(BASE_PATH, {
    method: "POST",
    body: jsonBody(input),
  });
}

export function updateAccount(
  accountId: number,
  input: UpdateAccountInput,
): Promise<Account> {
  return apiRequest<Account>(`${BASE_PATH}/${accountId}`, {
    method: "PATCH",
    body: jsonBody(input),
  });
}

export function deleteAccount(accountId: number): Promise<Account> {
  return apiRequest<Account>(`${BASE_PATH}/${accountId}`, {
    method: "DELETE",
  });
}
