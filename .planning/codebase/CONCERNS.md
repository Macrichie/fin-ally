---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# Technical Concerns

**Analysis Date:** 2026-11-30
**Project:** FinAlly — AI Trading Workstation

## Tech Debt

- **SQLite `check_same_thread=False`** (`backend/app/database.py`) — race condition risk under concurrent requests; acceptable for single-user demo but fragile
- **Code duplication**: trade execution logic likely duplicated between `routes/portfolio.py` and `routes/chat.py` (auto-execute path); should extract to shared service
- **CORS configuration**: hardcoded to `localhost:3000` for development; needs to be env-var-driven or absent in production Docker container
- **Static directory check**: runtime check for Next.js build output is silent instead of fail-fast with a clear error message

## Known Bugs / Edge Cases

- **SSE parse errors silently swallowed** (`frontend/src/hooks/usePriceStream.ts`) — malformed events drop silently; no user-visible error
- **Zero/negative quantity validation** missing on frontend (backend validates, but UX allows submitting bad values)
- **Portfolio value fallback**: uses `avg_cost` during market data outages rather than last-known price; can misrepresent P&L
- **Float rounding accumulation**: `avg_cost` calculated as running average with float arithmetic; small errors accumulate over many trades
- **Position row on partial sell**: if sell quantity equals position quantity, row should be deleted; needs careful boundary check

## Security Concerns

- **API key exposure**: `OPENROUTER_API_KEY` in `.env` file; mitigated by gitignore but risk in shared environments
- **Ticker symbol validation**: no validation on ticker symbols in API requests; SQL injection prevented by parameterization but no allowlist
- **LLM auto-execution**: AI chat auto-executes trades without confirmation — deliberate design choice for demo, but worth noting
- **CORS wildcard risk**: if CORS fallback configured to `["*"]`, enables CSRF in a future authenticated version

## Performance Bottlenecks

- **SSE broadcast not throttled**: pushes to every connected client at ~500ms regardless of client count; fine for single-user
- **Portfolio recomputed on every request**: no caching of portfolio value; recalculates positions + current prices on each `GET /api/portfolio`
- **Portfolio snapshot accumulation**: `portfolio_snapshots` table grows unboundedly; no pruning
- **LLM full context reload**: loads last 20 messages + full portfolio context on every chat message; no incremental context

## Fragile Areas

- **Market source sync**: `add_ticker`/`remove_ticker` must be called on the active market source when watchlist changes; if this call fails silently, prices stop updating for that ticker
- **Chat trade atomicity**: LLM auto-executes multiple trades sequentially; if trade 2 fails after trade 1 succeeds, there is no rollback
- **EventSource reconnection**: browser `EventSource` has built-in retry but no exponential backoff; may hammer server on persistent outage
- **Database lazy init race**: if two requests arrive simultaneously before DB is initialized, both may try to create tables; needs `IF NOT EXISTS` guards (standard pattern but verify)

## Incomplete / Not Yet Built

- FastAPI main app: not yet implemented
- Database layer: not yet implemented
- Portfolio/watchlist/trade routes: not yet implemented
- Frontend: no code yet (Next.js project not yet scaffolded)
- Dockerfile: not yet implemented
- Docker Compose + scripts: not yet implemented
- LLM chat integration: not yet implemented
- E2E tests: defined in plan, not yet written

## Test Gaps

- Portfolio route tests: not written
- Chat/LLM route tests: not written
- E2E tests: not yet implemented
- Concurrent trade execution: untested
- LLM error handling paths: untested
- Market source failover: untested
- Frontend component tests: not yet written

## Scaling Limits (Intentional for v1)

- SQLite single-writer bottleneck limits concurrent request throughput
- In-memory price cache doesn't survive process restart
- No LLM request queue or retry logic
- No monitoring or error tracking

---
*Technical concerns analysis: 2026-11-30*
<!-- refreshed: 2026-11-30 -->
