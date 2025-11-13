"""Copy a single table from one organization to another."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Dict, List, Optional, Tuple

from doss_api import DossAPI
from table_data_download import DossDataAPIV3
from table_data_upload import CSVUploader


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "copy-table",
        help="Copy a single table from one organization to another",
        description="Copies data from a source table to a target table. "
        "Validates that schemas match and target table is empty before copying. "
        "If target_table is omitted, uses the same name as source_table.",
    )
    parser.add_argument("source_org_id", help="Source organization ID")
    parser.add_argument("source_table", help="Source table name or ID")
    parser.add_argument("target_org_id", help="Target organization ID")
    parser.add_argument(
        "target_table",
        nargs="?",
        help="Target table name or ID (defaults to source_table if omitted)",
    )
    parser.add_argument(
        "--skip-empty-check",
        action="store_true",
        help="Skip check for target table being empty (allows overwriting)",
    )
    parser.add_argument(
        "--skip-schema-check",
        action="store_true",
        help="Skip schema validation (use with caution)",
    )
    parser.set_defaults(handler=_run)


def _run(args: argparse.Namespace) -> int:
    """Execute the copy-table command."""
    api = DossAPI()
    data_api = DossDataAPIV3(api.auth_token)
    uploader = CSVUploader(api.auth_token)

    # Default target_table to source_table if not provided
    target_table = args.target_table if args.target_table else args.source_table

    print(f"\n{'='*60}")
    print("TABLE COPY OPERATION")
    print(f"{'='*60}")
    print(f"Source: {args.source_org_id} / {args.source_table}")
    print(f"Target: {args.target_org_id} / {target_table}")
    if not args.target_table:
        print("  (using same table name as source)")
    print(f"{'='*60}\n")

    # Step 1: Resolve table IDs from names if needed
    print("Step 1: Resolving table identifiers...")
    source_table_id, source_table_name = _resolve_table(
        api, args.source_org_id, args.source_table
    )
    if not source_table_id:
        print(f"❌ Error: Source table '{args.source_table}' not found in source org")
        return 1

    target_table_id, target_table_name = _resolve_table(
        api, args.target_org_id, target_table
    )
    if not target_table_id:
        print(f"❌ Error: Target table '{target_table}' not found in target org")
        return 1

    print(f"✓ Source: {source_table_name} ({source_table_id})")
    print(f"✓ Target: {target_table_name} ({target_table_id})")

    # Step 2: Validate schemas match (unless skipped)
    if not args.skip_schema_check:
        print("\nStep 2: Validating schemas match...")
        schema_match, schema_error = _validate_schemas_match(
            api, source_table_id, target_table_id
        )
        if not schema_match:
            print(f"❌ Error: Schema mismatch detected")
            print(f"   {schema_error}")
            print("\n   Use --skip-schema-check to bypass this check (not recommended)")
            return 1
        print("✓ Schemas match")
    else:
        print("\nStep 2: Schema validation skipped (--skip-schema-check)")

    # Step 3: Check target table is empty (unless skipped)
    if not args.skip_empty_check:
        print("\nStep 3: Checking target table is empty...")
        is_empty, row_count = _check_table_empty(data_api, target_table_id)
        if not is_empty:
            print(f"❌ Error: Target table is not empty")
            print(f"   Target table contains {row_count} rows")
            print("\n   Use --skip-empty-check to bypass this check and overwrite data")
            return 1
        print("✓ Target table is empty")
    else:
        print("\nStep 3: Empty check skipped (--skip-empty-check) - will overwrite existing data")

    # Step 4: Download source table data
    print("\nStep 4: Downloading source table data...")
    with TemporaryDirectory() as tmp_dir:
        csv_path = Path(tmp_dir) / "table_data.csv"

        # Fetch column names from schema
        print("  Fetching column names from source schema...")
        column_names = data_api.get_column_names_by_order(source_table_id)
        if column_names:
            print(f"  ✓ Found {len(column_names)} column names")
        else:
            print("  ⚠️  Warning: Could not fetch column names, using column IDs")

        rows = data_api.download_all_table_rows(source_table_id)
        header, data_rows = data_api.rows_to_csv_data(rows, column_names)

        if not data_rows:
            print("❌ Error: Source table is empty - nothing to copy")
            return 1

        # Strip Row ID column (first column)
        trimmed_header = header[1:]
        trimmed_rows = [row[1:] for row in data_rows]

        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(trimmed_header)
            writer.writerows(trimmed_rows)

        print(f"✓ Downloaded {len(trimmed_rows)} rows from source table")

        # Step 5: Upload to target table
        print("\nStep 5: Uploading data to target table...")
        try:
            result = uploader.upload_csv_file(target_table_id, str(csv_path))

            # Check for errors in response
            if isinstance(result, dict) and "errors" in result:
                print(f"❌ Error: Upload failed with errors from API")
                return 1

            print(f"✓ Successfully uploaded data to target table")
            print(f"   Rows uploaded: {len(trimmed_rows)}")
        except Exception as exc:
            print(f"❌ Error: Upload failed: {exc}")
            return 1

    print(f"\n{'='*60}")
    print("COPY COMPLETE")
    print(f"{'='*60}")
    print(f"✓ Copied {len(trimmed_rows)} rows from {source_table_name} to {target_table_name}")
    return 0


def _resolve_table(api: DossAPI, org_id: str, table_identifier: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Resolve a table identifier (name or ID) to table ID and name.
    Searches top-level tables, child tables, and workspace-associated tables.

    Returns:
        Tuple of (table_id, table_name) or (None, None) if not found
    """
    # If it looks like a UUID, try using it directly as an ID
    if len(table_identifier) == 36 and table_identifier.count("-") == 4:
        try:
            response = api.fetch_table_detail(table_identifier)
            table_data = response.get("data", {}).get("table")
            if table_data:
                return table_data["id"], table_data["name"]
        except:
            pass  # Fall through to name search

    # Build complete list of all tables (top-level + child tables + workspace tables)
    all_tables = {}  # Use dict to deduplicate by ID

    # 1. Add top-level tables
    response = api.fetch_organization_tables(org_id)
    top_level_tables = response.get("data", {}).get("tables", [])

    for table in top_level_tables:
        table_id = table.get("id")
        if table_id:
            all_tables[table_id] = {
                "id": table_id,
                "name": table.get("name"),
            }

    # 2. Fetch child tables for each top-level table
    for table in top_level_tables:
        try:
            detail_response = api.fetch_table_detail(table["id"])
            table_detail = detail_response.get("data", {}).get("table", {})
            child_tables = table_detail.get("childTables", [])

            for child in child_tables:
                child_id = child.get("id")
                if child_id:
                    all_tables[child_id] = {
                        "id": child_id,
                        "name": child.get("name"),
                    }
        except:
            pass  # Skip tables we can't fetch details for

    # 3. Fetch workspace-associated tables
    try:
        workspace_response = api.fetch_workspaces(org_id)
        workspaces = workspace_response.get("data", {}).get("workspaces", [])

        for workspace in workspaces:
            views = workspace.get("views", [])
            for view in views:
                if view.get("viewableObjectType") == "TABLE":
                    table_info = view.get("table") or {}
                    table_id = table_info.get("id")
                    table_name = table_info.get("name")
                    if table_id and table_name:
                        all_tables[table_id] = {
                            "id": table_id,
                            "name": table_name,
                        }
    except:
        pass  # Continue even if workspace fetch fails

    # Convert dict values to list for searching
    tables_list = list(all_tables.values())

    # Try exact name match first
    for table in tables_list:
        if table.get("name") == table_identifier:
            return table["id"], table["name"]

    # Try case-insensitive match
    identifier_lower = table_identifier.lower()
    for table in tables_list:
        if table.get("name", "").lower() == identifier_lower:
            return table["id"], table["name"]

    return None, None


def _validate_schemas_match(api: DossAPI, source_table_id: str, target_table_id: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that source and target tables have matching schemas.

    Returns:
        Tuple of (is_match, error_message)
    """
    # Fetch both table schemas
    source_response = api.fetch_table_detail(source_table_id)
    target_response = api.fetch_table_detail(target_table_id)

    source_table = source_response.get("data", {}).get("table")
    target_table = target_response.get("data", {}).get("table")

    if not source_table or not target_table:
        return False, "Failed to fetch table schemas"

    source_columns = source_table.get("columns", [])
    target_columns = target_table.get("columns", [])

    # Build column maps (excluding system columns like Row ID)
    source_col_map = {
        col["name"]: {
            "type": col.get("type"),
            "innerType": col.get("innerType"),
        }
        for col in source_columns
        if col.get("type") != "ID"  # Skip Row ID columns
    }

    target_col_map = {
        col["name"]: {
            "type": col.get("type"),
            "innerType": col.get("innerType"),
        }
        for col in target_columns
        if col.get("type") != "ID"  # Skip Row ID columns
    }

    # Check column count matches
    if len(source_col_map) != len(target_col_map):
        return False, f"Column count mismatch: source has {len(source_col_map)} columns, target has {len(target_col_map)} columns"

    # Check each source column exists in target with same type
    for col_name, col_info in source_col_map.items():
        if col_name not in target_col_map:
            return False, f"Column '{col_name}' exists in source but not in target"

        target_col_info = target_col_map[col_name]
        if col_info["type"] != target_col_info["type"]:
            return False, f"Column '{col_name}' type mismatch: source is {col_info['type']}, target is {target_col_info['type']}"

        # Check inner type for arrays
        if col_info["innerType"] != target_col_info["innerType"]:
            return False, f"Column '{col_name}' inner type mismatch: source is {col_info['innerType']}, target is {target_col_info['innerType']}"

    return True, None


def _check_table_empty(data_api: DossDataAPIV3, table_id: str) -> Tuple[bool, int]:
    """
    Check if a table is empty.

    Returns:
        Tuple of (is_empty, row_count)
    """
    rows = data_api.download_all_table_rows(table_id)
    _, data_rows = data_api.rows_to_csv_data(rows)
    row_count = len(data_rows)
    return row_count == 0, row_count
