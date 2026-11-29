"""Tests for mock LLM responses."""

from app.llm.mock import get_mock_response


class TestMockResponses:
    def test_buy_pattern(self):
        resp = get_mock_response("buy 10 AAPL")
        assert len(resp.trades) == 1
        assert resp.trades[0].ticker == "AAPL"
        assert resp.trades[0].side == "buy"
        assert resp.trades[0].quantity == 10

    def test_buy_shares_of_pattern(self):
        resp = get_mock_response("buy 5 shares of TSLA")
        assert len(resp.trades) == 1
        assert resp.trades[0].ticker == "TSLA"
        assert resp.trades[0].side == "buy"
        assert resp.trades[0].quantity == 5

    def test_sell_pattern(self):
        resp = get_mock_response("sell 3 GOOGL")
        assert len(resp.trades) == 1
        assert resp.trades[0].ticker == "GOOGL"
        assert resp.trades[0].side == "sell"
        assert resp.trades[0].quantity == 3

    def test_sell_shares_pattern(self):
        resp = get_mock_response("sell 7 shares of MSFT")
        assert len(resp.trades) == 1
        assert resp.trades[0].ticker == "MSFT"
        assert resp.trades[0].quantity == 7

    def test_add_to_watchlist(self):
        resp = get_mock_response("add PYPL to watchlist")
        assert len(resp.watchlist_changes) == 1
        assert resp.watchlist_changes[0].ticker == "PYPL"
        assert resp.watchlist_changes[0].action == "add"

    def test_watch_ticker(self):
        resp = get_mock_response("watch PYPL")
        assert len(resp.watchlist_changes) == 1
        assert resp.watchlist_changes[0].ticker == "PYPL"
        assert resp.watchlist_changes[0].action == "add"

    def test_remove_from_watchlist(self):
        resp = get_mock_response("remove NFLX from watchlist")
        assert len(resp.watchlist_changes) == 1
        assert resp.watchlist_changes[0].ticker == "NFLX"
        assert resp.watchlist_changes[0].action == "remove"

    def test_portfolio_analysis(self):
        resp = get_mock_response("analyze my portfolio")
        assert "portfolio" in resp.message.lower()
        assert len(resp.trades) == 0

    def test_default_response(self):
        resp = get_mock_response("hello there")
        assert "FinAlly" in resp.message
        assert len(resp.trades) == 0
        assert len(resp.watchlist_changes) == 0

    def test_response_is_llm_response_type(self):
        from app.llm.schemas import LLMResponse
        resp = get_mock_response("hello")
        assert isinstance(resp, LLMResponse)
