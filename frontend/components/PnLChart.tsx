"use client";

import { useEffect, useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { api } from "@/lib/api";
import type { PortfolioSnapshot } from "@/lib/types";

export function PnLChart() {
  const [snapshots, setSnapshots] = useState<PortfolioSnapshot[]>([]);

  useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getPortfolioHistory();
        setSnapshots(data.reverse());
      } catch {
        // ignore
      }
    };
    load();
    const interval = setInterval(load, 30000);
    return () => clearInterval(interval);
  }, []);

  const chartData = snapshots.map((s) => ({
    time: new Date(s.recorded_at).toLocaleTimeString(),
    value: s.total_value,
  }));

  return (
    <div className="flex flex-col h-full">
      <div className="px-3 py-2 border-b border-border">
        <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          Portfolio P&L
        </h2>
      </div>
      <div className="flex-1 min-h-0 p-2">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <XAxis
                dataKey="time"
                tick={{ fill: "#8b949e", fontSize: 10 }}
                axisLine={{ stroke: "#30363d" }}
                tickLine={false}
              />
              <YAxis
                tick={{ fill: "#8b949e", fontSize: 10 }}
                axisLine={{ stroke: "#30363d" }}
                tickLine={false}
                domain={["dataMin - 100", "dataMax + 100"]}
                tickFormatter={(v: number) => `$${v.toLocaleString()}`}
              />
              <Tooltip
                contentStyle={{
                  background: "#161b22",
                  border: "1px solid #30363d",
                  borderRadius: 4,
                  color: "#e6edf3",
                  fontFamily: "monospace",
                  fontSize: 12,
                }}
                formatter={(value) => [
                  `$${Number(value).toLocaleString("en-US", { minimumFractionDigits: 2 })}`,
                  "Value",
                ]}
              />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#209dd7"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 3, fill: "#209dd7" }}
              />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex items-center justify-center h-full text-text-secondary text-sm">
            No portfolio history yet
          </div>
        )}
      </div>
    </div>
  );
}
