"use client";

import { useState, useCallback } from "react";
import { api } from "@/lib/api";

interface TradeBarProps {
  onTradeExecuted: () => void;
  selectedTicker?: string | null;
}

export function TradeBar({ onTradeExecuted, selectedTicker }: TradeBarProps) {
  const [ticker, setTicker] = useState("");
  const [quantity, setQuantity] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const activeTicker = ticker || selectedTicker || "";

  const executeTrade = useCallback(
    async (side: "buy" | "sell") => {
      const t = activeTicker.trim().toUpperCase();
      const q = parseInt(quantity, 10);
      if (!t || !q || q <= 0) {
        setError("Enter a valid ticker and quantity");
        return;
      }
      setLoading(true);
      setError(null);
      setSuccess(null);
      try {
        const result = await api.executeTrade(t, q, side);
        setSuccess(
          `${side === "buy" ? "Bought" : "Sold"} ${q} ${t} @ $${result.trade.price.toFixed(2)}`
        );
        setTicker("");
        setQuantity("");
        onTradeExecuted();
      } catch (err) {
        setError(err instanceof Error ? err.message : "Trade failed");
      } finally {
        setLoading(false);
      }
    },
    [activeTicker, quantity, onTradeExecuted]
  );

  return (
    <div className="px-3 py-2 bg-bg-secondary border-t border-border">
      <div className="flex items-center gap-2">
        <input
          type="text"
          value={ticker}
          onChange={(e) => setTicker(e.target.value.toUpperCase())}
          placeholder={selectedTicker || "Ticker"}
          className="w-20 bg-bg-primary border border-border rounded px-2 py-1 text-xs text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-accent-blue"
        />
        <input
          type="number"
          value={quantity}
          onChange={(e) => setQuantity(e.target.value)}
          placeholder="Qty"
          min="1"
          className="w-16 bg-bg-primary border border-border rounded px-2 py-1 text-xs text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-accent-blue"
        />
        <button
          onClick={() => executeTrade("buy")}
          disabled={loading}
          className="px-3 py-1 bg-profit/20 text-profit border border-profit/30 rounded text-xs font-semibold hover:bg-profit/30 disabled:opacity-50 transition-colors"
        >
          BUY
        </button>
        <button
          onClick={() => executeTrade("sell")}
          disabled={loading}
          className="px-3 py-1 bg-loss/20 text-loss border border-loss/30 rounded text-xs font-semibold hover:bg-loss/30 disabled:opacity-50 transition-colors"
        >
          SELL
        </button>
        {error && <span className="text-loss text-xs">{error}</span>}
        {success && <span className="text-profit text-xs">{success}</span>}
      </div>
    </div>
  );
}
