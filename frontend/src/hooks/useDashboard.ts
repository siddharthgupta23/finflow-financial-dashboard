import { useEffect, useState } from "react";

import { getDashboardSummary } from "../api/dashboard";
import { ApiRequestError } from "../api/client";
import type { DashboardSummaryResponse } from "../types";

interface DashboardFilters {
  year?: number;
  month?: number;
}

interface UseDashboardResult {
  dashboard: DashboardSummaryResponse | null;
  isLoading: boolean;
  error: string | null;
  filters: DashboardFilters;
  setFilters: (nextFilters: DashboardFilters) => void;
  refresh: () => Promise<void>;
}

export function useDashboard(
  initialFilters: DashboardFilters = {},
): UseDashboardResult {
  const [dashboard, setDashboard] = useState<DashboardSummaryResponse | null>(null);
  const [filters, setFilters] = useState<DashboardFilters>(initialFilters);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void refresh();
  }, [filters.month, filters.year]);

  async function refresh(): Promise<void> {
    setIsLoading(true);
    setError(null);

    try {
      const nextDashboard = await getDashboardSummary(filters);
      setDashboard(nextDashboard);
    } catch (caughtError) {
      setError(getErrorMessage(caughtError));
    } finally {
      setIsLoading(false);
    }
  }

  return {
    dashboard,
    isLoading,
    error,
    filters,
    setFilters,
    refresh,
  };
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiRequestError) {
    return error.message;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "Something went wrong while loading the dashboard.";
}
