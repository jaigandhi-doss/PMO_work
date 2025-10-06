"""State container for generated rows and lookup backfilling."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

from dummy_data.core.graph import DependencyGraph, FieldMetadata
from dummy_data.core.schema_loader import TYPE_HINT_MARKER


def _normalize_value(value: object) -> str:
    """Normalize values for key comparisons."""

    if value is None:
        return ""
    return str(value).strip()


@dataclass
class RowRecord:
    """Represents a single row tracked in the data store."""

    values: Dict[str, object]
    is_placeholder: bool = False
    sources: List[str] = field(default_factory=list)

    def merge(self, new_values: Dict[str, object], source: Optional[str] = None):
        """Merge in new values and optionally track the source."""

        for key, value in new_values.items():
            if value is None or key == TYPE_HINT_MARKER:
                continue
            self.values[key] = value
        if source:
            self.sources.append(source)
        self.is_placeholder = False


class TableState:
    """Holds row records for a table."""

    def __init__(self, table_id: str, table_name: str):
        self.table_id = table_id
        self.table_name = table_name
        self.rows: List[RowRecord] = []

    def add_row(self, record: RowRecord):
        self.rows.append(record)

    def iter_rows(self) -> Iterable[RowRecord]:
        return iter(self.rows)

    def placeholders(self) -> List[RowRecord]:
        return [row for row in self.rows if row.is_placeholder]


class DataStore:
    """Maintains generated data and manages lookup backflow."""

    def __init__(self, graph: DependencyGraph):
        self.graph = graph
        self._tables: Dict[str, TableState] = {
            tid: TableState(tid, table.table_name) for tid, table in graph.tables.items()
        }
        self._lookup_index: Dict[tuple, RowRecord] = {}

    def table_state(self, table_id: str) -> TableState:
        return self._tables[table_id]

    def record_rows(self, table_id: str, rows: Iterable[Dict[str, object]], source: str = "agent"):
        """Record fully generated rows, merging placeholders where applicable."""

        for row in rows:
            matched = self._merge_with_placeholders(table_id, row, source)
            if matched:
                continue
            record = RowRecord(values=_clean_row(row), is_placeholder=False, sources=[source])
            self._register_record(table_id, record)

    def ensure_lookup_value(
        self,
        field: FieldMetadata,
        generated_value: object,
        source: str = "backfill",
    ):
        """Ensure the lookup target table has a row with the referenced value."""

        if generated_value in (None, ""):
            return

        target_table_id = field.lookup_table_id
        target_field_name = field.lookup_field_name
        if not target_table_id or not target_field_name:
            return

        key = (target_table_id, target_field_name, _normalize_value(generated_value))
        if key in self._lookup_index:
            return

        placeholder = RowRecord(
            values={target_field_name: generated_value},
            is_placeholder=True,
            sources=[source],
        )
        self._lookup_index[key] = placeholder
        self._tables[target_table_id].add_row(placeholder)

    def existing_values(self, table_id: str) -> List[Dict[str, object]]:
        """Return current row dictionaries for the table."""

        return [dict(row.values) for row in self._tables[table_id].rows]

    def clear_table(self, table_id: str) -> None:
        """Remove all persisted rows and placeholders for a table."""

        table_state = self._tables[table_id]
        placeholders = [row for row in table_state.rows if row.is_placeholder]
        table_state.rows = placeholders

        placeholder_ids = {id(row) for row in placeholders}
        keys_to_remove = [
            key
            for key, record in self._lookup_index.items()
            if key[0] == table_id and id(record) not in placeholder_ids
        ]
        for key in keys_to_remove:
            self._lookup_index.pop(key, None)

    def missing_required_fields(self, table_id: str) -> Dict[str, bool]:
        """Return mapping of required column -> bool indicating if any row lacks value."""

        table = self.graph.tables[table_id]
        requirements: Dict[str, bool] = {}
        rows = self._tables[table_id].rows
        for field in table.required_fields:
            column = field.name
            if not rows:
                requirements[column] = True
                continue
            requirements[column] = any((row.values.get(column) in (None, "")) for row in rows)
        return requirements

    def _merge_with_placeholders(
        self, table_id: str, row: Dict[str, object], source: str
    ) -> bool:
        """Merge row into existing placeholder if a match exists."""

        candidate_records: List[RowRecord] = []
        seen_ids = set()
        for key, value in row.items():
            if value in (None, "") or key == TYPE_HINT_MARKER:
                continue
            record = self._lookup_index.get((table_id, key, _normalize_value(value)))
            if record:
                if id(record) not in seen_ids:
                    candidate_records.append(record)
                    seen_ids.add(id(record))

        if not candidate_records:
            return False

        # Merge into the first matching record and update lookup index entries.
        record = candidate_records[0]
        record.merge(_clean_row(row), source=source)
        for key, value in record.values.items():
            if value in (None, "") or key == TYPE_HINT_MARKER:
                continue
            self._lookup_index[(table_id, key, _normalize_value(value))] = record
        return True

    def _register_record(self, table_id: str, record: RowRecord):
        self._tables[table_id].add_row(record)
        for key, value in record.values.items():
            if value in (None, "") or key == TYPE_HINT_MARKER:
                continue
            self._lookup_index[(table_id, key, _normalize_value(value))] = record


def _clean_row(row: Dict[str, object]) -> Dict[str, object]:
    """Return a copy of the row without marker column values."""

    cleaned = dict(row)
    if TYPE_HINT_MARKER in cleaned:
        cleaned[TYPE_HINT_MARKER] = ""
    return cleaned
