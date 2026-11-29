"""Pydantic models for LLM structured output."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class TradeAction(BaseModel):
    """A trade the LLM wants to execute."""

    ticker: str
    side: str = Field(description="'buy' or 'sell'")
    quantity: int = Field(gt=0)


class WatchlistAction(BaseModel):
    """A watchlist change the LLM wants to make."""

    ticker: str
    action: str = Field(description="'add' or 'remove'")


class LLMResponse(BaseModel):
    """Structured response from the LLM."""

    message: str
    trades: list[TradeAction] = Field(default_factory=list)
    watchlist_changes: list[WatchlistAction] = Field(default_factory=list)


class TradeResult(BaseModel):
    """Result of executing a single trade from the LLM."""

    ticker: str
    side: str
    quantity: int
    status: str  # "success" or "error"
    price: Optional[float] = None
    error: Optional[str] = None


class WatchlistResult(BaseModel):
    """Result of executing a single watchlist change."""

    ticker: str
    action: str
    status: str  # "success" or "error"
    error: Optional[str] = None


class ExecutedActions(BaseModel):
    """All actions executed from an LLM response."""

    trades: list[TradeResult] = Field(default_factory=list)
    watchlist_changes: list[WatchlistResult] = Field(default_factory=list)


class ChatResponse(BaseModel):
    """Full response returned to the frontend from POST /api/chat."""

    message: str
    executed_actions: ExecutedActions = Field(default_factory=ExecutedActions)
