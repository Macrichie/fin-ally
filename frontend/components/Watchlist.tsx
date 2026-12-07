"use client";

import { useState } from "react";
import type { PriceUpdate } from "@/lib/types";
import { Sparkline } from "./Sparkline";

const SECTORS = [
  { name: "Tech", tickers: ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "ORCL", "CRM", "ADBE", "INTC", "AMD", "IBM", "TSLA"] },
  { name: "Financials", tickers: ["JPM", "BAC", "WFC", "C", "GS", "MS", "V", "MA", "AXP", "BLK", "SCHW", "BRK.B"] },
  { name: "Healthcare", tickers: ["JNJ", "PFE", "MRK", "UNH", "ABBV", "LLY", "TMO", "ABT", "DHR", "BMY", "AMGN", "GILD"] },
  { name: "Consumer", tickers: ["WMT", "COST", "HD", "MCD", "NKE", "SBUX", "KO", "PEP", "DIS", "NFLX", "TGT", "LOW"] },
  { name: "Industrials & energy", tickers: ["XOM", "CVX", "CAT", "DE", "BA", "GE", "RTX", "UPS", "UNP", "HON", "LMT", "ETN"] },
];

interface WatchlistProps {
  prices: Record<string, PriceUpdate>;
  sparklines: Record<string, number[]>;
  selectedTicker: string | null;
  onSelectTicker: (ticker: string) => void;
  onAddTicker: (ticker: string) => Promise<void>;
  onRemoveTicker: (ticker: string) => void;
  tickers: string[];
}

export function Watchlist({ prices, sparklines, selectedTicker, onSelectTicker, onAddTicker, onRemoveTicker, tickers }: WatchlistProps) {
  const [newTicker, setNewTicker] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);
  const known = new Set(SECTORS.flatMap((sector) => sector.tickers));
  const groups = SECTORS.map((sector) => ({ ...sector, tickers: tickers.filter((ticker) => sector.tickers.includes(ticker)) }));
  const other = tickers.filter((ticker) => !known.has(ticker));
  if (other.length) groups.push({ name: "Other", tickers: other });

  const add = async (event: React.FormEvent) => {
    event.preventDefault();
    const ticker = newTicker.trim().toUpperCase();
    if (!ticker || adding) return;
    setAdding(true);
    setError(null);
    try { await onAddTicker(ticker); setNewTicker(""); }
    catch (err) { setError(err instanceof Error ? err.message : "Unable to add ticker"); }
    finally { setAdding(false); }
  };

  return (
    <div className="panel-content">
      <div className="panel-heading">
        <h2>Watchlist</h2><span className="panel-meta">{tickers.length} symbols</span>
      </div>
      <div className="sector-grid">
        {groups.map((sector) => (
          <div className="sector-column" key={sector.name}>
            <h3>{sector.name}</h3>
            <div className="sector-stocks">
              {sector.tickers.map((ticker) => {
                const quote = prices[ticker];
                const positive = (quote?.change_percent ?? 0) >= 0;
                return (
                  <div className={`stock-tile ${ticker === selectedTicker ? "is-selected" : ""}`} key={ticker}>
                    <button className="stock-select" onClick={() => onSelectTicker(ticker)} aria-pressed={ticker === selectedTicker} aria-label={`View ${ticker} chart`}>
                      <span className="stock-symbol">{ticker}</span>
                      <span key={quote?.timestamp} className={`stock-price ${quote ? positive ? "text-profit" : "text-loss" : "text-text-secondary"} ${quote?.direction === "up" ? "flash-up" : quote?.direction === "down" ? "flash-down" : ""}`}>
                        {quote ? quote.price.toLocaleString("en-US", { style: "currency", currency: "USD" }) : "—"}
                      </span>
                      <Sparkline data={sparklines[ticker] ?? []} width={62} height={20} color={positive ? "#7dceaa" : "#d78090"} />
                      <span className={`stock-change ${quote ? positive ? "text-profit" : "text-loss" : "text-text-secondary"}`}>
                        {quote ? `${positive ? "+" : ""}${quote.change_percent.toFixed(2)}%` : "Waiting"}
                      </span>
                    </button>
                    <button className="stock-remove" onClick={() => onRemoveTicker(ticker)} title={`Remove ${ticker}`} aria-label={`Remove ${ticker} from watchlist`}>×</button>
                  </div>
                );
              })}
              {!sector.tickers.length && <span className="sector-empty">No symbols</span>}
            </div>
          </div>
        ))}
      </div>
      <form className="watchlist-add" onSubmit={add}>
        <input aria-label="Add ticker to watchlist" placeholder="Add ticker…" value={newTicker} onChange={(event) => setNewTicker(event.target.value)} maxLength={10} required />
        <button className="secondary-button" disabled={adding}>{adding ? "Adding…" : "+ Add"}</button>
        {error && <span className="form-feedback text-loss" role="alert">{error}</span>}
      </form>
    </div>
  );
}
