"""
Data discovery module for comprehensive table and relationship extraction
"""

import sys
from typing import Dict, List, Set, Optional, Any
from doss_api import DossAPI
from data_model import DataModel, Table, Workspace
from schema_parser import SchemaParser


class DataDiscovery:
    """Comprehensive data discovery for DOSS organizations"""

    def __init__(self, api_client: DossAPI):
        """
        Initialize data discovery with API client.

        Args:
            api_client: Configured DossAPI instance
        """
        self.api = api_client
        self.parser = SchemaParser()

    def discover_all_tables(self, org_id: str, fetch_schemas: bool = True) -> DataModel:
        """
        Discover all tables for an organization including child tables.

        Args:
            org_id: Organization ID
            fetch_schemas: Whether to fetch full schemas for each table

        Returns:
            Complete DataModel with all tables
        """
        print(f"Starting comprehensive table discovery for organization {org_id}")

        # Initialize data model
        data_model = DataModel(organization_id=org_id)

        # Fetch organization info
        print("Fetching organization information...")
        org_response = self.api.fetch_organization_info(org_id)
        if org_response and 'data' in org_response and 'organization' in org_response['data']:
            org_data = org_response['data']['organization']
            data_model.organization_name = org_data.get('name', org_id)
            print(f"Organization: {data_model.organization_name}")

        # Fetch top-level tables
        print("\nFetching top-level tables...")
        tables_response = self.api.fetch_organization_tables(org_id)
        top_level_tables = self.parser.parse_tables_list_response(tables_response)
        print(f"Found {len(top_level_tables)} top-level tables")

        # Add top-level tables to data model
        for table in top_level_tables:
            data_model.add_table(table)

        # Discover child tables recursively
        print("\nDiscovering child tables...")
        all_table_ids = set([t.id for t in top_level_tables])
        tables_to_check = list(all_table_ids)
        checked_tables = set()

        while tables_to_check:
            table_id = tables_to_check.pop(0)
            if table_id in checked_tables:
                continue
            checked_tables.add(table_id)

            # Fetch table detail to find children and get column details
            detail_response = self.api.fetch_table_detail(table_id)
            detailed_table, child_ids = self.parser.parse_table_detail_response(detail_response)

            # Update or add the table with full details
            if detailed_table:
                existing_table = data_model.get_table(table_id)
                if existing_table:
                    # Merge the detailed information
                    existing_table.columns = detailed_table.columns
                    existing_table.child_table_ids = detailed_table.child_table_ids
                    existing_table.child_table_names = detailed_table.child_table_names
                    if detailed_table.parent_table_id:
                        existing_table.parent_table_id = detailed_table.parent_table_id
                        existing_table.parent_table_name = detailed_table.parent_table_name
                else:
                    # Add new table with details
                    data_model.add_table(detailed_table)

            for i, child_id in enumerate(child_ids):
                if child_id not in all_table_ids:
                    child_name = detailed_table.child_table_names[i] if i < len(detailed_table.child_table_names) else child_id
                    print(f"  Found child table: {child_name} ({child_id})")
                    all_table_ids.add(child_id)
                    tables_to_check.append(child_id)

                    # Create or update child table entry
                    child_table = data_model.get_table(child_id)
                    if not child_table:
                        child_table = Table(id=child_id, name=child_name)
                        child_table.parent_table_id = table_id
                        child_table.parent_table_name = detailed_table.name if detailed_table else table_id
                        data_model.add_table(child_table)
                    else:
                        # Update parent info if not set
                        if not child_table.parent_table_id:
                            child_table.parent_table_id = table_id
                            child_table.parent_table_name = detailed_table.name if detailed_table else table_id

        print(f"Total tables discovered: {len(all_table_ids)}")

        # Fetch full schemas if requested
        if fetch_schemas:
            print("\nFetching full schemas for all tables...")
            self._fetch_and_merge_schemas(data_model, all_table_ids)

        # Discover workspace relationships
        print("\nDiscovering workspace relationships...")
        self._discover_workspace_relationships(data_model, org_id)

        # Validate the data model
        print("\nValidating data model...")
        issues = data_model.validate()
        if issues:
            print(f"  Found {len(issues)} validation issues:")
            for issue in issues[:5]:  # Show first 5 issues
                print(f"    - {issue}")
        else:
            print("  No validation issues found")

        return data_model

    def _fetch_and_merge_schemas(self, data_model: DataModel, table_ids: Set[str]):
        """
        Fetch and merge full schemas for all tables.

        Args:
            data_model: DataModel to update
            table_ids: Set of table IDs to fetch schemas for
        """
        total = len(table_ids)
        for i, table_id in enumerate(table_ids, 1):
            print(f"  Fetching schema {i}/{total}: {table_id}")

            try:
                schema_response = self.api.fetch_table_schema(table_id)

                if schema_response and 'data' in schema_response and 'downloadTableJson' in schema_response['data']:
                    schema = schema_response['data']['downloadTableJson']
                    if schema:
                        # Get existing table
                        table = data_model.get_table(table_id)
                        if table:
                            # Merge with schema information
                            updated_table = self.parser.merge_table_with_schema(table, schema)
                            # Update child table names if we have them
                            if updated_table.child_table_ids:
                                for child_id in updated_table.child_table_ids:
                                    child_table = data_model.get_table(child_id)
                                    if child_table and not child_table.name:
                                        # Name might be in the schema
                                        pass
            except Exception as e:
                print(f"    Error fetching schema for {table_id}: {e}", file=sys.stderr)

    def _discover_workspace_relationships(self, data_model: DataModel, org_id: str):
        """
        Discover workspace relationships (ON_WORKSPACE).
        A workspace relationship exists when Table A appears on Table B's workspace.

        Args:
            data_model: DataModel to update
            org_id: Organization ID
        """
        print("  Fetching all workspaces for organization...")

        try:
            # Fetch ALL workspaces for the organization
            response = self.api.fetch_workspaces(org_id)

            if not response or 'data' not in response or 'workspaces' not in response['data']:
                print("    No workspaces found")
                return

            workspaces = response['data']['workspaces']
            print(f"  Found {len(workspaces)} workspaces")

            workspace_count = 0
            tables_on_workspaces = set()
            workspace_to_table = {}  # Map workspace ID to owning table

            # First pass: identify which table owns each workspace
            for ws in workspaces:
                ws_id = ws.get('id')
                ws_table = ws.get('table')

                if ws_id and ws_table and isinstance(ws_table, dict):
                    owner_table_id = ws_table.get('id')
                    owner_table_name = ws_table.get('name', '')
                    owner_table_slug = ws_table.get('slug', '')

                    if owner_table_id:
                        workspace_to_table[ws_id] = (owner_table_id, owner_table_name, owner_table_slug)
                        workspace_count += 1

            print(f"  Found {workspace_count} workspaces owned by tables")

            # Second pass: process views to find tables appearing on workspaces
            for ws in workspaces:
                ws_id = ws.get('id')
                views = ws.get('views', [])

                if ws_id not in workspace_to_table:
                    continue

                owner_table_id, owner_table_name, owner_table_slug = workspace_to_table[ws_id]

                for view in views:
                    if view.get('viewableObjectType') == 'TABLE':
                        view_table = view.get('table')

                        if view_table and isinstance(view_table, dict):
                            view_table_id = view_table.get('id')
                            view_table_name = view_table.get('name', '')
                            view_table_slug = view_table.get('slug', '')

                            # Skip if table appears on its own workspace
                            if view_table_id and view_table_id != owner_table_id:
                                tables_on_workspaces.add(view_table_id)

                                # Update or create the table that appears on the workspace
                                target_table = data_model.get_table(view_table_id)

                                if target_table:
                                    if owner_table_id not in target_table.workspace_ids:
                                        target_table.workspace_ids.append(owner_table_id)
                                        target_table.workspace_names.append(owner_table_name)
                                        target_table.workspace_slugs.append(owner_table_slug)
                                        print(f"    Found: {view_table_name} appears on {owner_table_name}'s workspace")
                                else:
                                    # Create a new table entry for tables we haven't seen yet
                                    new_table = Table(id=view_table_id, name=view_table_name, slug=view_table_slug)
                                    new_table.workspace_ids.append(owner_table_id)
                                    new_table.workspace_names.append(owner_table_name)
                                    new_table.workspace_slugs.append(owner_table_slug)
                                    data_model.add_table(new_table)
                                    print(f"    Discovered new table: {view_table_name} on {owner_table_name}'s workspace")

            # Third pass: fetch detailed workspace info for workspaces with potential child workspaces
            # This is optional but can find additional relationships
            for ws_id in list(workspace_to_table.keys())[:10]:  # Limit to avoid too many requests
                try:
                    self._check_workspace_children(data_model, ws_id, workspace_to_table[ws_id])
                except:
                    pass  # Silently continue if there's an error

            print(f"  Found {len(tables_on_workspaces)} tables appearing on other tables' workspaces")

        except Exception as e:
            print(f"  Error discovering workspaces: {e}", file=sys.stderr)

    def _check_workspace_children(self, data_model: DataModel, workspace_id: str, owner_info: tuple):
        """
        Check child workspaces for additional tables.

        Args:
            data_model: DataModel to update
            workspace_id: The workspace ID to check
            owner_info: Tuple of (owner_table_id, owner_table_name, owner_table_slug)
        """
        try:
            response = self.api.fetch_workspace_detail(workspace_id)

            if response and 'data' in response and 'workspaceWithChildren' in response['data']:
                workspace_data = response['data']['workspaceWithChildren']
                owner_table_id, owner_table_name, owner_table_slug = owner_info

                # Check child workspaces
                child_workspaces = workspace_data.get('childWorkspaces', [])
                for child_ws in child_workspaces:
                    child_table_info = child_ws.get('table')
                    if child_table_info and isinstance(child_table_info, dict):
                        child_table_id = child_table_info.get('id')
                        child_table_name = child_table_info.get('name', '')
                        child_table_slug = child_table_info.get('slug', '')

                        # This child workspace's table also appears on the owner's workspace conceptually
                        if child_table_id and child_table_id != owner_table_id:
                            target_table = data_model.get_table(child_table_id)
                            if target_table:
                                if owner_table_id not in target_table.workspace_ids:
                                    target_table.workspace_ids.append(owner_table_id)
                                    target_table.workspace_names.append(owner_table_name)
                                    target_table.workspace_slugs.append(owner_table_slug)

                    # Also check views in child workspace
                    views = child_ws.get('views', [])
                    for view in views:
                        if view.get('viewableObjectType') == 'TABLE':
                            view_table = view.get('table')
                            if view_table and isinstance(view_table, dict):
                                view_table_id = view_table.get('id')
                                view_table_name = view_table.get('name', '')
                                view_table_slug = view_table.get('slug', '')

                                if view_table_id and view_table_id != owner_table_id:
                                    target_table = data_model.get_table(view_table_id)
                                    if target_table:
                                        if owner_table_id not in target_table.workspace_ids:
                                            target_table.workspace_ids.append(owner_table_id)
                                            target_table.workspace_names.append(owner_table_name)
                                            target_table.workspace_slugs.append(owner_table_slug)
                                    else:
                                        # Create a minimal table entry if it doesn't exist
                                        new_table = Table(id=view_table_id, name=view_table_name, slug=view_table_slug)
                                        new_table.workspace_ids.append(owner_table_id)
                                        new_table.workspace_names.append(owner_table_name)
                                        new_table.workspace_slugs.append(owner_table_slug)
                                        data_model.add_table(new_table)

        except Exception as e:
            # Silently continue if there's an error fetching child workspaces
            pass

    def discover_child_tables_only(self, parent_table_ids: List[str]) -> Dict[str, List[str]]:
        """
        Discover only child tables for given parent tables.

        Args:
            parent_table_ids: List of parent table IDs

        Returns:
            Dictionary mapping parent table ID to list of child table IDs
        """
        child_map = {}

        for parent_id in parent_table_ids:
            print(f"Checking for children of {parent_id}")
            try:
                response = self.api.fetch_table_detail(parent_id)
                _, child_ids = self.parser.parse_table_detail_response(response)

                if child_ids:
                    child_map[parent_id] = child_ids
                    print(f"  Found {len(child_ids)} child tables")
                else:
                    child_map[parent_id] = []

            except Exception as e:
                print(f"  Error fetching children for {parent_id}: {e}", file=sys.stderr)
                child_map[parent_id] = []

        return child_map

    def build_complete_data_model(self, org_id: str) -> DataModel:
        """
        Build a complete data model with all relationships.

        Args:
            org_id: Organization ID

        Returns:
            Complete DataModel with all tables, columns, and relationships
        """
        # This is the main entry point that combines everything
        data_model = self.discover_all_tables(org_id, fetch_schemas=True)

        # Additional processing if needed
        print("\nBuilding relationship graph...")
        lookup_rels = data_model.get_lookup_relationships()
        parent_child_rels = data_model.get_parent_child_relationships()
        workspace_rels = data_model.get_workspace_relationships()

        print(f"  Found {len(lookup_rels)} lookup relationships")
        print(f"  Found {len(parent_child_rels)} parent-child relationships")
        print(f"  Found {len(workspace_rels)} workspace relationships")

        return data_model

    def get_table_hierarchy(self, data_model: DataModel) -> Dict[str, Any]:
        """
        Build a hierarchical representation of tables.

        Args:
            data_model: The complete data model

        Returns:
            Dictionary representing the table hierarchy
        """
        hierarchy = {
            "top_level_tables": [],
            "child_tables_by_parent": {},
            "tables_by_workspace": {}
        }

        # Build top-level tables list
        for table in data_model.get_top_level_tables():
            table_info = {
                "id": table.id,
                "name": table.name,
                "children": [
                    {"id": child_id, "name": child_name}
                    for child_id, child_name in zip(table.child_table_ids, table.child_table_names)
                ],
                "workspaces": [
                    {"id": ws_id, "name": ws_name}
                    for ws_id, ws_name in zip(table.workspace_ids, table.workspace_names)
                ]
            }
            hierarchy["top_level_tables"].append(table_info)

            # Map children
            if table.child_table_ids:
                hierarchy["child_tables_by_parent"][table.id] = table.child_table_ids

        # Build workspace mapping
        for workspace in data_model.workspaces.values():
            hierarchy["tables_by_workspace"][workspace.id] = {
                "name": workspace.name,
                "tables": workspace.table_ids
            }

        return hierarchy