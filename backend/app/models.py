"""Pydantic request/response models for the API."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Trade
# ---------------------------------------------------------------------------

class TradeRequest(BaseModel):
    ticker: str
    quantity: int
    side: str  # "buy" or "sell"


class TradeDetail(BaseModel):
    id: str
    ticker: str
    side: str
    quantity: int
    price: float
    executed_at: str


class PositionDetail(BaseModel):
    ticker: str
    quantity: int
    avg_cost: float
    current_price: float
    unrealized_pnl: float
    pnl_percent: float
    market_value: float


class TradeResponse(BaseModel):
    trade: TradeDetail
    cash_balance: float
    position: Optional[PositionDetail] = None


# ---------------------------------------------------------------------------
# Portfolio
# ---------------------------------------------------------------------------

class PortfolioResponse(BaseModel):
    positions: list[PositionDetail]
    cash_balance: float
    total_value: float
    unrealized_pnl: float


class SnapshotOut(BaseModel):
    id: str
    total_value: float
    recorded_at: str


class TradeOut(BaseModel):
    id: str
    ticker: str
    side: str
    quantity: int
    price: float
    executed_at: str


# ---------------------------------------------------------------------------
# Watchlist
# ---------------------------------------------------------------------------

class WatchlistAddRequest(BaseModel):
    ticker: str


class WatchlistItem(BaseModel):
    ticker: str
    price: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None
    direction: Optional[str] = None


class WatchlistResponse(BaseModel):
    tickers: list[WatchlistItem]


# ---------------------------------------------------------------------------
# Error
# ---------------------------------------------------------------------------

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[dict[str, Any]] = None
