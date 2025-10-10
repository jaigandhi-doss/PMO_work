#!/usr/bin/env python3
"""
Populate Parent Row ID column in child tables using match column approach.

This script uses Approach A for matching child rows to parents:
- User adds _PARENT_MATCH_<ColumnName> columns to child CSVs
- Script matches these values against downloaded parent table data
- Populates the "Parent Row ID" column with DOSS-generated Row IDs

Usage:
    python3 automated_upload/scripts/populate_child_parent_ids.py <extracted_data_model_dir>

Example:
    python3 automated_upload/scripts/populate_child_parent_ids.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304

Match Column Convention:
    In child CSV, add column: _PARENT_MATCH_<ParentColumnName>

    Example for "PO Line Items" (child of "Purchase Orders"):
    - Add column: _PARENT_MATCH_External ID
    - Put PO identifier in this column: "PO-001"
    - Script finds "PO-001" in Purchase Orders "External ID" column
    - Gets Row ID from that parent row
    - Populates "Parent Row ID" in child row
"""

import sys
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
import csv
from datetime import datetime

# Add modules to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from dependency_resolver import load_data_model_from_csv


PARENT_MATCH_PREFIX = "_PARENT_MATCH_"


def load_parent_data(parent_csv_path: Path) -> Tuple[Dict[str, Dict[str, str]], List[str]]:
    """
    Load parent table data from downloaded CSV.

    Args:
        parent_csv_path: Path to parent CSV file

    Returns:
        Tuple of (data_by_column, column_names)
        - data_by_column: Dict mapping column_name -> {value: row_id}
        - column_names: List of all column names
    """
    if not parent_csv_path.exists():
        return {}, []

    data_by_column = {}

    with open(parent_csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        column_names = list(reader.fieldnames or [])

        # Initialize data structures for each column
        for col in column_names:
            if col and col != 'Row ID':
                data_by_column[col] = {}

        # Read all rows
        for row in reader:
            row_id = row.get('Row ID', '').strip()
            if not row_id:
                continue

            # Index this row by each column's value
            for col_name, value in row.items():
                if col_name and col_name != 'Row ID' and value and value.strip():
                    # Store mapping: column_value -> row_id
                    data_by_column[col_name][value.strip()] = row_id

    return data_by_column, column_names


def find_match_column(child_headers: List[str]) -> Optional[Tuple[str, str]]:
    """
    Find the _PARENT_MATCH_ column in child table headers.

    Args:
        child_headers: List of column headers from child CSV

    Returns:
        Tuple of (match_column_name, target_parent_column_name) or None
    """
    for header in child_headers:
        if header.startswith(PARENT_MATCH_PREFIX):
            parent_column = header[len(PARENT_MATCH_PREFIX):]
            return header, parent_column

    return None


def populate_child_table(
    child_csv_path: Path,
    parent_csv_path: Path,
    parent_table_name: str
) -> Dict[str, any]:
    """
    Populate Parent Row ID column in a child table CSV.

    Args:
        child_csv_path: Path to child CSV file
        parent_csv_path: Path to parent CSV file (downloaded with Row IDs)
        parent_table_name: Name of parent table

    Returns:
        Dict with results (success, matched_count, unmatched_count, etc.)
    """
    result = {
        'child_table': child_csv_path.stem,
        'parent_table': parent_table_name,
        'success': False,
        'total_rows': 0,
        'matched': 0,
        'unmatched': 0,
        'unmatched_values': [],
        'error': None
    }

    try:
        # Load child CSV
        with open(child_csv_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            child_headers = list(reader.fieldnames or [])
            child_rows = list(reader)

        result['total_rows'] = len(child_rows)

        if not child_rows:
            result['success'] = True
            result['error'] = 'No data rows'
            return result

        # Find match column
        match_info = find_match_column(child_headers)
        if not match_info:
            result['error'] = f'No {PARENT_MATCH_PREFIX}* column found'
            return result

        match_column, parent_column = match_info

        # Load parent data
        parent_data, parent_columns = load_parent_data(parent_csv_path)

        if not parent_data:
            result['error'] = f'Parent table {parent_table_name} has no data'
            return result

        if parent_column not in parent_data:
            result['error'] = f'Parent column "{parent_column}" not found. Available: {", ".join(parent_columns)}'
            return result

        # Match and populate
        parent_lookup = parent_data[parent_column]

        for row in child_rows:
            match_value = row.get(match_column, '').strip()

            if not match_value:
                continue

            # Look up parent Row ID
            if match_value in parent_lookup:
                row['Parent Row ID'] = parent_lookup[match_value]
                result['matched'] += 1
            else:
                result['unmatched'] += 1
                if len(result['unmatched_values']) < 10:  # Limit examples
                    result['unmatched_values'].append(match_value)

        # Write back to CSV
        # Create backup first
        backup_path = child_csv_path.parent / f"{child_csv_path.stem}_backup{child_csv_path.suffix}"
        import shutil
        shutil.copy2(child_csv_path, backup_path)

        with open(child_csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=child_headers)
            writer.writeheader()
            writer.writerows(child_rows)

        result['success'] = True
        result['backup_path'] = str(backup_path)

        return result

    except Exception as e:
        result['error'] = str(e)
        return result


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 automated_upload/scripts/populate_child_parent_ids.py <extracted_data_model_dir>")
        print("\nExample:")
        print("  python3 automated_upload/scripts/populate_child_parent_ids.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304")
        print("\nMatch Column Convention:")
        print(f"  In child CSV, add column: {PARENT_MATCH_PREFIX}<ParentColumnName>")
        print(f"  Example: {PARENT_MATCH_PREFIX}External ID")
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    child_tables_dir = data_model_dir / "prepped_to_migrate" / "child_tables"
    downloaded_parents_dir = data_model_dir / "downloaded_parents"

    if not child_tables_dir.exists():
        print(f"Error: child_tables/ directory not found")
        print(f"Expected: {child_tables_dir}")
        print("\nRun prep_migration_for_upload_v2.py first")
        sys.exit(1)

    if not downloaded_parents_dir.exists():
        print(f"Error: downloaded_parents/ directory not found")
        print(f"Expected: {downloaded_parents_dir}")
        print("\nRun download_parent_tables.py first")
        sys.exit(1)

    # Load data model to find parent-child relationships
    print(f"Loading data model from {data_model_dir}...")
    csv_files = list(data_model_dir.glob("*_tables_and_fields.csv"))
    if not csv_files:
        csv_files = list(data_model_dir.glob("Tables_and_Fields_Reference.csv"))
    if not csv_files:
        csv_files = list(data_model_dir.glob("*[Tt]ables*[Ff]ields*.csv"))
    if not csv_files:
        print("Error: No tables_and_fields.csv file found")
        sys.exit(1)

    data_model = load_data_model_from_csv(csv_files[0])

    # Find all child table CSVs
    child_csv_files = list(child_tables_dir.glob("*.csv"))

    if not child_csv_files:
        print(f"\nNo child table CSV files found in {child_tables_dir}")
        sys.exit(0)

    print(f"Found {len(child_csv_files)} child table CSV files")

    print(f"\n{'='*80}")
    print("POPULATING PARENT ROW IDS")
    print(f"{'='*80}\n")

    results = []
    success_count = 0
    warning_count = 0
    error_count = 0

    for child_csv in sorted(child_csv_files):
        child_table_name = child_csv.stem

        # Find parent table
        parent_table = None
        for table in data_model.tables.values():
            if table.name == child_table_name and table.parent_table_name:
                parent_table = table
                break

        if not parent_table:
            print(f"⚠️  {child_table_name}: Not found in data model or not a child table")
            warning_count += 1
            continue

        parent_table_name = parent_table.parent_table_name
        parent_csv = downloaded_parents_dir / f"{parent_table_name}.csv"

        print(f"Processing: {child_table_name}")
        print(f"  Parent: {parent_table_name}")

        if not parent_csv.exists():
            print(f"  ❌ Parent CSV not found: {parent_csv.name}")
            error_count += 1
            continue

        result = populate_child_table(child_csv, parent_csv, parent_table_name)
        results.append(result)

        if result['success']:
            if result['total_rows'] == 0:
                print(f"  ℹ️  No data rows")
                warning_count += 1
            elif result['unmatched'] > 0:
                print(f"  ⚠️  Matched: {result['matched']}, Unmatched: {result['unmatched']}")
                if result['unmatched_values']:
                    print(f"     Unmatched values: {', '.join(result['unmatched_values'][:5])}")
                    if len(result['unmatched_values']) > 5:
                        print(f"     ... and {len(result['unmatched_values']) - 5} more")
                warning_count += 1
            else:
                print(f"  ✅ Matched all {result['matched']} rows")
                success_count += 1
        else:
            print(f"  ❌ Error: {result['error']}")
            error_count += 1

        print()

    # Generate summary
    print(f"{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    print(f"Child tables processed: {len(child_csv_files)}")
    print(f"Fully matched: {success_count} ✅")
    print(f"Partial/warnings: {warning_count} ⚠️")
    print(f"Errors: {error_count} ❌")

    # Save detailed report
    report_path = data_model_dir / f"parent_id_population_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(report_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'child_table', 'parent_table', 'success', 'total_rows',
            'matched', 'unmatched', 'unmatched_values', 'error'
        ])
        writer.writeheader()
        for result in results:
            row = {
                'child_table': result['child_table'],
                'parent_table': result['parent_table'],
                'success': result['success'],
                'total_rows': result['total_rows'],
                'matched': result['matched'],
                'unmatched': result['unmatched'],
                'unmatched_values': ', '.join(result['unmatched_values'][:10]),
                'error': result['error']
            }
            writer.writerow(row)

    print(f"\n📄 Detailed report saved to: {report_path.name}")

    if error_count > 0:
        print(f"\n⚠️  {error_count} table(s) had errors. Review the report for details.")
        sys.exit(1)
    elif warning_count > 0:
        print(f"\n⚠️  {warning_count} table(s) had warnings. Review the report for details.")
        sys.exit(0)
    else:
        print(f"\n✅ All child tables successfully populated!")
        sys.exit(0)


if __name__ == '__main__':
    main()
