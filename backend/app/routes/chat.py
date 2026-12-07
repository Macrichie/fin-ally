"""Chat API route for LLM integration."""

from __future__ import annotations

import json
import logging
import os
import sqlite3

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.llm.client import get_llm_response
from app.llm.mock import get_mock_response
from app.llm.prompt import build_messages, build_portfolio_context
from app.llm.schemas import (
    ChatResponse,
    ExecutedActions,
    LLMResponse,
    TradeResult,
    WatchlistResult,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    message: str


@router.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest, request: Request):
    db = request.app.state.db
    cache = request.app.state.price_cache
    source = request.app.state.market_source

    user_message = body.message.strip()
    if not user_message:
        return JSONResponse(status_code=400, content={"error": "Message is required"})

    # Store user message
    db.create_chat_message(role="user", content=user_message)

    # Build portfolio context
    profile = db.get_user_profile()
    positions = db.get_positions()
    watchlist = db.get_watchlist()
    watchlist_tickers = [e.ticker for e in watchlist]

    portfolio_context = build_portfolio_context(
        cash_balance=profile.cash_balance,
        positions=positions,
        price_cache=cache,
        watchlist_tickers=watchlist_tickers,
    )

    # Load last 20 messages for history
    chat_history = db.get_chat_messages(limit=20)

    # Build LLM messages
    messages = build_messages(portfolio_context, chat_history, user_message)

    # Call LLM or mock
    use_mock = os.getenv("LLM_MOCK", "false").lower() == "true"
    try:
        if use_mock:
            llm_response = get_mock_response(user_message)
        else:
            llm_response = get_llm_response(messages)
    except ValueError as e:
        error_msg = f"I'm sorry, I encountered an error: {e}"
        db.create_chat_message(role="assistant", content=error_msg)
        return ChatResponse(message=error_msg)

    # Auto-execute trades
    trade_results = []
    for trade_action in llm_response.trades:
        result = _execute_trade(db, cache, trade_action.ticker, trade_action.side, trade_action.quantity)
        trade_results.append(result)

    # Auto-execute watchlist changes
    watchlist_results = []
    for wl_action in llm_response.watchlist_changes:
        result = await _execute_watchlist_change(db, cache, source, wl_action.ticker, wl_action.action)
        watchlist_results.append(result)

    executed_actions = ExecutedActions(trades=trade_results, watchlist_changes=watchlist_results)

    # Store assistant message with actions
    actions_json = json.dumps(executed_actions.model_dump()) if (trade_results or watchlist_results) else None
    db.create_chat_message(role="assistant", content=llm_response.message, actions=actions_json)

    return ChatResponse(message=llm_response.message, executed_actions=executed_actions)


def _execute_trade(db, cache, ticker: str, side: str, quantity: int) -> TradeResult:
    """Execute a single trade from the LLM response. Same logic as portfolio route."""
    ticker = ticker.upper().strip()
    side = side.lower().strip()

    if side not in ("buy", "sell"):
        return TradeResult(ticker=ticker, side=side, quantity=quantity, status="error", error="Invalid side")
    if quantity <= 0:
        return TradeResult(ticker=ticker, side=side, quantity=quantity, status="error", error="Quantity must be positive")

    current_price = cache.get_price(ticker)
    if current_price is None:
        return TradeResult(ticker=ticker, side=side, quantity=quantity, status="error", error="Ticker not found in price cache")

    profile = db.get_user_profile()

    if side == "buy":
        cost = round(current_price * quantity, 2)
        if cost > profile.cash_balance:
            return TradeResult(
                ticker=ticker, side=side, quantity=quantity, status="error",
                error=f"Insufficient cash: need ${cost:.2f}, have ${profile.cash_balance:.2f}",
            )
        new_balance = round(profile.cash_balance - cost, 2)
        db.update_cash_balance(new_balance)

        existing = db.get_position(ticker)
        if existing:
            total_qty = existing.quantity + quantity
            new_avg = round((existing.avg_cost * existing.quantity + current_price * quantity) / total_qty, 4)
            db.upsert_position(ticker, total_qty, new_avg)
        else:
            db.upsert_position(ticker, quantity, current_price)

    else:  # sell
        existing = db.get_position(ticker)
        if not existing:
            return TradeResult(ticker=ticker, side=side, quantity=quantity, status="error", error="No position to sell")
        if quantity > existing.quantity:
            return TradeResult(
                ticker=ticker, side=side, quantity=quantity, status="error",
                error=f"Insufficient shares: requested {quantity}, have {existing.quantity}",
            )
        proceeds = round(current_price * quantity, 2)
        new_balance = round(profile.cash_balance + proceeds, 2)
        db.update_cash_balance(new_balance)

        remaining = existing.quantity - quantity
        if remaining == 0:
            db.delete_position(ticker)
        else:
            db.upsert_position(ticker, remaining, existing.avg_cost)

    # Record trade
    db.create_trade(ticker, side, quantity, current_price)

    # Snapshot after trade
    from app.routes.portfolio import record_snapshot
    record_snapshot(db, cache)

    return TradeResult(ticker=ticker, side=side, quantity=quantity, status="success", price=current_price)


async def _execute_watchlist_change(db, cache, source, ticker: str, action: str) -> WatchlistResult:
    """Execute a single watchlist change from the LLM response."""
    ticker = ticker.upper().strip()
    action = action.lower().strip()

    if action == "add":
        try:
            db.add_to_watchlist(ticker)
        except sqlite3.IntegrityError:
            return WatchlistResult(ticker=ticker, action=action, status="error", error="Already on watchlist")
        await source.add_ticker(ticker)
        return WatchlistResult(ticker=ticker, action=action, status="success")

    elif action == "remove":
        removed = db.remove_from_watchlist(ticker)
        if not removed:
            return WatchlistResult(ticker=ticker, action=action, status="error", error="Not on watchlist")
        if not db.get_position(ticker):
            await source.remove_ticker(ticker)
            cache.remove(ticker)
        return WatchlistResult(ticker=ticker, action=action, status="success")

    return WatchlistResult(ticker=ticker, action=action, status="error", error=f"Invalid action: {action}")
