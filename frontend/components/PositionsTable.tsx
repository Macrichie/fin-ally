"use client";

import type { Position } from "@/lib/types";

interface PositionsTableProps {
  positions: Position[];
}

export function PositionsTable({ positions }: PositionsTableProps) {
  return (
    <div className="flex flex-col h-full">
      <div className="px-3 py-2 border-b border-border">
        <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          Positions
        </h2>
      </div>
      <div className="flex-1 overflow-auto">
        <table className="w-full text-xs">
          <thead className="sticky top-0 bg-bg-secondary">
            <tr className="text-text-secondary border-b border-border">
              <th className="text-left px-3 py-1.5 font-medium">Ticker</th>
              <th className="text-right px-3 py-1.5 font-medium">Qty</th>
              <th className="text-right px-3 py-1.5 font-medium">Avg Cost</th>
              <th className="text-right px-3 py-1.5 font-medium">Price</th>
              <th className="text-right px-3 py-1.5 font-medium">P&L</th>
              <th className="text-right px-3 py-1.5 font-medium">%</th>
            </tr>
          </thead>
          <tbody>
            {positions.length === 0 ? (
              <tr>
                <td colSpan={6} className="text-center py-4 text-text-secondary">
                  No positions
                </td>
              </tr>
            ) : (
              positions.map((p) => (
                <tr key={p.ticker} className="border-b border-border/30 hover:bg-bg-tertiary">
                  <td className="px-3 py-1.5 font-semibold">{p.ticker}</td>
                  <td className="text-right px-3 py-1.5">{p.quantity}</td>
                  <td className="text-right px-3 py-1.5">${p.avg_cost.toFixed(2)}</td>
                  <td className="text-right px-3 py-1.5">${p.current_price.toFixed(2)}</td>
                  <td
                    className={`text-right px-3 py-1.5 ${
                      p.unrealized_pnl >= 0 ? "text-profit" : "text-loss"
                    }`}
                  >
                    {p.unrealized_pnl >= 0 ? "+" : "-"}${Math.abs(p.unrealized_pnl).toFixed(2)}
                  </td>
                  <td
                    className={`text-right px-3 py-1.5 ${
                      p.pnl_percent >= 0 ? "text-profit" : "text-loss"
                    }`}
                  >
                    {p.pnl_percent >= 0 ? "+" : ""}{p.pnl_percent.toFixed(2)}%
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
