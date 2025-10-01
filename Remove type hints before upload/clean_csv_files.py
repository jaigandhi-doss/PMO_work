#!/usr/bin/env python3
"""
Clean CSV files by removing type hint rows and columns.
- Removes the second row (type hints row)
- Removes the last column if it contains "TYPE_HINT_DELETE_BEFORE_UPLOAD"
"""

import csv
import os
from pathlib import Path

def clean_csv_file(filepath):
    """Clean a single CSV file by removing type hints row and column."""
    try:
        # Read the CSV file
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)

        if len(rows) < 2:
            print(f"  ⏩ Skipping {filepath.name}: Less than 2 rows")
            return False

        # Check if the last column header contains the delete marker
        if not rows[0] or 'TYPE_HINT_DELETE_BEFORE_UPLOAD' not in rows[0][-1]:
            print(f"  ⏩ Skipping {filepath.name}: No type hint column found")
            return False

        # Remove the last column from all rows
        cleaned_rows = [row[:-1] if row else [] for row in rows]

        # Remove the second row (index 1, which is the type hints row)
        cleaned_rows.pop(1)

        # Write back to the file
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(cleaned_rows)

        print(f"  ✓ Cleaned {filepath.name}")
        return True

    except Exception as e:
        print(f"  ✗ Error processing {filepath.name}: {e}")
        return False

def main():
    """Find and clean all CSV files in the directory tree."""
    base_dir = Path(__file__).parent
    print(f"Scanning directory: {base_dir}\n")

    # Find all CSV files recursively
    csv_files = list(base_dir.rglob('*.csv'))
    print(f"Found {len(csv_files)} CSV files\n")

    cleaned_count = 0
    skipped_count = 0

    for csv_file in sorted(csv_files):
        if clean_csv_file(csv_file):
            cleaned_count += 1
        else:
            skipped_count += 1

    print(f"\n{'='*60}")
    print(f"Summary:")
    print(f"  Cleaned: {cleaned_count} files")
    print(f"  Skipped: {skipped_count} files")
    print(f"  Total:   {len(csv_files)} files")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()
