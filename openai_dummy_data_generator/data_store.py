"""State management for OpenAI structured dummy data generation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from dummy_data_generator.graph import DependencyGraph, FieldMetadata


def _normalize_value(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


@dataclass
class RowRecord:
    values: Dict[str, Any] = field(default_factory=dict)
    is_placeholder: bool = True
    sources: List[str] = field(default_factory=list)

    def merge(self, new_values: Dict[str, Any], source: Optional[str] = None):
        for key, value in new_values.items():
            if value is None:
                continue
            self.values[key] = value
        if source:
            self.sources.append(source)
        self.is_placeholder = False


@dataclass
class TableState:
    table_id: str
    table_name: str
    rows: List[RowRecord] = field(default_factory=list)

    def add_row(self, record: RowRecord):
        self.rows.append(record)

    def iter_rows(self) -> Iterable[RowRecord]:
        return iter(self.rows)

    def placeholders(self) -> List[RowRecord]:
        return [row for row in self.rows if row.is_placeholder]

    def non_placeholders(self) -> List[RowRecord]:
        return [row for row in self.rows if not row.is_placeholder]


@dataclass
class GenerationBatch:
    records: List[RowRecord]
    templates: List[Dict[str, Any]]


class StructuredDataStore:
    """Tracks table rows and manages lookup propagation."""

    def __init__(self, graph: DependencyGraph):
        self.graph = graph
        self._tables: Dict[str, TableState] = {
            tid: TableState(tid, table.table_name) for tid, table in graph.tables.items()
        }
        self._lookup_index: Dict[tuple, RowRecord] = {}

    def table_state(self, table_id: str) -> TableState:
        return self._tables[table_id]

    def existing_values(self, table_id: str) -> List[Dict[str, Any]]:
        return [dict(row.values) for row in self._tables[table_id].non_placeholders()]

    def prepare_generation_batches(
        self, table_id: str, target_count: int, batch_size: int = 50
    ) -> List[GenerationBatch]:
        state = self._tables[table_id]
        placeholders = state.placeholders()
        non_placeholder_count = len(state.non_placeholders())

        total_required = max(target_count, len(placeholders) + non_placeholder_count)

        additional_needed = max(total_required - (non_placeholder_count + len(placeholders)), 0)
        for _ in range(additional_needed):
            record = RowRecord()
            state.add_row(record)
            placeholders.append(record)

        if not placeholders:
            return []

        batches: List[GenerationBatch] = []
        for start in range(0, len(placeholders), batch_size):
            batch_records = placeholders[start : start + batch_size]
            templates = [dict(record.values) for record in batch_records]
            batches.append(GenerationBatch(records=batch_records, templates=templates))

        return batches

    def apply_generated_batch(
        self,
        table_id: str,
        records: List[RowRecord],
        generated_rows: List[Dict[str, Any]],
        source: str,
    ):
        if len(records) != len(generated_rows):
            raise ValueError("Generated row count does not match requested batch size")

        for record, generated in zip(records, generated_rows):
            cleaned = self._clean_row(generated)
            record.merge(cleaned, source=source)
            self._register_lookup_values(table_id, record)

    def ensure_lookup_value(
        self,
        field: FieldMetadata,
        generated_value: Any,
        source: str = "backfill",
    ):
        if generated_value in (None, ""):
            return

        target_table_id = field.lookup_table_id
        target_field_name = field.lookup_field_name
        if not target_table_id or not target_field_name:
            return

        key = (target_table_id, target_field_name, _normalize_value(generated_value))
        if key in self._lookup_index:
            return

        placeholder = RowRecord(values={target_field_name: generated_value}, is_placeholder=True, sources=[source])
        self._lookup_index[key] = placeholder
        self._tables[target_table_id].add_row(placeholder)

    def _register_lookup_values(self, table_id: str, record: RowRecord):
        for key, value in record.values.items():
            if value in (None, ""):
                continue
            self._lookup_index[(table_id, key, _normalize_value(value))] = record

    @staticmethod
    def _clean_row(row: Dict[str, Any]) -> Dict[str, Any]:
        return {key: ("" if value is None else value) for key, value in row.items()}
