"""Utilities to construct structured-output schemas for OpenAI Responses API."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Set, Tuple

from dummy_data_generator.schema_loader import ColumnSchema, TableSchema, TYPE_HINT_MARKER


ENUM_PATTERN = re.compile(r"ENUM\s*:\s*\{([^}]*)\}", re.IGNORECASE)


def build_schema_for_batch(
    table_schema: TableSchema, row_templates: List[Dict[str, Any]]
) -> Tuple[str, Dict[str, Any]]:
    """Create a JSON schema enforcing row templates and column constraints."""

    item_schemas = [
        _build_row_schema(table_schema, template, index)
        for index, template in enumerate(row_templates)
    ]

    rows_schema: Dict[str, Any] = {
        "type": "array",
        "minItems": len(item_schemas),
        "maxItems": len(item_schemas),
        "additionalItems": False,
    }

    if item_schemas:
        rows_schema["items"] = _merge_item_schemas(item_schemas)
        rows_schema["prefixItems"] = item_schemas

    schema = {
        "type": "object",
        "properties": {
            "rows": rows_schema,
        },
        "required": ["rows"],
        "additionalProperties": False,
    }

    name = f"{table_schema.table_name.replace(' ', '_').lower()}_batch"
    return name, schema


def _build_row_schema(
    table_schema: TableSchema, template: Dict[str, Any], index: int
) -> Dict[str, Any]:
    properties: Dict[str, Any] = {}
    required: List[str] = []

    for column in table_schema.columns:
        column_name = column.name
        if column.is_marker:
            properties[column_name] = _marker_schema()
        else:
            existing_value = template.get(column_name)
            if existing_value not in (None, ""):
                properties[column_name] = {"type": "string", "const": existing_value}
            else:
                properties[column_name] = _column_value_schema(column)
                if column.is_required:
                    required.append(column_name)

    row_schema: Dict[str, Any] = {
        "type": "object",
        "properties": properties,
        "additionalProperties": False,
        "required": list(properties.keys()),
    }

    return row_schema


def _merge_item_schemas(item_schemas: List[Dict[str, Any]]) -> Dict[str, Any]:
    all_columns: Set[str] = set()
    for schema in item_schemas:
        all_columns.update(schema.get("properties", {}).keys())

    merged_properties: Dict[str, Any] = {}
    for column in sorted(all_columns):
        column_schemas = [schema.get("properties", {}).get(column) for schema in item_schemas]

        # Default missing schemas to allow null values
        normalized_schemas: List[Dict[str, Any]] = [cs or {"type": "null"} for cs in column_schemas]

        if all("const" in cs for cs in normalized_schemas):
            const_values = {cs["const"] for cs in normalized_schemas}
            if len(const_values) == 1:
                merged_properties[column] = {"type": normalized_schemas[0].get("type", "string"), "const": const_values.pop()}
                continue

        if all("enum" in cs for cs in normalized_schemas):
            enum_values = set(normalized_schemas[0]["enum"])
            for cs in normalized_schemas[1:]:
                enum_values.intersection_update(cs["enum"])
            if enum_values:
                merged_properties[column] = {"type": normalized_schemas[0].get("type", "string"), "enum": sorted(enum_values)}
                continue

        type_set: Set[str] = set()
        for cs in normalized_schemas:
            ctype = cs.get("type")
            if isinstance(ctype, list):
                for entry in ctype:
                    type_set.add(entry)
            elif isinstance(ctype, str):
                type_set.add(ctype)
            else:
                type_set.add("string")

        if not type_set:
            type_set.add("string")

        merged_properties[column] = {"type": sorted(type_set) if len(type_set) > 1 else next(iter(type_set))}

    merged: Dict[str, Any] = {
        "type": "object",
        "properties": merged_properties,
        "additionalProperties": False,
        "required": sorted(all_columns),
    }

    return merged


def _column_value_schema(column: ColumnSchema) -> Dict[str, Any]:
    normalized = column.normalized_type

    if normalized == "ENUM":
        options = _parse_enum_options(column.type_hint)
        return {"type": "string", "enum": options}

    if normalized == "NUMBER":
        return {"type": ["number", "string"]}

    if normalized == "BOOLEAN":
        return {"type": "string", "enum": ["TRUE", "FALSE"]}

    if normalized == "DATE":
        return {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}

    # LOOKUP, TEXT, ARRAY, default
    schema: Dict[str, Any] = {"type": "string"}
    if column.is_required:
        schema["minLength"] = 1
    return schema


def _parse_enum_options(type_hint: str) -> List[str]:
    match = ENUM_PATTERN.search(type_hint or "")
    if not match:
        return []
    raw = match.group(1)
    return [option.strip() for option in raw.split(",") if option.strip()]


def _marker_schema() -> Dict[str, Any]:
    return {"type": "string", "const": ""}
