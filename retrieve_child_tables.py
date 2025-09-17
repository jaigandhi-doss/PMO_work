#!/usr/bin/env python3
"""
Helper script to detect and retrieve child tables from the Verve inventory management system.
Child tables are nested tables that won't appear in the main getTables query.

This script:
1. Fetches all top-level tables for an organization
2. Checks each table for child tables using the getTable query
3. Recursively retrieves all child tables and their schemas
4. Outputs a complete list including parent-child relationships

Usage: python3 retrieve_child_tables.py <organization_id>
"""

import json
import requests
import sys
import os
import subprocess
import re
import csv
from typing import Dict, List, Set, Any, Optional, Tuple
from pathlib import Path

# Hardcoded auth token - replace with your actual token
HARDCODED_AUTH_TOKEN = "eyJhbGciOiJSUzI1NiIsImtpZCI6IjUwMDZlMjc5MTVhMTcwYWIyNmIxZWUzYjgxZDExNjU0MmYxMjRmMjAiLCJ0eXAiOiJKV1QifQ.eyJuYW1lIjoiTWF0dGVvIENhcnJhYmJhIiwicGljdHVyZSI6Imh0dHBzOi8vbGgzLmdvb2dsZXVzZXJjb250ZW50LmNvbS9hL0FDZzhvY0lMOHNQWUNORENlQk41LWlndmVDVlJIT0E2eDJXeXpGNFZYQ01jZE1aMHJ2TEJCdz1zOTYtYyIsImlzcyI6Imh0dHBzOi8vc2VjdXJldG9rZW4uZ29vZ2xlLmNvbS9wcm9kdWN0aW9uLTM5NjAxNyIsImF1ZCI6InByb2R1Y3Rpb24tMzk2MDE3IiwiYXV0aF90aW1lIjoxNzU3MzcxNjY5LCJ1c2VyX2lkIjoiNnA5NHJLQ3J4TFRXTEJFYk5VMENUMVZad3g0MyIsInN1YiI6IjZwOTRyS0NyeExUV0xCRWJOVTBDVDFWWnd4NDMiLCJpYXQiOjE3NTgxMjAyNjIsImV4cCI6MTc1ODEyMzg2MiwiZW1haWwiOiJtYXR0ZW9AZG9zcy5jb20iLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiZmlyZWJhc2UiOnsiaWRlbnRpdGllcyI6eyJnb29nbGUuY29tIjpbIjExNzE0NDk1MjEyNDg1ODY4NDgzOSJdLCJlbWFpbCI6WyJtYXR0ZW9AZG9zcy5jb20iXX0sInNpZ25faW5fcHJvdmlkZXIiOiJnb29nbGUuY29tIn19.kYxFYlmej6EhFFMxTiLXYn_4CUEPNKBkvunU8qw_acCpQzh3dZm9sLhH1FpM5PLqvI5_3IOCh89kLmxTg3TRnrXytRo-4tV_nTfCq7C93_QqHS-HFtIW8Nlcy6SUbbWyaTrhq1aDpzIbD7kN_zVtPE1fh1CX-1AtMgsF5bKg2aMUoYFLkAbaOnl1cdKD-iqXifmGMZvEo4r3LFA9hyqS8u4nPjAamLJtF2zeKVvVA5QmcDv-4DBGlgaAzquATyqd9MHf0NSTIVH3LjJEYsSrN6UOl_KaoBVndVu_kbIS1ZybOA8txI7Zm2APRB8f9JAiZu1QetwNZMCG1HIM-Fb_eA"

def fetch_organization_info(org_id: str, auth_token: str) -> Dict[str, Any]:
    """
    Fetch organization information including name.

    Args:
        org_id: The organization ID
        auth_token: Authorization token

    Returns:
        API response as dictionary
    """
    url = "https://api-admin.doss.com/graphql"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}",
        "Accept": "*/*",
        "Origin": "https://admin.doss.com",
        "Referer": "https://admin.doss.com/"
    }

    query = """query getOrganization($organizationId: ID!) {
  organization(organizationId: $organizationId) {
    id
    name
    __typename
  }
}"""

    payload = {
        "operationName": "getOrganization",
        "variables": {
            "organizationId": org_id
        },
        "query": query
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Warning: Could not fetch organization name: {e}", file=sys.stderr)
        return None


def fetch_organization_tables(org_id: str, auth_token: str) -> Dict[str, Any]:
    """
    Fetch the list of top-level tables for an organization.
    """
    url = "https://api-admin.doss.com/graphql"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}",
        "Accept": "*/*",
        "Origin": "https://admin.doss.com",
        "Referer": "https://admin.doss.com/"
    }

    query = """query getTables($organizationId: ID!) {
  tables(organizationId: $organizationId) {
    id
    name
    columns {
      id
      name
      __typename
    }
    __typename
  }
}"""

    payload = {
        "operationName": "getTables",
        "variables": {
            "organizationId": org_id
        },
        "query": query
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching organization tables: {e}", file=sys.stderr)
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}", file=sys.stderr)
        sys.exit(1)


def fetch_table_with_children(table_id: str, auth_token: str) -> Dict[str, Any]:
    """
    Fetch detailed table information including child tables.
    Uses the getTable query which includes childTables field.
    """
    url = "https://api-admin.doss.com/graphql"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}",
        "Accept": "*/*",
        "Origin": "https://admin.doss.com",
        "Referer": "https://admin.doss.com/"
    }

    # Simplified query focusing on what we need for child table detection
    query = """query getTable($tableId: ID!) {
  table(tableId: $tableId) {
    id
    name
    slug
    parentTable {
      id
      name
      __typename
    }
    childTables {
      id
      name
      slug
      hasRows
      columns {
        id
        name
        type
        innerType
        lookupColumn {
          id
          name
          type
          table {
            id
            name
            __typename
          }
          __typename
        }
        __typename
      }
      __typename
    }
    columns {
      id
      name
      type
      innerType
      lookupColumn {
        id
        name
        type
        table {
          id
          name
          __typename
        }
        __typename
      }
      __typename
    }
    __typename
  }
}"""

    payload = {
        "operationName": "getTable",
        "variables": {
            "tableId": table_id
        },
        "query": query
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching table {table_id}: {e}", file=sys.stderr)
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}", file=sys.stderr)
        return None


def fetch_table_schema(table_id: str, auth_token: str) -> Dict[str, Any]:
    """
    Fetch full schema for a single table using downloadTableJson.
    """
    url = "https://api-admin.doss.com/graphql"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}",
        "Accept": "*/*",
        "Origin": "https://admin.doss.com",
        "Referer": "https://admin.doss.com/"
    }

    query = """
    query downloadTableJson($tableId: ID!) {
        downloadTableJson(tableId: $tableId)
    }
    """

    payload = {
        "operationName": "downloadTableJson",
        "variables": {
            "tableId": table_id
        },
        "query": query.strip()
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching schema for table {table_id}: {e}", file=sys.stderr)
        return None


def discover_all_tables(org_id: str, auth_token: str) -> Tuple[Dict[str, Dict], Dict[str, List[str]]]:
    """
    Discover all tables including child tables for an organization.

    Returns:
        - Dictionary of all tables (id -> table info)
        - Dictionary of parent-child relationships (parent_id -> [child_ids])
    """
    all_tables = {}
    parent_child_map = {}
    discovered_ids = set()
    tables_to_check = []

    # Step 1: Get all top-level tables
    print("Fetching top-level tables...")
    org_tables_response = fetch_organization_tables(org_id, auth_token)
    top_level_tables = org_tables_response.get('data', {}).get('tables', [])

    print(f"Found {len(top_level_tables)} top-level tables")

    # Add top-level tables to our list to check
    for table in top_level_tables:
        table_id = table['id']
        table_name = table['name']
        all_tables[table_id] = {
            'id': table_id,
            'name': table_name,
            'parent_id': None,
            'is_child': False,
            'columns': table.get('columns', [])
        }
        discovered_ids.add(table_id)
        tables_to_check.append(table_id)

    # Step 2: Check each table for child tables
    print("\nChecking for child tables...")
    checked_count = 0

    while tables_to_check:
        current_table_id = tables_to_check.pop(0)
        checked_count += 1

        print(f"[{checked_count}] Checking table: {all_tables[current_table_id]['name']} ({current_table_id})")

        # Fetch detailed info including child tables
        table_detail = fetch_table_with_children(current_table_id, auth_token)

        if table_detail and 'data' in table_detail and 'table' in table_detail['data']:
            table_data = table_detail['data']['table']
            child_tables = table_data.get('childTables', [])

            if child_tables:
                print(f"  → Found {len(child_tables)} child table(s):")
                parent_child_map[current_table_id] = []

                for child in child_tables:
                    child_id = child['id']
                    child_name = child['name']

                    print(f"     • {child_name} ({child_id})")

                    parent_child_map[current_table_id].append(child_id)

                    if child_id not in discovered_ids:
                        # Add newly discovered child table
                        all_tables[child_id] = {
                            'id': child_id,
                            'name': child_name,
                            'parent_id': current_table_id,
                            'is_child': True,
                            'columns': child.get('columns', [])
                        }
                        discovered_ids.add(child_id)

                        # No need to check for grandchildren as per requirement
                        # tables_to_check.append(child_id)

    return all_tables, parent_child_map


def sanitize_filename(name: str) -> str:
    """
    Sanitize a string to be safe for use in filenames.
    """
    # Replace problematic characters
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    # Replace multiple spaces with single underscore
    name = re.sub(r'\s+', '_', name)
    # Replace multiple underscores with single underscore
    name = re.sub(r'_+', '_', name)
    # Remove leading/trailing underscores and dots
    name = name.strip('_.')
    # Limit length
    if len(name) > 100:
        name = name[:100]
    return name if name else "unnamed"


def save_complete_table_list(all_tables: Dict, parent_child_map: Dict, output_dir: str, org_name: str = ""):
    """
    Save the complete table list including parent-child relationships.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Get safe org name for file naming
    safe_org_name = sanitize_filename(org_name) if org_name else "org"

    # Save complete table list
    table_list_file = os.path.join(output_dir, f"{safe_org_name}_complete_table_list.json")
    with open(table_list_file, 'w') as f:
        json.dump({
            'tables': all_tables,
            'parent_child_relationships': parent_child_map
        }, f, indent=2)

    print(f"\nSaved complete table list to: {table_list_file}")

    # Save human-readable summary
    summary_file = os.path.join(output_dir, f"{safe_org_name}_table_hierarchy.txt")
    with open(summary_file, 'w') as f:
        f.write("TABLE HIERARCHY\n")
        f.write("=" * 60 + "\n\n")

        # Write top-level tables and their children
        top_level_tables = [t for t in all_tables.values() if not t['is_child']]

        f.write(f"Found {len(all_tables)} total tables:\n")
        f.write(f"  - {len(top_level_tables)} top-level tables\n")
        f.write(f"  - {len(all_tables) - len(top_level_tables)} child tables\n\n")

        for table in sorted(top_level_tables, key=lambda x: x['name']):
            f.write(f"📁 {table['name']} ({table['id']})\n")

            # Write children if any
            if table['id'] in parent_child_map:
                for child_id in parent_child_map[table['id']]:
                    child = all_tables[child_id]
                    f.write(f"   └── {child['name']} ({child_id})\n")

                    # Check for grandchildren
                    if child_id in parent_child_map:
                        for grandchild_id in parent_child_map[child_id]:
                            grandchild = all_tables[grandchild_id]
                            f.write(f"       └── {grandchild['name']} ({grandchild_id})\n")

        f.write("\n")

    print(f"Saved hierarchy summary to: {summary_file}")


def generate_csv_with_all_fields(all_tables: Dict, schemas_dir: str, output_csv: str):
    """
    Generate a CSV file with all tables, fields, IDs, data types, and parent relationships.

    Args:
        all_tables: Dictionary of all tables including metadata
        schemas_dir: Directory containing the schema JSON files
        output_csv: Path to the output CSV file
    """
    csv_data = []

    # Process each table
    for table_id, table_info in all_tables.items():
        table_name = table_info['name']
        parent_name = ''
        parent_id = ''

        # Get parent information if it's a child table
        if table_info['is_child'] and table_info['parent_id']:
            parent_id = table_info['parent_id']
            parent_name = all_tables[parent_id]['name'] if parent_id in all_tables else ''

        # Try to load the full schema to get field details with data types
        schema_loaded = False
        columns_with_types = {}

        # Look for the schema file
        for filename in os.listdir(schemas_dir):
            if table_id in filename and filename.endswith('.json'):
                schema_path = os.path.join(schemas_dir, filename)
                try:
                    with open(schema_path, 'r') as f:
                        schema = json.load(f)
                        if 'data' in schema and 'downloadTableJson' in schema['data']:
                            table_data = schema['data']['downloadTableJson']
                            for idx, column in enumerate(table_data.get('columns', [])):
                                # Use index as a fallback if no columnId
                                col_id = column.get('columnId', '') or f"col_{idx}"
                                col_name = column.get('columnName', '')
                                col_type = column.get('type', '')
                                inner_type = column.get('innerType', '')

                                # Format type for arrays
                                if col_type == 'ARRAY' and inner_type:
                                    full_type = f"ARRAY<{inner_type}>"
                                else:
                                    full_type = col_type

                                columns_with_types[col_id] = {
                                    'name': col_name,
                                    'type': full_type
                                }
                            schema_loaded = True
                            break
                except Exception as e:
                    print(f"Warning: Could not load schema for {table_name}: {e}")

        # If we have schema data, use it; otherwise fall back to basic column info
        if schema_loaded and columns_with_types:
            # Add rows for each field from the schema
            for col_id, col_info in columns_with_types.items():
                csv_data.append({
                    'Table Name': table_name,
                    'Table ID': table_id,
                    'Parent Table': parent_name,
                    'Parent Table ID': parent_id,
                    'Field Name': col_info['name'],
                    'Field ID': col_id,
                    'Data Type': col_info['type']
                })
        else:
            # Fall back to basic column information if available
            columns = table_info.get('columns', [])
            if columns:
                for column in columns:
                    col_name = column.get('name', '')
                    col_id = column.get('id', '')
                    col_type = column.get('type', '')
                    inner_type = column.get('innerType', '')

                    # Format type for arrays
                    if col_type == 'ARRAY' and inner_type:
                        full_type = f"ARRAY<{inner_type}>"
                    elif col_type:
                        full_type = col_type
                    else:
                        full_type = ''

                    csv_data.append({
                        'Table Name': table_name,
                        'Table ID': table_id,
                        'Parent Table': parent_name,
                        'Parent Table ID': parent_id,
                        'Field Name': col_name,
                        'Field ID': col_id,
                        'Data Type': full_type
                    })
            else:
                # If no columns, still add a row for the table
                csv_data.append({
                    'Table Name': table_name,
                    'Table ID': table_id,
                    'Parent Table': parent_name,
                    'Parent Table ID': parent_id,
                    'Field Name': '',
                    'Field ID': '',
                    'Data Type': ''
                })

    # Sort by table name and field name for better readability
    csv_data.sort(key=lambda x: (x['Table Name'], x['Field Name']))

    # Write to CSV
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['Table Name', 'Table ID', 'Parent Table', 'Parent Table ID',
                     'Field Name', 'Field ID', 'Data Type']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_data)

    print(f"\nCSV file saved to: {output_csv}")
    print(f"  - {len(set(row['Table ID'] for row in csv_data))} tables")
    print(f"  - {len(csv_data)} total fields")

    return csv_data


def fetch_all_schemas_with_children(all_tables: Dict, auth_token: str, output_dir: str, org_name: str = ""):
    """
    Fetch full schemas for all discovered tables including child tables.
    """
    safe_org_name = sanitize_filename(org_name) if org_name else "org"
    schemas_dir = os.path.join(output_dir, f"{safe_org_name}_schemas")
    os.makedirs(schemas_dir, exist_ok=True)

    success_count = 0
    failed_count = 0

    print(f"\nFetching schemas for {len(all_tables)} tables (including child tables)...")

    for i, (table_id, table_info) in enumerate(all_tables.items(), 1):
        table_type = "child" if table_info['is_child'] else "top-level"
        print(f"[{i}/{len(all_tables)}] Fetching schema for {table_type} table: {table_info['name']}")

        schema = fetch_table_schema(table_id, auth_token)

        if schema:
            # Save to file with parent info in filename if it's a child
            if table_info['is_child']:
                parent_name = sanitize_filename(all_tables[table_info['parent_id']]['name'])
                table_name = sanitize_filename(table_info['name'])
                filename = f"child_{parent_name}___{table_name}_{table_id}.json"
            else:
                table_name = sanitize_filename(table_info['name'])
                filename = f"table_{table_name}_{table_id}.json"

            output_file = os.path.join(schemas_dir, filename)
            with open(output_file, 'w') as f:
                json.dump(schema, f, indent=2)

            success_count += 1
        else:
            print(f"  ✗ Failed to fetch schema")
            failed_count += 1

    print(f"\nSchema fetch complete: {success_count} successful, {failed_count} failed")
    return schemas_dir


def generate_dot_graph(all_tables: Dict, parent_child_map: Dict, output_dir: str) -> str:
    """
    Generate DOT format graph representation including parent-child relationships.
    Returns the DOT content string.
    """
    dot = ["digraph TableRelationships {"]
    dot.append("    rankdir=LR;")
    dot.append("    node [shape=box, style=filled];")
    dot.append("")

    # Add nodes with different colors for parent vs child tables
    for table_id, table_info in all_tables.items():
        # Escape quotes and special characters in table names
        safe_name = table_info['name'].replace('"', '\\"').replace('\\', '\\\\')
        if table_info['is_child']:
            # Child tables in peach color
            dot.append(f'    "{table_id}" [label="{safe_name}", fillcolor="#FFE5B4"];')
        else:
            # Top-level tables in light blue
            dot.append(f'    "{table_id}" [label="{safe_name}", fillcolor="#B4D4FF"];')

    dot.append("")

    # Add edges for parent-child relationships (red dashed)
    for parent_id, child_ids in parent_child_map.items():
        for child_id in child_ids:
            dot.append(f'    "{parent_id}" -> "{child_id}" [label="has child", color="red", style="dashed"];')

    # Add edges for LOOKUP relationships (blue solid)
    for table_id, table_info in all_tables.items():
        for column in table_info.get('columns', []):
            if column.get('type') == 'LOOKUP' and column.get('lookupColumn'):
                lookup_col = column['lookupColumn']
                if lookup_col.get('table') and lookup_col['table'].get('id'):
                    target_id = lookup_col['table']['id']
                    if target_id in all_tables:  # Only add if target exists
                        safe_column = column['name'].replace('"', '\\"').replace('\\', '\\\\')
                        dot.append(f'    "{table_id}" -> "{target_id}" [label="{safe_column}", color="blue"];')
            # Also check for ARRAY of LOOKUPs
            elif column.get('type') == 'ARRAY' and column.get('innerType') == 'LOOKUP' and column.get('lookupColumn'):
                lookup_col = column['lookupColumn']
                if lookup_col.get('table') and lookup_col['table'].get('id'):
                    target_id = lookup_col['table']['id']
                    if target_id in all_tables:
                        safe_column = column['name'].replace('"', '\\"').replace('\\', '\\\\')
                        dot.append(f'    "{table_id}" -> "{target_id}" [label="{safe_column}", color="blue"];')

    dot.append("}")
    return "\n".join(dot)


def generate_png_from_dot(dot_content: str, output_png: str, output_dot: str):
    """
    Generate PNG image from DOT content using Graphviz.
    """
    # Save DOT file
    with open(output_dot, 'w') as f:
        f.write(dot_content)
    print(f"DOT graph saved to: {output_dot}")

    # Try to generate PNG using Graphviz
    try:
        # Check if dot command is available
        result = subprocess.run(['which', 'dot'], capture_output=True, text=True)
        if result.returncode != 0:
            print("\nWarning: Graphviz 'dot' command not found. PNG generation skipped.")
            print("To install Graphviz:")
            print("  - macOS: brew install graphviz")
            print("  - Ubuntu/Debian: sudo apt-get install graphviz")
            print("  - Windows: Download from https://graphviz.org/download/")
            print(f"\nYou can manually generate the PNG with: dot -Tpng {output_dot} -o {output_png}")
            return

        # Generate PNG
        result = subprocess.run(
            ['dot', '-Tpng', output_dot, '-o', output_png],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print(f"PNG graph saved to: {output_png}")
        else:
            print(f"Error generating PNG: {result.stderr}")
            print(f"You can manually generate it with: dot -Tpng {output_dot} -o {output_png}")

    except Exception as e:
        print(f"Error generating PNG: {e}")
        print(f"You can manually generate it with: dot -Tpng {output_dot} -o {output_png}")


def generate_complete_visualization(all_tables: Dict, parent_child_map: Dict, output_dir: str, org_name: str = ""):
    """
    Generate visualizations that include parent-child relationships.
    Creates both HTML interactive and PNG/DOT formats.
    """
    safe_org_name = sanitize_filename(org_name) if org_name else "org"
    vis_file = os.path.join(output_dir, f"{safe_org_name}_table_relationships.html")

    # Prepare nodes and edges for visualization
    nodes = []
    edges = []

    # Create nodes with different colors for parent vs child tables
    for table_id, table_info in all_tables.items():
        color = '#FFE5B4' if table_info['is_child'] else '#B4D4FF'  # Peach for children, blue for top-level
        label = table_info['name']
        if table_info['is_child']:
            label = f"📎 {label}"  # Add icon for child tables

        nodes.append({
            'id': table_id,
            'label': label,
            'color': color,
            'title': f"ID: {table_id}\nType: {'Child' if table_info['is_child'] else 'Top-level'}"
        })

    # Create edges for parent-child relationships (different style)
    for parent_id, child_ids in parent_child_map.items():
        for child_id in child_ids:
            edges.append({
                'from': parent_id,
                'to': child_id,
                'label': 'has child',
                'color': {'color': '#FF6B6B'},
                'dashes': True,
                'arrows': 'to'
            })

    # Also scan for LOOKUP relationships
    print("\nScanning for LOOKUP relationships...")
    for table_id, table_info in all_tables.items():
        for column in table_info.get('columns', []):
            if column.get('type') == 'LOOKUP' and column.get('lookupColumn'):
                lookup_col = column['lookupColumn']
                if lookup_col.get('table') and lookup_col['table'].get('id'):
                    target_id = lookup_col['table']['id']
                    if target_id in all_tables:  # Only add if target exists
                        edges.append({
                            'from': table_id,
                            'to': target_id,
                            'label': column['name'],
                            'color': {'color': '#4A90E2'},
                            'arrows': 'to'
                        })

    # Generate HTML with vis.js
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Complete Table Relationships (Including Child Tables)</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 10px;
            font-family: Arial, sans-serif;
        }}
        #mynetwork {{
            width: 100%;
            height: 85vh;
            border: 1px solid #ccc;
            background-color: #f9f9f9;
        }}
        .info {{
            margin-bottom: 10px;
            padding: 10px;
            background: #f0f0f0;
            border-radius: 5px;
        }}
        .legend {{
            display: flex;
            gap: 20px;
            margin-top: 5px;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}
        .legend-box {{
            width: 20px;
            height: 20px;
            border: 1px solid #999;
        }}
    </style>
</head>
<body>
    <div class="info">
        <h2>Complete Table Relationships</h2>
        <p>Tables: {len(all_tables)} total ({len([t for t in all_tables.values() if not t['is_child']])} top-level, {len([t for t in all_tables.values() if t['is_child']])} child) | Relationships: {len(edges)}</p>
        <div class="legend">
            <div class="legend-item">
                <div class="legend-box" style="background: #B4D4FF;"></div>
                <span>Top-level Table</span>
            </div>
            <div class="legend-item">
                <div class="legend-box" style="background: #FFE5B4;"></div>
                <span>Child Table</span>
            </div>
            <div class="legend-item">
                <div style="width: 30px; border-top: 2px dashed #FF6B6B;"></div>
                <span>Parent-Child</span>
            </div>
            <div class="legend-item">
                <div style="width: 30px; border-top: 2px solid #4A90E2;"></div>
                <span>LOOKUP</span>
            </div>
        </div>
    </div>
    <div id="mynetwork"></div>
    <script type="text/javascript">
        var nodes = new vis.DataSet({json.dumps(nodes)});
        var edges = new vis.DataSet({json.dumps(edges)});

        var container = document.getElementById('mynetwork');
        var data = {{
            nodes: nodes,
            edges: edges
        }};

        var options = {{
            nodes: {{
                shape: 'box',
                margin: 10,
                font: {{
                    size: 14
                }}
            }},
            edges: {{
                font: {{
                    size: 10,
                    align: 'middle'
                }},
                smooth: {{
                    type: 'cubicBezier',
                    forceDirection: 'horizontal'
                }}
            }},
            layout: {{
                hierarchical: {{
                    enabled: true,
                    direction: 'UD',
                    sortMethod: 'directed',
                    levelSeparation: 150,
                    nodeSpacing: 100
                }}
            }},
            physics: {{
                enabled: false
            }},
            interaction: {{
                dragNodes: true,
                dragView: true,
                zoomView: true
            }}
        }};

        var network = new vis.Network(container, data, options);
    </script>
</body>
</html>"""

    with open(vis_file, 'w') as f:
        f.write(html_content)

    print(f"\nSaved complete visualization to: {vis_file}")


def main():
    """Main function to discover and process all tables including children."""
    if len(sys.argv) != 2:
        print("Usage: python3 retrieve_child_tables.py <organization_id>")
        print("Example: python3 retrieve_child_tables.py 7f003700-c3b0-45bf-b3c1-38d2f58afcca")
        sys.exit(1)

    org_id = sys.argv[1]
    auth_token = HARDCODED_AUTH_TOKEN

    # Validate auth token
    if not auth_token or auth_token == "your_auth_token_here":
        print("Error: Please update the HARDCODED_AUTH_TOKEN in this script.", file=sys.stderr)
        sys.exit(1)

    print(f"Starting child table discovery for organization: {org_id}")
    print("=" * 60)

    # Fetch organization name
    org_name = org_id  # Default to ID if name fetch fails
    org_info = fetch_organization_info(org_id, auth_token)
    if org_info and 'data' in org_info and 'organization' in org_info['data']:
        org_data = org_info['data']['organization']
        if org_data and 'name' in org_data:
            org_name = org_data['name']
            print(f"Organization: {org_name}")
    else:
        print(f"Using organization ID: {org_id}")

    # Sanitize org name for file/folder naming
    safe_org_name = sanitize_filename(org_name)

    # Create output directory with org name and timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"{safe_org_name}_child_tables_{timestamp}"
    os.makedirs(output_dir, exist_ok=True)
    print(f"Output directory: {output_dir}/")

    # Step 1: Discover all tables including children
    all_tables, parent_child_map = discover_all_tables(org_id, auth_token)

    # Step 2: Save the complete table list
    save_complete_table_list(all_tables, parent_child_map, output_dir, org_name)

    # Step 3: Fetch all schemas
    schemas_dir = fetch_all_schemas_with_children(all_tables, auth_token, output_dir, org_name)

    # Step 4: Generate CSV with all tables and fields
    csv_file = os.path.join(output_dir, f"{safe_org_name}_tables_and_fields.csv")
    generate_csv_with_all_fields(all_tables, schemas_dir, csv_file)

    # Step 5: Generate visualizations
    generate_complete_visualization(all_tables, parent_child_map, output_dir, org_name)

    # Step 6: Generate DOT and PNG graphs
    dot_content = generate_dot_graph(all_tables, parent_child_map, output_dir)
    dot_file = os.path.join(output_dir, f"{safe_org_name}_table_relationships.dot")
    png_file = os.path.join(output_dir, f"{safe_org_name}_table_relationships.png")
    generate_png_from_dot(dot_content, png_file, dot_file)

    # Print summary
    print("\n" + "=" * 60)
    print("DISCOVERY COMPLETE")
    print("=" * 60)
    print(f"Total tables found: {len(all_tables)}")
    print(f"  - Top-level: {len([t for t in all_tables.values() if not t['is_child']])}")
    print(f"  - Child tables: {len([t for t in all_tables.values() if t['is_child']])}")
    print(f"\nParent tables with children: {len(parent_child_map)}")

    print(f"\nOutput saved to: {output_dir}/")
    print(f"Files created (all prefixed with '{safe_org_name}_'):")
    print(f"  • {safe_org_name}_complete_table_list.json - Full table data with relationships")
    print(f"  • {safe_org_name}_tables_and_fields.csv - All tables, fields, IDs, and parent relationships")
    print(f"  • {safe_org_name}_table_hierarchy.txt - Human-readable hierarchy")
    print(f"  • {safe_org_name}_schemas/ - All table schemas")
    print(f"  • {safe_org_name}_table_relationships.html - Interactive visualization")
    print(f"  • {safe_org_name}_table_relationships.dot - DOT format graph")
    print(f"  • {safe_org_name}_table_relationships.png - PNG visualization (if Graphviz installed)")


if __name__ == "__main__":
    main()