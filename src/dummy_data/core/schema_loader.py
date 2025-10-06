"""Helpers for loading migration templates and column type hints."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


TYPE_HINT_MARKER = "TYPE_HINT_DELETE_BEFORE_UPLOAD"


@dataclass
class ColumnSchema:
    """Represents a column in a migration template."""

    name: str
    type_hint: str
    is_required: bool
    is_marker: bool = False

    @property
    def normalized_type(self) -> str:
        """Return a simplified type identifier from the type hint."""

        hint = (self.type_hint or "").upper()
        if "LOOKUP" in hint:
            return "LOOKUP"
        if "ENUM" in hint:
            return "ENUM"
        if "NUMBER" in hint:
            return "NUMBER"
        if "DATE" in hint or "DATETIME" in hint:
            return "DATE"
        if "BOOLEAN" in hint:
            return "BOOLEAN"
        if "ARRAY" in hint:
            return "ARRAY"
        return "TEXT"


@dataclass
class TableSchema:
    """Schema definition for a table including column type hints."""

    table_name: str
    columns: List[ColumnSchema]

    def get_column(self, column_name: str) -> Optional[ColumnSchema]:
        """Find a column by name."""

        for column in self.columns:
            if column.name == column_name:
                return column
        return None

    @property
    def header(self) -> List[str]:
        return [column.name for column in self.columns]

    @property
    def type_hint_row(self) -> List[str]:
        return [column.type_hint for column in self.columns]


def _parse_table_schema(template_path: Path) -> TableSchema:
    """Parse a single migration template CSV."""

    with template_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        rows = list(reader)

    if not rows:
        raise ValueError(f"Template {template_path} is empty")

    header = rows[0]
    type_hints = rows[1] if len(rows) > 1 else ["" for _ in header]

    columns: List[ColumnSchema] = []
    for name, hint in zip(header, type_hints):
        normalized_hint = hint.strip()
        is_required = normalized_hint.upper().startswith("REQUIRED")
        columns.append(
            ColumnSchema(
                name=name,
                type_hint=normalized_hint,
                is_required=is_required,
                is_marker=name == TYPE_HINT_MARKER,
            )
        )

    table_name = template_path.stem
    return TableSchema(table_name=table_name, columns=columns)


def load_migration_templates(migration_dir: Path) -> Dict[str, TableSchema]:
    """Load all migration templates from a directory."""

    if not migration_dir.exists():
        raise FileNotFoundError(f"Migration directory not found: {migration_dir}")

    schemas: Dict[str, TableSchema] = {}

    for template_path in sorted(migration_dir.glob("*.csv")):
        schema = _parse_table_schema(template_path)
        schemas[schema.table_name] = schema

    return schemas
