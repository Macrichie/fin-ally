"""System prompt construction for the LLM chat assistant."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.database import ChatMessage, Position
    from app.market.cache import PriceCache

SYSTEM_PROMPT = """\
You are FinAlly, an AI trading assistant for a simulated trading workstation. \
You help users analyze their portfolio, suggest trades, and execute trades on their behalf.

IMPORTANT RULES:
- Always respond with valid JSON matching this schema:
  {"message": "string", "trades": [{"ticker": "string", "side": "buy|sell", "quantity": integer}], "watchlist_changes": [{"ticker": "string", "action": "add|remove"}]}
- "message" is required. "trades" and "watchlist_changes" are optional arrays (default to empty).
- When the user asks you to buy or sell, include the trade in the "trades" array. Trades execute automatically.
- When the user mentions a new ticker they want to watch, add it via "watchlist_changes".
- Be concise and data-driven. Use numbers and percentages.
- Analyze portfolio composition, risk concentration, and P&L when asked.
- Only suggest trades with reasoning. Execute when the user asks or agrees.
- All prices and cash are in USD. The user has simulated money — no real risk.
- Quantity must be a positive whole number (integer).
- Side must be exactly "buy" or "sell".
- Do NOT include any text outside the JSON object. Your entire response must be valid JSON.
"""


def build_portfolio_context(
    cash_balance: float,
    positions: list[Position],
    price_cache: PriceCache,
    watchlist_tickers: list[str],
) -> str:
    """Build a human-readable portfolio context string for the LLM."""
    lines = []
    lines.append(f"Cash balance: ${cash_balance:,.2f}")

    # Positions with live prices and P&L
    total_positions_value = 0.0
    if positions:
        lines.append("\nCurrent positions:")
        for pos in positions:
            current_price = price_cache.get_price(pos.ticker)
            if current_price is not None:
                market_value = current_price * pos.quantity
                unrealized_pnl = (current_price - pos.avg_cost) * pos.quantity
                pnl_pct = ((current_price - pos.avg_cost) / pos.avg_cost * 100) if pos.avg_cost > 0 else 0
                total_positions_value += market_value
                lines.append(
                    f"  {pos.ticker}: {pos.quantity} shares @ avg ${pos.avg_cost:.2f}, "
                    f"current ${current_price:.2f}, "
                    f"P&L ${unrealized_pnl:+,.2f} ({pnl_pct:+.1f}%)"
                )
            else:
                cost_basis = pos.avg_cost * pos.quantity
                total_positions_value += cost_basis
                lines.append(
                    f"  {pos.ticker}: {pos.quantity} shares @ avg ${pos.avg_cost:.2f} (price unavailable)"
                )
    else:
        lines.append("\nNo open positions.")

    total_value = cash_balance + total_positions_value
    lines.append(f"\nTotal portfolio value: ${total_value:,.2f}")

    # Watchlist with live prices
    lines.append("\nWatchlist (live prices):")
    for ticker in watchlist_tickers:
        price_update = price_cache.get(ticker)
        if price_update:
            lines.append(
                f"  {ticker}: ${price_update.price:.2f} ({price_update.change_percent:+.2f}%)"
            )
        else:
            lines.append(f"  {ticker}: (no price data)")

    return "\n".join(lines)


def build_messages(
    portfolio_context: str,
    chat_history: list[ChatMessage],
    user_message: str,
) -> list[dict]:
    """Build the messages list for the LLM API call."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\nCurrent portfolio state:\n" + portfolio_context},
    ]

    for msg in chat_history:
        messages.append({"role": msg.role, "content": msg.content})

    messages.append({"role": "user", "content": user_message})

    return messages
