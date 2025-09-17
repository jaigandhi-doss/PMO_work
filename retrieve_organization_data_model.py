#!/usr/bin/env python3
"""
Comprehensive script to retrieve organization data model, parse schemas,
and generate visualizations.

Usage: python3 retrieve_organization_data_model.py <organization_id>
"""

import json
import requests
import csv
import sys
import os
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional

# Hardcoded auth token - replace with your actual token
HARDCODED_AUTH_TOKEN = "eyJhbGciOiJSUzI1NiIsImtpZCI6IjUwMDZlMjc5MTVhMTcwYWIyNmIxZWUzYjgxZDExNjU0MmYxMjRmMjAiLCJ0eXAiOiJKV1QifQ.eyJuYW1lIjoiTWF0dGVvIENhcnJhYmJhIiwicGljdHVyZSI6Imh0dHBzOi8vbGgzLmdvb2dsZXVzZXJjb250ZW50LmNvbS9hL0FDZzhvY0lMOHNQWUNORENlQk41LWlndmVDVlJIT0E2eDJXeXpGNFZYQ01jZE1aMHJ2TEJCdz1zOTYtYyIsImlzcyI6Imh0dHBzOi8vc2VjdXJldG9rZW4uZ29vZ2xlLmNvbS9wcm9kdWN0aW9uLTM5NjAxNyIsImF1ZCI6InByb2R1Y3Rpb24tMzk2MDE3IiwiYXV0aF90aW1lIjoxNzU3MzcxNjY5LCJ1c2VyX2lkIjoiNnA5NHJLQ3J4TFRXTEJFYk5VMENUMVZad3g0MyIsInN1YiI6IjZwOTRyS0NyeExUV0xCRWJOVTBDVDFWWnd4NDMiLCJpYXQiOjE3NTgwNDk0NzMsImV4cCI6MTc1ODA1MzA3MywiZW1haWwiOiJtYXR0ZW9AZG9zcy5jb20iLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiZmlyZWJhc2UiOnsiaWRlbnRpdGllcyI6eyJnb29nbGUuY29tIjpbIjExNzE0NDk1MjEyNDg1ODY4NDgzOSJdLCJlbWFpbCI6WyJtYXR0ZW9AZG9zcy5jb20iXX0sInNpZ25faW5fcHJvdmlkZXIiOiJnb29nbGUuY29tIn19.iUPFFqXEpssl8ZLA3jEj3xkf9PEPS93zHKCEGUD61KOuWCuCZc_t8VEuUCKBG52nR-Vdq_nfc-P_mwa47krZPPjk_Ug_n0L0gHFR3wklbDYNgecE8SvrnatL8S9ouF7tFA-8dZ6vP7XQIfwCKCq4yD3ApXXsPwKuzL4hn5HmkFTVe9pyqUCwrBM80NJ5MGsvkXEMpMi8P03bwLqEXeMBOkqR-zPQ77r271-LZYkTN7o1T7QNV8-9NXAgM04QVht6VXmyt-VolS8JPxXtmMQIXBM0_NUDCdv_WknC6n7iDVzj27dobv548ZIwqumxilqHy5VuvERKmflcmVPwp-DtMw"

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
        # If this fails, return None and we'll fall back to using org_id
        print(f"Warning: Could not fetch organization name: {e}", file=sys.stderr)
        return None

def fetch_organization_tables(org_id: str, auth_token: str) -> Dict[str, Any]:
    """
    Fetch the list of tables for an organization.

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
        "Referer": "https://admin.doss.com/",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "apollo-require-preflight": "true"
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

def fetch_table_schema(table_id: str, auth_token: str) -> Dict[str, Any]:
    """
    Fetch full schema for a single table.

    Args:
        table_id: The table ID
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
        print(f"Error fetching table {table_id}: {e}", file=sys.stderr)
        if hasattr(e, 'response') and hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}", file=sys.stderr)
        return None

def parse_tables_to_csv(tables_data: Dict[str, Any], output_csv_path: str) -> List[Dict[str, str]]:
    """
    Parse the tables data and write to CSV, returning the data for later augmentation.

    Args:
        tables_data: The API response containing tables
        output_csv_path: Path to the output CSV file

    Returns:
        List of dictionaries containing table and field data
    """
    tables = tables_data.get('data', {}).get('tables', [])

    if not tables:
        print("No tables found in the response.")
        return []

    # Prepare CSV data
    csv_data = []

    for table in tables:
        table_name = table.get('name', 'Unknown Table')
        table_id = table.get('id', 'Unknown Table ID')
        columns = table.get('columns', [])

        if not columns:
            # If no columns, still add the table name
            csv_data.append({
                'Table Name': table_name,
                'Table ID': table_id,
                'Field Name': '',
                'Field ID': '',
                'Data Type': ''  # Will be filled later
            })
        else:
            # Add each column as a separate row
            for column in columns:
                column_name = column.get('name', 'Unknown Column')
                column_id = column.get('id', 'Unknown Column ID')
                csv_data.append({
                    'Table Name': table_name,
                    'Table ID': table_id,
                    'Field Name': column_name,
                    'Field ID': column_id,
                    'Data Type': ''  # Will be filled later
                })

    # Write initial CSV (without data types)
    with open(output_csv_path, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['Table Name', 'Table ID', 'Field Name', 'Field ID', 'Data Type']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_data)

    print(f"Initial CSV created with {len(tables)} tables and {len(csv_data)} total fields.")

    return csv_data

def fetch_and_save_all_schemas(table_ids: List[str], auth_token: str, output_dir: str = "schemas") -> Dict[str, Dict]:
    """
    Fetch schemas for all tables and save to files.

    Args:
        table_ids: List of table IDs to fetch
        auth_token: Authorization token
        output_dir: Directory to save schema files

    Returns:
        Dictionary mapping table_id to schema data
    """
    os.makedirs(output_dir, exist_ok=True)

    schemas = {}
    success_count = 0
    failed_count = 0

    for i, table_id in enumerate(table_ids, 1):
        print(f"[{i}/{len(table_ids)}] Fetching schema for table: {table_id}")

        schema = fetch_table_schema(table_id, auth_token)

        if schema:
            # Save to file
            output_file = os.path.join(output_dir, f"table_{table_id}.json")
            with open(output_file, 'w') as f:
                json.dump(schema, f, indent=2)
            print(f"  ✓ Saved to {output_file}")

            # Store in memory for later use
            schemas[table_id] = schema
            success_count += 1
        else:
            print(f"  ✗ Failed to fetch schema")
            failed_count += 1

    print(f"\nSchema fetch summary: {success_count} successful, {failed_count} failed")

    return schemas

def augment_csv_with_data_types(csv_data: List[Dict[str, str]], schemas: Dict[str, Dict], output_csv_path: str):
    """
    Augment the CSV data with data types from full schemas.

    Args:
        csv_data: List of dictionaries containing table and field data
        schemas: Dictionary mapping table_id to schema data
        output_csv_path: Path to the output CSV file
    """
    # Create a mapping of table_id -> column_name -> data_type
    type_mapping = {}

    for table_id, schema in schemas.items():
        if schema and 'data' in schema and 'downloadTableJson' in schema['data']:
            table_data = schema['data']['downloadTableJson']
            type_mapping[table_id] = {}

            for column in table_data.get('columns', []):
                column_name = column.get('columnName', '')
                data_type = column.get('type', '')
                inner_type = column.get('innerType', '')

                # For array types, include the inner type
                if data_type == 'ARRAY' and inner_type:
                    full_type = f"ARRAY<{inner_type}>"
                else:
                    full_type = data_type

                type_mapping[table_id][column_name] = full_type

    # Update CSV data with types
    for row in csv_data:
        table_id = row['Table ID']
        field_name = row['Field Name']

        if table_id in type_mapping and field_name in type_mapping[table_id]:
            row['Data Type'] = type_mapping[table_id][field_name]

    # Write updated CSV
    with open(output_csv_path, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['Table Name', 'Table ID', 'Field Name', 'Field ID', 'Data Type']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_data)

    print(f"CSV augmented with data types and saved to: {output_csv_path}")

def extract_relationships(schemas: Dict[str, dict]) -> Tuple[Dict[str, str], List[Tuple[str, str, str]]]:
    """
    Extract table names and relationships from schemas.

    Args:
        schemas: Dictionary mapping table_id to schema data

    Returns:
        - Dict mapping table_id -> table_name
        - List of (source_table_id, target_table_id, column_name) tuples
    """
    table_names = {}
    relationships = []

    for table_id, schema in schemas.items():
        if not schema or 'data' not in schema or 'downloadTableJson' not in schema['data']:
            continue

        table_data = schema['data']['downloadTableJson']
        table_name = table_data.get('tableName', f'Table_{table_id}')
        table_names[table_id] = table_name

        # Find lookup columns
        for column in table_data.get('columns', []):
            column_name = column.get('columnName', '')

            # Direct lookup columns
            if column.get('type') == 'LOOKUP' and 'lookupColumn' in column:
                if 'table' in column['lookupColumn'] and 'id' in column['lookupColumn']['table']:
                    target_table_id = column['lookupColumn']['table']['id']
                    relationships.append((table_id, target_table_id, column_name))

            # Array of lookups
            elif column.get('type') == 'ARRAY' and column.get('innerType') == 'LOOKUP' and 'lookupColumn' in column:
                if 'table' in column['lookupColumn'] and 'id' in column['lookupColumn']['table']:
                    target_table_id = column['lookupColumn']['table']['id']
                    relationships.append((table_id, target_table_id, column_name))

    return table_names, relationships

def generate_dot_graph(table_names: Dict[str, str], relationships: List[Tuple[str, str, str]]) -> str:
    """
    Generate DOT format graph representation.

    Args:
        table_names: Dictionary mapping table_id to table_name
        relationships: List of (source_table_id, target_table_id, column_name) tuples

    Returns:
        DOT format string
    """
    dot = ["digraph TableRelationships {"]
    dot.append("    rankdir=LR;")
    dot.append("    node [shape=box, style=filled, fillcolor=lightblue];")
    dot.append("")

    # Add nodes
    for table_id, table_name in table_names.items():
        # Escape quotes and special characters in table names
        safe_name = table_name.replace('"', '\\"').replace('\\', '\\\\')
        dot.append(f'    "{table_id}" [label="{safe_name}"];')

    dot.append("")

    # Add edges
    for source_id, target_id, column_name in relationships:
        if target_id in table_names:  # Only add edge if target table exists
            safe_column = column_name.replace('"', '\\"').replace('\\', '\\\\')
            dot.append(f'    "{source_id}" -> "{target_id}" [label="{safe_column}"];')

    dot.append("}")
    return "\n".join(dot)

def generate_png_from_dot(dot_content: str, output_png: str, output_dot: str):
    """
    Generate PNG image from DOT content using Graphviz.

    Args:
        dot_content: The DOT format content
        output_png: Path for the output PNG file
        output_dot: Path for the output DOT file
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

def sanitize_filename(name: str) -> str:
    """
    Sanitize a string to be safe for use in filenames.

    Args:
        name: The string to sanitize

    Returns:
        Sanitized string safe for filenames
    """
    # Replace spaces with underscores and remove/replace problematic characters
    import re
    # Remove or replace characters that are problematic in filenames
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    # Replace spaces and multiple underscores with single underscore
    name = re.sub(r'[\s]+', '_', name)
    name = re.sub(r'_+', '_', name)
    # Remove leading/trailing underscores and dots
    name = name.strip('_.')
    # Limit length to be filesystem friendly
    if len(name) > 100:
        name = name[:100]
    return name if name else "organization"

def print_summary(org_name: str, org_id: str, table_names: Dict[str, str], relationships: List[Tuple[str, str, str]]):
    """
    Print a summary of the data model.

    Args:
        org_name: Organization name
        org_id: Organization ID
        table_names: Dictionary mapping table_id to table_name
        relationships: List of relationships
    """
    print("\n" + "=" * 60)
    print(f"DATA MODEL SUMMARY")
    print(f"Organization: {org_name} ({org_id})")
    print("=" * 60)

    print(f"\nFound {len(table_names)} tables:")
    for table_id, table_name in sorted(table_names.items(), key=lambda x: x[1]):
        print(f"  • {table_name}")

    print(f"\nFound {len(relationships)} relationships:")
    for source_id, target_id, column_name in relationships[:10]:  # Show first 10
        source_name = table_names.get(source_id, source_id)
        target_name = table_names.get(target_id, target_id)
        print(f"  • {source_name}.{column_name} → {target_name}")

    if len(relationships) > 10:
        print(f"  ... and {len(relationships) - 10} more relationships")

    print("\n" + "=" * 60)

def main():
    """Main function to orchestrate the entire pipeline."""
    if len(sys.argv) != 2:
        print("Usage: python3 retrieve_organization_data_model.py <organization_id>")
        print("Example: python3 retrieve_organization_data_model.py 7f003700-c3b0-45bf-b3c1-38d2f58afcca")
        sys.exit(1)

    org_id = sys.argv[1]
    auth_token = HARDCODED_AUTH_TOKEN

    # Validate auth token
    if not auth_token or auth_token == "your_auth_token_here":
        print("Error: Please update the HARDCODED_AUTH_TOKEN in this script with your actual token.", file=sys.stderr)
        sys.exit(1)

    print(f"Starting data model retrieval for organization: {org_id}")
    print("-" * 60)

    # Step 0: Try to fetch organization name
    print("\n[Step 0/6] Fetching organization information...")
    org_info = fetch_organization_info(org_id, auth_token)

    # Extract organization name or use ID as fallback
    org_name = org_id  # Default fallback
    if org_info and 'data' in org_info and 'organization' in org_info['data']:
        org_data = org_info['data']['organization']
        if org_data and 'name' in org_data:
            org_name = org_data['name']
            print(f"Organization name: {org_name}")
    else:
        print(f"Using organization ID for file naming: {org_id}")

    # Sanitize org name for file naming
    safe_org_name = sanitize_filename(org_name)

    # Create main output directory with timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"{safe_org_name} Data Model - {timestamp}"
    os.makedirs(output_dir, exist_ok=True)
    print(f"\nCreated output directory: {output_dir}/")

    # Step 1: Fetch organization tables
    print("\n[Step 1/6] Fetching organization tables...")
    org_tables = fetch_organization_tables(org_id, auth_token)

    # Step 2: Parse tables to CSV
    print("\n[Step 2/6] Parsing tables to CSV...")
    csv_file = os.path.join(output_dir, f"{safe_org_name}_tables_and_fields.csv")
    csv_data = parse_tables_to_csv(org_tables, csv_file)

    if not csv_data:
        print("No data to process. Exiting.")
        sys.exit(1)

    # Extract table IDs for schema fetching
    table_ids = list(set(row['Table ID'] for row in csv_data if row['Table ID']))
    print(f"Found {len(table_ids)} unique tables to fetch schemas for.")

    # Step 3: Fetch all table schemas
    print(f"\n[Step 3/6] Fetching full schemas for {len(table_ids)} tables...")
    schemas_dir = os.path.join(output_dir, f"{safe_org_name}_schemas")
    schemas = fetch_and_save_all_schemas(table_ids, auth_token, schemas_dir)

    # Step 4: Augment CSV with data types
    print("\n[Step 4/6] Augmenting CSV with data types...")
    augment_csv_with_data_types(csv_data, schemas, csv_file)

    # Step 5: Generate visualization
    print("\n[Step 5/6] Generating table relationship graph...")
    table_names, relationships = extract_relationships(schemas)

    if table_names:
        dot_content = generate_dot_graph(table_names, relationships)

        # Save DOT and generate PNG
        dot_file = os.path.join(output_dir, f"{safe_org_name}_table_relationships.dot")
        png_file = os.path.join(output_dir, f"{safe_org_name}_table_relationships.png")
        generate_png_from_dot(dot_content, png_file, dot_file)

        # Print summary
        print_summary(org_name, org_id, table_names, relationships)

        print("\nPipeline complete! All files saved to:")
        print(f"  {output_dir}/")
        print("\nGenerated files:")
        print(f"  • CSV with tables and fields: {os.path.basename(csv_file)}")
        print(f"  • Schema files directory: {os.path.basename(schemas_dir)}/")
        print(f"  • DOT visualization: {os.path.basename(dot_file)}")
        print(f"  • PNG visualization: {os.path.basename(png_file)} (if Graphviz is installed)")
    else:
        print("No tables found with valid schemas. Visualization skipped.")
        print("\nPipeline complete! All files saved to:")
        print(f"  {output_dir}/")
        print("\nGenerated files:")
        print(f"  • CSV with tables and fields: {os.path.basename(csv_file)}")
        print(f"  • Schema files directory: {os.path.basename(schemas_dir)}/")

if __name__ == "__main__":
    main()