"use client";

import { useState, useCallback, useEffect } from "react";
import { usePriceStream } from "@/lib/hooks/usePriceStream";
import { usePortfolio } from "@/lib/hooks/usePortfolio";
import { api } from "@/lib/api";
import type { MarketStatus } from "@/lib/types";
import { Header } from "@/components/Header";
import { Watchlist } from "@/components/Watchlist";
import { TickerChart } from "@/components/TickerChart";
import { PortfolioHeatmap } from "@/components/PortfolioHeatmap";
import { PnLChart } from "@/components/PnLChart";
import { PositionsTable } from "@/components/PositionsTable";
import { TradeBar } from "@/components/TradeBar";
import { ChatPanel } from "@/components/ChatPanel";

export default function Home() {
  const { prices, sparklines, history, status } = usePriceStream();
  const { portfolio, error: portfolioError, refresh: refreshPortfolio } = usePortfolio();
  const [selectedTicker, setSelectedTicker] = useState<string | null>(null);
  const [watchlistTickers, setWatchlistTickers] = useState<string[]>([]);
  const [market, setMarket] = useState<MarketStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refreshWatchlist = useCallback(async () => {
    const items = await api.getWatchlist();
    setWatchlistTickers(items.map((item) => item.ticker));
    setSelectedTicker((current) => current ?? items[0]?.ticker ?? null);
  }, []);

  useEffect(() => {
    refreshWatchlist().catch(() => setError("Unable to load watchlist. Check the server connection."));
    let active = true;
    const loadStatus = async () => {
      try {
        const data = await api.getMarketStatus();
        if (active) setMarket(data);
      } catch {
        if (active) setMarket(null);
      }
    };
    loadStatus();
    const timer = setInterval(loadStatus, 10000);
    return () => { active = false; clearInterval(timer); };
  }, [refreshWatchlist]);

  const handleAddTicker = useCallback(async (ticker: string) => {
    await api.addToWatchlist(ticker);
    await refreshWatchlist();
    setError(null);
  }, [refreshWatchlist]);

  const handleRemoveTicker = useCallback(async (ticker: string) => {
    try {
      await api.removeFromWatchlist(ticker);
      setWatchlistTickers((previous) => previous.filter((item) => item !== ticker));
      if (selectedTicker === ticker) setSelectedTicker(null);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to remove ticker");
    }
  }, [selectedTicker]);

  const handleActionsExecuted = useCallback(() => {
    refreshPortfolio();
    refreshWatchlist().catch(() => setError("Unable to refresh watchlist."));
  }, [refreshPortfolio, refreshWatchlist]);

  const positions = portfolio?.positions ?? [];

  return (
    <div className="terminal-shell">
      <Header totalValue={portfolio?.total_value ?? null} cashBalance={portfolio?.cash_balance ?? null}
        connectionStatus={status} market={market} />
      {(error || portfolioError || market?.status === "error") && (
        <div className="system-message" role="alert">{error || portfolioError || market?.message}</div>
      )}
      <main className="terminal-workspace">
        <section className="terminal-panel watchlist-panel" aria-label="Market watchlist">
          <Watchlist prices={prices} sparklines={sparklines} selectedTicker={selectedTicker}
            onSelectTicker={setSelectedTicker} onAddTicker={handleAddTicker}
            onRemoveTicker={handleRemoveTicker} tickers={watchlistTickers} />
        </section>
        <div className="analytics-column">
          <section className="terminal-panel main-chart-panel" aria-label="Stock chart">
            <TickerChart ticker={selectedTicker} data={selectedTicker ? history[selectedTicker] ?? [] : []}
              quote={selectedTicker ? prices[selectedTicker] : undefined} />
          </section>
          <div className="portfolio-charts">
            <section className="terminal-panel" aria-label="Position heatmap"><PortfolioHeatmap positions={positions} /></section>
            <section className="terminal-panel" aria-label="Portfolio performance"><PnLChart /></section>
          </div>
          <section className="terminal-panel positions-panel" aria-label="Open positions"><PositionsTable positions={positions} /></section>
        </div>
        <aside className="assistant-column" aria-label="Trading assistant">
          <section className="terminal-panel assistant-panel"><ChatPanel onTradeExecuted={handleActionsExecuted} /></section>
          <section className="terminal-panel trade-panel"><TradeBar onTradeExecuted={handleActionsExecuted}
            selectedTicker={selectedTicker} onWatchTicker={handleAddTicker} /></section>
        </aside>
      </main>
      <footer className="terminal-footer">
        <span>FinAlly Terminal <span className="footer-divider">/</span> Paper trading</span>
        <span>{market ? `${market.provider} · ${market.mode === "simulated" ? "SIMULATED PRICES" : "Subscription-based data delay"}` : "Connecting to market data…"}</span>
      </footer>
    </div>
  );
}
