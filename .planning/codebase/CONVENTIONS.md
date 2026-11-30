---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# Code Conventions

**Analysis Date:** 2026-11-30
**Project:** FinAlly — AI Trading Workstation

## Languages & Naming

### Python (Backend)
- Functions and variables: `lowercase_with_underscores`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Private members: `_leading_underscore`
- Imports organized with `from __future__ import annotations` first

### TypeScript (Frontend)
- Functions: `camelCase`
- React components: `PascalCase`
- Types/Interfaces: `PascalCase`
- Path aliases: `@/*` mapping to `src/*`

## Code Style

### Python
- Linter: Ruff (configured in `backend/pyproject.toml`)
- Line length: 100 characters
- Uses `from __future__ import annotations` for forward references
- Pydantic models for all API request/response shapes
- Frozen dataclasses for immutable data (`PriceUpdate` in market data)

### TypeScript
- Linter: ESLint with Next.js config (`frontend/.eslintrc.json`)
- Formatter: Prettier (inferred from Next.js scaffold)
- Strict TypeScript mode

## Patterns

### Python
- **Abstract base classes**: `MarketDataSource` ABC defines the shared interface for simulator and Massive API
- **Factory pattern**: `create_market_source()` factory selects implementation based on env vars
- **Frozen dataclasses**: `PriceUpdate` is a frozen dataclass for immutability
- **Background tasks**: Market data polling runs as an `asyncio` background task

### TypeScript/React
- Next.js App Router or Pages Router (static export configured)
- `output: 'export'` in `next.config.js` for static build
- Dev proxy: `/api/*` rewrites to `http://localhost:8000` via `next.config.js`

## Error Handling

### Backend
- Standard error response shape: `{"error": "...", "detail": {...}}`
- HTTP status codes: 400 (validation), 404 (not found), 409 (conflict)
- Pydantic validation errors surfaced with appropriate status codes
- LLM errors returned as chat response rather than HTTP error

### Frontend
- API errors handled per-component
- SSE reconnection handled automatically by `EventSource`

## Configuration
- Environment variables read via `python-dotenv` from `.env` at project root
- Backend: `pyproject.toml` for dependencies and tool config (`[tool.ruff]`, `[tool.pytest.ini_options]`)
- Frontend: `package.json`, `next.config.js`, `tailwind.config.js`, `tsconfig.json`

---
*Code conventions analysis: 2026-11-30*
<!-- refreshed: 2026-11-30 -->
