"use client";

import { Treemap, ResponsiveContainer } from "recharts";
import type { Position } from "@/lib/types";

interface PortfolioHeatmapProps {
  positions: Position[];
}

function getColor(pnlPercent: number): string {
  if (pnlPercent > 5) return "#238636";
  if (pnlPercent > 2) return "#2ea043";
  if (pnlPercent > 0) return "#3fb950";
  if (pnlPercent > -2) return "#f85149";
  if (pnlPercent > -5) return "#da3633";
  return "#b62324";
}

interface TreemapContentProps {
  x: number;
  y: number;
  width: number;
  height: number;
  name: string;
  pnlPercent: number;
}

function CustomContent({ x, y, width, height, name, pnlPercent }: TreemapContentProps) {
  if (width < 30 || height < 20) return null;
  return (
    <g>
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        fill={getColor(pnlPercent)}
        stroke="#0d1117"
        strokeWidth={2}
        rx={3}
      />
      {width > 50 && height > 30 && (
        <>
          <text
            x={x + width / 2}
            y={y + height / 2 - 6}
            textAnchor="middle"
            fill="#fff"
            fontSize={12}
            fontWeight="bold"
            fontFamily="monospace"
          >
            {name}
          </text>
          <text
            x={x + width / 2}
            y={y + height / 2 + 10}
            textAnchor="middle"
            fill="#fff"
            fontSize={10}
            fontFamily="monospace"
            opacity={0.8}
          >
            {pnlPercent >= 0 ? "+" : ""}{pnlPercent.toFixed(1)}%
          </text>
        </>
      )}
    </g>
  );
}

export function PortfolioHeatmap({ positions }: PortfolioHeatmapProps) {
  if (positions.length === 0) {
    return (
      <div className="flex flex-col h-full">
        <div className="px-3 py-2 border-b border-border">
          <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
            Portfolio Heatmap
          </h2>
        </div>
        <div className="flex-1 flex items-center justify-center text-text-secondary text-sm">
          No positions yet. Make a trade to get started.
        </div>
      </div>
    );
  }

  const data = positions.map((p) => ({
    name: p.ticker,
    size: p.market_value,
    pnlPercent: p.pnl_percent,
  }));

  return (
    <div className="flex flex-col h-full">
      <div className="px-3 py-2 border-b border-border">
        <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider">
          Portfolio Heatmap
        </h2>
      </div>
      <div className="flex-1 min-h-0">
        <ResponsiveContainer width="100%" height="100%">
          <Treemap
            data={data}
            dataKey="size"
            aspectRatio={4 / 3}
            content={<CustomContent x={0} y={0} width={0} height={0} name="" pnlPercent={0} />}
          />
        </ResponsiveContainer>
      </div>
    </div>
  );
}
