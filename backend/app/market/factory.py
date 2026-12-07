"""Factory for creating market data sources."""

from __future__ import annotations

import logging
import os

from .cache import PriceCache
from .interface import MarketDataSource
from .massive_client import MassiveDataSource
from .simulator import SimulatorDataSource

logger = logging.getLogger(__name__)


def create_market_data_source(price_cache: PriceCache) -> MarketDataSource:
    """Create the appropriate market data source based on environment variables.

    Production requires live mode and a server-side MASSIVE_API_KEY.
    Development auto mode uses Massive when configured, otherwise the simulator.
    Explicit simulated mode is available only outside production.

    Returns an unstarted source. Caller must await source.start(tickers).
    """
    api_key = os.environ.get("MASSIVE_API_KEY", "").strip()
    production = os.environ.get("APP_ENV", "development").lower() == "production"
    mode = os.environ.get("MARKET_DATA_MODE", "live" if production else "auto").lower()
    if mode not in {"auto", "live", "simulated"}:
        raise ValueError("MARKET_DATA_MODE must be live, simulated, or auto")
    if production and mode != "live":
        raise ValueError("Production requires MARKET_DATA_MODE=live")
    if api_key.startswith("your-"):
        api_key = ""
    if mode == "live" and not api_key:
        raise ValueError("Live market data requires MASSIVE_API_KEY in the server environment")

    if api_key and mode != "simulated":
        logger.info("Market data source: Massive API (real data)")
        return MassiveDataSource(api_key=api_key, price_cache=price_cache)
    else:
        logger.info("Market data source: GBM Simulator")
        return SimulatorDataSource(price_cache=price_cache)
