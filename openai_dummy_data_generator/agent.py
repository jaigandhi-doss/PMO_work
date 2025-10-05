"""OpenAI Responses API agent with structured outputs."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


class AgentError(RuntimeError):
    """Raised when the OpenAI agent cannot fulfill a request."""


@dataclass
class AgentResponse:
    rows: List[Dict[str, Any]]
    raw: str


@dataclass
class AgentConfig:
    model: str = "gpt-5-mini-2025-08-07"


class OpenAIResponsesAgent:
    """Thin wrapper around the OpenAI Responses API using structured outputs."""

    def __init__(self, config: Optional[AgentConfig] = None, api_key: Optional[str] = None):
        self.config = config or AgentConfig()
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise AgentError("OPENAI_API_KEY environment variable is not set")
        self._client = None

    def generate_rows(
        self,
        system_prompt: str,
        user_prompt: str,
        schema_name: str,
        json_schema: Dict[str, Any],
    ) -> AgentResponse:
        client = self._ensure_client()

        payload = {
            "model": self.config.model,
            "input": self._build_messages(system_prompt, user_prompt),
        }

        text_config = {
            "format": {
                "type": "json_schema",
                "name": schema_name,
                "schema": json_schema,
            }
        }

        try:
            response = client.responses.create(
                **payload,
                text=text_config,
            )
        except TypeError as type_err:
            # Fallback for older SDK versions that expect `response_format` instead of `text`.
            try:
                response = client.responses.create(
                    **payload,
                    response_format={
                        "type": "json_schema",
                        "json_schema": {
                            "name": schema_name,
                            "schema": json_schema,
                        },
                    },
                )
            except Exception as exc:  # pylint: disable=broad-except
                raise AgentError(f"OpenAI API request failed: {exc}") from exc
        except Exception as exc:  # pylint: disable=broad-except
            raise AgentError(f"OpenAI API request failed: {exc}") from exc

        raw = self._extract_response_text(response)

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise AgentError(f"OpenAI response was not valid JSON: {exc}") from exc

        if isinstance(payload, list):
            rows_payload = payload
        elif isinstance(payload, dict) and "rows" in payload:
            rows_payload = payload["rows"]
        else:
            raise AgentError("Structured output must be an object with a 'rows' array")

        if not isinstance(rows_payload, list):
            raise AgentError("Structured output 'rows' must be a JSON array")

        parsed_rows: List[Dict[str, Any]] = []
        for index, entry in enumerate(rows_payload):
            if not isinstance(entry, dict):
                raise AgentError(f"Row {index} is not a JSON object")
            parsed_rows.append(entry)

        return AgentResponse(rows=parsed_rows, raw=raw)

    def _ensure_client(self):
        if self._client is None:
            try:
                from openai import OpenAI  # type: ignore
            except ImportError as exc:  # pragma: no cover - optional dependency
                raise AgentError(
                    "The 'openai' package is required for OpenAIResponsesAgent. Install it via 'pip install openai'."
                ) from exc

            self._client = OpenAI(api_key=self.api_key)
        return self._client

    @staticmethod
    def _build_messages(system_prompt: str, user_prompt: str) -> List[Dict[str, Any]]:
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    @staticmethod
    def _extract_response_text(response: Any) -> str:
        """Handle variations in the Responses API SDK response shape."""

        if hasattr(response, "output"):
            output = getattr(response, "output")
            if isinstance(output, list) and output:
                content = getattr(output[0], "content", None)
                if isinstance(content, list) and content:
                    text = getattr(content[0], "text", None)
                    if isinstance(text, str):
                        return text
        if hasattr(response, "output_text"):
            text = getattr(response, "output_text")
            if isinstance(text, str):
                return text
        if hasattr(response, "content"):
            content = getattr(response, "content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "\n".join(str(part) for part in content)
        raise AgentError("Unable to extract text from OpenAI response object")
