#!/usr/bin/env python3
"""
Test script for enum extraction functionality
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from enum_extractor import EnumExtractor, EnumField


def test_schema_directory_extraction():
    """Test extracting enums from a schema directory."""
    schema_dir = "output/Bootloader_Complete_Data_Model_20250919_092318/schemas"

    if not Path(schema_dir).exists():
        print(f"Schema directory not found: {schema_dir}")
        print("Please run retrieve_complete_data_model.py first to generate schemas.")
        return

    print(f"Testing enum extraction from: {schema_dir}")
    print("="*60)

    # Create extractor and extract enums
    extractor = EnumExtractor()
    enum_fields = extractor.extract_from_schema_directory(schema_dir)

    # Print summary
    extractor.print_summary()

    # Export to files
    output_dir = Path("output/enum_analysis")
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_file = output_dir / "enum_fields.csv"
    json_file = output_dir / "enum_fields.json"

    extractor.export_to_csv(str(csv_file))
    extractor.export_to_json(str(json_file))

    print(f"\n{'='*60}")
    print("EXPORT COMPLETE:")
    print(f"{'='*60}")
    print(f"CSV exported to: {csv_file}")
    print(f"JSON exported to: {json_file}")

    # Show some examples
    if enum_fields:
        print(f"\n{'='*60}")
        print("SAMPLE ENUM FIELDS:")
        print(f"{'='*60}")
        for field in enum_fields[:5]:
            print(f"\nTable: {field.table_name}")
            print(f"Column: {field.column_name}")
            print(f"Options ({field.option_count}): {', '.join(field.options)}")

    return extractor


def test_specific_features():
    """Test specific features of the enum extractor."""
    schema_dir = "output/Bootloader_Complete_Data_Model_20250919_092318/schemas"

    if not Path(schema_dir).exists():
        print("Schema directory not found, skipping specific feature tests.")
        return

    extractor = EnumExtractor()
    extractor.extract_from_schema_directory(schema_dir)

    print(f"\n{'='*60}")
    print("TESTING SPECIFIC FEATURES:")
    print(f"{'='*60}")

    # Get all unique enum values
    unique_values = extractor.get_all_unique_enum_values()
    print(f"\nAll unique enum values ({len(unique_values)}):")
    if len(unique_values) <= 20:
        print(f"  {', '.join(unique_values)}")
    else:
        print(f"  {', '.join(unique_values[:20])}... (+{len(unique_values) - 20} more)")

    # Get statistics
    stats = extractor.get_enum_statistics()
    print(f"\n{'='*60}")
    print("DETAILED STATISTICS:")
    print(f"{'='*60}")
    for key, value in stats.items():
        if key != 'fields_by_option_count':
            print(f"{key}: {value}")

    if stats['fields_by_option_count']:
        print("\nFields grouped by option count:")
        for count, num_fields in sorted(stats['fields_by_option_count'].items()):
            print(f"  {count} options: {num_fields} field(s)")


if __name__ == "__main__":
    print("="*60)
    print("ENUM EXTRACTION TEST")
    print("="*60)

    # Test extraction from schema directory
    extractor = test_schema_directory_extraction()

    if extractor:
        # Test specific features
        test_specific_features()

    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)