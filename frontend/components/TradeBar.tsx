"use client";

import { useState } from "react";
import { api } from "@/lib/api";

interface TradeBarProps {
  onTradeExecuted: () => void;
  selectedTicker?: string | null;
  onWatchTicker?: (ticker: string) => Promise<void>;
}

export function TradeBar({ onTradeExecuted, selectedTicker, onWatchTicker }: TradeBarProps) {
  const [ticker, setTicker] = useState("");
  const [quantity, setQuantity] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const activeTicker = (ticker || selectedTicker || "").trim().toUpperCase();

  const executeTrade = async (side: "buy" | "sell") => {
    const amount = Number(quantity);
    if (!activeTicker || !Number.isSafeInteger(amount) || amount <= 0) {
      setError("Enter a valid ticker and quantity");
      return;
    }
    setLoading(true); setError(null); setSuccess(null);
    try {
      const result = await api.executeTrade(activeTicker, amount, side);
      setSuccess(`${side === "buy" ? "Bought" : "Sold"} ${amount} ${activeTicker} @ $${result.trade.price.toFixed(2)}`);
      setTicker(""); setQuantity("");
      onTradeExecuted();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Trade failed");
    } finally { setLoading(false); }
  };

  const watch = async () => {
    if (!activeTicker || !onWatchTicker) { setError("Enter a ticker to watch"); return; }
    setLoading(true); setError(null); setSuccess(null);
    try { await onWatchTicker(activeTicker); setSuccess(`Watching ${activeTicker}`); }
    catch (err) { setError(err instanceof Error ? err.message : "Unable to watch ticker"); }
    finally { setLoading(false); }
  };

  return (
    <div className="panel-content">
      <div className="panel-heading"><h2>Trade bar</h2><span className="panel-meta">Paper</span></div>
      <div className="trade-form">
        <div className="trade-inputs">
          <input aria-label="Trade ticker" type="text" value={ticker} onChange={(event) => setTicker(event.target.value.toUpperCase())} placeholder={selectedTicker || "Ticker"} />
          <input aria-label="Trade quantity" type="number" value={quantity} onChange={(event) => setQuantity(event.target.value)} placeholder="Qty" min="1" step="1" />
        </div>
        <div className="trade-actions">
          <button onClick={() => executeTrade("buy")} disabled={loading} className="buy-button">BUY</button>
          <button onClick={() => executeTrade("sell")} disabled={loading} className="sell-button">SELL</button>
        </div>
        {onWatchTicker && <button onClick={watch} disabled={loading} className="purple-button watch-button">Watch</button>}
        {error && <span className="form-feedback text-loss" role="alert">{error}</span>}
        {success && <span className="form-feedback text-profit" role="status">{success}</span>}
        <p className="trade-notice">Virtual funds · Market orders</p>
      </div>
    </div>
  );
}
