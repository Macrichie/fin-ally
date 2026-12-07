"""Health check endpoint."""

import time

from fastapi import APIRouter, Request
from app.market.massive_client import MassiveDataSource

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health")
async def health_check():
    return {"status": "ok"}


@router.get("/market/status")
async def market_status(request: Request):
    source = request.app.state.market_source
    quotes = request.app.state.price_cache.get_all()
    live = isinstance(source, MassiveDataSource)
    last_quote = max((q.timestamp for q in quotes.values()), default=None)
    return {
        "provider": "Massive" if live else "Simulator",
        "mode": "live" if live else "simulated",
        "status": "error" if live and source.error else "receiving" if quotes else "waiting",
        "message": source.error if live else "Simulated market data · paper trading",
        "last_quote_at": last_quote,
        "quote_age_seconds": max(0, time.time() - last_quote) if last_quote else None,
        "last_poll_at": source.last_success if live else None,
        "tracked_tickers": len(source.get_tickers()),
        "quoted_tickers": len(quotes),
    }
