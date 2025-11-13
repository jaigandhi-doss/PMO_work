"""Bootloader duplication utilities."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Dict, Set, List
from collections import deque

from doss_api import DossAPI
from table_data_download import DossDataAPIV3
from table_data_upload import CSVUploader


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "initialize-bootloader-dupe",
        help="Copy reference tables and icons from a bootloader source into a duped org",
    )
    parser.add_argument("source_org_id", help="Bootloader source organization ID")
    parser.add_argument("target_org_id", help="Target duplicated organization ID")
    parser.add_argument(
        "--workspace-name",
        default="Reference Tables",
        help="Workspace name containing reference tables (default: Reference Tables)",
    )
    parser.add_argument(
        "--use-ref-tag",
        action="store_true",
        help="Find tables with [RF] tag in description instead of using workspace",
    )
    parser.add_argument(
        "--icons-only",
        action="store_true",
        help="Only sync table icons between orgs, skip data copying",
    )
    parser.set_defaults(handler=_run_initialize)


def _run_initialize(args) -> int:
    api = DossAPI()
    data_api = DossDataAPIV3(api.auth_token)
    uploader = CSVUploader(api.auth_token)

    # Always sync icons for ALL tables (not just reference tables)
    _sync_all_icons(api, args.source_org_id, args.target_org_id)

    # If icons-only flag is set, exit after syncing icons
    if args.icons_only:
        print("Icon sync complete. Skipping data copying (--icons-only flag set).")
        return 0

    # Choose discovery method based on flag for data copying
    if args.use_ref_tag:
        print("Using [RF] tag-based discovery for data copying")
        source_tables = _get_ref_tagged_tables(api, args.source_org_id)
        if not source_tables:
            print("No tables with [RF] tag found in source org.")
            return 1
    else:
        print(f"Using workspace-based discovery for data copying (workspace: '{args.workspace_name}')")
        source_tables = _get_reference_tables(
            api, args.source_org_id, args.workspace_name
        )
        if not source_tables:
            print(f"No tables found on workspace '{args.workspace_name}' in source org.")
            return 1

    target_tables = _get_table_map(api, args.target_org_id)

    missing_targets = [name for name in source_tables if name not in target_tables]
    if missing_targets:
        print("Warning: These tables are missing in the target org and will be skipped:")
        for name in missing_targets:
            print(f"  - {name}")

    # Build list of tables that exist in both orgs
    tables_to_process_dict = {
        name: meta
        for name, meta in source_tables.items()
        if name in target_tables
    }

    if not tables_to_process_dict:
        print("No overlapping tables between source and target org.")
        return 1

    # Build dependency graph and sort tables
    print("\nAnalyzing dependencies...")
    dependency_graph = _build_dependency_graph(api, tables_to_process_dict)

    # Show dependencies if any exist
    has_deps = any(len(deps) > 0 for deps in dependency_graph.values())
    if has_deps:
        print("Dependencies found:")
        for table_name, deps in dependency_graph.items():
            if deps:
                print(f"  {table_name} depends on: {', '.join(sorted(deps))}")

    print("\nSorting tables by dependencies...")
    upload_order = _topological_sort(dependency_graph)
    print(f"Upload order: {' → '.join(upload_order)}")

    with TemporaryDirectory() as tmp_dir:
        for table_name in upload_order:
            meta = tables_to_process_dict[table_name]
            source_table_id = meta["id"]
            target_table_id = target_tables[table_name]["id"]
            csv_path = Path(tmp_dir) / f"{meta['filename']}.csv"

            if not _export_table(data_api, source_table_id, csv_path):
                print(f"Skipping {table_name}: no rows found")
                continue

            try:
                uploader.upload_csv_file(target_table_id, str(csv_path))
                print(f"Uploaded {table_name} ({csv_path.name})")
            except Exception as exc:  # pragma: no cover - network interaction
                print(f"Failed to upload {table_name}: {exc}")
                return 1

    print("Bootloader duplication complete.")
    return 0


def _get_ref_tagged_tables(api: DossAPI, org_id: str) -> Dict[str, Dict[str, str]]:
    """
    Find all tables with [RF] tag in their description.

    Args:
        api: DossAPI instance
        org_id: Organization ID

    Returns:
        Dict mapping table_name -> {"id": table_id, "icon_id": icon_id, "filename": sanitized_name}
    """
    print("Searching for tables with [RF] tag in descriptions...")

    # Fetch all tables with descriptions
    response = api.fetch_organization_tables(org_id, include_description=True)
    all_tables = response.get("data", {}).get("tables", [])

    table_icons = _get_table_icon_map(api, org_id)
    tagged_tables: Dict[str, Dict[str, str]] = {}

    for table in all_tables:
        table_name = table.get("name")
        table_id = table.get("id")
        description = table.get("description", "")

        if not table_name or not table_id:
            continue

        # Check if description contains [RF] tag
        if description and "[RF]" in description:
            sanitized = _sanitize_filename(table_name)
            tagged_tables[table_name] = {
                "id": table_id,
                "icon_id": table_icons.get(table_name),
                "filename": sanitized,
            }
            print(f"  Found: {table_name}")

    print(f"✓ Found {len(tagged_tables)} tables with [RF] tag")
    return tagged_tables


def _get_reference_tables(api: DossAPI, org_id: str, workspace_name: str) -> Dict[str, Dict[str, str]]:
    workspace_response = api.fetch_workspaces(org_id)
    workspaces = workspace_response.get("data", {}).get("workspaces", [])
    target = None
    normalized = workspace_name.strip().lower()
    for ws in workspaces:
        ws_name = (ws.get("name") or "").strip().lower()
        if ws_name == normalized:
            target = ws
            break

    if not target:
        return {}

    tables: Dict[str, Dict[str, str]] = {}
    table_icons = _get_table_icon_map(api, org_id)

    for view in target.get("views", []):
        if view.get("viewableObjectType") != "TABLE":
            continue
        table_info = view.get("table") or {}
        table_name = table_info.get("name")
        table_id = table_info.get("id")
        if not table_name or not table_id:
            continue

        sanitized = _sanitize_filename(table_name)
        tables[table_name] = {
            "id": table_id,
            "icon_id": table_icons.get(table_name),
            "filename": sanitized,
        }

    return tables


def _get_table_icon_map(api: DossAPI, org_id: str) -> Dict[str, str]:
    response = api.fetch_organization_tables(org_id)
    tables = response.get("data", {}).get("tables", [])
    mapping: Dict[str, str] = {}
    for tbl in tables:
        name = tbl.get("name")
        icon = (tbl.get("icon") or {}).get("id")
        if name and icon:
            mapping[name] = icon
    return mapping


def _get_table_map(api: DossAPI, org_id: str) -> Dict[str, Dict[str, str]]:
    response = api.fetch_organization_tables(org_id)
    tables = response.get("data", {}).get("tables", [])
    mapping: Dict[str, Dict[str, str]] = {}
    for tbl in tables:
        name = tbl.get("name")
        table_id = tbl.get("id")
        icon = (tbl.get("icon") or {}).get("id")
        if name and table_id:
            mapping[name] = {"id": table_id, "icon_id": icon}
    return mapping


def _sync_icons(api: DossAPI, source_tables: Dict[str, Dict[str, str]], target_tables: Dict[str, Dict[str, str]]) -> None:
    for table_name, meta in source_tables.items():
        icon_id = meta.get("icon_id")
        target_meta = target_tables.get(table_name)
        if not icon_id or not target_meta:
            continue

        if target_meta.get("icon_id") == icon_id:
            continue

        try:
            api.update_table_icon(target_meta["id"], icon_id)
            print(f"Updated icon for {table_name}")
        except Exception as exc:  # pragma: no cover - network interaction
            print(f"Failed to update icon for {table_name}: {exc}")


def _sync_all_icons(api: DossAPI, source_org_id: str, target_org_id: str) -> int:
    """
    Sync icons for ALL tables between source and target orgs (not just reference tables).

    Returns:
        Number of icons successfully updated
    """
    print("\nSyncing icons for all tables...")

    # Get all tables from both orgs
    source_tables = _get_table_map(api, source_org_id)
    target_tables = _get_table_map(api, target_org_id)

    updated_count = 0
    skipped_no_icon = 0
    skipped_matched = 0
    skipped_missing = 0
    failed_count = 0

    for table_name, source_meta in source_tables.items():
        icon_id = source_meta.get("icon_id")
        target_meta = target_tables.get(table_name)

        # Skip if no icon in source
        if not icon_id:
            skipped_no_icon += 1
            continue

        # Skip if table doesn't exist in target
        if not target_meta:
            print(f"  ⊘ {table_name}: not found in target org")
            skipped_missing += 1
            continue

        # Skip if icon already matches
        if target_meta.get("icon_id") == icon_id:
            print(f"  ✓ {table_name}: icon already matches")
            skipped_matched += 1
            continue

        # Update icon
        try:
            api.update_table_icon(target_meta["id"], icon_id)
            print(f"  ✓ Updated icon for {table_name}")
            updated_count += 1
        except Exception as exc:  # pragma: no cover - network interaction
            print(f"  ✗ Failed to update icon for {table_name}: {exc}")
            failed_count += 1

    # Print summary
    print(f"\n{'='*60}")
    print(f"Icon sync summary:")
    print(f"  Updated: {updated_count}")
    print(f"  Already matched: {skipped_matched}")
    print(f"  No icon in source: {skipped_no_icon}")
    print(f"  Missing in target: {skipped_missing}")
    print(f"  Failed: {failed_count}")
    print(f"{'='*60}\n")

    return updated_count


def _export_table(data_api: DossDataAPIV3, table_id: str, csv_path: Path) -> bool:
    # Fetch full table schema to check indexAutogenerate and FORMULA columns
    schema_response = data_api.fetch_table_schema(table_id)
    schema = schema_response.get("data", {}).get("downloadTableJson", {})
    schema_columns = schema.get("columns", [])

    # Build list of columns to exclude (autogenerated IDs and FORMULA)
    excluded_column_names = set()

    for col_schema in schema_columns:
        col_name = col_schema.get("columnName")
        col_type = col_schema.get("type")
        is_autogenerate = col_schema.get("indexAutogenerate", False)

        if not col_name:
            continue

        # Exclude FORMULA columns
        if col_type == "FORMULA":
            excluded_column_names.add(col_name)

        # Exclude only AUTOGENERATED ID columns (not manual ID columns)
        if col_type == "ID" and is_autogenerate:
            excluded_column_names.add(col_name)

    # Download rows and convert to CSV
    rows = data_api.download_all_table_rows(table_id)

    # Get column names from schema (all columns)
    all_column_names = data_api.get_column_names_by_order(table_id)
    header, data_rows = data_api.rows_to_csv_data(rows, all_column_names)

    if not data_rows:
        return False

    # Remove Row ID (first column) and any excluded columns
    # Build index map of columns to keep
    columns_to_keep = []
    for idx, col_name in enumerate(header):
        if idx == 0:  # Skip Row ID
            continue
        if col_name not in excluded_column_names:
            columns_to_keep.append(idx)

    # Filter header and data rows
    filtered_header = [header[idx] for idx in columns_to_keep]
    filtered_rows = []
    for row in data_rows:
        filtered_row = [row[idx] for idx in columns_to_keep]
        filtered_rows.append(filtered_row)

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(filtered_header)
        writer.writerows(filtered_rows)

    return True


def _build_dependency_graph(api: DossAPI, tables: Dict[str, Dict[str, str]]) -> Dict[str, Set[str]]:
    """
    Build a dependency graph showing which tables lookup to which other tables.

    Args:
        api: DossAPI instance
        tables: Dict of table_name -> metadata

    Returns:
        Dict mapping table_name -> set of table names it depends on
    """
    dependency_graph: Dict[str, Set[str]] = {name: set() for name in tables.keys()}

    for table_name, meta in tables.items():
        table_id = meta["id"]

        # Fetch table details to get lookup columns
        try:
            detail_response = api.fetch_table_detail(table_id)
            table_data = detail_response.get("data", {}).get("table", {})
            columns = table_data.get("columns", [])

            # Find lookup columns
            for col in columns:
                col_type = col.get("type", "")

                if col_type in ("LOOKUP", "ARRAY<LOOKUP>"):
                    # Get lookup target table
                    lookup_col = col.get("lookupColumn", {})
                    lookup_table = lookup_col.get("table", {})
                    lookup_table_name = lookup_table.get("name")

                    # Check lookup column group as well
                    if not lookup_table_name:
                        lookup_group = col.get("lookupColumnGroup", {})
                        lookup_table = lookup_group.get("lookupTable", {})
                        lookup_table_name = lookup_table.get("name")

                    # Add dependency if target is in our table set
                    if lookup_table_name and lookup_table_name in tables:
                        dependency_graph[table_name].add(lookup_table_name)
        except:
            pass  # Skip tables we can't analyze

    return dependency_graph


def _topological_sort(dependency_graph: Dict[str, Set[str]]) -> List[str]:
    """
    Perform topological sort on dependency graph.

    Args:
        dependency_graph: Dict mapping table_name -> set of dependencies

    Returns:
        List of table names in dependency order (dependencies first)
    """
    # Calculate in-degree (number of dependencies) for each table
    in_degree = {table: len(deps) for table, deps in dependency_graph.items()}

    # Start with tables that have no dependencies
    queue = deque([table for table, degree in in_degree.items() if degree == 0])
    sorted_order = []

    while queue:
        table = queue.popleft()
        sorted_order.append(table)

        # Reduce in-degree for tables that depend on this one
        for other_table, deps in dependency_graph.items():
            if table in deps:
                in_degree[other_table] -= 1
                if in_degree[other_table] == 0:
                    queue.append(other_table)

    # Check for cycles
    if len(sorted_order) < len(dependency_graph):
        remaining = set(dependency_graph.keys()) - set(sorted_order)
        print(f"  WARNING: Circular dependencies detected involving: {', '.join(remaining)}")
        # Add remaining tables at the end
        sorted_order.extend(remaining)

    return sorted_order


def _sanitize_filename(name: str) -> str:
    sanitized = name.strip().replace("/", "-")
    sanitized = "".join(c for c in sanitized if c not in '<>:"\\|?*')
    return sanitized or "table"
