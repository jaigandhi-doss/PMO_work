"""Build DataModel from locally synced files instead of API calls."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from data_model import DataModel, Table, Column


def build_data_model_from_local(doss_dir: Path, org_id: str, org_name: str | None = None) -> DataModel:
    """Build a DataModel from locally synced files.

    Args:
        doss_dir: Path to doss-admin/ directory containing synced data
        org_id: Organization ID
        org_name: Optional organization name (read from org.json if not provided)

    Returns:
        DataModel populated from local files
    """
    # Read org name from org.json if not provided
    if org_name is None:
        org_json_path = doss_dir / "org.json"
        if org_json_path.exists():
            with open(org_json_path, "r", encoding="utf-8") as f:
                org_data = json.load(f)
                org_name = org_data.get("name", org_id)
        else:
            org_name = org_id

    data_model = DataModel(organization_id=org_id, organization_name=org_name)

    # Load table index
    tables_dir = doss_dir / "tables"
    index_path = tables_dir / "_index.json"

    if not index_path.exists():
        return data_model

    with open(index_path, "r", encoding="utf-8") as f:
        table_index = json.load(f)

    # Load each table schema
    for table_id, index_entry in table_index.items():
        schema_path = tables_dir / f"{table_id}.json"
        if not schema_path.exists():
            continue

        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)

        # Parse table from schema
        table = _parse_table_from_schema(table_id, index_entry, schema)
        data_model.add_table(table)

    # Second pass: resolve lookup table names and parent/child relationships
    _resolve_references(data_model)

    return data_model


def _parse_table_from_schema(table_id: str, index_entry: dict, schema: dict) -> Table:
    """Parse a Table object from schema and index data."""
    table = Table(
        id=table_id,
        name=index_entry.get("name", schema.get("name", table_id)),
        slug=index_entry.get("slug", schema.get("slug")),
    )

    # Set parent info from index
    if index_entry.get("is_child"):
        table.parent_table_id = index_entry.get("parent_id")

    # Parse columns from schema
    columns = _parse_columns(schema)
    table.columns = columns

    # Parse child tables if present
    if "childTables" in schema:
        for child in schema.get("childTables", []):
            if isinstance(child, dict):
                table.child_table_ids.append(child.get("id", ""))
                table.child_table_names.append(child.get("name", ""))
            elif isinstance(child, str):
                table.child_table_ids.append(child)

    table.raw_schema = schema
    return table


def _parse_columns(schema: dict) -> list[Column]:
    """Parse columns from various schema formats."""
    columns = []

    # Try columns array format (from downloadTableJson / getTable)
    if "columns" in schema and isinstance(schema["columns"], list):
        for col_data in schema["columns"]:
            column = _parse_column_from_dict(col_data)
            if column:
                columns.append(column)
        return columns

    # Try RJSF properties format
    if "properties" in schema:
        for field_id, field_schema in schema["properties"].items():
            column = _parse_column_from_rjsf(field_id, field_schema)
            if column:
                columns.append(column)
        return columns

    # Try items.properties format
    if "items" in schema and isinstance(schema["items"], dict):
        items = schema["items"]
        if "properties" in items:
            for field_id, field_schema in items["properties"].items():
                column = _parse_column_from_rjsf(field_id, field_schema)
                if column:
                    columns.append(column)

    return columns


def _parse_column_from_dict(col_data: dict) -> Column | None:
    """Parse a column from a column dict (getTable format)."""
    if not col_data:
        return None

    column_type = col_data.get("type", "TEXT")
    is_nullable = col_data.get("isNullable", True)

    column = Column(
        id=col_data.get("id", ""),
        name=col_data.get("name", col_data.get("columnName", "")),
        slug=col_data.get("slug"),
        type=column_type,
        is_nullable=is_nullable,
        order=col_data.get("order", 0),
    )

    # Extract enum options
    if col_data.get("enumOptions"):
        column.enum_options = col_data["enumOptions"]
        if column_type not in ["ENUM", "ARRAY"]:
            column.type = "ENUM"

    # Auto-generate index
    if col_data.get("indexAutogenerate"):
        column.index_autogenerate = True

    # Handle lookup columns
    lookup_col = col_data.get("lookupColumn")
    lookup_group = col_data.get("lookupColumnGroup")

    if lookup_col and isinstance(lookup_col, dict):
        column.lookup_column_id = lookup_col.get("id")
        column.lookup_column_name = lookup_col.get("name")
        column.lookup_column_slug = lookup_col.get("slug")

        group_value = lookup_col.get("group")
        if group_value is not None:
            column.lookup_group_id = str(group_value)

        lookup_table = lookup_col.get("table")
        if lookup_table and isinstance(lookup_table, dict):
            column.lookup_table_id = lookup_table.get("id")
            column.lookup_table_name = lookup_table.get("name")
            column.lookup_table_slug = lookup_table.get("slug")
            if column_type == "ARRAY":
                column.type = "ARRAY<LOOKUP>"
            elif column_type not in ["LOOKUP", "ARRAY<LOOKUP>"]:
                column.type = "LOOKUP"

    elif lookup_group and isinstance(lookup_group, dict):
        lookup_table = lookup_group.get("lookupTable")
        if lookup_table and isinstance(lookup_table, dict):
            column.lookup_table_id = lookup_table.get("id")
            column.lookup_table_name = lookup_table.get("name")
            column.lookup_table_slug = lookup_table.get("slug")

        group_identifier = lookup_group.get("id") or lookup_group.get("groupKey")
        if group_identifier:
            column.lookup_group_id = str(group_identifier)

        group_label = lookup_group.get("name") or lookup_group.get("label")
        if group_label:
            column.lookup_group_label = group_label

        group_columns = lookup_group.get("columns", [])
        if group_columns and isinstance(group_columns[0], dict):
            column.lookup_column_id = group_columns[0].get("id")
            column.lookup_column_name = group_columns[0].get("name")
            column.lookup_column_slug = group_columns[0].get("slug")

        if column_type == "ARRAY":
            column.type = "ARRAY<LOOKUP>"
        elif column_type not in ["LOOKUP", "ARRAY<LOOKUP>"]:
            column.type = "LOOKUP"

    # Also handle downloadTableJson format
    if "lookupColumn" in col_data and isinstance(col_data["lookupColumn"], dict):
        lookup_info = col_data["lookupColumn"]
        col_info = lookup_info.get("column", {})
        table_info = lookup_info.get("table", {})

        if col_info and isinstance(col_info, dict):
            column.lookup_column_id = col_info.get("id")
            column.lookup_column_name = col_info.get("name")

        if table_info and isinstance(table_info, dict):
            column.lookup_table_id = table_info.get("id")
            column.lookup_table_name = table_info.get("name")

        group_value = lookup_info.get("group")
        if group_value is not None:
            column.lookup_group_id = str(group_value)

    return column


def _parse_column_from_rjsf(field_id: str, field_schema: dict) -> Column | None:
    """Parse a column from RJSF format."""
    if not field_schema:
        return None

    # Determine type
    column_type = "TEXT"
    if "columnType" in field_schema:
        column_type = field_schema["columnType"]
    elif "type" in field_schema:
        schema_type = field_schema["type"]
        type_map = {
            "string": "TEXT",
            "number": "NUMBER",
            "integer": "NUMBER",
            "boolean": "BOOLEAN",
            "array": "ARRAY",
            "object": "OBJECT",
        }
        column_type = type_map.get(schema_type, schema_type.upper() if schema_type else "TEXT")

    # Check for lookup
    if "lookupTableId" in field_schema or "relatedTable" in field_schema:
        column_type = "LOOKUP"

    column = Column(
        id=field_id,
        name=field_schema.get("title", field_id),
        type=column_type,
    )

    # Extract enum options
    if field_schema.get("enumOptions"):
        column.enum_options = field_schema["enumOptions"]
        column.type = "ENUM"

    # Extract lookup info
    if "lookupTableId" in field_schema:
        column.lookup_table_id = field_schema["lookupTableId"]
    elif "relatedTable" in field_schema:
        related = field_schema["relatedTable"]
        if isinstance(related, dict):
            column.lookup_table_id = related.get("id")
            column.lookup_table_name = related.get("name")
        elif isinstance(related, str):
            column.lookup_table_id = related

    if "lookupColumnId" in field_schema:
        column.lookup_column_id = field_schema["lookupColumnId"]
    elif "lookupColumn" in field_schema:
        lookup_col = field_schema["lookupColumn"]
        if isinstance(lookup_col, dict):
            column.lookup_column_id = lookup_col.get("id")
            column.lookup_column_name = lookup_col.get("name")

    return column


def _resolve_references(data_model: DataModel) -> None:
    """Resolve lookup table names and parent table names using the data model."""
    table_name_map = {t.id: t.name for t in data_model.tables.values()}

    for table in data_model.tables.values():
        # Resolve parent table name
        if table.parent_table_id and not table.parent_table_name:
            table.parent_table_name = table_name_map.get(table.parent_table_id, "")

        # Resolve lookup table names in columns
        for column in table.columns:
            if column.lookup_table_id and not column.lookup_table_name:
                column.lookup_table_name = table_name_map.get(column.lookup_table_id, "")
