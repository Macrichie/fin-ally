import type {
  Portfolio,
  TradeResponse,
  PortfolioSnapshot,
  Trade,
  WatchlistItem,
  ChatResponse,
  MarketStatus,
} from "./types";

const BASE = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  getPortfolio: () => request<Portfolio>("/portfolio"),

  executeTrade: (ticker: string, quantity: number, side: "buy" | "sell") =>
    request<TradeResponse>("/portfolio/trade", {
      method: "POST",
      body: JSON.stringify({ ticker, quantity, side }),
    }),

  getPortfolioHistory: (limit = 500) =>
    request<PortfolioSnapshot[]>(`/portfolio/history?limit=${limit}`),

  getTradeHistory: (limit = 50) =>
    request<Trade[]>(`/portfolio/trades?limit=${limit}`),

  getWatchlist: () =>
    request<{ tickers: WatchlistItem[] } | WatchlistItem[]>("/watchlist").then(
      (r) => (Array.isArray(r) ? r : r.tickers)
    ),

  addToWatchlist: (ticker: string) =>
    request<WatchlistItem>("/watchlist", {
      method: "POST",
      body: JSON.stringify({ ticker }),
    }),

  removeFromWatchlist: (ticker: string) =>
    request<void>(`/watchlist/${ticker}`, { method: "DELETE" }),

  sendChatMessage: (content: string) =>
    request<ChatResponse>("/chat", {
      method: "POST",
      body: JSON.stringify({ message: content }),
    }),

  healthCheck: () => request<{ status: string }>("/health"),
  getMarketStatus: () => request<MarketStatus>("/market/status"),
};
