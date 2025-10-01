"""
Test script for exploring table data download patterns

Usage:
    python3 DupeBot/tests/test_download.py <table_id> [limit]

Example:
    python3 DupeBot/tests/test_download.py abc123def456 20
"""

import sys
import json
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from doss_data_api import DossDataAPI


def save_results(results: dict, table_id: str):
    """Save test results to JSON file for analysis"""
    output_dir = Path(__file__).parent.parent / 'examples' / 'responses'
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f'download_test_{table_id[:8]}.json'

    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\n📝 Results saved to: {output_file}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 test_download.py <table_id> [limit]")
        print("\nExample: python3 test_download.py abc123def456 20")
        sys.exit(1)

    table_id = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    print("\n" + "="*80)
    print("DOSS Table Data Download Testing")
    print("="*80)
    print(f"Table ID: {table_id}")
    print(f"Row Limit: {limit}")
    print("="*80)

    # Initialize API client
    try:
        api = DossDataAPI()
        print("✅ Authentication successful\n")
    except ValueError as e:
        print(f"❌ Authentication failed: {e}")
        print("\nPlease set DOSS_AUTH_TOKEN in environment or .env file")
        sys.exit(1)

    # Test all download patterns
    results = api.test_all_download_patterns(table_id, limit)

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
    else:
        print("\n⚠️  No patterns worked. Check:")
        print("   1. Table ID is correct")
        print("   2. Auth token is valid")
        print("   3. Table has data")
        print("   4. API schema may be different - check DOSS docs")

    print("\n" + "="*80)


if __name__ == "__main__":
    main()
