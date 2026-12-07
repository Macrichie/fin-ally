# FinAlly — AI Trading Workstation

A visually stunning AI-powered trading workstation that streams live market data, simulates portfolio trading, and integrates an LLM chat assistant that can analyze positions and execute trades via natural language.

Built entirely by coding agents as a capstone project for an agentic AI coding course.

## Features

- **Live price streaming** via SSE with green/red flash animations
- **Simulated portfolio** — $10k virtual cash, market orders, instant fills
- **Portfolio visualizations** — heatmap (treemap), P&L chart, positions table
- **AI chat assistant** — analyzes holdings, suggests and auto-executes trades
- **Watchlist management** — track tickers manually or via AI
- **Dark terminal aesthetic** — Bloomberg-inspired, data-dense layout

## Architecture

Single Docker container serving everything on port 8000:

- **Frontend**: Next.js (static export) with TypeScript and Tailwind CSS
- **Backend**: FastAPI (Python/uv) with SSE streaming
- **Database**: SQLite with lazy initialization
- **AI**: LiteLLM → OpenRouter (Cerebras inference) with structured outputs
- **Market data**: Massive stock snapshots in production; an explicitly labeled GBM simulator for local development

## Quick Start

```bash
# Clone and configure
cp .env.example .env
# Add OPENROUTER_API_KEY and MASSIVE_API_KEY to .env

# Run with Docker
docker build -t finally .
docker run -v finally-data:/app/db -p 8000:8000 --env-file .env finally

# Open http://localhost:8000
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | OpenRouter API key for AI chat |
| `MASSIVE_API_KEY` | Production | Server-side Massive (Polygon.io) key with stock snapshot access |
| `APP_ENV` | No | Docker sets `production`; local Python defaults to `development` |
| `MARKET_DATA_MODE` | No | Docker sets `live`; production rejects simulated/auto mode. Development supports `auto`, `live`, or `simulated` |
| `LLM_MOCK` | No | Set `true` for deterministic mock LLM responses (testing) |

## Production market data

Set `MASSIVE_API_KEY` in `.env`, then run `docker compose up --build -d`.
The production image requires live mode and refuses to start without a key;
provider failures are shown in the terminal and never switch to simulated prices.
Keys stay on the backend and are never included in the exported frontend.

The existing integration polls all watched and held stocks in one snapshot request
every 15 seconds. Your subscription determines quote recency and snapshot access:
see [Massive's snapshot documentation](https://massive.com/docs/rest/stocks/snapshots/full-market-snapshot).
The terminal shows the source and selected stock's actual quote timestamp. Daily
percentage changes use the previous session close. Charts collect received quotes
during the browser session, rather than inventing historical prices.

`GET /api/market/status` reports the provider, feed errors, latest quote time and
quote age. `GET /api/health` remains the application liveness check.
Verify the status endpoint after deployment; an API key alone does not establish
that the account has snapshot access.

Trading remains paper trading with virtual funds. Your existing database,
watchlist and holdings are preserved. Removing a held stock from the watchlist
keeps its market subscription active for portfolio valuation.

For local development, run the backend from `backend/` with
`uv run uvicorn app.main:app --reload`, and the frontend from `frontend/` with
`npm run dev`. Without a provider key, development auto mode uses the simulator
and labels it **Simulated data** in the header. Production assets are generated
with `cd frontend && npm run build`; Docker copies that export to the backend's
served static directory automatically.

## Project Structure

```
finally/
├── frontend/    # Next.js static export
├── backend/     # FastAPI uv project
├── planning/    # Project documentation and agent contracts
├── test/        # Playwright E2E tests
├── db/          # SQLite volume mount (runtime)
└── scripts/     # Start/stop helpers
```

## Screenshots

![alt text](image-3.png)
