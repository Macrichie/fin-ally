"""FastAPI application entry point for FinAlly."""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import Database
from app.market import PriceCache, create_market_data_source, create_stream_router
from app.routes import chat, health, portfolio, watchlist

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

SNAPSHOT_INTERVAL_SECONDS = 30

# Module-level cache so the SSE stream router and lifespan share the same instance
price_cache = PriceCache()


async def _snapshot_loop(app: FastAPI):
    """Background task: record a portfolio snapshot every 30 seconds."""
    while True:
        await asyncio.sleep(SNAPSHOT_INTERVAL_SECONDS)
        try:
            portfolio.record_snapshot(app.state.db, app.state.price_cache)
        except Exception:
            logger.exception("Error recording portfolio snapshot")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    db = Database()
    _ = db.connection  # trigger lazy init
    app.state.db = db
    app.state.price_cache = price_cache

    source = create_market_data_source(price_cache)
    app.state.market_source = source

    # Start market data with watchlist tickers
    tickers = list(dict.fromkeys(
        [e.ticker for e in db.get_watchlist()] + [p.ticker for p in db.get_positions()]
    ))
    await source.start(tickers)
    logger.info("Market data source started with %d tickers", len(tickers))

    # Record initial snapshot
    portfolio.record_snapshot(db, price_cache)

    # Start periodic snapshot task
    snapshot_task = asyncio.create_task(_snapshot_loop(app))

    try:
        yield
    finally:
        snapshot_task.cancel()
        try:
            await snapshot_task
        except asyncio.CancelledError:
            pass
        await source.stop()
        db.close()
        logger.info("Application shut down cleanly")


app = FastAPI(title="FinAlly", version="0.1.0", lifespan=lifespan)

# CORS middleware for dev (frontend on :3000, backend on :8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router)
app.include_router(portfolio.router)
app.include_router(watchlist.router)
app.include_router(chat.router)
app.include_router(create_stream_router(price_cache))

# Serve static frontend files if the directory exists
_static_dir = Path(__file__).resolve().parent.parent / "static"
if _static_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(_static_dir), html=True), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
