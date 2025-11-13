"""Agent interfaces for dummy data generation."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol

from dummy_data.core.graph import FieldMetadata
from dummy_data.core.schema_loader import TableSchema


@dataclass
class AgentTaskContext:
    """Structured context describing the table to populate."""

    theme: str
    table_id: str
    table_name: str
    schema: TableSchema
    lookup_fields: List[FieldMetadata]
    placeholders: List[Dict[str, Any]]
    existing_rows: List[Dict[str, Any]]
    row_count: int = 5
    validator_feedback: List[str] = field(default_factory=list)
    initial_prompt: Optional[str] = None

    def build_user_prompt(self) -> str:
        """Render a human-readable prompt for the agent."""

        column_lines = [
            f"- {col.name}: {col.type_hint or 'Provide a realistic value'}"
            for col in self.schema.columns
            if not col.is_marker
        ]

        lookup_lines = []
        for field in self.lookup_fields:
            if field.lookup_table_name and field.lookup_field_name:
                lookup_lines.append(
                    f"- Column '{field.name}' must reference field '{field.lookup_field_name}' on table '{field.lookup_table_name}'."
                )

        placeholder_summary = json.dumps(self.placeholders, indent=2) if self.placeholders else "[]"
        existing_summary = json.dumps(self.existing_rows, indent=2) if self.existing_rows else "[]"
        feedback = "\n".join(self.validator_feedback)
        extra_prompt = f"Additional instructions:\n{self.initial_prompt}\n" if self.initial_prompt else ""

        return (
            f"Theme: {self.theme}\n"
            f"Target table: {self.table_name} ({self.table_id})\n"
            f"Generate {self.row_count} distinct rows that satisfy the column hints below.\n"
            f"{extra_prompt}"
            "Columns:\n"
            + "\n".join(column_lines)
            + "\n"
            + ("Lookup constraints:\n" + "\n".join(lookup_lines) + "\n" if lookup_lines else "")
            + "Existing rows (may be partial placeholders):\n"
            + existing_summary
            + "\nPlaceholders derived from dependent tables:\n"
            + placeholder_summary
            + ("\nValidator feedback to resolve:\n" + feedback if feedback else "")
            + "\nReturn ONLY a JSON array of objects keyed by the exact column names."
        )


@dataclass
class AgentResult:
    """Result from an agent generation step."""

    rows: List[Dict[str, Any]]
    raw_response: str


class AgentInterface(Protocol):
    """Protocol for agent implementations."""

    def generate_rows(self, context: AgentTaskContext, system_prompt: str) -> AgentResult:
        ...


class ConsoleAgent:
    """Simple console-based agent for manual testing."""

    def generate_rows(self, context: AgentTaskContext, system_prompt: str) -> AgentResult:
        print("\n=== SYSTEM PROMPT ===")
        print(system_prompt)
        print("\n=== USER PROMPT ===")
        print(context.build_user_prompt())
        print("\nEnter JSON array response (end with blank line):")
        lines: List[str] = []
        while True:
            line = input()
            if not line:
                break
            lines.append(line)
        raw = "\n".join(lines)
        return AgentResult(rows=_parse_rows(raw), raw_response=raw)


class ClaudeCodeAgent:
    """Adapter around the ClaudeCode SDK."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-3-5-sonnet-20240620",
        max_output_tokens: int = 2000,
    ):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY") or os.getenv("CLAUDE_API_KEY")
        if not self.api_key:
            raise RuntimeError("Anthropic API key not provided. Set ANTHROPIC_API_KEY before use.")
        self.model = model
        self.max_output_tokens = max_output_tokens
        self._client = None

    def generate_rows(self, context: AgentTaskContext, system_prompt: str) -> AgentResult:
        client = self._ensure_client()
        user_prompt = context.build_user_prompt()
        response = client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            max_tokens=self.max_output_tokens,
        )

        raw = "".join(
            block.text for block in getattr(response, "content", []) if getattr(block, "type", "") == "text"
        )

        return AgentResult(rows=_parse_rows(raw), raw_response=raw)

    def _ensure_client(self):
        if self._client is None:
            try:
                from anthropic import Anthropic
            except ImportError as exc:
                raise RuntimeError(
                    "Anthropic SDK not installed. Install 'anthropic' to use ClaudeCodeAgent."
                ) from exc

            self._client = Anthropic(api_key=self.api_key)
        return self._client


def _parse_rows(raw: str) -> List[Dict[str, Any]]:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Agent did not return valid JSON: {exc}") from exc

    if not isinstance(data, list):
        raise ValueError("Expected agent to return a JSON array of row objects")

    rows: List[Dict[str, Any]] = []
    for entry in data:
        if not isinstance(entry, dict):
            raise ValueError("Each entry must be an object with column keys")
        rows.append(entry)
    return rows
