"""Tests for the chat route trade/watchlist execution logic."""

import pytest

from app.database import Database
from app.market.cache import PriceCache
from app.routes.chat import _execute_trade, _execute_watchlist_change


@pytest.fixture
def db(tmp_path):
    database = Database(db_path=tmp_path / "test.db")
    _ = database.connection  # trigger init + seed
    return database


@pytest.fixture
def cache():
    c = PriceCache()
    c.update("AAPL", 190.0)
    c.update("GOOGL", 175.0)
    c.update("MSFT", 420.0)
    return c


class TestExecuteTrade:
    def test_buy_success(self, db, cache):
        result = _execute_trade(db, cache, "AAPL", "buy", 10)
        assert result.status == "success"
        assert result.price == 190.0
        assert result.ticker == "AAPL"
        assert result.side == "buy"
        assert result.quantity == 10

        # Check DB state
        profile = db.get_user_profile()
        assert profile.cash_balance == 10000.0 - (190.0 * 10)
        pos = db.get_position("AAPL")
        assert pos is not None
        assert pos.quantity == 10

    def test_buy_insufficient_cash(self, db, cache):
        result = _execute_trade(db, cache, "MSFT", "buy", 100)  # 100 * 420 = 42000 > 10000
        assert result.status == "error"
        assert "Insufficient cash" in result.error

    def test_sell_success(self, db, cache):
        # Buy first
        _execute_trade(db, cache, "AAPL", "buy", 10)
        # Then sell
        result = _execute_trade(db, cache, "AAPL", "sell", 5)
        assert result.status == "success"
        pos = db.get_position("AAPL")
        assert pos.quantity == 5

    def test_sell_no_position(self, db, cache):
        result = _execute_trade(db, cache, "AAPL", "sell", 5)
        assert result.status == "error"
        assert "No position" in result.error

    def test_sell_insufficient_shares(self, db, cache):
        _execute_trade(db, cache, "AAPL", "buy", 5)
        result = _execute_trade(db, cache, "AAPL", "sell", 10)
        assert result.status == "error"
        assert "Insufficient shares" in result.error

    def test_sell_full_position_deletes(self, db, cache):
        _execute_trade(db, cache, "AAPL", "buy", 10)
        result = _execute_trade(db, cache, "AAPL", "sell", 10)
        assert result.status == "success"
        pos = db.get_position("AAPL")
        assert pos is None

    def test_unknown_ticker(self, db, cache):
        result = _execute_trade(db, cache, "UNKNOWN", "buy", 1)
        assert result.status == "error"
        assert "not found" in result.error

    def test_invalid_side(self, db, cache):
        result = _execute_trade(db, cache, "AAPL", "short", 1)
        assert result.status == "error"
        assert "Invalid side" in result.error

    def test_zero_quantity(self, db, cache):
        result = _execute_trade(db, cache, "AAPL", "buy", 0)
        assert result.status == "error"
        assert "positive" in result.error

    def test_buy_updates_avg_cost(self, db, cache):
        _execute_trade(db, cache, "AAPL", "buy", 10)  # 10 @ 190
        cache.update("AAPL", 200.0)
        _execute_trade(db, cache, "AAPL", "buy", 10)  # 10 @ 200
        pos = db.get_position("AAPL")
        assert pos.quantity == 20
        expected_avg = (190.0 * 10 + 200.0 * 10) / 20
        assert abs(pos.avg_cost - expected_avg) < 0.01


class TestExecuteWatchlistChange:
    @pytest.fixture
    def mock_source(self):
        """A simple mock for MarketDataSource."""
        class MockSource:
            def __init__(self):
                self.added = []
                self.removed = []
            async def add_ticker(self, ticker):
                self.added.append(ticker)
            async def remove_ticker(self, ticker):
                self.removed.append(ticker)
        return MockSource()

    @pytest.mark.asyncio
    async def test_add_new_ticker(self, db, cache, mock_source):
        result = await _execute_watchlist_change(db, cache, mock_source, "PYPL", "add")
        assert result.status == "success"
        assert result.ticker == "PYPL"
        assert "PYPL" in mock_source.added

    @pytest.mark.asyncio
    async def test_add_duplicate_ticker(self, db, cache, mock_source):
        # AAPL is already in the default watchlist
        result = await _execute_watchlist_change(db, cache, mock_source, "AAPL", "add")
        assert result.status == "error"
        assert "Already on watchlist" in result.error

    @pytest.mark.asyncio
    async def test_remove_ticker(self, db, cache, mock_source):
        result = await _execute_watchlist_change(db, cache, mock_source, "AAPL", "remove")
        assert result.status == "success"
        assert "AAPL" in mock_source.removed

    @pytest.mark.asyncio
    async def test_removing_held_ticker_keeps_market_subscription(self, db, cache, mock_source):
        db.upsert_position("AAPL", 1, 190)
        result = await _execute_watchlist_change(db, cache, mock_source, "AAPL", "remove")
        assert result.status == "success"
        assert "AAPL" not in mock_source.removed
        assert cache.get_price("AAPL") == 190

    @pytest.mark.asyncio
    async def test_remove_missing_ticker(self, db, cache, mock_source):
        result = await _execute_watchlist_change(db, cache, mock_source, "PYPL", "remove")
        assert result.status == "error"
        assert "Not on watchlist" in result.error

    @pytest.mark.asyncio
    async def test_invalid_action(self, db, cache, mock_source):
        result = await _execute_watchlist_change(db, cache, mock_source, "AAPL", "toggle")
        assert result.status == "error"
        assert "Invalid action" in result.error
