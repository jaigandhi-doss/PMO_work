#!/usr/bin/env python3

import json
import os
import sys

def debug_lookups(org_dir: str):
    """Debug script to show all lookup relationships found."""
    schemas_dir = None
    for item in os.listdir(org_dir):
        if item.endswith('_schemas'):
            schemas_dir = os.path.join(org_dir, item)
            break

    if not schemas_dir:
        print(f"No schemas directory found in {org_dir}")
        return

    print(f"Analyzing schemas in: {schemas_dir}")
    print("-" * 60)

    lookup_count = 0
    for filename in sorted(os.listdir(schemas_dir)):
        if filename.startswith('table_') and filename.endswith('.json'):
            filepath = os.path.join(schemas_dir, filename)
            with open(filepath, 'r') as f:
                schema = json.load(f)

            table_data = schema.get('data', {}).get('downloadTableJson', {})
            table_name = table_data.get('tableName', 'Unknown')
            table_id = filename.replace('table_', '').replace('.json', '')
            columns = table_data.get('columns', [])

            for column in columns:
                if column.get('type') == 'LOOKUP':
                    lookup_count += 1
                    column_name = column.get('columnName', 'Unknown')
                    lookup_info = column.get('lookupColumn', {})

                    target_table = lookup_info.get('table', {})
                    target_column = lookup_info.get('column', {})

                    print(f"\nLOOKUP #{lookup_count}:")
                    print(f"  FROM: ({table_name}, {column_name})")
                    print(f"    Table ID: {table_id}")
                    print(f"  TO: ({target_table.get('name', 'Unknown')}, {target_column.get('name', 'Unknown')})")
                    print(f"    Table ID: {target_table.get('id', 'Unknown')}")
                    print(f"    Column ID: {target_column.get('id', 'Unknown')}")
                    print(f"  Raw lookup data: {json.dumps(lookup_info, indent=4)}")

    print(f"\n\nTotal lookups found: {lookup_count}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 debug_lookups.py <org_dir>")
        sys.exit(1)
    debug_lookups(sys.argv[1])