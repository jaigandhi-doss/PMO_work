#!/usr/bin/env python3
"""
Prepare migration files for upload - Version 2 (Automated Upload Support)

This script:
1. Reads data model to identify child vs non-child tables
2. Organizes cleaned files into child_tables/ and non_child_tables/ subdirectories
3. Skips empty tables (no data rows after type hints)
4. Adds "Parent Row ID" column as first column for child tables
5. Removes type hint rows and marker columns

Usage:
    python3 automated_upload/scripts/prep_migration_for_upload_v2.py <extracted_data_model_dir>

Example:
    python3 automated_upload/scripts/prep_migration_for_upload_v2.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304
"""

import csv
import os
import sys
from pathlib import Path
from typing import Dict, Set, Tuple, List

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src'))

from data_model import DataModel, Table


def detect_type_hint_row(rows: List[List[str]]) -> int:
    """
    Detect which row is the type hint row (if it exists).
    Returns the index of the type hint row, or None if not found.
    """
    if len(rows) < 2:
        return None

    # Check rows 1 and 2 (indices 1 and 2 since row 0 is header)
    for idx in [1, 2]:
        if idx >= len(rows):
            continue

        row = rows[idx]

        # Method 1: Check for marker column value
        if row and row[-1] == 'TYPE_HINT_DELETE_BEFORE_UPLOAD':
            return idx

        # Method 2: Pattern matching (fallback for older templates)
        type_hint_indicators = [
            'TEXT', 'NUMBER', 'DATE', 'LOOKUP TO:',
            'ENUM:', 'BOOLEAN', 'ARRAY', 'DOSS ID', 'REQUIRED -'
        ]

        if row:
            # Check if most cells contain type hint patterns
            matches = sum(1 for cell in row if any(indicator in str(cell).upper() for indicator in type_hint_indicators))
            if matches >= len(row) * 0.5:  # At least 50% match
                return idx

    return None


def is_empty_table(rows: List[List[str]], type_hint_row_idx: int = None) -> bool:
    """
    Check if table has any data rows (excluding header and type hint row).

    Args:
        rows: All rows including header
        type_hint_row_idx: Index of type hint row if detected

    Returns:
        True if table is empty (no data rows), False otherwise
    """
    if len(rows) <= 1:  # Only header or no rows
        return True

    # Check rows after header (and type hint row if present)
    for idx, row in enumerate(rows):
        if idx == 0:  # Skip header
            continue
        if type_hint_row_idx is not None and idx == type_hint_row_idx:  # Skip type hint
            continue

        # Check if row has any non-empty values
        if any(cell and str(cell).strip() for cell in row):
            return False

    return True


def load_child_table_info(data_model_dir: Path) -> Set[str]:
    """
    Load information about which tables are child tables from the data model.

    Args:
        data_model_dir: Path to extracted data model directory

    Returns:
        Set of child table names
    """
    # Find the tables_and_fields CSV
    csv_files = list(data_model_dir.glob("*_tables_and_fields.csv"))
    if not csv_files:
        print("WARNING: No tables_and_fields.csv found. Cannot identify child tables.")
        return set()

    csv_file = csv_files[0]
    child_tables = set()

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # If "Is Child Of" columns are populated, this is a child table
            if row.get('Is Child Of (Table Name)') and row.get('Is Child Of (Table ID)'):
                child_tables.add(row['Table Name'])

    return child_tables


def clean_and_organize_csv(
    input_path: Path,
    output_base_dir: Path,
    table_name: str,
    is_child_table: bool
) -> Tuple[bool, str]:
    """
    Clean a CSV file and save to appropriate subdirectory.

    Args:
        input_path: Path to source CSV file
        output_base_dir: Base output directory (prepped_to_migrate/)
        table_name: Name of the table
        is_child_table: Whether this is a child table

    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        # Read the CSV file
        with open(input_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

        if len(rows) < 1:
            return False, "File is empty"

        # Check if the last column header contains the delete marker
        has_marker_column = (rows[0] and 'TYPE_HINT_DELETE_BEFORE_UPLOAD' in rows[0][-1])

        # Detect type hint row
        type_hint_row_idx = detect_type_hint_row(rows)

        # Check if table is empty (before removing columns)
        if is_empty_table(rows, type_hint_row_idx):
            return False, "Skipped (empty table - no data rows)"

        # Remove the marker column if present
        if has_marker_column:
            cleaned_rows = [row[:-1] if row else [] for row in rows]
        else:
            cleaned_rows = [row[:] for row in rows]  # Copy rows as-is

        # Remove type hint row if it exists
        if type_hint_row_idx is not None:
            cleaned_rows.pop(type_hint_row_idx)

        # Add "Parent Row ID" column for child tables
        if is_child_table and cleaned_rows:
            # Insert as first column in header
            cleaned_rows[0].insert(0, 'Parent Row ID')
            # Add empty values for data rows
            for i in range(1, len(cleaned_rows)):
                cleaned_rows[i].insert(0, '')

        # Determine output subdirectory
        subdir = "child_tables" if is_child_table else "non_child_tables"
        output_dir = output_base_dir / subdir
        output_dir.mkdir(parents=True, exist_ok=True)

        output_path = output_dir / input_path.name

        # Write to the output file
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(cleaned_rows)

        # Build status message
        actions = []
        if has_marker_column:
            actions.append("removed marker column")
        if type_hint_row_idx is not None:
            actions.append(f"removed type hint row (row {type_hint_row_idx + 1})")
        if is_child_table:
            actions.append("added Parent Row ID column")
        actions.append(f"saved to {subdir}/")

        if actions:
            return True, f"Cleaned: {', '.join(actions)}"
        else:
            return True, f"Copied to {subdir}/ (no cleaning needed)"

    except Exception as e:
        return False, f"Error: {e}"


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 automated_upload/scripts/prep_migration_for_upload_v2.py <extracted_data_model_dir>")
        print("\nExample:")
        print("  python3 automated_upload/scripts/prep_migration_for_upload_v2.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304")
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    migration_dir = data_model_dir / "migration"

    if not migration_dir.exists():
        print(f"Error: migration/ subdirectory not found in {data_model_dir}")
        sys.exit(1)

    prepped_dir = data_model_dir / "prepped_to_migrate"

    # Load child table information
    print(f"Loading data model from {data_model_dir}...")
    child_tables = load_child_table_info(data_model_dir)
    print(f"Identified {len(child_tables)} child tables")

    # Find all CSV files in migration directory
    csv_files = list(migration_dir.glob('*.csv'))

    if not csv_files:
        print(f"No CSV files found in {migration_dir}")
        sys.exit(0)

    print(f"Found {len(csv_files)} CSV files in migration/")
    print(f"Output directory: {prepped_dir}/")
    print(f"\n{'='*80}")

    success_count = 0
    error_count = 0
    skipped_count = 0
    child_count = 0
    non_child_count = 0

    for csv_file in sorted(csv_files):
        # Extract table name from filename
        table_name = csv_file.stem

        # Determine if this is a child table
        is_child = table_name in child_tables

        success, message = clean_and_organize_csv(
            csv_file,
            prepped_dir,
            table_name,
            is_child
        )

        status_icon = "✓" if success else "✗"
        table_type = "[CHILD]" if is_child else "[NON-CHILD]"

        print(f"{status_icon} {table_type:12} {csv_file.name}: {message}")

        if success:
            success_count += 1
            if is_child:
                child_count += 1
            else:
                non_child_count += 1
        elif "Skipped (empty" in message:
            skipped_count += 1
        else:
            error_count += 1

    print(f"{'='*80}")
    print(f"\nSummary:")
    print(f"  Successfully processed: {success_count} files")
    print(f"    - Child tables: {child_count} files in child_tables/")
    print(f"    - Non-child tables: {non_child_count} files in non_child_tables/")
    print(f"  Skipped (empty): {skipped_count} files")
    print(f"  Errors: {error_count} files")
    print(f"  Total: {len(csv_files)} files")
    print(f"\nPrepped files saved to: {prepped_dir}/")
    print(f"  - Child tables: {prepped_dir}/child_tables/")
    print(f"  - Non-child tables: {prepped_dir}/non_child_tables/")
    print(f"\nThese files are ready for automated upload!")


if __name__ == '__main__':
    main()
