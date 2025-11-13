"""Google Sheets validator generation commands."""

from __future__ import annotations

import subprocess
from pathlib import Path


def register(subparsers) -> None:
    """Register the generate-sheets-validator command."""
    parser = subparsers.add_parser(
        "generate-sheets-validator",
        help="Generate Google Sheets validator from extracted data model",
    )
    parser.add_argument(
        "data_model_dir",
        type=Path,
        help="Path to extracted DOSS data model directory",
    )
    parser.add_argument(
        "--tables",
        nargs='+',
        help="Specific table names to include (default: all tables)",
    )
    parser.add_argument(
        "--tables-file",
        type=Path,
        help="File containing table names (one per line)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output directory (default: data model directory)",
    )
    parser.add_argument(
        "--include-dependencies",
        action='store_true',
        default=True,
        help="Automatically include tables that selected tables look up to (default: True)",
    )
    parser.add_argument(
        "--no-dependencies",
        dest='include_dependencies',
        action='store_false',
        help="Do NOT include lookup dependencies (only specified tables)",
    )
    parser.add_argument(
        "--ms",
        action='store_true',
        help="Include only tables with [MS] tag in description",
    )
    parser.set_defaults(handler=_run_generate)


def _run_generate(args) -> int:
    """Execute the sheets validator generation by calling the standalone script."""

    # Find the generator script
    script_path = Path(__file__).parents[3] / 'google_sheets_validator' / 'generate_validator.py'

    if not script_path.exists():
        print(f"ERROR: Generator script not found at {script_path}")
        return 1

    # Build command arguments
    cmd = ['python3', str(script_path), str(args.data_model_dir)]

    if args.tables:
        cmd.extend(['--tables'] + args.tables)

    if args.tables_file:
        cmd.extend(['--tables-file', str(args.tables_file)])

    if args.output:
        cmd.extend(['--output', str(args.output)])

    if not args.include_dependencies:
        cmd.append('--no-dependencies')

    if args.ms:
        cmd.append('--ms')

    # Execute the script
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"ERROR: Failed to run generator: {e}")
        return 1
