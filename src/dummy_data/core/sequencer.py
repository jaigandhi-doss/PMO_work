"""Generation sequencing utilities for dummy data backfilling."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Protocol, Set
from .graph import DependencyGraph, FieldMetadata, TableMetadata


@dataclass
class GenerationTask:
    """Represents a single table generation task with context."""

    table: TableMetadata
    dependencies: Set[str]
    dependents: Set[str]
    placeholders: List[Dict[str, object]]
    existing_rows: List[Dict[str, object]]

    @property
    def lookup_fields(self) -> List[FieldMetadata]:
        return self.table.lookup_fields


class SupportsDataStore(Protocol):
    def table_state(self, table_id: str): ...

    def existing_values(self, table_id: str) -> List[Dict[str, object]]: ...


class GenerationSequencer:
    """Determines table ordering for dummy data generation."""

    def __init__(self, graph: DependencyGraph, store: SupportsDataStore):
        self.graph = graph
        self.store = store
        self._remaining: Set[str] = set(graph.tables.keys())
        self._completed: Set[str] = set()
        self._in_progress: Set[str] = set()

    def has_pending(self) -> bool:
        return bool(self._remaining)

    def next_task(self) -> Optional[GenerationTask]:
        """Select the next table ready for generation."""

        candidates = [
            tid
            for tid in self._remaining
            if tid not in self._in_progress
            and self.graph.dependents_of(tid).issubset(self._completed)
        ]

        if not candidates:
            return None

        candidates.sort(key=self._score_table_id, reverse=True)
        table_id = candidates[0]
        self._in_progress.add(table_id)

        table = self.graph.tables[table_id]
        placeholders = [record.values for record in self.store.table_state(table_id).placeholders()]
        existing = self.store.existing_values(table_id)

        return GenerationTask(
            table=table,
            dependencies=self.graph.dependencies_of(table_id),
            dependents=self.graph.dependents_of(table_id),
            placeholders=placeholders,
            existing_rows=existing,
        )

    def _score_table_id(self, table_id: str) -> tuple:
        dependents = self.graph.dependents_of(table_id)
        dependencies = self.graph.dependencies_of(table_id)
        no_dependents_bonus = 1 if not dependents else 0
        return (
            no_dependents_bonus,
            len(dependencies),
            -len(dependents),
            self.graph.tables[table_id].table_name,
        )

    def mark_complete(self, table_id: str):
        """Mark a table as completed once generation succeeds."""

        self._completed.add(table_id)
        self._remaining.discard(table_id)
        self._in_progress.discard(table_id)

    def mark_failed(self, table_id: str):
        """Return a table to the pool if generation failed."""

        self._in_progress.discard(table_id)

    def remaining_tables(self) -> Iterable[TableMetadata]:
        for table_id in self._remaining:
            yield self.graph.tables[table_id]
