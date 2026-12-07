"""Tests for market data source factory."""

import os
import pytest
from unittest.mock import patch

from app.market.cache import PriceCache
from app.market.factory import create_market_data_source
from app.market.massive_client import MassiveDataSource
from app.market.simulator import SimulatorDataSource


class TestFactory:
    """Tests for create_market_data_source factory."""

    def test_production_requires_api_key(self):
        with patch.dict(os.environ, {"APP_ENV": "production"}, clear=True):
            with pytest.raises(ValueError, match="requires MASSIVE_API_KEY"):
                create_market_data_source(PriceCache())

    @pytest.mark.parametrize("mode", ["auto", "simulated"])
    def test_production_rejects_simulation(self, mode):
        with patch.dict(os.environ, {"APP_ENV": "production", "MARKET_DATA_MODE": mode, "MASSIVE_API_KEY": "test-key"}, clear=True):
            with pytest.raises(ValueError, match="Production requires"):
                create_market_data_source(PriceCache())

    def test_production_uses_real_provider(self):
        with patch.dict(os.environ, {"APP_ENV": "production", "MASSIVE_API_KEY": "test-key"}, clear=True):
            assert isinstance(create_market_data_source(PriceCache()), MassiveDataSource)

    def test_live_mode_rejects_placeholder_key(self):
        with patch.dict(os.environ, {"MARKET_DATA_MODE": "live", "MASSIVE_API_KEY": "your-massive-api-key-here"}, clear=True):
            with pytest.raises(ValueError, match="requires MASSIVE_API_KEY"):
                create_market_data_source(PriceCache())

    def test_explicit_development_simulator_with_key(self):
        with patch.dict(os.environ, {"MARKET_DATA_MODE": "simulated", "MASSIVE_API_KEY": "test-key"}, clear=True):
            assert isinstance(create_market_data_source(PriceCache()), SimulatorDataSource)

    def test_creates_simulator_when_no_api_key(self):
        """Test that simulator is created when MASSIVE_API_KEY is not set."""
        cache = PriceCache()

        with patch.dict(os.environ, {}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, SimulatorDataSource)

    def test_creates_simulator_when_api_key_empty(self):
        """Test that simulator is created when MASSIVE_API_KEY is empty."""
        cache = PriceCache()

        with patch.dict(os.environ, {"MASSIVE_API_KEY": ""}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, SimulatorDataSource)

    def test_creates_simulator_when_api_key_whitespace(self):
        """Test that simulator is created when MASSIVE_API_KEY is whitespace."""
        cache = PriceCache()

        with patch.dict(os.environ, {"MASSIVE_API_KEY": "   "}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, SimulatorDataSource)

    def test_creates_massive_when_api_key_set(self):
        """Test that Massive client is created when MASSIVE_API_KEY is set."""
        cache = PriceCache()

        with patch.dict(os.environ, {"MASSIVE_API_KEY": "test-key"}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, MassiveDataSource)

    def test_massive_receives_api_key(self):
        """Test that Massive client receives the API key."""
        cache = PriceCache()

        with patch.dict(os.environ, {"MASSIVE_API_KEY": "test-key-123"}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, MassiveDataSource)
        assert source._api_key == "test-key-123"

    def test_simulator_receives_cache(self):
        """Test that simulator receives the cache reference."""
        cache = PriceCache()

        with patch.dict(os.environ, {}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, SimulatorDataSource)
        assert source._cache is cache

    def test_massive_receives_cache(self):
        """Test that Massive client receives the cache reference."""
        cache = PriceCache()

        with patch.dict(os.environ, {"MASSIVE_API_KEY": "test-key"}, clear=True):
            source = create_market_data_source(cache)

        assert isinstance(source, MassiveDataSource)
        assert source._cache is cache
