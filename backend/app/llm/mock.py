"""Deterministic mock LLM responses for testing."""

from __future__ import annotations

import re

from .schemas import LLMResponse, TradeAction, WatchlistAction


def get_mock_response(user_message: str) -> LLMResponse:
    """Return a deterministic mock response based on the user message.

    Handles common patterns: buy/sell requests, portfolio analysis, watchlist management.
    """
    msg_lower = user_message.lower().strip()

    # Buy pattern: "buy 10 AAPL" or "buy 5 shares of TSLA"
    buy_match = re.search(r"buy\s+(\d+)\s+(?:shares?\s+(?:of\s+)?)?(\w+)", msg_lower)
    if buy_match:
        quantity = int(buy_match.group(1))
        ticker = buy_match.group(2).upper()
        return LLMResponse(
            message=f"Buying {quantity} shares of {ticker} for you.",
            trades=[TradeAction(ticker=ticker, side="buy", quantity=quantity)],
        )

    # Sell pattern: "sell 10 AAPL" or "sell 5 shares of TSLA"
    sell_match = re.search(r"sell\s+(\d+)\s+(?:shares?\s+(?:of\s+)?)?(\w+)", msg_lower)
    if sell_match:
        quantity = int(sell_match.group(1))
        ticker = sell_match.group(2).upper()
        return LLMResponse(
            message=f"Selling {quantity} shares of {ticker} for you.",
            trades=[TradeAction(ticker=ticker, side="sell", quantity=quantity)],
        )

    # Add to watchlist: "add PYPL" or "watch PYPL"
    add_match = re.search(r"(?:add|watch)\s+(\w+)", msg_lower)
    if add_match and "watchlist" in msg_lower or add_match and "watch " in msg_lower:
        ticker = add_match.group(1).upper()
        return LLMResponse(
            message=f"Adding {ticker} to your watchlist.",
            watchlist_changes=[WatchlistAction(ticker=ticker, action="add")],
        )

    # Remove from watchlist: "remove PYPL from watchlist"
    remove_match = re.search(r"remove\s+(\w+)\s+(?:from\s+)?watchlist", msg_lower)
    if remove_match:
        ticker = remove_match.group(1).upper()
        return LLMResponse(
            message=f"Removing {ticker} from your watchlist.",
            watchlist_changes=[WatchlistAction(ticker=ticker, action="remove")],
        )

    # Portfolio analysis
    if any(word in msg_lower for word in ["portfolio", "positions", "holdings", "analysis", "analyze"]):
        return LLMResponse(
            message=(
                "Here's a quick portfolio analysis: Your portfolio is currently allocated across "
                "your open positions. Consider diversifying across sectors to reduce concentration "
                "risk. Monitor your largest positions closely for any significant price movements."
            ),
        )

    # Default response
    return LLMResponse(
        message=(
            "I'm FinAlly, your AI trading assistant. I can help you buy and sell stocks, "
            "analyze your portfolio, and manage your watchlist. What would you like to do?"
        ),
    )
