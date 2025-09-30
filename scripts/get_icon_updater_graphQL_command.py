#!/usr/bin/env python3
"""
Generate GraphQL mutation for bulk icon updates based on extracted data model.

This script:
1. Reads the tables_and_fields_reference.csv from an extracted data model
2. Reads icon_updater/table_names_and_icons.csv with desired icon mappings
3. Matches table names between the two files
4. Generates a GraphQL mutation to update all matched tables with new icons
"""

import csv
import sys
import os
import glob
from typing import Dict, List, Tuple
from pathlib import Path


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


def main():
    """Main execution function."""
    if len(sys.argv) != 2:
        print("Usage: python3 get_icon_updater_graphQL_command.py <extracted_data_model_dir>")
        print("\nExample:")
        print("  python3 scripts/get_icon_updater_graphQL_command.py output/MyOrg_Complete_Data_Model_20250925_120000")
        sys.exit(1)

    # Get paths
    data_model_dir = sys.argv[1]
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

    # Generate mutation
    print("\nGenerating GraphQL mutation...")
    mutation = generate_graphql_mutation(matches)

    # Write output file
    output_filename = "icon_update_mutation.txt"
    output_path = os.path.join(data_model_dir, output_filename)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(mutation)

    print(f"  Mutation written to: {output_path}")

    # Print summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"Total tables in extracted model: {len(extracted_tables)}")
    print(f"Total icon mappings available: {len(icon_mappings)}")
    print(f"Matched tables for update: {len(matches)}")
    print(f"\nOutput file: {output_path}")
    print("\nMatched tables:")
    for table_name, _, _ in sorted(matches, key=lambda x: x[0]):
        print(f"  - {table_name}")

    # List unmatched tables from icon mappings
    unmatched_icon_tables = set(icon_mappings.keys()) - set(m[0] for m in matches)
    if unmatched_icon_tables:
        print(f"\nTables in icon_updater CSV not found in extracted model ({len(unmatched_icon_tables)}):")
        for table_name in sorted(unmatched_icon_tables):
            print(f"  - {table_name}")


if __name__ == "__main__":
    main()