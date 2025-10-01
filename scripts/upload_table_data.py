"""
Upload CSV data to DOSS table

Usage:
    python3 scripts/upload_table_data.py <table_id> <csv_file>

Example:
    python3 scripts/upload_table_data.py 01e7eccc-f88d-4cb6-b35c-6baaa9de2c9f Departments.csv
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from table_data_upload import CSVUploader


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    table_id = sys.argv[1]
    csv_file = sys.argv[2]

    print("\n" + "="*80)
    print("DOSS Table CSV Upload")
    print("="*80)
    print(f"Table ID: {table_id}")
    print(f"CSV File: {csv_file}")
    print("="*80 + "\n")

    try:
        uploader = CSVUploader()

        # Validate CSV first
        print("Validating CSV file...")
        validation = uploader.validate_csv_structure(csv_file)

        if not validation.get("valid"):
            print(f"❌ Validation failed: {validation.get('error')}")
            if "expected" in validation:
                print(f"   Expected headers: {validation['expected']}")
                print(f"   Actual headers: {validation['actual']}")
            sys.exit(1)

        print(f"✓ CSV is valid")
        print(f"  - Headers: {', '.join(validation['headers'][:3])}...")
        print(f"  - Rows: {validation['row_count']}")
        print(f"  - Size: {validation['file_size']} bytes")
        print()

        # Confirm upload
        response = input("Proceed with upload? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Upload cancelled.")
            sys.exit(0)

        # Upload
        result = uploader.upload_csv_file(
            table_id=table_id,
            csv_file_path=csv_file
        )

        if "errors" in result:
            print(f"\n{'='*80}")
            print("❌ Upload failed")
            print("="*80 + "\n")
            sys.exit(1)

        print(f"\n{'='*80}")
        print(f"✓ Success! Data uploaded to table {table_id}")
        print("="*80 + "\n")

    except ValueError as e:
        print(f"\n❌ Error: {e}\n")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"\n❌ File error: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
