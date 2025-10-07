"""Bootloader duplication utilities."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Dict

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
    parser.set_defaults(handler=_run_initialize)


def _run_initialize(args) -> int:
    api = DossAPI()
    data_api = DossDataAPIV3(api.auth_token)
    uploader = CSVUploader(api.auth_token)

    workspace_tables = _get_reference_tables(
        api, args.source_org_id, args.workspace_name
    )

    if not workspace_tables:
        print(f"No tables found on workspace '{args.workspace_name}' in source org.")
        return 1

    target_tables = _get_table_map(api, args.target_org_id)

    missing_targets = [name for name in workspace_tables if name not in target_tables]
    if missing_targets:
        print("Warning: These tables are missing in the target org and will be skipped:")
        for name in missing_targets:
            print(f"  - {name}")

    _sync_icons(api, workspace_tables, target_tables)

    tables_to_process = [
        (name, meta)
        for name, meta in workspace_tables.items()
        if name in target_tables
    ]

    if not tables_to_process:
        print("No overlapping tables between source workspace and target org.")
        return 1

    with TemporaryDirectory() as tmp_dir:
        for table_name, meta in tables_to_process:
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


def _export_table(data_api: DossDataAPIV3, table_id: str, csv_path: Path) -> bool:
    rows = data_api.download_all_table_rows(table_id)
    header, data_rows = data_api.rows_to_csv_data(rows)

    if not data_rows:
        return False

    trimmed_header = header[1:]
    trimmed_rows = [row[1:] for row in data_rows]

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(trimmed_header)
        writer.writerows(trimmed_rows)

    return True


def _sanitize_filename(name: str) -> str:
    sanitized = name.strip().replace("/", "-")
    sanitized = "".join(c for c in sanitized if c not in '<>:"\\|?*')
    return sanitized or "table"
