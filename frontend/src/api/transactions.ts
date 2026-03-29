import { apiRequest, buildQueryString, jsonBody } from "./client";
import type {
  CreateTransactionInput,
  Transaction,
  TransactionQueryParams,
} from "../types";

const BASE_PATH = "/api/transactions";

export function listTransactions(
  params: TransactionQueryParams = {},
): Promise<Transaction[]> {
  return apiRequest<Transaction[]>(`${BASE_PATH}${buildQueryString(params)}`);
}

export function getTransaction(transactionId: number): Promise<Transaction> {
  return apiRequest<Transaction>(`${BASE_PATH}/${transactionId}`);
}

export function createTransaction(
  input: CreateTransactionInput,
): Promise<Transaction> {
  return apiRequest<Transaction>(BASE_PATH, {
    method: "POST",
    body: jsonBody(input),
  });
}

export function deleteTransaction(transactionId: number): Promise<Transaction> {
  return apiRequest<Transaction>(`${BASE_PATH}/${transactionId}`, {
    method: "DELETE",
  });
}
