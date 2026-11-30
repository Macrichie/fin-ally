---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# Architecture

**Analysis Date:** 2026-11-30
**Project:** FinAlly — AI Trading Workstation

## Pattern

**Single-container full-stack with static frontend served by backend.**

- FastAPI (Python) serves everything on port 8000
- Next.js built as static export (`output: 'export'`), served by FastAPI as static files
- SQLite database (single file, lazily initialized)
- SSE (Server-Sent Events) for real-time price streaming
- LiteLLM → OpenRouter (Cerebras) for LLM integration

## Layers

```
Browser (Next.js static export)
  ↕ HTTP /api/* + SSE /api/stream/prices
FastAPI Application
  ├── Routes: portfolio, watchlist, chat, stream, health
  ├── Market Data: simulator or Massive API (via abstract interface)
  │   └── Price Cache (in-memory, shared)
  ├── Database: SQLite (stdlib sqlite3, synchronous)
  └── LLM: LiteLLM → OpenRouter → Cerebras (gpt-oss-120b)
```

## Entry Points

- **Backend**: `backend/app/main.py` — FastAPI app, mounts static files, registers routers, starts background tasks
- **Frontend**: `frontend/src/app/page.tsx` (App Router) or `frontend/src/pages/index.tsx` (Pages Router)
- **Docker**: `CMD: uvicorn backend.app.main:app --host 0.0.0.0 --port 8000`

## Key Abstractions

### Market Data (`backend/app/market/`)
- `MarketDataSource` — abstract base class defining `get_prices()`, `add_ticker()`, `remove_ticker()`
- `MarketSimulator` — GBM-based price simulator, runs as background asyncio task
- `MassiveClient` — REST polling client for real market data
- `PriceCache` — in-memory dict of `{ticker: PriceUpdate}`, shared across all SSE connections
- `create_market_source()` — factory function selects implementation from env vars

### Database (`backend/app/database.py`)
- Lazy initialization: creates schema + seeds on first startup if DB file missing
- Schema: `users_profile`, `watchlist`, `positions`, `trades`, `portfolio_snapshots`, `chat_messages`
- All tables have `user_id` defaulting to `"default"` for future multi-user support
- Uses stdlib `sqlite3` (synchronous) — sub-millisecond for single-user queries

### API Routes (`backend/app/routes/`)
- `portfolio.py` — GET/POST portfolio, trade execution, history
- `watchlist.py` — GET/POST/DELETE watchlist, synced with market source
- `chat.py` — POST chat message → LLM → auto-execute trades/watchlist changes
- `stream.py` — SSE endpoint that reads from PriceCache and pushes updates

### LLM Integration (`backend/app/llm/`)
- Loads portfolio context + last 20 chat messages
- Calls LiteLLM → OpenRouter → Cerebras `openrouter/openai/gpt-oss-120b`
- Structured JSON output: `{message, trades[], watchlist_changes[]}`
- Auto-executes trades/watchlist changes, returns `executed_actions` in response

## Data Flow

### Price Streaming
```
MarketSimulator/MassiveClient
  → PriceCache (500ms updates)
  → SSE /api/stream/prices
  → Frontend EventSource
  → React state → price flash animation + sparkline
```

### Trade Execution
```
Frontend Trade Bar / AI Chat
  → POST /api/portfolio/trade
  → Validate (cash/shares available)
  → INSERT trades table
  → UPDATE positions table (or DELETE if qty=0)
  → UPDATE users_profile (cash)
  → INSERT portfolio_snapshots
  → Return trade + updated position + cash
```

### Chat Flow
```
Frontend Chat Input
  → POST /api/chat
  → Load portfolio context + last 20 messages
  → LiteLLM → OpenRouter → Cerebras
  → Parse structured JSON response
  → Auto-execute trades/watchlist changes
  → Store message + actions in chat_messages
  → Return {message, executed_actions}
```

## Background Tasks
- **Market data task**: simulator or Massive poller updates PriceCache every ~500ms
- **Portfolio snapshot task**: records total portfolio value every 30 seconds

---
*Architecture analysis: 2026-11-30*
<!-- refreshed: 2026-11-30 -->
