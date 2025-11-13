"""Lookup backfill utilities for migration CSVs."""

from __future__ import annotations

import csv
import re
import shutil
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

from data_model import Column, Table


_TYPE_HINT_PATTERNS = [
    "LOOKUP TO:",
    "ENUM:",
    "DOSS ID - DELETE BEFORE UPLOAD",
    "TEXT",
    "NUMBER",
    "INTEGER",
    "DECIMAL",
    "TRUE/FALSE",
    "DATE",
    "DATETIME",
    "TIMESTAMP",
    "EMAIL",
    "URL",
    "PHONE",
    "CURRENCY",
    "PERCENTAGE",
    "JSON",
    "ARRAY",
    "(OPTIONS NOT FOUND)",
]

_SANITIZE_PATTERN = re.compile(r"[<>:\"/\\|?*]")


def sanitize_table_filename(name: str) -> str:
    """Sanitize table name for use as a filename."""

    sanitized = _SANITIZE_PATTERN.sub("_", name)
    sanitized = sanitized.strip(" .")
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    return sanitized or "table"


def _clean_header(header: str) -> str:
    return (header or "").replace("\ufeff", "").strip()


def _is_type_hint_row(row: Dict[str, str]) -> bool:
    marker = (row.get("TYPE_HINT_DELETE_BEFORE_UPLOAD") or "").strip()
    if marker:
        return True

    matches = 0
    non_empty = 0
    for value in row.values():
        if value and value.strip():
            non_empty += 1
            upper = value.strip().upper()
            if any(pattern in upper for pattern in _TYPE_HINT_PATTERNS):
                matches += 1

    return non_empty > 0 and matches >= max(2, int(non_empty * 0.5))


def _split_lookup_values(column: Column, raw: str) -> List[str]:
    if not raw:
        return []
    value = raw.strip()
    if not value:
        return []

    type_upper = (column.type or "").upper()
    if type_upper.startswith("ARRAY"):
        return [part.strip() for part in value.split(",") if part.strip()]

    return [value]


def _candidate_keys(name: str) -> Set[str]:
    base = name.lower()
    sanitized = sanitize_table_filename(name).lower()
    return {
        base,
        sanitized,
        sanitized.replace(" ", "_"),
        sanitized.replace(" ", ""),
        base.replace(" ", "_"),
        base.replace(" ", ""),
    }


@dataclass
class GroupChange:
    columns: List[str]
    rows_added: int = 0


@dataclass
class TableChange:
    rows_added: int = 0
    column_changes: Dict[str, int] = field(default_factory=dict)
    group_changes: Dict[str, GroupChange] = field(default_factory=dict)


@dataclass
class ReferenceCatalog:
    tables_by_name: Dict[str, Table]
    tables_by_id: Dict[str, Table]

    def get_table(self, name: str) -> Optional[Table]:
        return self.tables_by_name.get(name)

    def resolve_table_name(self, column: Column) -> Optional[str]:
        if column.lookup_table_name:
            return column.lookup_table_name
        if column.lookup_table_id:
            table = self.tables_by_id.get(column.lookup_table_id)
            if table:
                return table.name
        return None

    def resolve_column_name(self, column: Column) -> str:
        if column.lookup_column_name:
            return column.lookup_column_name
        if column.lookup_column_id and column.lookup_table_id:
            table = self.tables_by_id.get(column.lookup_table_id)
            if table:
                target_column = table.get_column_by_id(column.lookup_column_id)
                if target_column:
                    return target_column.name
        return "ID"


class CSVFileState:
    """Represents a CSV file on disk and tracks staged modifications."""

    def __init__(self, table_name: str, path: Path, table_schema: Optional[Table] = None):
        self.table_name = table_name
        self.path = path
        self.table_schema = table_schema
        self.headers: List[str] = []
        self.type_hint_row: Optional[Dict[str, str]] = None
        self.rows: List[Dict[str, str]] = []
        self.column_values: Dict[str, Set[str]] = defaultdict(set)
        self.column_values_lower: Dict[str, Set[str]] = defaultdict(set)
        self.dirty = False
        self._loaded = False

    def load(self) -> None:
        if self._loaded:
            return
        self._loaded = True

        if not self.path.exists():
            return

        with self.path.open("r", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                return

            self.headers = [_clean_header(col) for col in reader.fieldnames]
            mapping = {orig: clean for orig, clean in zip(reader.fieldnames, self.headers)}

            for raw_row in reader:
                row = {mapping.get(key, key): (value or "") for key, value in raw_row.items()}

                if _is_type_hint_row(row):
                    self.type_hint_row = row
                    continue

                if all(not cell or not cell.strip() for cell in row.values()):
                    continue

                self.rows.append(row)
                self._update_column_cache(row)

    def _update_column_cache(self, row: Dict[str, str]) -> None:
        for column, value in row.items():
            if not value:
                continue
            stripped = value.strip()
            if not stripped:
                continue
            self.column_values[column].add(stripped)
            self.column_values_lower[column].add(stripped.lower())

    def _marker_index(self) -> Optional[int]:
        if "TYPE_HINT_DELETE_BEFORE_UPLOAD" in self.headers:
            return self.headers.index("TYPE_HINT_DELETE_BEFORE_UPLOAD")
        return None

    def ensure_columns(self, columns: Iterable[str]) -> None:
        marker_index = self._marker_index()
        for column in columns:
            if not column or column in self.headers:
                continue

            if marker_index is not None:
                self.headers.insert(marker_index, column)
                marker_index += 1
            else:
                self.headers.append(column)

            for row in self.rows:
                row[column] = ""
            if self.type_hint_row is not None:
                self.type_hint_row[column] = ""
            self.column_values[column] = set()
            self.column_values_lower[column] = set()
            self.dirty = True

    def has_value(self, column: str, value: str) -> bool:
        lowered = value.lower()
        return lowered in self.column_values_lower.get(column, set())

    def has_group_values(self, columns: Iterable[str], values: Dict[str, str]) -> bool:
        target_columns = list(columns)
        for row in self.rows:
            match = True
            for column in target_columns:
                expected = values.get(column, "")
                if not expected:
                    match = False
                    break
                cell = row.get(column, "")
                cell = cell.strip() if isinstance(cell, str) else cell
                if isinstance(cell, str):
                    if cell == expected or cell.lower() == expected.lower():
                        continue
                elif cell == expected:
                    continue
                match = False
                break
            if match:
                return True
        return False

    def add_row_with_defaults(
        self,
        values: Dict[str, str],
        identifier: str,
        identifier_columns: Iterable[str],
    ) -> None:
        required = set(values.keys()) | set(identifier_columns)
        self.ensure_columns(required)

        row: Dict[str, str] = {}
        for column in self.headers:
            if column in values:
                row[column] = values[column]
            elif column in identifier_columns and identifier:
                row[column] = identifier
            else:
                row[column] = ""

        self.rows.append(row)
        self._update_column_cache(row)
        self.dirty = True

    def save(self, *, backup: bool = True) -> bool:
        if not self.dirty:
            return False

        self.path.parent.mkdir(parents=True, exist_ok=True)

        if backup and self.path.exists():
            backup_dir = self.path.parent / ".backfill_backups"
            backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = backup_dir / f"{self.path.name}.{stamp}.bak"
            shutil.copy2(self.path, backup_path)

        headers = self.headers or list({key for row in self.rows for key in row.keys()})
        if self.type_hint_row and headers:
            for header in headers:
                self.type_hint_row.setdefault(header, "")

        with self.path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader()
            if self.type_hint_row:
                writer.writerow(self.type_hint_row)
            for row in self.rows:
                writer.writerow({header: row.get(header, "") for header in headers})

        self.dirty = False
        return True


class BackfillContext:
    def __init__(
        self,
        catalog: ReferenceCatalog,
        base_dir: Path,
        existing_paths: Dict[str, Path],
        logger,
    ) -> None:
        self.catalog = catalog
        self.base_dir = base_dir
        self.logger = logger
        self.csv_states: Dict[str, CSVFileState] = {}
        self.table_paths: Dict[str, Path] = existing_paths.copy()
        self.created_files: Dict[str, Path] = {}
        self.changes: Dict[str, TableChange] = {}
        self.identifier_columns: Dict[str, List[str]] = {}

        for table in catalog.tables_by_name.values():
            identifiers: List[str] = []
            for candidate in ["ID", "id", "Name", "name"]:
                if any(col.name == candidate for col in table.columns):
                    identifiers.append(candidate)
            self.identifier_columns[table.name] = identifiers

    def log(self, message: str) -> None:
        if self.logger:
            self.logger(message)

    def get_csv_state(self, table_name: str) -> CSVFileState:
        if table_name in self.csv_states:
            return self.csv_states[table_name]

        table = self.catalog.get_table(table_name)
        if not table:
            raise KeyError(f"Unknown table: {table_name}")

        path = self.table_paths.get(table_name)
        if path is None:
            sanitized = sanitize_table_filename(table_name)
            path = self.base_dir / f"{sanitized}.csv"
            self.table_paths[table_name] = path
            if not path.exists():
                self.created_files[table_name] = path

        state = CSVFileState(table_name, path, table)
        state.load()
        self.csv_states[table_name] = state
        return state

    def record_field_addition(self, table_name: str, column_name: str) -> None:
        change = self.changes.setdefault(table_name, TableChange())
        change.rows_added += 1
        change.column_changes[column_name] = change.column_changes.get(column_name, 0) + 1

    def record_group_addition(self, table_name: str, group_id: str, columns: Iterable[str]) -> None:
        change = self.changes.setdefault(table_name, TableChange())
        change.rows_added += 1
        entry = change.group_changes.get(group_id)
        if not entry:
            entry = GroupChange(columns=list(columns))
            change.group_changes[group_id] = entry
        entry.rows_added += 1

    def save_all(self, *, dry_run: bool = False) -> List[str]:
        if dry_run:
            return []
        saved: List[str] = []
        for table_name, state in self.csv_states.items():
            if state.save():
                saved.append(table_name)
        return saved


@dataclass
class BackfillResult:
    changes: Dict[str, TableChange]
    saved_tables: List[str]
    created_files: Dict[str, Path]
    paths: Dict[str, Path]


def load_reference_catalog(reference_csv: Path) -> ReferenceCatalog:
    tables_by_name: Dict[str, Table] = {}
    tables_by_id: Dict[str, Table] = {}

    with reference_csv.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            table_name = (row.get("Table Name") or "").strip()
            if not table_name:
                continue

            table_id = (row.get("Table ID") or table_name).strip()
            table_slug = (row.get("Table Slug") or "").strip() or None

            table = tables_by_name.get(table_name)
            if not table:
                table = Table(id=table_id, name=table_name, slug=table_slug)
                tables_by_name[table_name] = table
                if table_id:
                    tables_by_id[table_id] = table

            field_name = (row.get("Field Name") or "").strip()
            if not field_name:
                continue

            field_id = (row.get("Field ID") or "").strip()
            field_slug = (row.get("Field Slug") or "").strip() or None
            field_type = (row.get("Field Type") or "").strip()

            column = None
            if field_id:
                column = table.get_column_by_id(field_id)
            if not column:
                column = table.get_column_by_name(field_name)

            if not column:
                column = Column(id=field_id, name=field_name, type=field_type, slug=field_slug)
                table.columns.append(column)
            else:
                if field_type:
                    column.type = field_type
                if field_slug:
                    column.slug = field_slug

            lookup_table_id = (row.get("Field Looks Up to Table (ID)") or "").strip()
            lookup_table_name = (row.get("Field Looks Up to Table (Name)") or "").strip()
            lookup_column_id = (row.get("Field Looks Up to Field (ID)") or "").strip()
            lookup_column_name = (row.get("Field Looks Up to Field (Name)") or "").strip()
            lookup_group_id = (row.get("Field Lookup Group ID") or "").strip()
            lookup_group_label = (row.get("Field Lookup Group Label") or "").strip()

            if lookup_table_id:
                column.lookup_table_id = lookup_table_id
            if lookup_table_name:
                column.lookup_table_name = lookup_table_name
            if lookup_column_id:
                column.lookup_column_id = lookup_column_id
            if lookup_column_name:
                column.lookup_column_name = lookup_column_name
            if lookup_group_id:
                column.lookup_group_id = lookup_group_id
            if lookup_group_label:
                column.lookup_group_label = lookup_group_label

    # Resolve missing lookup names using collected tables
    for table in tables_by_name.values():
        for column in table.columns:
            if column.lookup_table_id and not column.lookup_table_name:
                target_table = tables_by_id.get(column.lookup_table_id)
                if target_table:
                    column.lookup_table_name = target_table.name
            if (
                column.lookup_column_id
                and column.lookup_table_id
                and not column.lookup_column_name
            ):
                target_table = tables_by_id.get(column.lookup_table_id)
                if target_table:
                    target_column = target_table.get_column_by_id(column.lookup_column_id)
                    if target_column:
                        column.lookup_column_name = target_column.name

    return ReferenceCatalog(tables_by_name=tables_by_name, tables_by_id=tables_by_id)


def build_dependency_graph(catalog: ReferenceCatalog) -> Dict[str, Set[str]]:
    graph: Dict[str, Set[str]] = defaultdict(set)
    for table_name, table in catalog.tables_by_name.items():
        for column in table.get_lookup_columns():
            target = catalog.resolve_table_name(column)
            if target:
                graph[table_name].add(target)
    return graph


def map_existing_files(base_dir: Path, catalog: ReferenceCatalog) -> Dict[str, Path]:
    lookup: Dict[str, List[str]] = defaultdict(list)
    for name in catalog.tables_by_name.keys():
        for key in _candidate_keys(name):
            lookup[key].append(name)

    mapping: Dict[str, Path] = {}
    for path in base_dir.glob("*.csv"):
        stem_key = path.stem.lower()
        if stem_key.startswith("validation") or stem_key.endswith("_generated") or stem_key.endswith("_updated"):
            continue

        candidates = lookup.get(stem_key)
        if not candidates:
            normalized = stem_key.replace(" ", "")
            candidates = lookup.get(normalized)
        if not candidates:
            continue

        chosen: Optional[str] = None
        if len(candidates) == 1:
            chosen = candidates[0]
        else:
            for candidate in candidates:
                if candidate.lower() == stem_key:
                    chosen = candidate
                    break
        if chosen and chosen not in mapping:
            mapping[chosen] = path

    return mapping


def match_table_name_from_path(path: Path, catalog: ReferenceCatalog) -> Optional[str]:
    stem_key = path.stem.lower()
    matches = [name for name in catalog.tables_by_name if stem_key in _candidate_keys(name)]
    if not matches:
        normalized = stem_key.replace(" ", "")
        matches = [name for name in catalog.tables_by_name if normalized in _candidate_keys(name)]
    if not matches:
        return None
    if len(matches) == 1:
        return matches[0]
    for candidate in matches:
        if candidate.lower() == stem_key:
            return candidate
    return matches[0]


def topological_sort(nodes: Set[str], edges: Dict[str, Set[str]]) -> List[str]:
    indegree: Dict[str, int] = {node: 0 for node in nodes}
    for node in nodes:
        for target in edges.get(node, set()):
            if target in nodes:
                indegree[target] += 1

    queue = deque(sorted(node for node, degree in indegree.items() if degree == 0))
    order: List[str] = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for target in edges.get(node, set()):
            if target not in nodes:
                continue
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)

    if len(order) != len(nodes):
        raise ValueError("Lookup graph contains a cycle; cannot determine processing order")

    return order


def backfill_lookup_column(
    context: BackfillContext,
    source_table: str,
    column: Column,
) -> None:
    source_state = context.get_csv_state(source_table)
    if not source_state.rows:
        return

    target_table = context.catalog.resolve_table_name(column)
    if not target_table:
        context.log(f"      Skipping column '{column.name}': unresolved target table")
        return

    target_state = context.get_csv_state(target_table)
    target_column = context.catalog.resolve_column_name(column)
    identifier_columns = context.identifier_columns.get(target_table, [])

    required_columns = set(identifier_columns)
    required_columns.add(target_column)
    target_state.ensure_columns(required_columns)

    for row in source_state.rows:
        raw_value = row.get(column.name, "")
        for value in _split_lookup_values(column, raw_value):
            if target_state.has_value(target_column, value):
                continue

            target_state.add_row_with_defaults(
                {target_column: value},
                identifier=value,
                identifier_columns=identifier_columns,
            )
            context.record_field_addition(target_table, target_column)


def backfill_lookup_group(
    context: BackfillContext,
    source_table: str,
    group_id: str,
    columns: List[Column],
) -> None:
    source_state = context.get_csv_state(source_table)
    if not source_state.rows:
        return

    target_table = context.catalog.resolve_table_name(columns[0])
    if not target_table:
        context.log(f"      Skipping lookup group '{group_id}': unresolved target table")
        return

    target_state = context.get_csv_state(target_table)
    target_columns = [context.catalog.resolve_column_name(col) for col in columns]
    identifier_columns = context.identifier_columns.get(target_table, [])

    required = set(target_columns) | set(identifier_columns)
    target_state.ensure_columns(required)

    for row in source_state.rows:
        values_map: Dict[str, str] = {}
        missing = False
        for column, target_column in zip(columns, target_columns):
            raw_value = row.get(column.name, "")
            values = _split_lookup_values(column, raw_value)
            if not values:
                missing = True
                break
            if len(values) > 1:
                context.log(
                    f"      Warning: Column '{column.name}' in group '{group_id}' contains multiple values; taking first"
                )
            values_map[target_column] = values[0]

        if missing:
            continue

        if target_state.has_group_values(target_columns, values_map):
            continue

        identifier = " | ".join(values_map.get(column, "") for column in target_columns if values_map.get(column, ""))
        target_state.add_row_with_defaults(values_map, identifier, identifier_columns)
        context.record_group_addition(target_table, group_id, target_columns)


def backfill_table(context: BackfillContext, table_name: str) -> None:
    table = context.catalog.get_table(table_name)
    if not table:
        context.log(f"  Skipping unknown table '{table_name}'")
        return

    source_state = context.get_csv_state(table_name)
    if not source_state.rows:
        context.log(f"  Skipping {table_name}: no data rows")
        return

    context.log(f"  Processing {table_name} ({len(source_state.rows)} rows)")

    grouped: Dict[str, List[Column]] = defaultdict(list)
    standalone: List[Column] = []
    for column in table.get_lookup_columns():
        if column.lookup_group_id:
            grouped[column.lookup_group_id].append(column)
        else:
            standalone.append(column)

    for group_id, columns in grouped.items():
        backfill_lookup_group(context, table_name, group_id, columns)

    for column in standalone:
        backfill_lookup_column(context, table_name, column)


def backfill_path(
    target_path: Path,
    reference_csv: Path,
    *,
    dry_run: bool = False,
    logger = print,
) -> BackfillResult:
    target_path = target_path.resolve()
    reference_csv = reference_csv.resolve()

    if not reference_csv.exists():
        raise FileNotFoundError(f"Reference CSV not found: {reference_csv}")

    catalog = load_reference_catalog(reference_csv)

    if target_path.is_file():
        base_dir = target_path.parent
        table_name = match_table_name_from_path(target_path, catalog)
        if not table_name:
            raise ValueError(f"Could not determine table name for {target_path.name}")
        existing_paths = map_existing_files(base_dir, catalog)
        existing_paths[table_name] = target_path
        process_tables = {table_name}
    elif target_path.is_dir():
        base_dir = target_path
        existing_paths = map_existing_files(base_dir, catalog)
        process_tables = set(existing_paths.keys())
    else:
        raise FileNotFoundError(f"Target path not found: {target_path}")

    context = BackfillContext(catalog, base_dir, existing_paths, logger)

    edges = build_dependency_graph(catalog)
    nodes: Set[str] = set(process_tables)
    for table_name in process_tables:
        for target in edges.get(table_name, set()):
            nodes.add(target)

    order: List[str]
    if nodes:
        try:
            order = topological_sort(nodes, edges)
        except ValueError:
            logger("Lookup graph contains cycles; falling back to arbitrary order")
            order = list(nodes)
    else:
        order = []

    processed = False
    for table_name in reversed(order):
        if table_name in process_tables:
            backfill_table(context, table_name)
            processed = True

    if not order:
        for table_name in sorted(process_tables):
            backfill_table(context, table_name)
            processed = True

    if not processed:
        logger("No lookup columns detected for the provided inputs")

    saved_tables = context.save_all(dry_run=dry_run)

    return BackfillResult(
        changes=context.changes,
        saved_tables=saved_tables,
        created_files=context.created_files,
        paths=context.table_paths.copy(),
    )


def discover_reference_csv(start: Path) -> Optional[Path]:
    directory = start if start.is_dir() else start.parent
    searched: Set[Path] = set()
    patterns = [
        "Tables_and_Fields_Reference.csv",
        "tables_and_fields_reference.csv",
        "tables_and_fields.csv",
    ]

    while directory not in searched:
        searched.add(directory)

        for pattern in patterns:
            candidate = directory / pattern
            if candidate.exists():
                return candidate

        matches = sorted(directory.glob("*tables_and_fields*.csv"))
        for match in matches:
            try:
                with match.open("r", encoding="utf-8") as handle:
                    reader = csv.reader(handle)
                    headers = next(reader, None)
                    if headers and "Table Name" in headers:
                        return match
            except Exception:
                continue

        if directory.parent == directory:
            break
        directory = directory.parent

    return None
