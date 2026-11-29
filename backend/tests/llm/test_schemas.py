"""Tests for LLM schema models."""

from app.llm.schemas import (
    ChatResponse,
    ExecutedActions,
    LLMResponse,
    TradeAction,
    TradeResult,
    WatchlistAction,
    WatchlistResult,
)


class TestLLMResponse:
    def test_message_only(self):
        resp = LLMResponse(message="Hello")
        assert resp.message == "Hello"
        assert resp.trades == []
        assert resp.watchlist_changes == []

    def test_with_trades(self):
        resp = LLMResponse(
            message="Buying AAPL",
            trades=[TradeAction(ticker="AAPL", side="buy", quantity=10)],
        )
        assert len(resp.trades) == 1
        assert resp.trades[0].ticker == "AAPL"
        assert resp.trades[0].side == "buy"
        assert resp.trades[0].quantity == 10

    def test_with_watchlist_changes(self):
        resp = LLMResponse(
            message="Adding PYPL",
            watchlist_changes=[WatchlistAction(ticker="PYPL", action="add")],
        )
        assert len(resp.watchlist_changes) == 1
        assert resp.watchlist_changes[0].ticker == "PYPL"
        assert resp.watchlist_changes[0].action == "add"

    def test_full_response(self):
        resp = LLMResponse(
            message="Done",
            trades=[
                TradeAction(ticker="AAPL", side="buy", quantity=5),
                TradeAction(ticker="TSLA", side="sell", quantity=3),
            ],
            watchlist_changes=[WatchlistAction(ticker="PYPL", action="add")],
        )
        assert len(resp.trades) == 2
        assert len(resp.watchlist_changes) == 1

    def test_from_dict(self):
        data = {
            "message": "Test",
            "trades": [{"ticker": "MSFT", "side": "buy", "quantity": 1}],
            "watchlist_changes": [],
        }
        resp = LLMResponse.model_validate(data)
        assert resp.message == "Test"
        assert resp.trades[0].ticker == "MSFT"


class TestTradeResult:
    def test_success(self):
        r = TradeResult(ticker="AAPL", side="buy", quantity=10, status="success", price=190.0)
        assert r.status == "success"
        assert r.price == 190.0
        assert r.error is None

    def test_error(self):
        r = TradeResult(ticker="AAPL", side="buy", quantity=10, status="error", error="Insufficient cash")
        assert r.status == "error"
        assert r.error == "Insufficient cash"


class TestChatResponse:
    def test_message_only(self):
        resp = ChatResponse(message="Hello")
        assert resp.message == "Hello"
        assert resp.executed_actions.trades == []
        assert resp.executed_actions.watchlist_changes == []

    def test_with_actions(self):
        resp = ChatResponse(
            message="Done",
            executed_actions=ExecutedActions(
                trades=[TradeResult(ticker="AAPL", side="buy", quantity=10, status="success", price=190.0)],
                watchlist_changes=[WatchlistResult(ticker="PYPL", action="add", status="success")],
            ),
        )
        assert len(resp.executed_actions.trades) == 1
        assert len(resp.executed_actions.watchlist_changes) == 1
