"""SQLite database layer with lazy initialization and CRUD helpers."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

DEFAULT_USER_ID = "default"
DEFAULT_CASH_BALANCE = 10_000.0
DEFAULT_TICKERS = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META", "JPM", "V", "NFLX"]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _uuid() -> str:
    return str(uuid.uuid4())


class UserProfile(BaseModel):
    id: str = DEFAULT_USER_ID
    cash_balance: float = DEFAULT_CASH_BALANCE
    created_at: str = Field(default_factory=_now_iso)


class WatchlistEntry(BaseModel):
    user_id: str = DEFAULT_USER_ID
    ticker: str
    added_at: str = Field(default_factory=_now_iso)


class Position(BaseModel):
    id: str = Field(default_factory=_uuid)
    user_id: str = DEFAULT_USER_ID
    ticker: str
    quantity: int
    avg_cost: float
    updated_at: str = Field(default_factory=_now_iso)


class Trade(BaseModel):
    id: str = Field(default_factory=_uuid)
    user_id: str = DEFAULT_USER_ID
    ticker: str
    side: str  # "buy" or "sell"
    quantity: int
    price: float
    executed_at: str = Field(default_factory=_now_iso)


class PortfolioSnapshot(BaseModel):
    id: str = Field(default_factory=_uuid)
    user_id: str = DEFAULT_USER_ID
    total_value: float
    recorded_at: str = Field(default_factory=_now_iso)


class ChatMessage(BaseModel):
    id: str = Field(default_factory=_uuid)
    user_id: str = DEFAULT_USER_ID
    role: str  # "user" or "assistant"
    content: str
    actions: Optional[str] = None  # JSON string
    created_at: str = Field(default_factory=_now_iso)


# ---------------------------------------------------------------------------
# Schema DDL
# ---------------------------------------------------------------------------

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users_profile (
    id TEXT PRIMARY KEY,
    cash_balance REAL NOT NULL DEFAULT 10000.0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS watchlist (
    user_id TEXT NOT NULL DEFAULT 'default',
    ticker TEXT NOT NULL,
    added_at TEXT NOT NULL,
    PRIMARY KEY (user_id, ticker)
);

CREATE TABLE IF NOT EXISTS positions (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL DEFAULT 'default',
    ticker TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    avg_cost REAL NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (user_id, ticker)
);

CREATE TABLE IF NOT EXISTS trades (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL DEFAULT 'default',
    ticker TEXT NOT NULL,
    side TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    executed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS portfolio_snapshots (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL DEFAULT 'default',
    total_value REAL NOT NULL,
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL DEFAULT 'default',
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    actions TEXT,
    created_at TEXT NOT NULL
);
"""

# ---------------------------------------------------------------------------
# Database class
# ---------------------------------------------------------------------------


class Database:
    """Synchronous SQLite database with lazy initialization."""

    def __init__(self, db_path: str | Path = "db/finally.db"):
        self._db_path = Path(db_path)
        self._conn: Optional[sqlite3.Connection] = None

    @property
    def connection(self) -> sqlite3.Connection:
        if self._conn is None:
            self._init()
        return self._conn

    def _init(self) -> None:
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._create_tables()
        self._seed_if_empty()

    def _create_tables(self) -> None:
        self._conn.executescript(_SCHEMA_SQL)

    def _seed_if_empty(self) -> None:
        row = self._conn.execute(
            "SELECT COUNT(*) FROM users_profile WHERE id = ?", (DEFAULT_USER_ID,)
        ).fetchone()
        if row[0] > 0:
            return
        now = _now_iso()
        self._conn.execute(
            "INSERT INTO users_profile (id, cash_balance, created_at) VALUES (?, ?, ?)",
            (DEFAULT_USER_ID, DEFAULT_CASH_BALANCE, now),
        )
        for ticker in DEFAULT_TICKERS:
            self._conn.execute(
                "INSERT INTO watchlist (user_id, ticker, added_at) VALUES (?, ?, ?)",
                (DEFAULT_USER_ID, ticker, now),
            )
        self._conn.commit()

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None

    # --- User profile ---

    def get_user_profile(self, user_id: str = DEFAULT_USER_ID) -> Optional[UserProfile]:
        row = self.connection.execute(
            "SELECT id, cash_balance, created_at FROM users_profile WHERE id = ?", (user_id,)
        ).fetchone()
        if row is None:
            return None
        return UserProfile(id=row["id"], cash_balance=row["cash_balance"], created_at=row["created_at"])

    def update_cash_balance(self, new_balance: float, user_id: str = DEFAULT_USER_ID) -> None:
        self.connection.execute(
            "UPDATE users_profile SET cash_balance = ? WHERE id = ?", (new_balance, user_id)
        )
        self.connection.commit()

    # --- Watchlist ---

    def get_watchlist(self, user_id: str = DEFAULT_USER_ID) -> list[WatchlistEntry]:
        rows = self.connection.execute(
            "SELECT user_id, ticker, added_at FROM watchlist WHERE user_id = ? ORDER BY added_at",
            (user_id,),
        ).fetchall()
        return [WatchlistEntry(user_id=r["user_id"], ticker=r["ticker"], added_at=r["added_at"]) for r in rows]

    def add_to_watchlist(self, ticker: str, user_id: str = DEFAULT_USER_ID) -> WatchlistEntry:
        entry = WatchlistEntry(user_id=user_id, ticker=ticker)
        self.connection.execute(
            "INSERT INTO watchlist (user_id, ticker, added_at) VALUES (?, ?, ?)",
            (entry.user_id, entry.ticker, entry.added_at),
        )
        self.connection.commit()
        return entry

    def remove_from_watchlist(self, ticker: str, user_id: str = DEFAULT_USER_ID) -> bool:
        cursor = self.connection.execute(
            "DELETE FROM watchlist WHERE user_id = ? AND ticker = ?", (user_id, ticker)
        )
        self.connection.commit()
        return cursor.rowcount > 0

    # --- Positions ---

    def get_positions(self, user_id: str = DEFAULT_USER_ID) -> list[Position]:
        rows = self.connection.execute(
            "SELECT id, user_id, ticker, quantity, avg_cost, updated_at FROM positions WHERE user_id = ? ORDER BY ticker",
            (user_id,),
        ).fetchall()
        return [
            Position(
                id=r["id"], user_id=r["user_id"], ticker=r["ticker"],
                quantity=r["quantity"], avg_cost=r["avg_cost"], updated_at=r["updated_at"],
            )
            for r in rows
        ]

    def get_position(self, ticker: str, user_id: str = DEFAULT_USER_ID) -> Optional[Position]:
        row = self.connection.execute(
            "SELECT id, user_id, ticker, quantity, avg_cost, updated_at FROM positions WHERE user_id = ? AND ticker = ?",
            (user_id, ticker),
        ).fetchone()
        if row is None:
            return None
        return Position(
            id=row["id"], user_id=row["user_id"], ticker=row["ticker"],
            quantity=row["quantity"], avg_cost=row["avg_cost"], updated_at=row["updated_at"],
        )

    def upsert_position(self, ticker: str, quantity: int, avg_cost: float, user_id: str = DEFAULT_USER_ID) -> Position:
        now = _now_iso()
        existing = self.get_position(ticker, user_id)
        if existing:
            self.connection.execute(
                "UPDATE positions SET quantity = ?, avg_cost = ?, updated_at = ? WHERE user_id = ? AND ticker = ?",
                (quantity, avg_cost, now, user_id, ticker),
            )
            self.connection.commit()
            existing.quantity = quantity
            existing.avg_cost = avg_cost
            existing.updated_at = now
            return existing
        pos = Position(user_id=user_id, ticker=ticker, quantity=quantity, avg_cost=avg_cost, updated_at=now)
        self.connection.execute(
            "INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (pos.id, pos.user_id, pos.ticker, pos.quantity, pos.avg_cost, pos.updated_at),
        )
        self.connection.commit()
        return pos

    def delete_position(self, ticker: str, user_id: str = DEFAULT_USER_ID) -> bool:
        cursor = self.connection.execute(
            "DELETE FROM positions WHERE user_id = ? AND ticker = ?", (user_id, ticker)
        )
        self.connection.commit()
        return cursor.rowcount > 0

    # --- Trades ---

    def create_trade(self, ticker: str, side: str, quantity: int, price: float, user_id: str = DEFAULT_USER_ID) -> Trade:
        trade = Trade(user_id=user_id, ticker=ticker, side=side, quantity=quantity, price=price)
        self.connection.execute(
            "INSERT INTO trades (id, user_id, ticker, side, quantity, price, executed_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (trade.id, trade.user_id, trade.ticker, trade.side, trade.quantity, trade.price, trade.executed_at),
        )
        self.connection.commit()
        return trade

    def get_trades(self, limit: int = 50, user_id: str = DEFAULT_USER_ID) -> list[Trade]:
        rows = self.connection.execute(
            "SELECT id, user_id, ticker, side, quantity, price, executed_at FROM trades WHERE user_id = ? ORDER BY executed_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [
            Trade(
                id=r["id"], user_id=r["user_id"], ticker=r["ticker"],
                side=r["side"], quantity=r["quantity"], price=r["price"], executed_at=r["executed_at"],
            )
            for r in rows
        ]

    # --- Portfolio snapshots ---

    def create_snapshot(self, total_value: float, user_id: str = DEFAULT_USER_ID) -> PortfolioSnapshot:
        snap = PortfolioSnapshot(user_id=user_id, total_value=total_value)
        self.connection.execute(
            "INSERT INTO portfolio_snapshots (id, user_id, total_value, recorded_at) VALUES (?, ?, ?, ?)",
            (snap.id, snap.user_id, snap.total_value, snap.recorded_at),
        )
        self.connection.commit()
        return snap

    def get_snapshots(self, limit: int = 500, user_id: str = DEFAULT_USER_ID) -> list[PortfolioSnapshot]:
        rows = self.connection.execute(
            "SELECT id, user_id, total_value, recorded_at FROM portfolio_snapshots WHERE user_id = ? ORDER BY recorded_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [
            PortfolioSnapshot(
                id=r["id"], user_id=r["user_id"], total_value=r["total_value"], recorded_at=r["recorded_at"],
            )
            for r in rows
        ]

    # --- Chat messages ---

    def create_chat_message(
        self, role: str, content: str, actions: Optional[str] = None, user_id: str = DEFAULT_USER_ID
    ) -> ChatMessage:
        msg = ChatMessage(user_id=user_id, role=role, content=content, actions=actions)
        self.connection.execute(
            "INSERT INTO chat_messages (id, user_id, role, content, actions, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (msg.id, msg.user_id, msg.role, msg.content, msg.actions, msg.created_at),
        )
        self.connection.commit()
        return msg

    def get_chat_messages(self, limit: int = 20, user_id: str = DEFAULT_USER_ID) -> list[ChatMessage]:
        rows = self.connection.execute(
            "SELECT id, user_id, role, content, actions, created_at FROM chat_messages WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [
            ChatMessage(
                id=r["id"], user_id=r["user_id"], role=r["role"],
                content=r["content"], actions=r["actions"], created_at=r["created_at"],
            )
            for r in reversed(rows)  # Return in chronological order
        ]
