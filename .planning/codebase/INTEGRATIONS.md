---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# External Integrations

**Analysis Date:** 2026-11-30

## APIs & External Services

**LLM Chat:**
- OpenRouter (via LiteLLM)
  - What it's used for: Chat assistant for portfolio analysis and trade execution via natural language
  - SDK/Client: `litellm` 1.40.0+
  - Model: `openrouter/openai/gpt-oss-120b` (Cerebras inference provider)
  - Auth: `OPENROUTER_API_KEY` environment variable (required)
  - Implementation: `app/llm/client.py` - calls `litellm.completion()` with structured JSON output format
  - Response format: Structured JSON with `message`, `trades`, and `watchlist_changes` fields

**Market Data (Conditional):**
- Massive (Polygon.io) - REST API for real-time stock quotes
  - What it's used for: Live market data feed (optional, used if `MASSIVE_API_KEY` is provided)
  - SDK/Client: `massive` 1.0.0+ (Python REST client)
  - Endpoint: `GET /v2/snapshot/locale/us/markets/stocks/tickers` (batch polling)
  - Auth: `MASSIVE_API_KEY` environment variable (optional - if absent, falls back to simulator)
  - Rate limits: Free tier 5 req/min (polls every 15s), paid tiers higher limits (2-5s intervals)
  - Implementation: `app/market/massive_client.py` - `MassiveDataSource` class that polls and updates price cache
  - Fallback: If `MASSIVE_API_KEY` is empty or unset, the system uses built-in market simulator instead

## Data Storage

**Databases:**
- SQLite 3 (local file-based)
  - Connection: File path `db/finally.db` (default) - volume-mounted in Docker at `/app/db/`
  - Client: Python built-in `sqlite3` module (no ORM)
  - Initialization: Lazy on first connection; auto-creates schema if missing
  - Configuration: WAL mode enabled, foreign keys enabled
  - Implementation: `app/database.py` - `Database` class with CRUD helpers for all entities

**File Storage:**
- Local filesystem only - no external file storage service
- Frontend static files served by FastAPI from `static/` directory (created during Docker build)
- Database and runtime files persist via Docker volume at `/app/db/`

**Caching:**
- In-memory price cache (not external service)
  - Implementation: `app/market/cache.py` - `PriceCache` class holds latest prices for all watched tickers
  - Used by: SSE streaming, portfolio calculation, chat context building
  - Lifecycle: Created at app startup, shared across market data source and SSE router

## Authentication & Identity

**Auth Provider:**
- None - single-user application with hardcoded user ID
- User ID: `"default"` (hardcoded in all database operations)
- Architecture: Prepared for future multi-user support (all tables include `user_id` column) but currently single-user only

## Monitoring & Observability

**Error Tracking:**
- None - errors logged to stdout/stderr via Python `logging` module

**Logs:**
- Backend: Python logging configured in `app/main.py`
  - Format: `%(asctime)s %(name)s %(levelname)s %(message)s`
  - Level: INFO by default
  - Output: Console (stdout)
- Frontend: Browser console logging (no external integration)

## CI/CD & Deployment

**Hosting:**
- Docker container deployment (single-stage multi-stage Dockerfile)
- Port: 8000 (FastAPI backend + static file serving)
- Environment: Python 3.12-slim + Node.js build artifacts

**CI Pipeline:**
- None detected - no GitHub Actions, GitLab CI, or other CI service configuration

**Docker Build:**
- Multi-stage build in `Dockerfile`:
  - Stage 1: Node 20-slim builds Next.js frontend → static export at `out/`
  - Stage 2: Python 3.12-slim runs FastAPI, copies built frontend to `static/` directory, serves via `uvicorn`
- Container runs: `uv run uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Environment Configuration

**Required env vars:**
- `OPENROUTER_API_KEY` - OpenRouter API key for LLM integration (chat will fail without this)

**Optional env vars:**
- `MASSIVE_API_KEY` - Polygon.io API key for real market data; if absent, simulator is used
- `LLM_MOCK` - Set to `"true"` for deterministic mock LLM responses (testing mode)

**Secrets location:**
- `.env` file in project root (gitignored)
- Reference template: `.env.example` (committed to repo, contains variable names only)
- Loading: `python-dotenv` loads `.env` on backend startup via `load_dotenv()`

## Real-time Data Flow

**Server-Sent Events (SSE):**
- Endpoint: `GET /api/stream/prices`
- Protocol: HTTP/1.1 with `text/event-stream` content type
- Purpose: Pushes live price updates from server to connected frontend clients
- Architecture:
  - Market data source (simulator or Massive client) → updates price cache
  - SSE stream router periodically reads from cache and pushes to all connected clients
  - Frontend uses native `EventSource` API with automatic reconnection
- Implementation: `app/market/stream.py` - creates streaming router registered in FastAPI

## Webhooks & Callbacks

**Incoming:**
- None - no external systems call back into this application

**Outgoing:**
- None - no webhooks or callbacks to external services
- Trade execution is not communicated to any external system (simulated portfolio only)

## Third-Party Service Dependencies Summary

| Service | Type | Purpose | Required | Env Var |
|---------|------|---------|----------|---------|
| OpenRouter (LiteLLM) | API | LLM chat/trade execution | Yes | `OPENROUTER_API_KEY` |
| Massive (Polygon.io) | API | Market data | No (simulator fallback) | `MASSIVE_API_KEY` |
| Docker Hub | Registry | Base images (node:20, python:3.12) | Yes (build time) | None |

---

*Integration audit: 2026-11-30*
