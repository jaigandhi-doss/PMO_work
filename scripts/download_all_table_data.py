#!/usr/bin/env python3
"""
Download CSV data for all tables in a DOSS organization.

This script reads an extracted data model directory and downloads CSV data
for all tables in the organization. It creates an "all instance data" subdirectory
with the downloaded CSVs and generates a detailed extraction report.

Usage:
    # Download all tables (default: 2000 row limit per table)
    python3 scripts/download_all_table_data.py <extracted_data_model_dir>

    # Download all tables with custom default row limit
    python3 scripts/download_all_table_data.py <extracted_data_model_dir> --limit 1000

    # Download specific tables with custom row limits
    python3 scripts/download_all_table_data.py <extracted_data_model_dir> --tables "Table Name1:5000" "Table Name2:10000"

    # Download specific tables with unlimited rows
    python3 scripts/download_all_table_data.py <extracted_data_model_dir> --tables "Table Name1:0" "Table Name2:0"

Examples:
    python3 scripts/download_all_table_data.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304

    python3 scripts/download_all_table_data.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --limit 1000

    python3 scripts/download_all_table_data.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --tables "SKUs:5000" "Orders:10000"
"""

import sys
import json
import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from table_data_download import DossDataAPIV3


class TableDataExtractor:
    """Manages bulk table data extraction for an organization."""

    def __init__(self, data_model_dir: Path):
        """
        Initialize the extractor.

        Args:
            data_model_dir: Path to the extracted data model directory
        """
        self.data_model_dir = data_model_dir
        self.complete_model_path = data_model_dir / "complete_data_model.json"
        self.output_dir = data_model_dir / "all instance data"
        self.api = DossDataAPIV3()

        # Results tracking
        self.results = []
        self.total_rows_downloaded = 0
        self.successful_tables = 0
        self.failed_tables = 0
        self.empty_tables = 0
        self.truncated_tables = []

    def load_data_model(self) -> Dict[str, Any]:
        """Load the complete data model JSON."""
        if not self.complete_model_path.exists():
            raise FileNotFoundError(
                f"complete_data_model.json not found in {self.data_model_dir}"
            )

        with open(self.complete_model_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def download_table(
        self,
        table_id: str,
        table_name: str,
        max_rows: Optional[int] = 2000
    ) -> Tuple[str, int, bool, Optional[int], Optional[str]]:
        """
        Download data for a single table.

        Args:
            table_id: The table ID
            table_name: The table name
            max_rows: Maximum rows to download (None = unlimited)

        Returns:
            Tuple of (status, row_count, was_truncated, total_rows_available, error_message)
            status: "success", "empty", or "error"
        """
        try:
            # Sanitize table name for filename
            safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in table_name)
            safe_name = safe_name.strip().replace(' ', '_')
            output_file = self.output_dir / f"{safe_name}.csv"

            print(f"\n{'='*80}")
            print(f"Table: {table_name}")
            print(f"ID: {table_id}")
            print(f"Max rows: {max_rows if max_rows else 'unlimited'}")
            print(f"{'='*80}")

            # Get column names from schema
            print(f"Fetching schema...")
            column_names = self.api.get_column_names_by_order(table_id)
            if column_names:
                print(f"  Found {len(column_names)} columns")

            # Download rows
            print(f"Downloading rows...")
            rows = self.api.download_all_table_rows(table_id, max_rows=max_rows)

            if not rows:
                print(f"  ⏩ Table is empty, skipping")
                return ("empty", 0, False, 0, None)

            # Check if truncated and get total row count
            # We know it's truncated if we got exactly max_rows and the API says there are more
            was_truncated = False
            total_rows_available = len(rows)  # Default to what we downloaded

            if max_rows and len(rows) == max_rows:
                # Make one more request to check if there are more rows
                test_result = self.api.download_table_rows(table_id, limit=1, offset=max_rows)
                if "data" in test_result:
                    paginated_data = test_result["data"].get("paginatedTableRows", {})
                    total_count = paginated_data.get("totalCount", 0)
                    total_rows_available = total_count
                    if total_count > max_rows:
                        was_truncated = True
                        print(f"  ⚠️  Table has {total_count} total rows, downloaded only {max_rows}")

            # Convert to CSV format
            headers, data_rows = self.api.rows_to_csv_data(rows, column_names)

            # Write CSV
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(data_rows)

            print(f"  ✓ Exported {len(data_rows)} rows to {output_file.name}")

            return ("success", len(data_rows), was_truncated, total_rows_available, None)

        except Exception as e:
            error_msg = str(e)
            print(f"  ✗ Error: {error_msg}")
            return ("error", 0, False, None, error_msg)

    def download_all_tables(
        self,
        default_max_rows: int = 2000,
        specific_tables: Optional[Dict[str, Optional[int]]] = None
    ):
        """
        Download data for all tables in the organization.

        Args:
            default_max_rows: Default max rows per table
            specific_tables: Dict of table_name -> max_rows (None = use default, 0 = unlimited)
        """
        # Load data model
        print(f"\n{'='*80}")
        print(f"LOADING DATA MODEL")
        print(f"{'='*80}")
        data_model = self.load_data_model()

        org_name = data_model.get("organization_name", "Unknown")
        org_id = data_model.get("organization_id", "Unknown")
        tables = data_model.get("tables", {})

        print(f"Organization: {org_name}")
        print(f"Organization ID: {org_id}")
        print(f"Total tables: {len(tables)}")
        print(f"Default max rows per table: {default_max_rows}")

        if specific_tables:
            print(f"\nSpecific table limits:")
            for table_name, limit in specific_tables.items():
                limit_str = "unlimited" if limit == 0 else str(limit)
                print(f"  - {table_name}: {limit_str}")

        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        print(f"\nOutput directory: {self.output_dir}")

        # Download each table
        print(f"\n{'='*80}")
        print(f"STARTING TABLE DOWNLOADS")
        print(f"{'='*80}")

        for table_id, table_data in tables.items():
            table_name = table_data.get("name", "Unknown")

            # If specific tables are requested, skip tables not in the list
            if specific_tables and table_name not in specific_tables:
                continue

            # Determine max rows for this table
            max_rows = default_max_rows
            if specific_tables and table_name in specific_tables:
                custom_limit = specific_tables[table_name]
                max_rows = None if custom_limit == 0 else custom_limit

            status, row_count, was_truncated, total_rows, error = self.download_table(
                table_id, table_name, max_rows
            )

            # Track results
            self.results.append({
                "table_name": table_name,
                "table_id": table_id,
                "status": status,
                "row_count": row_count,
                "was_truncated": was_truncated,
                "total_rows_available": total_rows,
                "max_rows": max_rows,
                "error": error
            })

            if status == "success":
                self.successful_tables += 1
                self.total_rows_downloaded += row_count
                if was_truncated:
                    self.truncated_tables.append((table_name, row_count, max_rows))
            elif status == "empty":
                self.empty_tables += 1
            elif status == "error":
                self.failed_tables += 1

        # Generate reports
        self.generate_reports()

    def generate_reports(self):
        """Generate extraction reports."""
        print(f"\n{'='*80}")
        print(f"GENERATING REPORTS")
        print(f"{'='*80}")

        # Console summary
        print(f"\nExtraction Summary:")
        print(f"  Successful: {self.successful_tables} tables")
        print(f"  Empty: {self.empty_tables} tables")
        print(f"  Failed: {self.failed_tables} tables")
        print(f"  Total rows downloaded: {self.total_rows_downloaded:,}")

        if self.truncated_tables:
            print(f"\n⚠️  Truncated tables ({len(self.truncated_tables)}):")
            for table_name, rows, limit in self.truncated_tables:
                print(f"    - {table_name}: downloaded {rows} rows (limit: {limit})")
            print(f"\n  To download more rows from these tables, use:")
            print(f'    python3 scripts/download_all_table_data.py {self.data_model_dir} --tables "{self.truncated_tables[0][0]}:5000"')

        # Write detailed CSV report
        report_file = self.data_model_dir / "extraction_report.csv"
        with open(report_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                "table_name", "table_id", "status", "row_count",
                "total_rows_available", "was_truncated", "max_rows", "error"
            ])
            writer.writeheader()
            writer.writerows(self.results)

        print(f"\n✓ Detailed report saved to: {report_file}")

        # Write truncated tables log
        if self.truncated_tables:
            truncated_file = self.data_model_dir / "truncated_tables.csv"
            with open(truncated_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Table Name", "Rows Downloaded", "Total Rows Available", "Limit", "Command to Re-download"])
                for table_name, rows, limit in self.truncated_tables:
                    # Find the total rows for this table
                    total_rows = next((r.get("total_rows_available", rows) for r in self.results if r["table_name"] == table_name), rows)
                    cmd = f'python3 scripts/download_all_table_data.py {self.data_model_dir.name} --tables "{table_name}:0"'
                    writer.writerow([table_name, rows, total_rows, limit, cmd])

            print(f"✓ Truncated tables log saved to: {truncated_file}")

        # Write summary text report
        summary_file = self.data_model_dir / "extraction_summary.txt"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("TABLE DATA EXTRACTION SUMMARY\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Extraction Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Data Model Directory: {self.data_model_dir}\n")
            f.write(f"Output Directory: {self.output_dir}\n\n")

            f.write(f"RESULTS:\n")
            f.write(f"  Successful downloads: {self.successful_tables} tables\n")
            f.write(f"  Empty tables: {self.empty_tables} tables\n")
            f.write(f"  Failed downloads: {self.failed_tables} tables\n")
            f.write(f"  Total rows downloaded: {self.total_rows_downloaded:,}\n\n")

            # Add detailed table breakdown
            f.write(f"TABLE ROW COUNTS:\n")
            f.write("-" * 80 + "\n")

            # Sort results: successful tables by row count (desc), then empty, then failed
            successful = [r for r in self.results if r["status"] == "success"]
            empty = [r for r in self.results if r["status"] == "empty"]
            failed = [r for r in self.results if r["status"] == "error"]

            successful_sorted = sorted(successful, key=lambda x: x["row_count"], reverse=True)

            if successful_sorted:
                f.write(f"\nTables with Data ({len(successful_sorted)}):\n")
                for result in successful_sorted:
                    if result["was_truncated"]:
                        total = result.get("total_rows_available", "unknown")
                        f.write(f"  {result['table_name']}: {result['row_count']:,} rows (TRUNCATED - {total:,} total rows available)\n")
                    else:
                        f.write(f"  {result['table_name']}: {result['row_count']:,} rows\n")

            if empty:
                f.write(f"\nEmpty Tables ({len(empty)}):\n")
                for result in sorted(empty, key=lambda x: x["table_name"]):
                    f.write(f"  {result['table_name']}: 0 rows\n")

            if failed:
                f.write(f"\nFailed Tables ({len(failed)}):\n")
                for result in sorted(failed, key=lambda x: x["table_name"]):
                    f.write(f"  {result['table_name']}: Error - {result['error']}\n")

            f.write("\n")

            if self.truncated_tables:
                f.write(f"TRUNCATED TABLES ({len(self.truncated_tables)}):\n")
                f.write("These tables have more rows than were downloaded.\n")
                f.write("Use the commands in truncated_tables.csv to download complete data.\n\n")
                for table_name, rows, limit in self.truncated_tables:
                    f.write(f"  - {table_name}: {rows} rows downloaded (limit: {limit})\n")
                f.write("\n")

            if self.failed_tables > 0:
                f.write(f"FAILED TABLES:\n")
                for result in self.results:
                    if result["status"] == "error":
                        f.write(f"  - {result['table_name']}: {result['error']}\n")
                f.write("\n")

            f.write("=" * 80 + "\n")

        print(f"✓ Summary report saved to: {summary_file}")

        # Write table row counts CSV
        row_counts_file = self.data_model_dir / "table_row_counts.csv"
        with open(row_counts_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Table Name", "Rows Downloaded", "Total Rows Available", "Status", "Truncated"])

            # Sort by status (success first), then by row count (desc), then by name
            all_results = sorted(
                self.results,
                key=lambda x: (
                    0 if x["status"] == "success" else (1 if x["status"] == "empty" else 2),
                    -x["row_count"],
                    x["table_name"]
                )
            )

            for result in all_results:
                writer.writerow([
                    result["table_name"],
                    result["row_count"],
                    result.get("total_rows_available", result["row_count"]),
                    result["status"],
                    "Yes" if result["was_truncated"] else "No"
                ])

        print(f"✓ Table row counts saved to: {row_counts_file}")
        print(f"\n{'='*80}")
        print(f"EXTRACTION COMPLETE")
        print(f"{'='*80}\n")


def parse_table_specs(table_specs: List[str]) -> Dict[str, Optional[int]]:
    """
    Parse table specifications from command line.

    Args:
        table_specs: List of "TableName:MaxRows" strings

    Returns:
        Dict mapping table_name -> max_rows (0 means unlimited)
    """
    result = {}
    for spec in table_specs:
        if ':' in spec:
            name, limit_str = spec.rsplit(':', 1)
            try:
                limit = int(limit_str)
                result[name.strip()] = None if limit == 0 else limit
            except ValueError:
                print(f"Warning: Invalid limit '{limit_str}' for table '{name}', using default")
                result[name.strip()] = None
        else:
            # No limit specified, use default
            result[spec.strip()] = None

    return result


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    # Parse command line arguments
    default_max_rows = 2000
    specific_tables = None

    # Check for --limit flag
    if len(sys.argv) > 2 and sys.argv[2] == '--limit':
        if len(sys.argv) < 4:
            print("Error: --limit flag requires a numeric value")
            print(__doc__)
            sys.exit(1)

        try:
            default_max_rows = int(sys.argv[3])
            if default_max_rows < 0:
                print("Error: --limit must be a positive number (use 0 with --tables for unlimited)")
                sys.exit(1)
        except ValueError:
            print(f"Error: Invalid limit value '{sys.argv[3]}', must be a number")
            sys.exit(1)

    # Check for --tables flag
    if len(sys.argv) > 2 and sys.argv[2] == '--tables':
        if len(sys.argv) < 4:
            print("Error: --tables flag requires at least one table specification")
            print(__doc__)
            sys.exit(1)

        table_specs = sys.argv[3:]
        specific_tables = parse_table_specs(table_specs)

        # When specific tables are specified, only download those tables
        print(f"\nMode: Downloading specific tables only")
    elif len(sys.argv) > 4 and sys.argv[4] == '--tables':
        # Handle case: script <dir> --limit 1000 --tables "Table:5000"
        if len(sys.argv) < 6:
            print("Error: --tables flag requires at least one table specification")
            print(__doc__)
            sys.exit(1)

        table_specs = sys.argv[5:]
        specific_tables = parse_table_specs(table_specs)

        # When specific tables are specified, only download those tables
        print(f"\nMode: Downloading specific tables only")

    try:
        extractor = TableDataExtractor(data_model_dir)
        extractor.download_all_tables(
            default_max_rows=default_max_rows,
            specific_tables=specific_tables
        )

    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
