"""
Download DOSS table data as CSV

Usage:
    python3 scripts/download_table_data.py <table_id> [output_file] [max_rows]

Examples:
    # Download all rows with auto-generated filename
    python3 scripts/download_table_data.py 85b8aefc-54ac-484c-8e51-721cd5418dfe

    # Download to specific file
    python3 scripts/download_table_data.py 85b8aefc-54ac-484c-8e51-721cd5418dfe mydata.csv

    # Download maximum 100 rows
    python3 scripts/download_table_data.py 85b8aefc-54ac-484c-8e51-721cd5418dfe mydata.csv 100
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from table_data_download import DossDataAPIV3


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    table_id = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    max_rows = int(sys.argv[3]) if len(sys.argv) > 3 else None

    print("\n" + "="*80)
    print("DOSS Table CSV Download")
    print("="*80)
    print(f"Table ID: {table_id}")
    if output_file:
        print(f"Output file: {output_file}")
    if max_rows:
        print(f"Max rows: {max_rows}")
    print("="*80 + "\n")

    try:
        api = DossDataAPIV3()
        csv_file = api.download_table_as_csv(
            table_id=table_id,
            output_file=output_file,
            max_rows=max_rows
        )

        if csv_file:
            print(f"\n{'='*80}")
            print(f"✓ Success! CSV file: {csv_file}")
            print("="*80 + "\n")
        else:
            print("\n❌ Failed to create CSV file")
            sys.exit(1)

    except ValueError as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
