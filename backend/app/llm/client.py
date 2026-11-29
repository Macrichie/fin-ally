"""LiteLLM wrapper for calling the LLM via OpenRouter."""

from __future__ import annotations

import json
import logging
import os

import litellm

from .schemas import LLMResponse

logger = logging.getLogger(__name__)

MODEL = "openrouter/openai/gpt-oss-120b"


def get_llm_response(messages: list[dict]) -> LLMResponse:
    """Call the LLM via LiteLLM/OpenRouter and return a structured response.

    Raises ValueError if the LLM returns invalid JSON or the response doesn't
    match the expected schema.
    """
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    try:
        response = litellm.completion(
            model=MODEL,
            messages=messages,
            api_key=api_key,
            response_format={"type": "json_object"},
        )
    except Exception as e:
        logger.error("LLM API call failed: %s", e)
        raise ValueError(f"LLM API call failed: {e}") from e

    raw_content = response.choices[0].message.content
    if not raw_content:
        raise ValueError("LLM returned empty response")

    try:
        data = json.loads(raw_content)
    except json.JSONDecodeError as e:
        logger.error("LLM returned invalid JSON: %s", raw_content[:500])
        raise ValueError(f"LLM returned invalid JSON: {e}") from e

    try:
        return LLMResponse.model_validate(data)
    except Exception as e:
        logger.error("LLM response doesn't match schema: %s", e)
        raise ValueError(f"LLM response doesn't match schema: {e}") from e
