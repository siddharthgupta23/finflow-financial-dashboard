import { apiRequest, jsonBody } from "./client";
import type { AICategorizeInput, AICategorizeResult } from "../types";

const BASE_PATH = "/api/ai/categorize";

export function categorizeTransaction(
  input: AICategorizeInput,
): Promise<AICategorizeResult> {
  return apiRequest<AICategorizeResult>(BASE_PATH, {
    method: "POST",
    body: jsonBody(input),
  });
}
