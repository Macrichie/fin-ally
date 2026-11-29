"use client";

import { useState, useCallback, useEffect } from "react";
import { usePriceStream } from "@/lib/hooks/usePriceStream";
import { usePortfolio } from "@/lib/hooks/usePortfolio";
import { api } from "@/lib/api";
import { Header } from "@/components/Header";
import { Watchlist } from "@/components/Watchlist";
import { TickerChart } from "@/components/TickerChart";
import { PortfolioHeatmap } from "@/components/PortfolioHeatmap";
import { PnLChart } from "@/components/PnLChart";
import { PositionsTable } from "@/components/PositionsTable";
import { TradeBar } from "@/components/TradeBar";
import { ChatPanel } from "@/components/ChatPanel";

export default function Home() {
  const { prices, sparklines, status } = usePriceStream();
  const { portfolio, refresh: refreshPortfolio } = usePortfolio();
  const [selectedTicker, setSelectedTicker] = useState<string | null>(null);
  const [watchlistTickers, setWatchlistTickers] = useState<string[]>([]);

  useEffect(() => {
    api.getWatchlist().then((items) => {
      setWatchlistTickers(items.map((w) => w.ticker));
    }).catch(() => {});
  }, []);

  const handleAddTicker = useCallback(async (ticker: string) => {
    try {
      await api.addToWatchlist(ticker);
      setWatchlistTickers((prev) =>
        prev.includes(ticker) ? prev : [...prev, ticker]
      );
    } catch {
      // ignore duplicates
    }
  }, []);

  const handleRemoveTicker = useCallback(async (ticker: string) => {
    try {
      await api.removeFromWatchlist(ticker);
      setWatchlistTickers((prev) => prev.filter((t) => t !== ticker));
      if (selectedTicker === ticker) setSelectedTicker(null);
    } catch {
      // ignore
    }
  }, [selectedTicker]);

  const handleTradeExecuted = useCallback(() => {
    refreshPortfolio();
  }, [refreshPortfolio]);

  const totalValue = portfolio?.total_value ?? 10000;
  const cashBalance = portfolio?.cash_balance ?? 10000;
  const positions = portfolio?.positions ?? [];

  return (
    <div className="h-screen flex flex-col">
      <Header
        totalValue={totalValue}
        cashBalance={cashBalance}
        connectionStatus={status}
      />

      <div className="flex-1 flex min-h-0">
        {/* Left sidebar - Watchlist */}
        <div className="w-64 flex-shrink-0 border-r border-border bg-bg-secondary overflow-hidden">
          <Watchlist
            prices={prices}
            sparklines={sparklines}
            selectedTicker={selectedTicker}
            onSelectTicker={setSelectedTicker}
            onAddTicker={handleAddTicker}
            onRemoveTicker={handleRemoveTicker}
            tickers={watchlistTickers}
          />
        </div>

        {/* Main content */}
        <div className="flex-1 flex flex-col min-w-0">
          {/* Top row: Chart + Heatmap */}
          <div className="flex flex-1 min-h-0">
            <div className="flex-1 min-w-0 border-r border-border">
              <TickerChart
                ticker={selectedTicker}
                sparklineData={selectedTicker ? (sparklines[selectedTicker] || []) : []}
              />
            </div>
            <div className="w-80 flex-shrink-0">
              <PortfolioHeatmap positions={positions} />
            </div>
          </div>

          {/* Bottom row: P&L + Positions */}
          <div className="flex h-56 border-t border-border">
            <div className="flex-1 min-w-0 border-r border-border">
              <PnLChart />
            </div>
            <div className="flex-1 min-w-0">
              <PositionsTable positions={positions} />
            </div>
          </div>

          {/* Trade bar */}
          <TradeBar
            onTradeExecuted={handleTradeExecuted}
            selectedTicker={selectedTicker}
          />
        </div>

        {/* Right sidebar - Chat */}
        <div className="w-80 flex-shrink-0">
          <ChatPanel onTradeExecuted={handleTradeExecuted} />
        </div>
      </div>
    </div>
  );
}
