"""CLI command for backfilling lookup values in migration CSVs."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from ..backfill import BackfillResult, backfill_path, discover_reference_csv


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "backfill-values",
        help="Populate lookup target tables with values present in migration CSVs",
    )
    parser.add_argument(
        "target",
        type=Path,
        help="Either a migration CSV file or a directory containing multiple CSV files",
    )
    parser.add_argument(
        "--reference",
        type=Path,
        help="Path to the tables_and_fields reference CSV (auto-detected if omitted)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Analyze required changes without modifying any files",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress progress output and only print the final summary",
    )
    parser.set_defaults(handler=_run)


def _run(args: argparse.Namespace) -> int:
    target_path: Path = args.target.resolve()
    if not target_path.exists():
        raise FileNotFoundError(f"Target path not found: {target_path}")

    reference_path: Optional[Path]
    if args.reference:
        reference_path = args.reference.resolve()
    else:
        reference_path = discover_reference_csv(target_path)

    if not reference_path or not reference_path.exists():
        raise FileNotFoundError(
            "Could not locate the tables_and_fields reference CSV. "
            "Provide it explicitly with --reference."
        )

    logger = (lambda *_: None) if args.quiet else print

    result: BackfillResult = backfill_path(
        target_path,
        reference_path,
        dry_run=args.dry_run,
        logger=logger,
    )

    if args.dry_run:
        return _print_dry_run_summary(result)

    if not result.saved_tables:
        print("No lookup values required backfilling.")
        return 0

    print("Backfill summary:\n")
    for table_name in sorted(result.saved_tables):
        path = result.paths.get(table_name)
        file_name = path.name if path else "(unknown)"
        status = "Created" if table_name in result.created_files else "Updated"
        print(f"{status} {table_name} [{file_name}]")

        change = result.changes.get(table_name)
        if not change:
            print("  • No row additions were necessary")
            continue

        if change.column_changes:
            for column_name, count in sorted(change.column_changes.items()):
                print(f"  • Added {count} value(s) for column '{column_name}'")

        if change.group_changes:
            for group_id, info in change.group_changes.items():
                columns = ", ".join(info.columns)
                print(f"  • Added {info.rows_added} row(s) for lookup group '{group_id}' ({columns})")

        print(f"  • Total rows appended: {change.rows_added}\n")

    print("Finished backfilling lookup values.")
    return 0


def _print_dry_run_summary(result: BackfillResult) -> int:
    if not result.changes:
        print("Dry run: no lookup values require backfilling.")
        return 0

    print("Dry run summary (no files were modified):\n")
    for table_name in sorted(result.changes.keys()):
        change = result.changes[table_name]
        print(f"Would update {table_name}:")
        if change.column_changes:
            for column_name, count in sorted(change.column_changes.items()):
                print(f"  • Insert {count} value(s) for column '{column_name}'")
        if change.group_changes:
            for group_id, info in change.group_changes.items():
                columns = ", ".join(info.columns)
                print(f"  • Insert {info.rows_added} row(s) for lookup group '{group_id}' ({columns})")
        print(f"  • Total rows that would be appended: {change.rows_added}\n")

    return 0
