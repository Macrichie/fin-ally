"use client";

import { Treemap, ResponsiveContainer } from "recharts";
import type { Position } from "@/lib/types";

interface PortfolioHeatmapProps {
  positions: Position[];
}

function getColor(pnlPercent: number): string {
  if (pnlPercent > 5) return "#61af87";
  if (pnlPercent > 0) return "#498e72";
  if (pnlPercent === 0) return "#4a6074";
  if (pnlPercent > -5) return "#ac6577";
  return "#92475e";
}

interface TreemapContentProps {
  x: number;
  y: number;
  width: number;
  height: number;
  name: string;
  pnlPercent: number;
  quantity?: number;
  marketValue?: number;
}

function CustomContent({ x, y, width, height, name, pnlPercent, quantity = 0, marketValue = 0 }: TreemapContentProps) {
  if (!name || width < 30 || height < 20) return null;
  return (
    <g>
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        fill={getColor(pnlPercent)}
        stroke="#191e2c"
        strokeWidth={5}
        rx={3}
      />
      {width > 50 && height > 30 && (
        <>
          <text
            x={x + 12}
            y={y + 24}
            textAnchor="start"
            fill="#fff"
            fontSize={14}
            fontWeight="bold"
            fontFamily="monospace"
          >
            {name}
          </text>
          <text
            x={width > 160 ? x + width - 12 : x + 12}
            y={width > 160 ? y + 24 : y + 44}
            textAnchor={width > 160 ? "end" : "start"}
            fill="#fff"
            fontSize={12}
            fontFamily="monospace"
            opacity={0.8}
          >
            {pnlPercent >= 0 ? "+" : ""}{pnlPercent.toFixed(1)}%
          </text>
          {height > 90 && <>
            <text x={x + 12} y={y + height - 34} fill="#fff" fontSize={12} fontFamily="monospace">{quantity} sh</text>
            <text x={x + 12} y={y + height - 14} fill="#fff" fontSize={14} fontWeight="bold" fontFamily="monospace">
              {marketValue.toLocaleString("en-US", { style: "currency", currency: "USD" })}
            </text>
          </>}
        </>
      )}
    </g>
  );
}

export function PortfolioHeatmap({ positions }: PortfolioHeatmapProps) {
  if (positions.length === 0) {
    return (
      <div className="panel-content">
        <div className="panel-heading">
          <h2>
            Position heatmap
          </h2>
        </div>
        <div className="panel-empty">
          <strong>No open positions</strong>
          <span>Your holdings will appear here after your first paper trade.</span>
        </div>
      </div>
    );
  }

  const data = positions.map((p) => ({
    name: p.ticker,
    size: p.market_value,
    pnlPercent: p.pnl_percent,
    quantity: p.quantity,
    marketValue: p.market_value,
  }));

  return (
    <div className="panel-content">
      <div className="panel-heading">
        <h2>
          Position heatmap
        </h2>
      </div>
      <div className="heatmap-body">
        <ResponsiveContainer width="100%" height="100%">
          <Treemap
            isAnimationActive={false}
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
