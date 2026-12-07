"""Data models for market data."""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class PriceUpdate:
    """Immutable snapshot of a single ticker's price at a point in time."""

    ticker: str
    price: float
    previous_price: float
    timestamp: float = field(default_factory=time.time)  # Unix seconds
    previous_close: float | None = None  # Previous session close for daily change

    @property
    def change(self) -> float:
        """Daily change when previous close is available, otherwise tick change."""
        baseline = self.previous_close if self.previous_close is not None else self.previous_price
        return round(self.price - baseline, 4)

    @property
    def change_percent(self) -> float:
        """Daily percentage change, falling back to tick change for simulation."""
        baseline = self.previous_close if self.previous_close is not None else self.previous_price
        if baseline == 0:
            return 0.0
        return round((self.price - baseline) / baseline * 100, 4)

    @property
    def direction(self) -> str:
        """'up', 'down', or 'flat'."""
        if self.price > self.previous_price:
            return "up"
        elif self.price < self.previous_price:
            return "down"
        return "flat"

    def to_dict(self) -> dict:
        """Serialize for JSON / SSE transmission."""
        return {
            "ticker": self.ticker,
            "price": self.price,
            "previous_price": self.previous_price,
            "timestamp": self.timestamp,
            "change": self.change,
            "change_percent": self.change_percent,
            "direction": self.direction,
        }
