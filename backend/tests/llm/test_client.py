"""Tests for the LLM client."""

import json
from unittest.mock import MagicMock, patch

import pytest

from app.llm.client import get_llm_response
from app.llm.schemas import LLMResponse


class TestGetLLMResponse:
    def test_missing_api_key(self):
        with patch.dict("os.environ", {"OPENROUTER_API_KEY": ""}, clear=False):
            with pytest.raises(ValueError, match="OPENROUTER_API_KEY"):
                get_llm_response([{"role": "user", "content": "hi"}])

    def test_successful_response(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps({
            "message": "Hello from LLM",
            "trades": [],
            "watchlist_changes": [],
        })

        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}, clear=False):
            with patch("app.llm.client.litellm.completion", return_value=mock_response):
                result = get_llm_response([{"role": "user", "content": "hi"}])

        assert isinstance(result, LLMResponse)
        assert result.message == "Hello from LLM"
        assert result.trades == []

    def test_response_with_trades(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = json.dumps({
            "message": "Buying AAPL",
            "trades": [{"ticker": "AAPL", "side": "buy", "quantity": 10}],
        })

        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}, clear=False):
            with patch("app.llm.client.litellm.completion", return_value=mock_response):
                result = get_llm_response([{"role": "user", "content": "buy 10 AAPL"}])

        assert len(result.trades) == 1
        assert result.trades[0].ticker == "AAPL"

    def test_invalid_json_response(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "not json at all"

        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}, clear=False):
            with patch("app.llm.client.litellm.completion", return_value=mock_response):
                with pytest.raises(ValueError, match="invalid JSON"):
                    get_llm_response([{"role": "user", "content": "hi"}])

    def test_empty_response(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = ""

        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}, clear=False):
            with patch("app.llm.client.litellm.completion", return_value=mock_response):
                with pytest.raises(ValueError, match="empty response"):
                    get_llm_response([{"role": "user", "content": "hi"}])

    def test_api_call_failure(self):
        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}, clear=False):
            with patch("app.llm.client.litellm.completion", side_effect=Exception("API down")):
                with pytest.raises(ValueError, match="LLM API call failed"):
                    get_llm_response([{"role": "user", "content": "hi"}])

    def test_schema_mismatch(self):
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        # Valid JSON but missing required "message" field
        mock_response.choices[0].message.content = json.dumps({"trades": []})

        with patch.dict("os.environ", {"OPENROUTER_API_KEY": "test-key"}, clear=False):
            with patch("app.llm.client.litellm.completion", return_value=mock_response):
                with pytest.raises(ValueError, match="doesn't match schema"):
                    get_llm_response([{"role": "user", "content": "hi"}])
