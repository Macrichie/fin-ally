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
  const start = snapshots[0]?.total_value;
  const change = snapshots.length ? snapshots[snapshots.length - 1].total_value - start : 0;

  return (
    <div className="panel-content">
      <div className="panel-heading">
        <h2>
          Portfolio P&L
        </h2>
      </div>
      <div className="pnl-surface">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <XAxis
                hide
                dataKey="time"
                tick={{ fill: "#8b949e", fontSize: 10 }}
                axisLine={{ stroke: "#30363d" }}
                tickLine={false}
              />
              <YAxis
                hide
                tick={{ fill: "#8b949e", fontSize: 10 }}
                axisLine={{ stroke: "#30363d" }}
                tickLine={false}
                domain={[(value: number) => value - Math.max(1, Math.abs(value) * 0.0001), (value: number) => value + Math.max(1, Math.abs(value) * 0.0001)]}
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
                stroke="#e7c451"
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 3, fill: "#e7c451" }}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex items-center justify-center h-full text-text-secondary text-sm">
            No portfolio history yet
          </div>
        )}
      </div>
      <div className="chart-caption">
        <span>{start !== undefined ? `Start $${start.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : "Awaiting snapshots"}</span>
        <span className={change >= 0 ? "text-profit" : "text-loss"}>{change >= 0 ? "+" : "−"}${Math.abs(change).toFixed(2)}</span>
      </div>
    </div>
  );
}
