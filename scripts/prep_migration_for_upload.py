#!/usr/bin/env python3
"""
Prepare migration files for upload by removing type hints.

This script:
1. Reads all CSV files from the migration/ subdirectory
2. Creates a prepped_to_migrate/ folder
3. Copies all files with type hint rows and marker columns removed

Usage:
    python3 scripts/prep_migration_for_upload.py <extracted_data_model_dir>

Example:
    python3 scripts/prep_migration_for_upload.py output/Bootloader_Complete_Data_Model_20250925_162013
"""

import csv
import os
import sys
from pathlib import Path
import shutil


def detect_type_hint_row(rows):
    """
    Detect which row is the type hint row (if it exists).
    Returns the index of the type hint row, or None if not found.

    Detection logic:
    1. Check for TYPE_HINT_DELETE_BEFORE_UPLOAD marker column (most reliable)
    2. Fallback: Pattern matching for type hint indicators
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
            'ENUM:', 'BOOLEAN', 'ARRAY', 'DOSS ID'
        ]

        if row:
            # Check if most cells contain type hint patterns
            matches = sum(1 for cell in row if any(indicator in str(cell).upper() for indicator in type_hint_indicators))
            if matches >= len(row) * 0.5:  # At least 50% match
                return idx

    return None


def clean_csv_file(input_path, output_path):
    """
    Clean a single CSV file by removing type hints row and marker column.

    Args:
        input_path: Path to source CSV file
        output_path: Path where cleaned CSV should be written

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

        # Remove the last column from all rows if marker exists
        if has_marker_column:
            cleaned_rows = [row[:-1] if row else [] for row in rows]
        else:
            cleaned_rows = [row[:] for row in rows]  # Copy rows as-is

        # Detect and remove type hint row if it exists
        type_hint_row_idx = detect_type_hint_row(cleaned_rows)
        if type_hint_row_idx is not None:
            cleaned_rows.pop(type_hint_row_idx)

        # Create output directory if it doesn't exist
        output_path.parent.mkdir(parents=True, exist_ok=True)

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

        if actions:
            return True, f"Cleaned: {', '.join(actions)}"
        else:
            return True, "Copied (no cleaning needed)"

    except Exception as e:
        return False, f"Error: {e}"


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/prep_migration_for_upload.py <extracted_data_model_dir>")
        print("\nExample:")
        print("  python3 scripts/prep_migration_for_upload.py output/Bootloader_Complete_Data_Model_20250925_162013")
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    migration_dir = data_model_dir / "migration"

    if not migration_dir.exists():
        print(f"Error: migration/ subdirectory not found in {data_model_dir}")
        sys.exit(1)

    source_dir = migration_dir / "target_schemas"
    if not source_dir.exists():
        source_dir = migration_dir

    prepped_dir = migration_dir / "prepped_for_upload"

    # Find all CSV files in migration directory
    csv_files = list(source_dir.glob('*.csv'))

    if not csv_files:
        print(f"No CSV files found in {migration_dir}")
        sys.exit(0)

    print(f"Found {len(csv_files)} CSV files in {source_dir.relative_to(data_model_dir)}")
    print(f"Output directory: {prepped_dir}/")
    print(f"\n{'='*80}")

    success_count = 0
    error_count = 0

    for csv_file in sorted(csv_files):
        output_path = prepped_dir / csv_file.name
        success, message = clean_csv_file(csv_file, output_path)

        status = "✓" if success else "✗"
        print(f"{status} {csv_file.name}: {message}")

        if success:
            success_count += 1
        else:
            error_count += 1

    print(f"{'='*80}")
    print(f"\nSummary:")
    print(f"  Successfully processed: {success_count} files")
    print(f"  Errors: {error_count} files")
    print(f"  Total: {len(csv_files)} files")
    print(f"\nPrepped files saved to: {prepped_dir}/")
    print(f"\nThese files are ready to upload to DOSS!")


if __name__ == '__main__':
    main()
