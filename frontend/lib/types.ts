export interface PriceUpdate {
  ticker: string;
  price: number;
  previous_price: number;
  timestamp: number;
  change: number;
  change_percent: number;
  direction: "up" | "down" | "flat";
}

export interface ChartPoint { time: number; value: number; }

export interface MarketStatus {
  provider: string;
  mode: "live" | "simulated";
  status: "receiving" | "waiting" | "error";
  message: string | null;
  last_quote_at: number | null;
  quote_age_seconds: number | null;
  last_poll_at: number | null;
  tracked_tickers: number;
  quoted_tickers: number;
}

export interface Position {
  ticker: string;
  quantity: number;
  avg_cost: number;
  current_price: number;
  unrealized_pnl: number;
  pnl_percent: number;
  market_value: number;
}

export interface Portfolio {
  cash_balance: number;
  total_value: number;
  positions: Position[];
}

export interface Trade {
  id: string;
  ticker: string;
  side: "buy" | "sell";
  quantity: number;
  price: number;
  executed_at: string;
}

export interface TradeResponse {
  trade: Trade;
  cash_balance: number;
  position: Position | null;
}

export interface PortfolioSnapshot {
  id: string;
  total_value: number;
  recorded_at: string;
}

export interface WatchlistItem {
  ticker: string;
  price: number | null;
  previous_price: number | null;
  change: number | null;
  change_percent: number | null;
  direction: "up" | "down" | "flat" | null;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  actions?: ExecutedActions | null;
  created_at: string;
}

export interface ExecutedActions {
  trades: Array<{
    ticker: string;
    side: "buy" | "sell";
    quantity: number;
    status: "success" | "error";
    price?: number;
    error?: string;
  }>;
  watchlist_changes: Array<{
    ticker: string;
    action: "add" | "remove";
    status: "success" | "error";
    error?: string;
  }>;
}

export interface ChatResponse {
  message: string;
  executed_actions: ExecutedActions;
}
