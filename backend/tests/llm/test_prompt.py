"""Tests for prompt construction."""

from app.database import ChatMessage, Position
from app.llm.prompt import build_messages, build_portfolio_context
from app.market.cache import PriceCache


class TestBuildPortfolioContext:
    def test_empty_portfolio(self):
        cache = PriceCache()
        cache.update("AAPL", 190.0)
        ctx = build_portfolio_context(
            cash_balance=10000.0,
            positions=[],
            price_cache=cache,
            watchlist_tickers=["AAPL"],
        )
        assert "$10,000.00" in ctx
        assert "No open positions" in ctx
        assert "AAPL" in ctx
        assert "$190.00" in ctx

    def test_with_positions(self):
        cache = PriceCache()
        cache.update("AAPL", 200.0)
        positions = [
            Position(ticker="AAPL", quantity=10, avg_cost=180.0),
        ]
        ctx = build_portfolio_context(
            cash_balance=8200.0,
            positions=positions,
            price_cache=cache,
            watchlist_tickers=["AAPL"],
        )
        assert "AAPL" in ctx
        assert "10 shares" in ctx
        assert "$180.00" in ctx  # avg cost
        assert "$200.00" in ctx  # current price
        assert "Total portfolio value" in ctx

    def test_price_unavailable(self):
        cache = PriceCache()
        positions = [
            Position(ticker="XYZ", quantity=5, avg_cost=100.0),
        ]
        ctx = build_portfolio_context(
            cash_balance=9500.0,
            positions=positions,
            price_cache=cache,
            watchlist_tickers=["XYZ"],
        )
        assert "price unavailable" in ctx

    def test_watchlist_no_price(self):
        cache = PriceCache()
        ctx = build_portfolio_context(
            cash_balance=10000.0,
            positions=[],
            price_cache=cache,
            watchlist_tickers=["UNKNOWN"],
        )
        assert "no price data" in ctx


class TestBuildMessages:
    def test_basic_messages(self):
        msgs = build_messages("Cash: $10000", [], "Hello")
        assert len(msgs) == 2  # system + user
        assert msgs[0]["role"] == "system"
        assert "Cash: $10000" in msgs[0]["content"]
        assert msgs[1]["role"] == "user"
        assert msgs[1]["content"] == "Hello"

    def test_with_history(self):
        history = [
            ChatMessage(role="user", content="Hi"),
            ChatMessage(role="assistant", content="Hello!"),
        ]
        msgs = build_messages("Cash: $10000", history, "What's up?")
        assert len(msgs) == 4  # system + 2 history + user
        assert msgs[1]["role"] == "user"
        assert msgs[1]["content"] == "Hi"
        assert msgs[2]["role"] == "assistant"
        assert msgs[2]["content"] == "Hello!"
        assert msgs[3]["role"] == "user"
        assert msgs[3]["content"] == "What's up?"

    def test_system_prompt_contains_instructions(self):
        msgs = build_messages("Context", [], "Hi")
        system = msgs[0]["content"]
        assert "FinAlly" in system
        assert "JSON" in system
