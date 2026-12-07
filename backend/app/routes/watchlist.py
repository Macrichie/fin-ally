"""Watchlist API routes."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.models import WatchlistAddRequest, WatchlistItem, WatchlistResponse

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


@router.get("")
async def get_watchlist(request: Request):
    db = request.app.state.db
    cache = request.app.state.price_cache
    entries = db.get_watchlist()
    items = []
    for entry in entries:
        update = cache.get(entry.ticker)
        items.append(WatchlistItem(
            ticker=entry.ticker,
            price=update.price if update else None,
            change=update.change if update else None,
            change_percent=update.change_percent if update else None,
            direction=update.direction if update else None,
        ))
    return items


@router.post("", status_code=201)
async def add_to_watchlist(body: WatchlistAddRequest, request: Request):
    db = request.app.state.db
    source = request.app.state.market_source
    ticker = body.ticker.upper().strip()
    if not ticker:
        return JSONResponse(status_code=400, content={"error": "Ticker is required", "detail": None})
    try:
        entry = db.add_to_watchlist(ticker)
    except sqlite3.IntegrityError:
        return JSONResponse(status_code=409, content={"error": "Ticker already on watchlist", "detail": {"ticker": ticker}})
    await source.add_ticker(ticker)
    return {"ticker": entry.ticker, "added_at": entry.added_at}


@router.delete("/{ticker}")
async def remove_from_watchlist(ticker: str, request: Request):
    db = request.app.state.db
    source = request.app.state.market_source
    cache = request.app.state.price_cache
    ticker = ticker.upper().strip()
    removed = db.remove_from_watchlist(ticker)
    if not removed:
        return JSONResponse(status_code=404, content={"error": "Ticker not on watchlist", "detail": {"ticker": ticker}})
    if not db.get_position(ticker):
        await source.remove_ticker(ticker)
        cache.remove(ticker)
    return {"ticker": ticker, "removed": True}
