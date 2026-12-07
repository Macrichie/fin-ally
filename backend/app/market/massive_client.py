"""Massive (Polygon.io) API client for real market data."""

from __future__ import annotations

import asyncio
import logging
import math
import time
from numbers import Real

from massive import RESTClient
from massive.rest.models import SnapshotMarketType

from .cache import PriceCache
from .interface import MarketDataSource

logger = logging.getLogger(__name__)


class MassiveDataSource(MarketDataSource):
    """MarketDataSource backed by the Massive (Polygon.io) REST API.

    Polls GET /v2/snapshot/locale/us/markets/stocks/tickers for all watched
    tickers in a single API call, then writes results to the PriceCache.

    Requires a subscription with stock snapshots. Data recency depends on
    subscription entitlements; the UI exposes the actual quote timestamp.
    """

    def __init__(
        self,
        api_key: str,
        price_cache: PriceCache,
        poll_interval: float = 15.0,
    ) -> None:
        self._api_key = api_key
        self._cache = price_cache
        self._interval = poll_interval
        self._tickers: list[str] = []
        self._task: asyncio.Task | None = None
        self._client: RESTClient | None = None
        self.last_success: float | None = None
        self.error: str | None = None

    async def start(self, tickers: list[str]) -> None:
        self._client = RESTClient(api_key=self._api_key, connect_timeout=5, read_timeout=10, retries=2)
        self._tickers = list(tickers)

        # Do an immediate first poll so the cache has data right away
        await self._poll_once()

        self._task = asyncio.create_task(self._poll_loop(), name="massive-poller")
        logger.info(
            "Massive poller started: %d tickers, %.1fs interval",
            len(tickers),
            self._interval,
        )

    async def stop(self) -> None:
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._task = None
        self._client = None
        logger.info("Massive poller stopped")

    async def add_ticker(self, ticker: str) -> None:
        ticker = ticker.upper().strip()
        if ticker not in self._tickers:
            self._tickers.append(ticker)
            logger.info("Massive: added ticker %s (will appear on next poll)", ticker)

    async def remove_ticker(self, ticker: str) -> None:
        ticker = ticker.upper().strip()
        self._tickers = [t for t in self._tickers if t != ticker]
        self._cache.remove(ticker)
        logger.info("Massive: removed ticker %s", ticker)

    def get_tickers(self) -> list[str]:
        return list(self._tickers)

    # --- Internal ---

    async def _poll_loop(self) -> None:
        """Poll on interval. First poll already happened in start()."""
        while True:
            await asyncio.sleep(self._interval)
            await self._poll_once()

    async def _poll_once(self) -> None:
        """Execute one poll cycle: fetch snapshots, update cache."""
        if not self._tickers or not self._client:
            return

        try:
            # The Massive RESTClient is synchronous — run in a thread to
            # avoid blocking the event loop.
            snapshots = await asyncio.to_thread(self._fetch_snapshots)
            processed = 0
            for snap in snapshots:
                try:
                    if snap.ticker not in self._tickers:
                        continue
                    # Starter snapshots may omit last_trade. Prefer the latest
                    # minute bar, then the daily bar, then the previous close.
                    candidates = [
                        (getattr(snap, "last_trade", None), "price", "sip_timestamp"),
                        (getattr(snap, "min", None), "close", "timestamp"),
                        (getattr(snap, "day", None), "close", "timestamp"),
                        (getattr(snap, "prev_day", None), "close", "timestamp"),
                    ]
                    price = timestamp = None
                    for bar, price_field, time_field in candidates:
                        value = getattr(bar, price_field, None)
                        raw_time = getattr(bar, time_field, None)
                        if not isinstance(raw_time, Real):
                            raw_time = getattr(bar, "timestamp", None)
                        if not isinstance(raw_time, Real) and bar is not getattr(snap, "prev_day", None):
                            raw_time = getattr(snap, "updated", None)
                        if (isinstance(value, Real) and math.isfinite(value) and value > 0
                                and isinstance(raw_time, Real) and math.isfinite(raw_time) and raw_time > 0):
                            price = float(value)
                            timestamp = self._unix_seconds(raw_time)
                            break
                    if price is None or timestamp is None:
                        continue
                    baseline = getattr(getattr(snap, "prev_day", None), "close", None)
                    if not isinstance(baseline, Real) or not math.isfinite(baseline) or baseline <= 0:
                        baseline = None
                    previous = self._cache.get(snap.ticker)
                    if previous and (timestamp < previous.timestamp or (
                        timestamp == previous.timestamp and price == previous.price
                        and baseline == previous.previous_close
                    )):
                        processed += 1
                        continue
                    self._cache.update(
                        ticker=snap.ticker,
                        price=price,
                        timestamp=timestamp,
                        previous_close=baseline,
                    )
                    processed += 1
                except (AttributeError, TypeError) as e:
                    logger.warning(
                        "Skipping snapshot for %s: %s",
                        getattr(snap, "ticker", "???"),
                        e,
                    )
            logger.debug("Massive poll: updated %d/%d tickers", processed, len(self._tickers))
            self.last_success = time.time()
            self.error = None if processed or not self._tickers else "No quotes returned. Check symbol availability and snapshot access."

        except Exception as e:
            # Provider exceptions may contain a request URL with the API key.
            self.error = "Market data unavailable. Check your API key, snapshot access, and connection."
            logger.error("Massive poll failed (%s)", type(e).__name__)
            # Don't re-raise — the loop will retry on the next interval.
            # Common failures: 401 (bad key), 429 (rate limit), network errors.

    @staticmethod
    def _unix_seconds(timestamp: float) -> float:
        if timestamp >= 1e17:  # Nanoseconds (snapshot.updated, last trade)
            return timestamp / 1e9
        if timestamp >= 1e14:  # Microseconds
            return timestamp / 1e6
        if timestamp >= 1e11:  # Milliseconds (minute aggregates)
            return timestamp / 1e3
        return float(timestamp)

    def _fetch_snapshots(self) -> list:
        """Synchronous call to the Massive REST API. Runs in a thread."""
        return self._client.get_snapshot_all(
            market_type=SnapshotMarketType.STOCKS,
            tickers=self._tickers,
        )
