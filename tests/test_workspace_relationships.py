#!/usr/bin/env python3
"""Test workspace relationship discovery"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from config import get_auth_token
from doss_api import DossAPI
from data_discovery import DataDiscovery

def test_workspace_relationships():
    # Get auth token
    token = get_auth_token()
    if not token:
        print("No auth token found")
        return

    # Initialize
    api = DossAPI(auth_token=token)
    discovery = DataDiscovery(api)

    org_id = "b70991b4-e31d-4a19-b3bc-f62e58eb3653"  # Bootloader

    # Build complete data model
    print("Building data model...")
    data_model = discovery.build_complete_data_model(org_id)

    # Check workspace relationships
    workspace_rels = data_model.get_workspace_relationships()
    print(f"\nFound {len(workspace_rels)} workspace relationships:")

    # Show examples
    sku_alias_found = False
    for rel in workspace_rels:
        if "SKU" in rel.source_table_name and "SKU" in rel.target_table_name:
            print(f"  {rel.source_table_name} appears on {rel.target_table_name}'s workspace")
            if "Alias" in rel.source_table_name or "Reference" in rel.source_table_name:
                sku_alias_found = True

    if sku_alias_found:
        print("\n✓ SUCCESS: SKU Alias/Reference table found on SKUs workspace!")
    else:
        print("\n✗ FAILURE: SKU Alias/Reference table NOT found on any workspace")

    # Check CSV output
    print("\nChecking tables with workspace relationships:")
    tables_with_workspaces = [
        table for table in data_model.tables.values()
        if table.workspace_ids
    ]
    print(f"  {len(tables_with_workspaces)} tables appear on other tables' workspaces")

    # Find SKU Alias specifically
    sku_alias_id = "a6cb42fc-dbba-4c34-9973-6cdee87c2d7c"
    sku_alias = data_model.get_table(sku_alias_id)
    if sku_alias:
        print(f"\nSKU Alias table found:")
        print(f"  Name: {sku_alias.name}")
        print(f"  ID: {sku_alias.id}")
        print(f"  Appears on workspaces: {sku_alias.workspace_names}")
        print(f"  Workspace owner IDs: {sku_alias.workspace_ids}")
    else:
        print(f"\nSKU Alias table (ID: {sku_alias_id}) not found in data model")

if __name__ == "__main__":
    test_workspace_relationships()