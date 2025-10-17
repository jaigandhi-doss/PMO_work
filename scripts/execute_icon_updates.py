#!/usr/bin/env python3
"""
Execute bulk icon updates against the DOSS API.

This script:
1. Reads the tables_and_fields_reference.csv from an extracted data model
2. Reads icon_updater/table_names_and_icons.csv with desired icon mappings
3. Matches table names between the two files
4. Generates a GraphQL mutation to update all matched tables with new icons
5. Executes the mutation against the DOSS API

IMPORTANT: This script uses the front-end API endpoint (https://api.doss.com/graphql)
which requires a different auth token than the admin API.

To get the correct token:
1. Open https://app.doss.com in your browser
2. Open DevTools (F12) → Network tab
3. Look for any request to api.doss.com/graphql
4. Copy the Bearer token from the Authorization header
5. Set it: export DOSS_APP_TOKEN="your_app_token_here"

Note: This script now uses DOSS_APP_TOKEN for app.doss.com operations.
Note: Tokens from admin.doss.com (DOSS_AUTH_TOKEN) will NOT work for icon updates.
"""

import csv
import sys
import os
import glob
from typing import Dict, List, Tuple
from pathlib import Path

# Add src directory to path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

from doss_api import DossAPI


def read_extracted_tables(reference_csv_path: str) -> Dict[str, str]:
    """
    Read the tables_and_fields_reference.csv and extract unique tables.

    Args:
        reference_csv_path: Path to tables_and_fields_reference.csv

    Returns:
        Dictionary mapping table_name -> table_id
    """
    tables = {}

    with open(reference_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            table_name = row['Table Name']
            table_id = row['Table ID']
            if table_name and table_id:
                # Use dict to automatically deduplicate by table name
                tables[table_name] = table_id

    return tables


def read_icon_mappings(icon_csv_path: str) -> Dict[str, str]:
    """
    Read table_names_and_icons.csv to get desired icon mappings.

    Args:
        icon_csv_path: Path to table_names_and_icons.csv

    Returns:
        Dictionary mapping table_name -> icon_id
    """
    icon_mappings = {}

    with open(icon_csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            table_name = row['table_name']
            icon_id = row['icon_id']
            if table_name and icon_id:
                icon_mappings[table_name] = icon_id

    return icon_mappings


def match_tables(extracted_tables: Dict[str, str],
                icon_mappings: Dict[str, str]) -> List[Tuple[str, str, str]]:
    """
    Match tables from extracted data model with icon mappings.

    Args:
        extracted_tables: Dict of table_name -> table_id from extracted model
        icon_mappings: Dict of table_name -> icon_id from icon CSV

    Returns:
        List of tuples (table_name, table_id, icon_id) for matched tables
    """
    matches = []

    for table_name in extracted_tables:
        if table_name in icon_mappings:
            table_id = extracted_tables[table_name]
            icon_id = icon_mappings[table_name]
            matches.append((table_name, table_id, icon_id))

    return matches


def generate_graphql_mutation(matches: List[Tuple[str, str, str]]) -> str:
    """
    Generate GraphQL mutation for bulk table icon updates.

    Args:
        matches: List of tuples (table_name, table_id, icon_id)

    Returns:
        GraphQL mutation string
    """
    mutation_parts = ["mutation BulkTableIconUpdates {"]

    for idx, (table_name, table_id, icon_id) in enumerate(matches, start=1):
        # Add comment with row number and table info
        mutation_parts.append(f"  # Row {idx}: {table_id} ({table_name})")

        # Add mutation for this table
        mutation_parts.append(f'  updateTable{idx}: updateTable(input: {{ tableId: "{table_id}", iconId: "{icon_id}" }}) {{')
        mutation_parts.append("    id")
        mutation_parts.append("    name")
        mutation_parts.append("    icon {")
        mutation_parts.append("      id")
        mutation_parts.append("    }")
        mutation_parts.append("  }")

    mutation_parts.append("}")

    return "\n".join(mutation_parts)


def execute_bulk_mutation(api: DossAPI, mutation: str) -> Dict:
    """
    Execute the bulk icon update mutation against the DOSS API.

    Args:
        api: DossAPI instance
        mutation: GraphQL mutation string (with comments)

    Returns:
        API response dictionary
    """
    import requests

    # Use api.doss.com endpoint for icon updates
    # NOTE: DO NOT strip comments - GraphQL supports # comments and they work fine!
    API_DOSS_URL = "https://api.doss.com/graphql"

    payload = {
        "query": mutation,
        "variables": {},
        "operationName": "BulkTableIconUpdates"
    }

    try:
        # Use app_headers for api.doss.com endpoint (requires DOSS_APP_TOKEN)
        response = requests.post(API_DOSS_URL, json=payload, headers=api.app_headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_detail = e.response.json()
                print(f"Error response: {error_detail}")
            except:
                print(f"Error response text: {e.response.text[:500]}")
        raise


def main():
    """Main execution function."""
    if len(sys.argv) < 2:
        print("Usage: python3 execute_icon_updates.py <extracted_data_model_dir> [--yes]")
        print("\nExample:")
        print("  python3 scripts/execute_icon_updates.py output/MyOrg_Complete_Data_Model_20250925_120000")
        print("  python3 scripts/execute_icon_updates.py output/MyOrg_Complete_Data_Model_20250925_120000 --yes")
        sys.exit(1)

    # Get paths
    data_model_dir = sys.argv[1]
    skip_confirmation = '--yes' in sys.argv
    icon_csv_path = "icon_updater/table_names_and_icons.csv"

    # Validate directory exists
    if not os.path.exists(data_model_dir):
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    # Try both possible naming conventions for the reference CSV
    reference_csv_path = os.path.join(data_model_dir, "tables_and_fields_reference.csv")

    # If standard name doesn't exist, look for organization-prefixed version
    if not os.path.exists(reference_csv_path):
        # Look for CSV files matching *_tables_and_fields.csv pattern
        csv_pattern = os.path.join(data_model_dir, "*_tables_and_fields.csv")
        matching_files = glob.glob(csv_pattern)

        if matching_files:
            # Use the first matching file
            reference_csv_path = matching_files[0]
            print(f"Using reference CSV: {os.path.basename(reference_csv_path)}")
        else:
            print(f"Error: No reference CSV found in {data_model_dir}")
            print("Expected 'tables_and_fields_reference.csv' or '*_tables_and_fields.csv'")
            print("Make sure you've run retrieve_complete_data_model.py first")
            sys.exit(1)

    if not os.path.exists(icon_csv_path):
        print(f"Error: Icon mappings CSV not found: {icon_csv_path}")
        sys.exit(1)

    # Read data
    print(f"Reading extracted tables from {reference_csv_path}...")
    extracted_tables = read_extracted_tables(reference_csv_path)
    print(f"  Found {len(extracted_tables)} unique tables in extracted model")

    print(f"\nReading icon mappings from {icon_csv_path}...")
    icon_mappings = read_icon_mappings(icon_csv_path)
    print(f"  Found {len(icon_mappings)} icon mappings")

    # Match tables
    print("\nMatching tables...")
    matches = match_tables(extracted_tables, icon_mappings)
    print(f"  Matched {len(matches)} tables")

    if not matches:
        print("\nNo matching tables found. Check that table names match exactly.")
        sys.exit(1)

    # Print matched tables
    print("\nMatched tables:")
    for table_name, _, _ in sorted(matches, key=lambda x: x[0]):
        print(f"  - {table_name}")

    # Generate mutation
    print("\nGenerating GraphQL mutation...")
    mutation = generate_graphql_mutation(matches)

    # Save mutation to file for reference
    output_filename = "icon_update_mutation.txt"
    output_path = os.path.join(data_model_dir, output_filename)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(mutation)
    print(f"  Mutation saved to: {output_path}")

    # Confirm before executing
    print("\n" + "="*60)
    print("READY TO EXECUTE")
    print("="*60)
    print(f"This will update icons for {len(matches)} tables.")

    if not skip_confirmation:
        response = input("\nProceed with icon updates? (yes/no): ")
        if response.lower() != 'yes':
            print("Aborted.")
            sys.exit(0)
    else:
        print("  (--yes flag provided, skipping confirmation)")

    # Initialize API client
    print("\nInitializing DOSS API client...")
    try:
        api = DossAPI()
    except ValueError as e:
        print(f"Error: {e}")
        print("\nFor icon updates, you need BOTH tokens:")
        print("  - DOSS_AUTH_TOKEN for admin operations (api-admin.doss.com)")
        print("  - DOSS_APP_TOKEN for icon operations (api.doss.com)")
        print("\nSet them using one of these methods:")
        print("  1. Environment variables:")
        print("     export DOSS_AUTH_TOKEN='your_admin_token'")
        print("     export DOSS_APP_TOKEN='your_app_token'")
        print("  2. .env file:")
        print("     echo 'DOSS_AUTH_TOKEN=\"your_admin_token\"' >> .env")
        print("     echo 'DOSS_APP_TOKEN=\"your_app_token\"' >> .env")
        print("  3. config.json:")
        print("     echo '{\"DOSS_AUTH_TOKEN\": \"admin_token\", \"DOSS_APP_TOKEN\": \"app_token\"}' > config.json")
        sys.exit(1)

    # Execute bulk mutation
    print(f"\nExecuting bulk icon update for {len(matches)} tables...")

    try:
        result = execute_bulk_mutation(api, mutation)

        # Check for errors
        if 'errors' in result:
            print("\n❌ Mutation failed with errors:")
            for error in result['errors']:
                print(f"  - {error.get('message', 'Unknown error')}")
            sys.exit(1)

        # Check for successful updates
        if 'data' in result:
            print("\n✅ Icon updates completed successfully!")

            # Count successful updates
            successful_updates = sum(1 for key in result['data'].keys() if result['data'][key] is not None)

            print(f"\nUpdated {successful_updates}/{len(matches)} tables")

            # Show updated table details
            print("\nUpdated tables:")
            for key, value in sorted(result['data'].items()):
                if value:
                    table_name = value.get('name', 'Unknown')
                    icon_id = value.get('icon', {}).get('id', 'Unknown')
                    print(f"  ✓ {table_name} → Icon: {icon_id}")
        else:
            print("\n⚠️  Unexpected response format:")
            print(result)

    except Exception as e:
        print(f"\n❌ Error executing mutation: {e}")
        sys.exit(1)

    print("\n" + "="*60)
    print("COMPLETE")
    print("="*60)


if __name__ == "__main__":
    main()
