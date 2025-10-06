"""OpenAI agent that prompts for CSV output without structured enforcement."""

from __future__ import annotations

import csv
import io
import os
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from .agent import AgentConfig, AgentError, AgentResponse, OpenAIResponsesAgent


CSV_CODE_BLOCK_PATTERN = re.compile(r"```(?:csv)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


@dataclass
class CsvAgentConfig(AgentConfig):
    max_attempts: int = 2


class OpenAICsvAgent:
    """Wrapper around the OpenAI Responses API requesting CSV output."""

    def __init__(self, config: Optional[CsvAgentConfig] = None, api_key: Optional[str] = None):
        self.config = config or CsvAgentConfig()
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise AgentError("OPENAI_API_KEY environment variable is not set")
        self._client = None

    def generate_rows(
        self,
        system_prompt: str,
        user_prompt: str,
        csv_template: str,
        expected_header: List[str],
        expected_type_hints: List[str],
        expected_rows: int,
    ) -> AgentResponse:
        client = self._ensure_client()

        prompt = f"{user_prompt}\n\nCSV TEMPLATE:\n```csv\n{csv_template}\n```"

        attempts_remaining = self.config.max_attempts
        last_error: Optional[str] = None

        while attempts_remaining > 0:
            attempts_remaining -= 1
            try:
                response = client.responses.create(
                    model=self.config.model,
                    input=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                )
            except Exception as exc:  # pylint: disable=broad-except
                last_error = str(exc)
                continue

            raw_text = _extract_response_text(response)

            try:
                rows = _parse_csv_rows(raw_text, expected_header, expected_type_hints, expected_rows)
                return AgentResponse(rows=rows, raw=raw_text)
            except AgentError as exc:
                last_error = str(exc)
                prompt = (
                    f"The previous response was invalid because: {exc}.\n"
                    "Please try again. Remember to return only CSV with the same header and type hint row."
                    f"\n\nCSV TEMPLATE:\n```csv\n{csv_template}\n```"
                )

        raise AgentError(f"OpenAI API request failed after retries: {last_error}")

    def _ensure_client(self):
        if self._client is None:
            try:
                from openai import OpenAI  # type: ignore
            except ImportError as exc:  # pragma: no cover - optional dependency
                raise AgentError(
                    "The 'openai' package is required for OpenAICsvAgent. Install it via 'pip install openai'."
                ) from exc

            self._client = OpenAI(api_key=self.api_key)
        return self._client


def _extract_response_text(response: Any) -> str:
    """Extract text content from Responses API result."""

    try:
        return OpenAIResponsesAgent._extract_response_text(response)  # type: ignore[attr-defined]
    except AttributeError:
        raise AgentError("Unable to extract text from OpenAI response object")


def _parse_csv_rows(
    raw_text: str,
    expected_header: List[str],
    expected_type_hints: List[str],
    expected_count: int,
) -> List[Dict[str, Any]]:
    """Parse CSV output from the model into row dictionaries."""

    csv_text = _extract_csv_block(raw_text)
    if not csv_text:
        raise AgentError("Response did not contain a CSV block")

    reader = csv.reader(io.StringIO(csv_text))
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        raise AgentError("CSV response was empty")

    header_index = _find_header_index(rows, expected_header)
    if header_index is None:
        raise AgentError("CSV response missing expected header row")

    data = rows[header_index:]
    if len(data) < 2:
        raise AgentError("CSV response missing type hint row")

    header = data[0]
    type_hints = data[1]
    data_rows = data[2:]

    if header != expected_header:
        raise AgentError("Header row does not match template")

    if len(type_hints) != len(expected_type_hints) or any(
        left.strip() != right for left, right in zip(type_hints, expected_type_hints)
    ):
        raise AgentError("Type hint row does not match template")

    if len(data_rows) < expected_count:
        raise AgentError("CSV response returned fewer data rows than requested")

    trimmed_rows = data_rows[:expected_count]

    result: List[Dict[str, Any]] = []
    for row in trimmed_rows:
        padded = (row + [""] * len(header))[: len(header)]
        result.append(dict(zip(header, padded)))

    return result


def _extract_csv_block(raw_text: str) -> str:
    match = CSV_CODE_BLOCK_PATTERN.search(raw_text)
    if match:
        return match.group(1).strip()
    return raw_text.strip()


def _find_header_index(rows: List[List[str]], expected_header: List[str]) -> Optional[int]:
    for index, row in enumerate(rows):
        if row == expected_header:
            return index
    return None
