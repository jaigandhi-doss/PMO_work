"""Table schema synchronization."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from doss_api import DossAPI

from .index import IndexManager, write_json_file, delete_removed_files


class TableSync:
    """Synchronizes table schemas to doss/tables/ directory."""

    def __init__(self, tables_dir: Path, api: DossAPI, org_id: str):
        self.tables_dir = tables_dir
        self.api = api
        self.org_id = org_id
        self.index_manager = IndexManager(tables_dir)

    def sync(self, verbose: bool = False) -> dict[str, Any]:
        """Sync all tables from DOSS.

        Returns:
            Dict with 'synced', 'deleted', and 'errors' counts
        """
        self.tables_dir.mkdir(parents=True, exist_ok=True)

        result = {
            "synced": 0,
            "deleted": 0,
            "errors": [],
        }

        # Fetch all tables
        tables_data = self._fetch_all_tables()
        if not tables_data:
            result["errors"].append("Failed to fetch tables")
            return result

        # Build index and write files
        index = {}
        current_ids = set()

        for table in tables_data:
            table_id = table["id"]
            current_ids.add(table_id)

            # Write table schema
            try:
                schema = self._fetch_table_schema(table_id)
                if schema:
                    write_json_file(self.tables_dir / f"{table_id}.json", schema)
                    result["synced"] += 1

                    if verbose:
                        print(f"    {table.get('name', table_id)}")
            except Exception as e:
                result["errors"].append(f"Failed to fetch table {table_id}: {e}")
                continue

            # Build index entry
            index[table_id] = {
                "name": table.get("name", ""),
                "slug": table.get("slug", ""),
                "is_child": table.get("is_child", False),
                "parent_id": table.get("parent_id"),
            }

        # Delete files for removed tables
        deleted = delete_removed_files(self.tables_dir, current_ids)
        result["deleted"] = len(deleted)

        # Save index
        self.index_manager.save_index(index)

        # Rebuild browse directory
        self.index_manager.rebuild_browse_dir(index, name_key="name")

        return result

    def _fetch_all_tables(self) -> list[dict]:
        """Fetch all tables including children and workspace tables."""
        all_tables = []
        seen_ids = set()

        # Fetch top-level tables
        try:
            response = self.api.fetch_organization_tables(self.org_id, include_description=True)
            top_level_tables = response.get("data", {}).get("tables", [])

            for table in top_level_tables:
                if table["id"] not in seen_ids:
                    table["is_child"] = False
                    table["parent_id"] = None
                    all_tables.append(table)
                    seen_ids.add(table["id"])

                    # Fetch child tables
                    child_tables = self._fetch_child_tables(table["id"])
                    for child in child_tables:
                        if child["id"] not in seen_ids:
                            child["is_child"] = True
                            child["parent_id"] = table["id"]
                            all_tables.append(child)
                            seen_ids.add(child["id"])

        except Exception as e:
            print(f"Error fetching tables: {e}")
            return []

        return all_tables

    def _fetch_child_tables(self, parent_table_id: str) -> list[dict]:
        """Fetch child tables for a parent table."""
        try:
            response = self.api.fetch_table_detail(parent_table_id)
            table_data = response.get("data", {}).get("table", {})
            return table_data.get("childTables", [])
        except Exception:
            return []

    def _fetch_table_schema(self, table_id: str) -> dict | None:
        """Fetch full schema for a single table."""
        try:
            response = self.api.fetch_table_schema(table_id)
            schema_json = response.get("data", {}).get("table", {}).get("rjsfSchema")

            if schema_json:
                import json
                if isinstance(schema_json, str):
                    return json.loads(schema_json)
                return schema_json

            # Fall back to table detail if no RJSF schema
            response = self.api.fetch_table_detail(table_id)
            return response.get("data", {}).get("table", {})

        except Exception as e:
            print(f"Error fetching schema for {table_id}: {e}")
            return None
