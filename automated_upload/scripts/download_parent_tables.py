#!/usr/bin/env python3
"""
Download parent tables with DOSS-generated Row IDs.

This script:
1. Identifies parent tables (tables with child tables) from the data model
2. Downloads full data for each parent table including Row ID column
3. Saves downloaded data to downloaded_parents/ folder
4. Generates download report with row counts

This is needed before uploading child tables because DOSS requires the
"Parent Row ID" column to contain actual Row IDs from the parent table.

Usage:
    python3 automated_upload/scripts/download_parent_tables.py <extracted_data_model_dir>

Example:
    python3 automated_upload/scripts/download_parent_tables.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304
"""

import sys
import os
from pathlib import Path
from typing import Dict, List, Set
import csv
from datetime import datetime

# Add modules to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from dependency_resolver import load_data_model_from_csv
from table_data_download import DossDataAPIV3


def identify_parent_tables(data_model) -> List[tuple]:
    """
    Identify all parent tables (tables that have child tables).

    Args:
        data_model: DataModel instance

    Returns:
        List of (table_name, table_id, child_table_names) tuples
    """
    parent_tables = []

    for table in data_model.tables.values():
        if table.has_children:
            parent_tables.append((
                table.name,
                table.id,
                table.child_table_names
            ))

    return parent_tables


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 automated_upload/scripts/download_parent_tables.py <extracted_data_model_dir>")
        print("\nExample:")
        print("  python3 automated_upload/scripts/download_parent_tables.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304")
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    # Load data model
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
    print(f"Loaded {len(data_model.tables)} tables from data model")

    # Identify parent tables
    parent_tables = identify_parent_tables(data_model)

    if not parent_tables:
        print("\nNo parent tables found in data model.")
        print("(Parent tables are tables that have child tables)")
        sys.exit(0)

    print(f"\n{'='*80}")
    print(f"IDENTIFIED {len(parent_tables)} PARENT TABLES")
    print(f"{'='*80}")

    for table_name, table_id, children in sorted(parent_tables):
        print(f"  • {table_name}")
        print(f"    ID: {table_id}")
        print(f"    Children: {', '.join(children)}")

    # Create output directory
    output_dir = data_model_dir / "downloaded_parents"
    output_dir.mkdir(exist_ok=True)

    print(f"\n{'='*80}")
    print(f"DOWNLOADING PARENT TABLES")
    print(f"{'='*80}")
    print(f"Output directory: {output_dir}/")
    print(f"Row ID column will be included as first column\n")

    # Initialize API
    try:
        api = DossDataAPIV3()
    except ValueError as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease set your DOSS authentication token:")
        print("  export DOSS_AUTH_TOKEN='your_token_here'")
        print("\nOr create a .env file or config.json with your token.")
        sys.exit(1)

    # Download each parent table
    download_results = []
    successful_downloads = 0
    failed_downloads = 0

    for idx, (table_name, table_id, children) in enumerate(sorted(parent_tables), 1):
        print(f"\n[{idx}/{len(parent_tables)}] Downloading: {table_name}")
        print(f"{'='*80}")

        output_file = output_dir / f"{table_name}.csv"

        try:
            csv_file = api.download_table_as_csv(
                table_id=table_id,
                output_file=str(output_file),
                max_rows=None  # Download all rows
            )

            if csv_file:
                # Count rows
                with open(csv_file, 'r', encoding='utf-8') as f:
                    row_count = sum(1 for line in f) - 1  # Subtract header

                print(f"✅ Downloaded {row_count} rows")
                download_results.append({
                    'table_name': table_name,
                    'table_id': table_id,
                    'success': True,
                    'row_count': row_count,
                    'file_path': str(csv_file),
                    'children': children
                })
                successful_downloads += 1
            else:
                print(f"❌ Failed to download")
                download_results.append({
                    'table_name': table_name,
                    'table_id': table_id,
                    'success': False,
                    'error': 'Download returned None',
                    'children': children
                })
                failed_downloads += 1

        except Exception as e:
            print(f"❌ Error: {e}")
            download_results.append({
                'table_name': table_name,
                'table_id': table_id,
                'success': False,
                'error': str(e),
                'children': children
            })
            failed_downloads += 1

    # Generate report
    print(f"\n{'='*80}")
    print("DOWNLOAD SUMMARY")
    print(f"{'='*80}")
    print(f"Total parent tables: {len(parent_tables)}")
    print(f"Successfully downloaded: {successful_downloads} ✅")
    print(f"Failed: {failed_downloads} ❌")

    if successful_downloads > 0:
        print(f"\nDownloaded tables:")
        total_rows = 0
        for result in download_results:
            if result['success']:
                print(f"  • {result['table_name']}: {result['row_count']} rows")
                total_rows += result['row_count']
        print(f"  Total rows: {total_rows}")

    if failed_downloads > 0:
        print(f"\n❌ Failed downloads:")
        for result in download_results:
            if not result['success']:
                error_msg = result.get('error', 'Unknown error')
                print(f"  • {result['table_name']}: {error_msg}")

    # Save detailed report
    report_path = data_model_dir / f"parent_download_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(report_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'table_name', 'table_id', 'success', 'row_count', 'file_path', 'error', 'children'
        ])
        writer.writeheader()
        for result in download_results:
            row = {
                'table_name': result['table_name'],
                'table_id': result['table_id'],
                'success': result['success'],
                'row_count': result.get('row_count', 0),
                'file_path': result.get('file_path', ''),
                'error': result.get('error', ''),
                'children': ', '.join(result['children'])
            }
            writer.writerow(row)

    print(f"\n📄 Detailed report saved to: {report_path.name}")
    print(f"📁 Downloaded files in: {output_dir}/")

    print(f"\n{'='*80}")
    print("NEXT STEPS")
    print(f"{'='*80}")
    print("These parent table CSVs now contain DOSS Row IDs.")
    print("Use these Row IDs to populate the 'Parent Row ID' column in child tables.")
    print("\nRun populate_child_parent_ids.py to match child rows to parents.")
    print(f"{'='*80}\n")

    # Exit with appropriate code
    if failed_downloads > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
