---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# Testing Patterns

**Analysis Date:** 2026-11-30
**Project:** FinAlly — AI Trading Workstation

## Frameworks

### Backend (Python)
- **Framework**: pytest
- **Async support**: `asyncio_mode = "auto"` (pytest-asyncio)
- **Coverage**: pytest-cov
- **Location**: `backend/tests/`
- **Config**: `backend/pyproject.toml` → `[tool.pytest.ini_options]`

### Frontend (TypeScript)
- **Framework**: Jest with `jsdom` environment
- **Component testing**: React Testing Library (`@testing-library/react`)
- **Location**: `frontend/__tests__/` or co-located `*.test.ts(x)` files
- **Config**: `frontend/jest.config.js` or `package.json`

### E2E
- **Framework**: Playwright
- **Location**: `test/`
- **Infrastructure**: `test/docker-compose.test.yml` — spins up app + Playwright container
- **Environment**: `LLM_MOCK=true` for deterministic tests

## Test Structure

### Backend
- Fixtures defined in `backend/tests/conftest.py`
- Class-based test organization: `class TestMarketSimulator`, `class TestMassiveClient`
- Current coverage: `backend/tests/market/` — 73 tests passing for the market data module
  - `backend/tests/market/test_simulator.py`
  - `backend/tests/market/test_massive.py`
  - `backend/tests/market/test_cache.py`
  - `backend/tests/market/test_source_interface.py`

### Frontend
- `describe` / `it` block structure
- Component tests render with mock data

## Mocking

### Backend
- Stub classes: `MockMarketSource` implements `MarketDataSource` ABC for deterministic testing
- LLM mock mode: `LLM_MOCK=true` env var returns deterministic responses, bypasses OpenRouter
- Market simulator: fully in-process (no external deps), usable in tests directly

### Frontend
- Jest module mocks for API calls
- `EventSource` mocked for SSE tests

## Coverage Targets
- Backend market data: 73 tests, all passing (complete coverage of market module)
- Remaining modules (portfolio, chat, routes): tests not yet written
- E2E: key user flows defined in plan, not yet implemented

## Running Tests

```bash
# Backend
cd backend && uv run pytest

# Backend with coverage
cd backend && uv run pytest --cov=app --cov-report=html

# Frontend
cd frontend && npm test

# E2E (requires Docker)
cd test && docker-compose -f docker-compose.test.yml up
```

---
*Testing patterns analysis: 2026-11-30*
<!-- refreshed: 2026-11-30 -->
