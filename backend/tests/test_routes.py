"""Tests for portfolio, watchlist, and trade routes."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.database import Database
from app.market import PriceCache, create_stream_router
from app.routes import health, portfolio, watchlist


class MockMarketSource:
    async def add_ticker(self, ticker: str):
        pass

    async def remove_ticker(self, ticker: str):
        pass

    def get_tickers(self):
        return []


def _create_test_app(db: Database, cache: PriceCache) -> FastAPI:
    """Create a FastAPI app for testing (no lifespan, injected state)."""
    test_app = FastAPI()
    test_app.state.db = db
    test_app.state.price_cache = cache
    test_app.state.market_source = MockMarketSource()
    test_app.include_router(health.router)
    test_app.include_router(portfolio.router)
    test_app.include_router(watchlist.router)
    return test_app


@pytest.fixture
def test_db(tmp_path):
    db = Database(db_path=tmp_path / "test.db")
    _ = db.connection
    yield db
    db.close()


@pytest.fixture
def test_cache():
    cache = PriceCache()
    cache.update("AAPL", 190.00)
    cache.update("GOOGL", 175.00)
    cache.update("MSFT", 420.00)
    cache.update("AMZN", 185.00)
    cache.update("TSLA", 250.00)
    cache.update("NVDA", 800.00)
    cache.update("META", 500.00)
    cache.update("JPM", 195.00)
    cache.update("V", 280.00)
    cache.update("NFLX", 600.00)
    return cache


@pytest.fixture
def client(test_db, test_cache):
    app = _create_test_app(test_db, test_cache)
    with TestClient(app) as c:
        yield c


class TestHealth:
    def test_health(self, client):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_market_status_identifies_simulated_data(self, client):
        data = client.get("/api/market/status").json()
        assert data["mode"] == "simulated"
        assert data["status"] == "receiving"
        assert data["quoted_tickers"] == 10


class TestPortfolio:
    def test_get_portfolio_initial(self, client):
        resp = client.get("/api/portfolio")
        assert resp.status_code == 200
        data = resp.json()
        assert data["cash_balance"] == 10000.0
        assert data["positions"] == []
        assert data["total_value"] == 10000.0
        assert data["unrealized_pnl"] == 0.0

    def test_get_portfolio_history_empty(self, client):
        resp = client.get("/api/portfolio/history")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_trades_empty(self, client):
        resp = client.get("/api/portfolio/trades")
        assert resp.status_code == 200
        assert resp.json() == []


class TestTrade:
    def test_buy_success(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["trade"]["ticker"] == "AAPL"
        assert data["trade"]["side"] == "buy"
        assert data["trade"]["quantity"] == 10
        assert data["trade"]["price"] == 190.00
        assert data["cash_balance"] == 10000.0 - 1900.0
        assert data["position"]["ticker"] == "AAPL"
        assert data["position"]["quantity"] == 10
        assert data["position"]["avg_cost"] == 190.00

    def test_buy_insufficient_cash(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "NVDA", "quantity": 100, "side": "buy"})
        assert resp.status_code == 400
        data = resp.json()
        assert data["error"] == "Insufficient cash"
        assert data["detail"]["required"] == 80000.0
        assert data["detail"]["available"] == 10000.0

    def test_sell_no_position(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 5, "side": "sell"})
        assert resp.status_code == 400
        assert resp.json()["error"] == "No position to sell"

    def test_sell_insufficient_shares(self, client):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 5, "side": "buy"})
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "sell"})
        assert resp.status_code == 400
        assert resp.json()["error"] == "Insufficient shares"
        assert resp.json()["detail"]["requested"] == 10
        assert resp.json()["detail"]["available"] == 5

    def test_sell_success(self, client):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy"})
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 5, "side": "sell"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["trade"]["side"] == "sell"
        assert data["trade"]["quantity"] == 5
        assert data["position"]["quantity"] == 5

    def test_sell_full_position_deletes(self, client):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy"})
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "sell"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["position"] is None
        assert data["cash_balance"] == 10000.0

    def test_buy_weighted_avg_cost(self, client, test_cache):
        # Buy 10 at 190
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy"})
        # Update price to 200
        test_cache.update("AAPL", 200.00)
        # Buy 10 more at 200
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy"})
        data = resp.json()
        # Weighted avg: (190*10 + 200*10) / 20 = 195.00
        assert data["position"]["avg_cost"] == 195.00
        assert data["position"]["quantity"] == 20

    def test_invalid_side(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 1, "side": "short"})
        assert resp.status_code == 400
        assert resp.json()["error"] == "Invalid side"

    def test_invalid_quantity_zero(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 0, "side": "buy"})
        assert resp.status_code == 400
        assert resp.json()["error"] == "Quantity must be positive"

    def test_invalid_quantity_negative(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": -5, "side": "buy"})
        assert resp.status_code == 400
        assert resp.json()["error"] == "Quantity must be positive"

    def test_unknown_ticker(self, client):
        resp = client.post("/api/portfolio/trade", json={"ticker": "ZZZZ", "quantity": 1, "side": "buy"})
        assert resp.status_code == 404
        assert resp.json()["error"] == "Ticker not found"

    def test_trade_records_in_history(self, client):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 5, "side": "buy"})
        resp = client.get("/api/portfolio/trades")
        trades = resp.json()
        assert len(trades) == 1
        assert trades[0]["ticker"] == "AAPL"
        assert trades[0]["side"] == "buy"

    def test_trade_records_snapshot(self, client):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 5, "side": "buy"})
        resp = client.get("/api/portfolio/history")
        snapshots = resp.json()
        assert len(snapshots) >= 1

    def test_portfolio_after_buy(self, client):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 10, "side": "buy"})
        resp = client.get("/api/portfolio")
        data = resp.json()
        assert data["cash_balance"] == 10000.0 - 1900.0
        assert len(data["positions"]) == 1
        pos = data["positions"][0]
        assert pos["ticker"] == "AAPL"
        assert pos["quantity"] == 10
        assert data["total_value"] == 10000.0  # cash + position at same price


class TestWatchlist:
    def test_get_watchlist(self, client):
        resp = client.get("/api/watchlist")
        assert resp.status_code == 200
        data = resp.json()
        tickers = [item["ticker"] for item in data]
        assert "AAPL" in tickers
        assert len(tickers) == 10

    def test_add_to_watchlist(self, client):
        resp = client.post("/api/watchlist", json={"ticker": "PYPL"})
        assert resp.status_code == 201
        assert resp.json()["ticker"] == "PYPL"

    def test_add_duplicate(self, client):
        resp = client.post("/api/watchlist", json={"ticker": "AAPL"})
        assert resp.status_code == 409

    def test_remove_from_watchlist(self, client):
        resp = client.delete("/api/watchlist/AAPL")
        assert resp.status_code == 200
        assert resp.json()["removed"] is True

    def test_removing_held_ticker_preserves_portfolio_quote(self, client, test_cache):
        client.post("/api/portfolio/trade", json={"ticker": "AAPL", "quantity": 1, "side": "buy"})
        assert client.delete("/api/watchlist/AAPL").status_code == 200
        assert test_cache.get_price("AAPL") == 190
        assert client.get("/api/portfolio").json()["total_value"] == 10000

    def test_remove_nonexistent(self, client):
        resp = client.delete("/api/watchlist/ZZZZ")
        assert resp.status_code == 404

    def test_watchlist_prices_included(self, client):
        resp = client.get("/api/watchlist")
        data = resp.json()
        aapl = next(t for t in data if t["ticker"] == "AAPL")
        assert aapl["price"] == 190.00
