"use client";

import { useState, useRef, useCallback } from "react";
import type { PriceUpdate } from "@/lib/types";
import { Sparkline } from "./Sparkline";

interface WatchlistProps {
  prices: Record<string, PriceUpdate>;
  sparklines: Record<string, number[]>;
  selectedTicker: string | null;
  onSelectTicker: (ticker: string) => void;
  onAddTicker: (ticker: string) => void;
  onRemoveTicker: (ticker: string) => void;
  tickers: string[];
}

function PriceCell({ price }: { price: PriceUpdate }) {
  const prevDirection = useRef(price.direction);
  const flashKey = useRef(0);

  if (price.direction !== prevDirection.current) {
    flashKey.current += 1;
    prevDirection.current = price.direction;
  }

  const flashClass = price.direction === "up" ? "flash-up" : price.direction === "down" ? "flash-down" : "";

  return (
    <span
      key={flashKey.current}
      className={`px-1 rounded ${flashClass}`}
    >
      ${price.price.toFixed(2)}
    </span>
  );
}

export function Watchlist({
  prices,
  sparklines,
  selectedTicker,
  onSelectTicker,
  onAddTicker,
  onRemoveTicker,
  tickers,
}: WatchlistProps) {
  const [newTicker, setNewTicker] = useState("");

  const handleAdd = useCallback(() => {
    const t = newTicker.trim().toUpperCase();
    if (t) {
      onAddTicker(t);
      setNewTicker("");
    }
  }, [newTicker, onAddTicker]);

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-2 px-3 py-2 border-b border-border">
        <h2 className="text-xs font-semibold text-text-secondary uppercase tracking-wider flex-1">
          Watchlist
        </h2>
        <input
          type="text"
          value={newTicker}
          onChange={(e) => setNewTicker(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleAdd()}
          placeholder="Add..."
          className="w-20 bg-bg-primary border border-border rounded px-2 py-0.5 text-xs text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-accent-blue"
        />
      </div>
      <div className="flex-1 overflow-y-auto">
        {tickers.map((ticker) => {
          const p = prices[ticker];
          const spark = sparklines[ticker] || [];
          const isSelected = ticker === selectedTicker;
          const changePercent = p?.change_percent ?? 0;
          const isPositive = changePercent >= 0;

          return (
            <div
              key={ticker}
              onClick={() => onSelectTicker(ticker)}
              className={`group flex items-center px-3 py-1.5 cursor-pointer border-b border-border/50 hover:bg-bg-tertiary transition-colors ${
                isSelected ? "bg-bg-tertiary border-l-2 border-l-accent-blue" : ""
              }`}
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold">{ticker}</span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onRemoveTicker(ticker);
                    }}
                    className="text-text-secondary hover:text-loss text-xs ml-1 opacity-0 group-hover:opacity-100"
                    title="Remove"
                  >
                    x
                  </button>
                </div>
                <div className="flex items-center gap-2 mt-0.5">
                  {p ? (
                    <>
                      <PriceCell price={p} />
                      <span
                        className={`text-xs ${isPositive ? "text-profit" : "text-loss"}`}
                      >
                        {isPositive ? "+" : ""}
                        {changePercent.toFixed(2)}%
                      </span>
                    </>
                  ) : (
                    <span className="text-xs text-text-secondary">--</span>
                  )}
                </div>
              </div>
              <div className="ml-2">
                <Sparkline data={spark} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
