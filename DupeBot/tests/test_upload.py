"""
Test script for exploring table data upload patterns

⚠️  WARNING: This script attempts to CREATE ROWS in your table!
Only use on test tables that you can safely modify.

Usage:
    python3 DupeBot/tests/test_upload.py <table_id>

Example:
    python3 DupeBot/tests/test_upload.py abc123def456
"""

import sys
import json
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from doss_data_api import DossDataAPI


def get_test_row_data():
    """
    Generate test row data.
    You'll need to modify this based on your table's schema.
    """
    return {
        "name": "Test Row",
        "description": "Created by upload test script",
        "status": "active"
    }


def save_results(results: dict, table_id: str):
    """Save test results to JSON file for analysis"""
    output_dir = Path(__file__).parent.parent / 'examples' / 'responses'
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f'upload_test_{table_id[:8]}.json'

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\n📝 Results saved to: {output_file}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 test_upload.py <table_id>")
        print("\nExample: python3 test_upload.py abc123def456")
        print("\n⚠️  WARNING: This will attempt to create rows in your table!")
        sys.exit(1)

    table_id = sys.argv[1]

    print("\n" + "="*80)
    print("⚠️  DOSS Table Data Upload Testing")
    print("="*80)
    print("WARNING: This will attempt to CREATE TEST ROWS in your table!")
    print(f"Table ID: {table_id}")
    print("="*80)

    # Confirm before proceeding
    response = input("\nAre you sure you want to continue? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Aborted.")
        sys.exit(0)

    # Initialize API client
    try:
        api = DossDataAPI()
        print("✅ Authentication successful\n")
    except ValueError as e:
        print(f"❌ Authentication failed: {e}")
        print("\nPlease set DOSS_AUTH_TOKEN in environment or .env file")
        sys.exit(1)

    # Get test row data
    test_row = get_test_row_data()
    print(f"Test row data: {json.dumps(test_row, indent=2)}\n")

    # Test all upload patterns
    results = api.test_all_upload_patterns(table_id, test_row)

    # Save results
    save_results(results, table_id)

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    successful_patterns = []
    for pattern_name, result in results.items():
        if "error" not in result and "errors" not in result:
            successful_patterns.append(pattern_name)
            print(f"✅ {pattern_name} - SUCCESS")
        else:
            error_msg = result.get("error", result.get("errors", "Unknown error"))
            print(f"❌ {pattern_name} - FAILED")
            if isinstance(error_msg, str) and len(error_msg) > 100:
                print(f"   Error: {error_msg[:100]}...")
            else:
                print(f"   Error: {error_msg}")

    if successful_patterns:
        print(f"\n🎉 Found {len(successful_patterns)} working pattern(s)!")
        print("Recommended pattern:", successful_patterns[0])
        print("\n⚠️  Remember to check your table for created test rows!")
    else:
        print("\n⚠️  No patterns worked. Check:")
        print("   1. Table ID is correct")
        print("   2. Auth token is valid and has write permissions")
        print("   3. Test row data matches table schema")
        print("   4. API schema may be different - check DOSS docs")

    print("\n" + "="*80)


if __name__ == "__main__":
    main()
