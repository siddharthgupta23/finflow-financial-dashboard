import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { DashboardTrendPoint } from "../../types";
import { formatCurrency } from "../../utils/formatCurrency";

interface TrendChartProps {
  data: DashboardTrendPoint[];
}

export function TrendChart({ data }: TrendChartProps) {
  const chartData = data.map((item) => ({
    ...item,
    incomeValue: Number(item.income),
    expenseValue: Number(item.expenses),
  }));

  return (
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={chartData}>
          <defs>
            <linearGradient id="incomeFill" x1="0" x2="0" y1="0" y2="1">
              <stop offset="5%" stopColor="#0f766e" stopOpacity={0.45} />
              <stop offset="95%" stopColor="#0f766e" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="expenseFill" x1="0" x2="0" y1="0" y2="1">
              <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.4} />
              <stop offset="95%" stopColor="#f59e0b" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke="rgba(16, 36, 49, 0.08)" vertical={false} />
          <XAxis dataKey="label" tickLine={false} axisLine={false} />
          <YAxis
            tickFormatter={(value: number) => `$${value}`}
            tickLine={false}
            axisLine={false}
            width={48}
          />
          <Tooltip
            formatter={(value: number) => formatCurrency(String(value))}
            contentStyle={{
              borderRadius: 16,
              border: "1px solid rgba(16, 36, 49, 0.08)",
            }}
          />
          <Area
            type="monotone"
            dataKey="incomeValue"
            stroke="#0f766e"
            strokeWidth={3}
            fill="url(#incomeFill)"
          />
          <Area
            type="monotone"
            dataKey="expenseValue"
            stroke="#f59e0b"
            strokeWidth={3}
            fill="url(#expenseFill)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
