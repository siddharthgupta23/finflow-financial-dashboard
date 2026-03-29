import { apiRequest, buildQueryString } from "./client";
import type { DashboardSummaryResponse } from "../types";

const BASE_PATH = "/api/dashboard/summary";

export function getDashboardSummary(params?: {
  year?: number;
  month?: number;
}): Promise<DashboardSummaryResponse> {
  return apiRequest<DashboardSummaryResponse>(
    `${BASE_PATH}${buildQueryString({
      year: params?.year,
      month: params?.month,
    })}`,
  );
}
