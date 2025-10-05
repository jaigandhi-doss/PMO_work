"""Dependency graph utilities built from extracted data model CSV output."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple


@dataclass(frozen=True)
class FieldMetadata:
    """Represents a single column entry from the reference CSV."""

    name: str
    field_id: str
    type: str
    required: bool
    lookup_table_id: Optional[str] = None
    lookup_table_name: Optional[str] = None
    lookup_field_id: Optional[str] = None
    lookup_field_name: Optional[str] = None

    @property
    def is_lookup(self) -> bool:
        """Return True if this field represents a lookup relationship."""

        lookup_types = {"LOOKUP", "ARRAY<LOOKUP>", "ARRAY_LOOKUP", "ARRAY< lookup >"}
        normalized = (self.type or "").upper().replace(" ", "")
        return normalized in lookup_types or bool(self.lookup_table_id)


@dataclass
class TableMetadata:
    """Aggregated field metadata for a single table."""

    table_id: str
    table_name: str
    parent_table_id: Optional[str]
    parent_table_name: Optional[str]
    fields: List[FieldMetadata] = field(default_factory=list)

    @property
    def lookup_fields(self) -> List[FieldMetadata]:
        """Return all lookup fields in this table."""

        return [field for field in self.fields if field.is_lookup]

    @property
    def required_fields(self) -> List[FieldMetadata]:
        """Return fields marked as required."""

        return [field for field in self.fields if field.required]


class DependencyGraph:
    """Graph representation of table lookup dependencies."""

    def __init__(self, tables: Dict[str, TableMetadata]):
        self._tables = tables
        self._dependencies: Dict[str, Set[str]] = {tid: set() for tid in tables}
        self._reverse_dependencies: Dict[str, Set[str]] = {tid: set() for tid in tables}

        for table in tables.values():
            for lookup_field in table.lookup_fields:
                target_id = lookup_field.lookup_table_id
                if not target_id or target_id not in tables:
                    continue
                self._dependencies[table.table_id].add(target_id)
                self._reverse_dependencies[target_id].add(table.table_id)

    @property
    def tables(self) -> Dict[str, TableMetadata]:
        """Return table metadata keyed by table ID."""

        return self._tables

    def dependencies_of(self, table_id: str) -> Set[str]:
        """Return the set of tables this table depends on."""

        return set(self._dependencies.get(table_id, set()))

    def dependents_of(self, table_id: str) -> Set[str]:
        """Return the set of tables that depend on the given table."""

        return set(self._reverse_dependencies.get(table_id, set()))

    def topological_order(self) -> List[str]:
        """Return a topological ordering of tables based on lookup dependencies."""

        incoming_counts = {tid: len(deps) for tid, deps in self._dependencies.items()}
        ready = [tid for tid, count in incoming_counts.items() if count == 0]
        ordered: List[str] = []

        while ready:
            current = ready.pop()
            ordered.append(current)
            for dependent in self._reverse_dependencies.get(current, set()):
                incoming_counts[dependent] -= 1
                if incoming_counts[dependent] == 0:
                    ready.append(dependent)

        if len(ordered) != len(self._tables):
            missing = set(self._tables) - set(ordered)
            raise ValueError(f"Dependency graph contains a cycle involving: {sorted(missing)}")

        return ordered

    def choose_initial_tables(self) -> List[str]:
        """Return candidate tables to seed first based on dependency fan-out."""

        no_parents = [tid for tid, deps in self._dependencies.items() if not deps]
        ranked = sorted(
            no_parents,
            key=lambda tid: len(self._reverse_dependencies.get(tid, set())),
            reverse=True,
        )
        return ranked


def load_dependency_graph(reference_csv: Path) -> DependencyGraph:
    """Load the reference CSV and build the dependency graph."""

    if not reference_csv.exists():
        raise FileNotFoundError(f"Reference CSV not found: {reference_csv}")

    tables: Dict[str, TableMetadata] = {}

    with reference_csv.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            table_id = row.get("Table ID") or ""
            table_name = row.get("Table Name") or table_id
            parent_table_id = row.get("Is Child Of (Table ID)") or None
            parent_table_name = row.get("Is Child Of (Table Name)") or None

            if not table_id:
                # Skip aggregate rows without a table context
                continue

            field = FieldMetadata(
                name=row.get("Field Name") or "",
                field_id=row.get("Field ID") or "",
                type=row.get("Field Type") or "",
                required=(row.get("Field Required?") or "").upper() == "TRUE",
                lookup_table_id=row.get("Field Looks Up to Table (ID)") or None,
                lookup_table_name=row.get("Field Looks Up to Table (Name)") or None,
                lookup_field_id=row.get("Field Looks Up to Field (ID)") or None,
                lookup_field_name=row.get("Field Looks Up to Field (Name)") or None,
            )

            if table_id not in tables:
                tables[table_id] = TableMetadata(
                    table_id=table_id,
                    table_name=table_name,
                    parent_table_id=parent_table_id,
                    parent_table_name=parent_table_name,
                    fields=[field],
                )
            else:
                tables[table_id].fields.append(field)

    return DependencyGraph(tables)


def iter_lookup_edges(graph: DependencyGraph) -> Iterable[Tuple[str, str, FieldMetadata]]:
    """Yield (source_table_id, target_table_id, field) for each lookup field."""

    for table in graph.tables.values():
        for field in table.lookup_fields:
            target = field.lookup_table_id
            if target and target in graph.tables:
                yield table.table_id, target, field
