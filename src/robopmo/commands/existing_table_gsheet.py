"""Existing table Google Sheets validator generation commands."""

from __future__ import annotations

import subprocess
from pathlib import Path


def register(subparsers) -> None:
    """Register the existing-table-gsheet command."""
    parser = subparsers.add_parser(
        "existing-table-gsheet",
        help="Generate Google Sheets validator with pre-populated dependency data",
        description="""
        Creates a Google Sheets validator for migrating data into a table that
        already exists in DOSS. Downloads existing data from dependency tables
        (and optionally the target table) for lookup validation.

        The output includes:
        - Google Sheets validator script (.gs file)
        - Excel workbook with pre-populated data
        - Setup instructions

        The Excel workbook can be uploaded to Google Drive and converted to
        Google Sheets, then the validator script applied for validation.
        """
    )
    parser.add_argument(
        "table_name",
        help="Target table to migrate data into"
    )
    parser.add_argument(
        "org_id",
        help="Organization ID for data download"
    )
    parser.add_argument(
        "--data-model-dir",
        type=Path,
        help="Path to extracted data model (avoids re-extraction, faster)"
    )
    parser.add_argument(
        "--row-limit",
        type=int,
        default=1000,
        help="Max rows to download per table (default: 1000)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output directory (default: ./<table_name>_Migration_<timestamp>)"
    )
    parser.add_argument(
        "--target-only-headers",
        action="store_true",
        help="Exclude existing data from target table (headers only)"
    )
    parser.set_defaults(handler=_run_existing_table_gsheet)


def _run_existing_table_gsheet(args) -> int:
    """Execute the existing table gsheet generation by calling the standalone script."""

    # Find the generator script
    script_path = Path(__file__).parents[3] / 'scripts' / 'generate_existing_table_gsheet.py'

    if not script_path.exists():
        print(f"ERROR: Generator script not found at {script_path}")
        return 1

    # Build command arguments
    cmd = ['python3', str(script_path), args.table_name, args.org_id]

    if args.data_model_dir:
        cmd.extend(['--data-model-dir', str(args.data_model_dir)])

    if args.row_limit:
        cmd.extend(['--row-limit', str(args.row_limit)])

    if args.output:
        cmd.extend(['--output', str(args.output)])

    if args.target_only_headers:
        cmd.append('--target-only-headers')

    # Execute the script
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"ERROR: Failed to run generator: {e}")
        return 1
