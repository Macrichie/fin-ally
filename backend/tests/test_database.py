"""Tests for the SQLite database layer."""

import sqlite3
from pathlib import Path

import pytest

from app.database import (
    DEFAULT_CASH_BALANCE,
    DEFAULT_TICKERS,
    DEFAULT_USER_ID,
    ChatMessage,
    Database,
    Position,
    PortfolioSnapshot,
    Trade,
    UserProfile,
    WatchlistEntry,
)


@pytest.fixture
def db(tmp_path: Path) -> Database:
    """Create a fresh database in a temp directory."""
    database = Database(db_path=tmp_path / "test.db")
    yield database
    database.close()


class TestInitialization:
    """Tests for lazy initialization and seeding."""

    def test_creates_db_file(self, tmp_path: Path):
        db_path = tmp_path / "sub" / "test.db"
        database = Database(db_path=db_path)
        _ = database.connection  # trigger lazy init
        assert db_path.exists()
        database.close()

    def test_seeds_default_user(self, db: Database):
        profile = db.get_user_profile()
        assert profile is not None
        assert profile.id == DEFAULT_USER_ID
        assert profile.cash_balance == DEFAULT_CASH_BALANCE

    def test_seeds_default_watchlist(self, db: Database):
        entries = db.get_watchlist()
        tickers = [e.ticker for e in entries]
        assert len(tickers) == 10
        for t in DEFAULT_TICKERS:
            assert t in tickers

    def test_seed_is_idempotent(self, db: Database):
        """Closing and reopening should not duplicate seed data."""
        db.close()
        db2 = Database(db_path=db._db_path)
        entries = db2.get_watchlist()
        assert len(entries) == 10
        db2.close()

    def test_tables_created(self, db: Database):
        tables = db.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
        table_names = {r["name"] for r in tables}
        expected = {
            "users_profile", "watchlist", "positions",
            "trades", "portfolio_snapshots", "chat_messages",
        }
        assert expected.issubset(table_names)


class TestUserProfile:
    """Tests for user profile CRUD."""

    def test_get_user_profile(self, db: Database):
        profile = db.get_user_profile()
        assert isinstance(profile, UserProfile)
        assert profile.cash_balance == 10_000.0

    def test_get_nonexistent_user(self, db: Database):
        assert db.get_user_profile("nobody") is None

    def test_update_cash_balance(self, db: Database):
        db.update_cash_balance(5_000.0)
        profile = db.get_user_profile()
        assert profile.cash_balance == 5_000.0

    def test_update_cash_balance_zero(self, db: Database):
        db.update_cash_balance(0.0)
        profile = db.get_user_profile()
        assert profile.cash_balance == 0.0


class TestWatchlist:
    """Tests for watchlist CRUD."""

    def test_get_watchlist_returns_seeded(self, db: Database):
        entries = db.get_watchlist()
        assert len(entries) == 10
        assert all(isinstance(e, WatchlistEntry) for e in entries)

    def test_add_to_watchlist(self, db: Database):
        entry = db.add_to_watchlist("PYPL")
        assert entry.ticker == "PYPL"
        assert entry.user_id == DEFAULT_USER_ID
        entries = db.get_watchlist()
        assert any(e.ticker == "PYPL" for e in entries)

    def test_add_duplicate_raises(self, db: Database):
        with pytest.raises(sqlite3.IntegrityError):
            db.add_to_watchlist("AAPL")  # Already seeded

    def test_remove_from_watchlist(self, db: Database):
        removed = db.remove_from_watchlist("AAPL")
        assert removed is True
        entries = db.get_watchlist()
        assert not any(e.ticker == "AAPL" for e in entries)

    def test_remove_nonexistent(self, db: Database):
        removed = db.remove_from_watchlist("ZZZZ")
        assert removed is False


class TestPositions:
    """Tests for position CRUD."""

    def test_no_positions_initially(self, db: Database):
        assert db.get_positions() == []

    def test_upsert_creates_position(self, db: Database):
        pos = db.upsert_position("AAPL", 10, 190.50)
        assert isinstance(pos, Position)
        assert pos.ticker == "AAPL"
        assert pos.quantity == 10
        assert pos.avg_cost == 190.50

    def test_upsert_updates_existing(self, db: Database):
        db.upsert_position("AAPL", 10, 190.50)
        updated = db.upsert_position("AAPL", 20, 191.00)
        assert updated.quantity == 20
        assert updated.avg_cost == 191.00
        assert len(db.get_positions()) == 1

    def test_get_position(self, db: Database):
        db.upsert_position("AAPL", 10, 190.50)
        pos = db.get_position("AAPL")
        assert pos is not None
        assert pos.quantity == 10

    def test_get_position_nonexistent(self, db: Database):
        assert db.get_position("AAPL") is None

    def test_delete_position(self, db: Database):
        db.upsert_position("AAPL", 10, 190.50)
        deleted = db.delete_position("AAPL")
        assert deleted is True
        assert db.get_position("AAPL") is None

    def test_delete_nonexistent_position(self, db: Database):
        assert db.delete_position("AAPL") is False

    def test_positions_ordered_by_ticker(self, db: Database):
        db.upsert_position("TSLA", 5, 250.0)
        db.upsert_position("AAPL", 10, 190.0)
        db.upsert_position("MSFT", 8, 400.0)
        positions = db.get_positions()
        tickers = [p.ticker for p in positions]
        assert tickers == ["AAPL", "MSFT", "TSLA"]

    def test_unique_constraint(self, db: Database):
        """Direct INSERT of duplicate (user_id, ticker) should fail."""
        db.upsert_position("AAPL", 10, 190.0)
        with pytest.raises(sqlite3.IntegrityError):
            db.connection.execute(
                "INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                ("dup-id", DEFAULT_USER_ID, "AAPL", 5, 180.0, "2024-01-01T00:00:00+00:00"),
            )


class TestTrades:
    """Tests for trade CRUD."""

    def test_create_trade(self, db: Database):
        trade = db.create_trade("AAPL", "buy", 10, 190.50)
        assert isinstance(trade, Trade)
        assert trade.ticker == "AAPL"
        assert trade.side == "buy"
        assert trade.quantity == 10
        assert trade.price == 190.50

    def test_get_trades_empty(self, db: Database):
        assert db.get_trades() == []

    def test_get_trades_ordered_desc(self, db: Database):
        db.create_trade("AAPL", "buy", 10, 190.0)
        db.create_trade("GOOGL", "buy", 5, 175.0)
        db.create_trade("MSFT", "sell", 3, 400.0)
        trades = db.get_trades()
        assert len(trades) == 3
        # Most recent first
        assert trades[0].ticker == "MSFT"
        assert trades[2].ticker == "AAPL"

    def test_get_trades_limit(self, db: Database):
        for i in range(10):
            db.create_trade("AAPL", "buy", 1, 190.0 + i)
        trades = db.get_trades(limit=3)
        assert len(trades) == 3

    def test_trade_has_uuid(self, db: Database):
        trade = db.create_trade("AAPL", "buy", 10, 190.0)
        assert len(trade.id) == 36  # UUID format


class TestPortfolioSnapshots:
    """Tests for portfolio snapshot CRUD."""

    def test_create_snapshot(self, db: Database):
        snap = db.create_snapshot(10_500.0)
        assert isinstance(snap, PortfolioSnapshot)
        assert snap.total_value == 10_500.0

    def test_get_snapshots_empty(self, db: Database):
        assert db.get_snapshots() == []

    def test_get_snapshots_ordered_desc(self, db: Database):
        db.create_snapshot(10_000.0)
        db.create_snapshot(10_500.0)
        db.create_snapshot(11_000.0)
        snapshots = db.get_snapshots()
        assert len(snapshots) == 3
        # Most recent first
        assert snapshots[0].total_value == 11_000.0

    def test_get_snapshots_limit(self, db: Database):
        for i in range(10):
            db.create_snapshot(10_000.0 + i * 100)
        snapshots = db.get_snapshots(limit=5)
        assert len(snapshots) == 5


class TestChatMessages:
    """Tests for chat message CRUD."""

    def test_create_message(self, db: Database):
        msg = db.create_chat_message("user", "Hello!")
        assert isinstance(msg, ChatMessage)
        assert msg.role == "user"
        assert msg.content == "Hello!"
        assert msg.actions is None

    def test_create_message_with_actions(self, db: Database):
        actions_json = '{"trades": [{"ticker": "AAPL", "side": "buy", "quantity": 10}]}'
        msg = db.create_chat_message("assistant", "Done!", actions=actions_json)
        assert msg.actions == actions_json

    def test_get_messages_empty(self, db: Database):
        assert db.get_chat_messages() == []

    def test_get_messages_chronological(self, db: Database):
        db.create_chat_message("user", "First")
        db.create_chat_message("assistant", "Second")
        db.create_chat_message("user", "Third")
        messages = db.get_chat_messages()
        assert len(messages) == 3
        assert messages[0].content == "First"
        assert messages[2].content == "Third"

    def test_get_messages_limit(self, db: Database):
        for i in range(30):
            db.create_chat_message("user", f"Message {i}")
        messages = db.get_chat_messages(limit=20)
        assert len(messages) == 20
        # Should return the most recent 20 in chronological order
        assert messages[0].content == "Message 10"
        assert messages[-1].content == "Message 29"

    def test_message_has_uuid(self, db: Database):
        msg = db.create_chat_message("user", "test")
        assert len(msg.id) == 36


class TestPydanticModels:
    """Tests for Pydantic model defaults and validation."""

    def test_user_profile_defaults(self):
        profile = UserProfile()
        assert profile.id == DEFAULT_USER_ID
        assert profile.cash_balance == DEFAULT_CASH_BALANCE

    def test_position_generates_uuid(self):
        pos = Position(ticker="AAPL", quantity=10, avg_cost=190.0)
        assert len(pos.id) == 36

    def test_trade_model(self):
        trade = Trade(ticker="AAPL", side="buy", quantity=10, price=190.0)
        assert trade.user_id == DEFAULT_USER_ID
        assert trade.side == "buy"

    def test_watchlist_entry(self):
        entry = WatchlistEntry(ticker="AAPL")
        assert entry.user_id == DEFAULT_USER_ID
        assert entry.ticker == "AAPL"
