#!/usr/bin/env python3
"""
Upload non-child tables to DOSS in dependency order.

This script:
1. Identifies non-child tables in prepped_to_migrate/non_child_tables/
2. Builds dependency graph based on lookup relationships
3. Uploads tables in topological sort order
4. Provides retry logic with exponential backoff
5. Generates detailed upload report

Usage:
    python3 automated_upload/scripts/upload_non_child_tables.py <extracted_data_model_dir> [--dry-run]

Example:
    python3 automated_upload/scripts/upload_non_child_tables.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304
    python3 automated_upload/scripts/upload_non_child_tables.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --dry-run
"""

import sys
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple

# Add modules to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from dependency_resolver import DependencyResolver, load_data_model_from_csv
from upload_orchestrator import UploadOrchestrator


def find_table_id(data_model, table_name: str) -> str:
    """Find table ID by name"""
    for table in data_model.tables.values():
        if table.name == table_name:
            return table.id
    return None


def main():
    # Parse arguments
    dry_run = "--dry-run" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]

    if len(args) != 1:
        print("Usage: python3 automated_upload/scripts/upload_non_child_tables.py <extracted_data_model_dir> [--dry-run]")
        print("\nExample:")
        print("  python3 automated_upload/scripts/upload_non_child_tables.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304")
        print("\nOptions:")
        print("  --dry-run    Show upload order without actually uploading")
        sys.exit(1)

    data_model_dir = Path(args[0])

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    prepped_dir = data_model_dir / "prepped_to_migrate" / "non_child_tables"

    if not prepped_dir.exists():
        print(f"Error: non_child_tables/ directory not found in {data_model_dir / 'prepped_to_migrate'}")
        print("\nPlease run prep_migration_for_upload_v2.py first")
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

    # Find all CSV files in non_child_tables directory
    csv_files_to_upload = list(prepped_dir.glob("*.csv"))

    if not csv_files_to_upload:
        print(f"\nNo CSV files found in {prepped_dir}")
        sys.exit(0)

    # Extract table names
    table_names = [f.stem for f in csv_files_to_upload]

    print(f"\nFound {len(table_names)} non-child tables to upload:")
    for name in sorted(table_names):
        print(f"  - {name}")

    # Build dependency graph
    print(f"\n{'='*80}")
    print("ANALYZING DEPENDENCIES")
    print(f"{'='*80}")

    resolver = DependencyResolver(data_model)
    upload_order, circular_deps, added_deps = resolver.resolve_with_dependencies(
        table_names,
        include_child_dependencies=False  # We're only uploading non-child tables
    )

    if circular_deps:
        print(f"\n❌ ERROR: Circular dependencies detected!")
        print(f"Tables involved in circular dependencies: {', '.join(circular_deps)}")
        print(f"\nPlease resolve these circular dependencies manually before proceeding.")
        print(f"You may need to temporarily remove some lookup columns or upload tables in multiple passes.")
        sys.exit(1)

    if added_deps:
        print(f"\nℹ️  Added {len(added_deps)} additional tables as dependencies:")
        for dep in sorted(added_deps):
            print(f"  - {dep}")
        print(f"\n⚠️  WARNING: These dependency tables are not in your migration data.")
        print(f"Make sure they already exist in DOSS or add them to your migration.")

    print(f"\n{'='*80}")
    print(f"UPLOAD ORDER ({len(upload_order)} tables)")
    print(f"{'='*80}")

    # Show upload order with dependencies
    for idx, table_name in enumerate(upload_order, 1):
        deps = resolver.dependency_graph.get(table_name, set())
        deps_str = f" (depends on: {', '.join(sorted(deps))})" if deps else ""
        in_migration = "✓" if table_name in table_names else "⚠️"
        print(f"{idx:2d}. {in_migration} {table_name}{deps_str}")

    # Filter to only tables in our migration
    tables_to_upload = [t for t in upload_order if t in table_names]

    print(f"\n{'='*80}")
    print(f"TABLES TO UPLOAD: {len(tables_to_upload)}")
    print(f"{'='*80}")

    # Build upload specs (table_name, table_id, csv_path)
    upload_specs: List[Tuple[str, str, Path]] = []
    missing_ids = []

    for table_name in tables_to_upload:
        table_id = find_table_id(data_model, table_name)
        if not table_id:
            missing_ids.append(table_name)
            continue

        csv_path = prepped_dir / f"{table_name}.csv"
        if not csv_path.exists():
            print(f"Warning: CSV file not found for {table_name}")
            continue

        upload_specs.append((table_name, table_id, csv_path))

    if missing_ids:
        print(f"\n❌ ERROR: Cannot find table IDs for the following tables:")
        for name in missing_ids:
            print(f"  - {name}")
        print("\nThese tables may not exist in the data model.")
        sys.exit(1)

    if dry_run:
        print(f"\n{'='*80}")
        print("DRY RUN MODE - No uploads will be performed")
        print(f"{'='*80}")
        print(f"\nWould upload {len(upload_specs)} tables in this order:")
        for idx, (name, tid, path) in enumerate(upload_specs, 1):
            print(f"  {idx}. {name} (ID: {tid})")
        print("\nRun without --dry-run to perform actual uploads.")
        sys.exit(0)

    # Confirm before upload
    print(f"\n{'='*80}")
    print("READY TO UPLOAD")
    print(f"{'='*80}")
    print(f"This will upload {len(upload_specs)} tables to DOSS.")
    print(f"Each table will be retried up to 3 times on failure.")
    response = input("\nProceed with upload? (yes/no): ").strip().lower()

    if response != "yes":
        print("Upload cancelled.")
        sys.exit(0)

    # Perform uploads
    print(f"\n{'='*80}")
    print("STARTING UPLOADS")
    print(f"{'='*80}")

    orchestrator = UploadOrchestrator(max_retries=3, retry_delay_base=1.0)
    session = orchestrator.upload_tables(upload_specs, verbose=True)

    # Save report
    report_path = orchestrator.save_session_report(data_model_dir)

    # Print summary
    orchestrator.print_session_summary()

    print(f"📄 Upload report saved to: {report_path}")

    # Exit with appropriate code
    if session.failure_count > 0:
        print(f"\n⚠️  {session.failure_count} table(s) failed to upload.")
        print(f"Review the errors above and the report file.")
        print(f"\nYou can retry failed uploads after addressing the issues.")
        sys.exit(1)
    else:
        print(f"\n✅ All {session.success_count} table(s) uploaded successfully!")
        sys.exit(0)


if __name__ == '__main__':
    main()
