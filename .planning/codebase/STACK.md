---
last_mapped_commit: cfbbb47959b5d16314bf20173f3f669a579f7cd7
last_mapped_at: 2026-11-30
---
# Technology Stack

**Analysis Date:** 2026-11-30

## Languages

**Primary:**
- TypeScript 5 - Frontend UI components and configuration (`frontend/`)
- Python 3.12+ - Backend API server and market data processing (`backend/`)

**Secondary:**
- JavaScript (Node.js) - Build tooling and package management (Next.js)
- CSS/PostCSS - Styling via Tailwind CSS v4

## Runtime

**Environment:**
- Node.js 20 (LTS) - Frontend build and development (specified in `Dockerfile` Stage 1: `node:20-slim`)
- Python 3.12 (slim) - Backend runtime (specified in `Dockerfile` Stage 2: `python:3.12-slim`)

**Package Manager:**
- npm (Node) - Frontend dependencies managed in `frontend/package.json` with `package-lock.json` v3
- uv - Python project manager for backend (`backend/pyproject.toml`). Lockfile: `backend/uv.lock` present

## Frameworks

**Core:**
- FastAPI 0.115.0+ - REST API server with async support (`backend/app/main.py`)
- Next.js 16.4.6 - React frontend framework with static export (`frontend/`)
- React 19.3.0 - UI library
- React DOM 19.3.0 - React rendering

**Build/Dev:**
- Uvicorn 0.32.0+ - ASGI server for FastAPI (`backend/pyproject.toml`)
- Turbopack (Tailwind) 4.3.3 - Next.js build optimizer
- PostCSS 4.3.3 - CSS processing with Tailwind
- TypeScript 5 - Type safety for frontend

**Testing:**
- Jest 30.5.2 - Frontend test runner with jsdom environment (`frontend/jest.config.ts`)
- pytest 8.3.0+ - Python test framework (`backend/pyproject.toml`)
- pytest-asyncio 0.24.0+ - Async test support
- pytest-cov 5.0.0+ - Coverage reporting

**Linting/Formatting:**
- ESLint 9 - JavaScript/TypeScript linting (`frontend/eslint.config.mjs`)
- Tailwind CSS 4.3.3 - PostCSS plugin for utility CSS generation
- Ruff 0.7.0+ - Python linter and formatter (`backend/pyproject.toml`)

## Key Dependencies

**Critical:**
- `litellm` 1.40.0+ - LLM API abstraction layer for OpenRouter integration (`app/llm/client.py`)
- `massive` 1.0.0+ - Polygon.io market data REST client (`app/market/massive_client.py`)
- `pydantic` 2.0.0+ - Data validation and schema definition (FastAPI transitive, explicitly pinned)
- `numpy` 2.0.0+ - Numerical computing for market simulator (`app/market/simulator.py`)

**Infrastructure:**
- `python-dotenv` 1.0.0+ - Environment variable loading from `.env` file
- `uvicorn[standard]` 0.32.0+ - ASGI server with standard extra (HTTP/WebSocket support)
- `rich` 13.0.0+ - Terminal output formatting for logging and demos

**Frontend:**
- `lightweight-charts` 5.3.0 - Canvas-based stock charting library
- `recharts` 3.11.2 - React component library for charts and visualizations

**Testing/Development:**
- `ts-jest` 29.4.15 - Jest transformer for TypeScript
- `@testing-library/react` 16.3.3 - React component testing utilities
- `@testing-library/jest-dom` 8.0.0 - Jest matchers for DOM
- `@types/*` - TypeScript type definitions for Node, React, Jest

## Configuration

**Environment:**
- `.env` file (gitignored) stores sensitive secrets
- `.env.example` documents required variables:
  - `OPENROUTER_API_KEY` - Required for LLM chat functionality
  - `MASSIVE_API_KEY` - Optional for real market data (defaults to simulator)
  - `LLM_MOCK` - Optional boolean flag for deterministic test responses

**Build:**
- Frontend: `frontend/next.config.ts` - Next.js configuration with static export (`output: 'export'`)
- Frontend: `frontend/tsconfig.json` - TypeScript compiler options (target: ES2017, strict mode enabled)
- Frontend: `frontend/jest.config.ts` - Jest test configuration with jsdom environment
- Backend: `backend/pyproject.toml` - uv project manifest with tool configurations for Ruff and pytest
- PostCSS: `frontend/postcss.config.mjs` - Tailwind CSS plugin configuration
- ESLint: `frontend/eslint.config.mjs` - ESLint FlatConfig with Next.js and TypeScript rules

## Platform Requirements

**Development:**
- Node.js 20+
- Python 3.12+
- uv (Python project manager)
- npm (Node package manager)
- Docker (for multi-stage container build)

**Production:**
- Deployment target: Docker container (single image with both frontend static files and Python backend)
- Single port: 8000 (FastAPI + static file serving)
- Volume mount required: `/app/db/` for SQLite database persistence
- Environment variables required: `OPENROUTER_API_KEY` at minimum

## Database

**Type:** SQLite 3

**Location:** `db/finally.db` (created at runtime in volume-mounted `/app/db/` directory)

**Initialization:** Lazy initialization on first connection - schema created and default data seeded automatically if DB file is missing or empty (`app/database.py`)

**Configuration:**
- WAL mode enabled (`PRAGMA journal_mode=WAL`)
- Foreign keys enabled (`PRAGMA foreign_keys=ON`)
- Synchronous SQLite client (no async ORM) - acceptable for single-user local file I/O

---

*Stack analysis: 2026-11-30*
