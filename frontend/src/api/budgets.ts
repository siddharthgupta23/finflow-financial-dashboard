import { apiRequest, buildQueryString, jsonBody } from "./client";
import type { Budget, CreateBudgetInput, UpdateBudgetInput } from "../types";

const BASE_PATH = "/api/budgets";

export function listBudgets(params?: {
  year?: number;
  month?: number;
}): Promise<Budget[]> {
  return apiRequest<Budget[]>(
    `${BASE_PATH}${buildQueryString({
      year: params?.year,
      month: params?.month,
    })}`,
  );
}

export function getBudget(budgetId: number): Promise<Budget> {
  return apiRequest<Budget>(`${BASE_PATH}/${budgetId}`);
}

export function createBudget(input: CreateBudgetInput): Promise<Budget> {
  return apiRequest<Budget>(BASE_PATH, {
    method: "POST",
    body: jsonBody(input),
  });
}

export function updateBudget(
  budgetId: number,
  input: UpdateBudgetInput,
): Promise<Budget> {
  return apiRequest<Budget>(`${BASE_PATH}/${budgetId}`, {
    method: "PATCH",
    body: jsonBody(input),
  });
}

export function deleteBudget(budgetId: number): Promise<Budget> {
  return apiRequest<Budget>(`${BASE_PATH}/${budgetId}`, {
    method: "DELETE",
  });
}
