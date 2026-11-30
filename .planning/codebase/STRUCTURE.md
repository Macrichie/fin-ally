---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# Directory Structure

**Analysis Date:** 2026-11-30
**Project:** FinAlly — AI Trading Workstation

## Top-Level Layout

```
finally/
├── frontend/           # Next.js TypeScript project (static export)
├── backend/            # FastAPI uv project (Python)
├── planning/           # Project documentation (PLAN.md, summaries)
├── .planning/          # GSD planning artifacts (this codebase map)
├── scripts/            # Docker start/stop scripts
├── test/               # Playwright E2E tests + docker-compose.test.yml
├── db/                 # Volume mount target for SQLite (finally.db at runtime)
│   └── .gitkeep
├── Dockerfile          # Multi-stage build (Node → Python)
├── docker-compose.yml  # Optional convenience wrapper
├── .env                # Environment variables (gitignored)
├── .env.example        # Template for required env vars
└── CLAUDE.md           # Project instructions for AI agents
```

## Backend (`backend/`)

```
backend/
├── pyproject.toml          # uv project config, dependencies, tool config
├── uv.lock                 # Lockfile
└── app/
    ├── main.py             # FastAPI app, router registration, background tasks, static serving
    ├── database.py         # Schema, lazy init, seed data, DB connection
    ├── market/             # Market data abstraction
    │   ├── __init__.py
    │   ├── interface.py    # MarketDataSource ABC + PriceUpdate dataclass
    │   ├── simulator.py    # GBM-based price simulator
    │   ├── massive.py      # Massive/Polygon.io REST polling client
    │   ├── cache.py        # In-memory PriceCache
    │   └── factory.py      # create_market_source() factory
    ├── routes/
    │   ├── portfolio.py    # GET /api/portfolio, POST /api/portfolio/trade, history
    │   ├── watchlist.py    # GET/POST/DELETE /api/watchlist
    │   ├── chat.py         # POST /api/chat
    │   ├── stream.py       # GET /api/stream/prices (SSE)
    │   └── health.py       # GET /api/health
    └── llm/
        ├── client.py       # LiteLLM → OpenRouter integration
        └── schemas.py      # Pydantic models for structured LLM output
tests/
└── market/                 # 73 passing tests for market data module
    ├── conftest.py
    ├── test_simulator.py
    ├── test_massive.py
    ├── test_cache.py
    └── test_source_interface.py
```

## Frontend (`frontend/`)

```
frontend/
├── package.json
├── tsconfig.json
├── next.config.js          # Static export config + /api/* proxy rewrites
├── tailwind.config.js
├── src/
│   ├── app/                # Next.js App Router
│   │   ├── layout.tsx      # Root layout (dark theme, fonts)
│   │   └── page.tsx        # Main trading terminal page
│   ├── components/
│   │   ├── Watchlist/      # Ticker grid with price flash animations
│   │   ├── Chart/          # Main chart area (selected ticker)
│   │   ├── Portfolio/
│   │   │   ├── Heatmap/    # Treemap visualization
│   │   │   ├── PnLChart/   # Portfolio value over time
│   │   │   └── Positions/  # Positions table
│   │   ├── TradeBar/       # Ticker + quantity input, buy/sell buttons
│   │   ├── Chat/           # AI chat panel with message history
│   │   └── Header/         # Total value, cash, connection status
│   ├── hooks/
│   │   ├── usePriceStream.ts   # EventSource SSE connection + reconnection
│   │   └── usePortfolio.ts     # Portfolio data fetching + refresh
│   ├── lib/
│   │   └── api.ts          # Typed API client for all /api/* endpoints
│   └── types/
│       └── index.ts        # Shared TypeScript types
└── __tests__/              # Jest + React Testing Library tests
```

## Key File Locations

| Purpose | Path |
|---------|------|
| FastAPI app entry | `backend/app/main.py` |
| Database schema | `backend/app/database.py` |
| Market interface | `backend/app/market/interface.py` |
| Price simulator | `backend/app/market/simulator.py` |
| Portfolio routes | `backend/app/routes/portfolio.py` |
| Chat route + LLM | `backend/app/routes/chat.py` |
| SSE stream | `backend/app/routes/stream.py` |
| Frontend entry | `frontend/src/app/page.tsx` |
| SSE hook | `frontend/src/hooks/usePriceStream.ts` |
| API client | `frontend/src/lib/api.ts` |
| Backend tests | `backend/tests/market/` |
| E2E tests | `test/` |
| Docker build | `Dockerfile` |
| Start scripts | `scripts/start_mac.sh`, `scripts/start_windows.ps1` |

## Naming Conventions

- Python modules: `snake_case.py`
- Python classes: `PascalCase`
- React components: `PascalCase/` directory with `index.tsx`
- TypeScript hooks: `useHookName.ts` (camelCase with `use` prefix)
- Test files: `test_*.py` (Python), `*.test.tsx` (TypeScript)

---
*Structure analysis: 2026-11-30*
<!-- refreshed: 2026-11-30 -->
