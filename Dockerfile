# Stage 1: Build frontend static export
FROM node:20-slim AS frontend-build

WORKDIR /app/frontend

COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# Stage 2: Python backend + serve static frontend
FROM python:3.12-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Copy backend and install dependencies
COPY backend/ ./backend/
WORKDIR /app/backend
RUN uv sync --frozen --no-dev

# Copy frontend build output to static directory
WORKDIR /app
COPY --from=frontend-build /app/frontend/out /app/backend/static/

# Create db directory for volume mount and symlink so the backend
# finds it at its default relative path (db/finally.db)
RUN mkdir -p /app/db && ln -sfn /app/db /app/backend/db

ENV APP_ENV=production MARKET_DATA_MODE=live

EXPOSE 8000

WORKDIR /app/backend
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
