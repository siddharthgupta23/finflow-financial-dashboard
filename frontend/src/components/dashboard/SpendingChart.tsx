import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

import type { DashboardCategorySpend } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";

interface SpendingChartProps {
  data: DashboardCategorySpend[];
}

const COLORS = [
  "#0f766e",
  "#f59e0b",
  "#3b82f6",
  "#ef4444",
  "#8b5cf6",
  "#84cc16",
];

export function SpendingChart({ data }: SpendingChartProps) {
  const chartData = data.map((item) => ({
    ...item,
    numericAmount: Number(item.amount),
  }));

  return (
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={chartData}
            dataKey="numericAmount"
            nameKey="category"
            innerRadius={72}
            outerRadius={110}
            paddingAngle={3}
          >
            {chartData.map((entry, index) => (
              <Cell
                key={entry.category}
                fill={COLORS[index % COLORS.length]}
              />
            ))}
          </Pie>
          <Tooltip
            formatter={(value: number) => formatCurrency(String(value))}
            contentStyle={{
              borderRadius: 16,
              border: "1px solid rgba(16, 36, 49, 0.08)",
            }}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
