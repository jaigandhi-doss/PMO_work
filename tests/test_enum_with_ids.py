#!/usr/bin/env python3
"""
Test script to verify enum extraction with IDs works correctly
"""

import sys
import os
import json
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_model import DataModel, Table, Column
from enum_extractor import EnumExtractor
from schema_parser import SchemaParser


def test_enum_extraction_with_complete_model():
    """Test extracting enums from complete data model with IDs."""

    print("="*60)
    print("TESTING ENUM EXTRACTION WITH IDS")
    print("="*60)

    # Load complete data model
    model_file = "output/Bootloader_Complete_Data_Model_20250919_092318/complete_data_model.json"

    if not Path(model_file).exists():
        print(f"Complete data model not found: {model_file}")
        return

    # Create DataModel from JSON
    print(f"\nLoading data model from: {model_file}")
    with open(model_file, 'r') as f:
        model_data = json.load(f)

    # Create DataModel object
    data_model = DataModel(
        organization_id=model_data.get('organization_id', ''),
        organization_name=model_data.get('organization_name', '')
    )

    # Load tables and columns
    for table_id, table_data in model_data.get('tables', {}).items():
        table = Table(
            id=table_id,
            name=table_data.get('name', '')
        )

        # Load columns
        for col_data in table_data.get('columns', []):
            column = Column(
                id=col_data.get('id', ''),
                name=col_data.get('name', ''),
                type=col_data.get('type', 'TEXT'),
                enum_options=col_data.get('enum_options', [])
            )
            table.columns.append(column)

        data_model.add_table(table)

    print(f"Loaded {len(data_model.tables)} tables")

    # Now we need to merge with schema files to get enum options
    schemas_dir = Path("output/Bootloader_Complete_Data_Model_20250919_092318/schemas")

    if schemas_dir.exists():
        print(f"\nMerging with schema files from: {schemas_dir}")
        schema_count = 0

        for schema_file in schemas_dir.glob("*.json"):
            # Extract table ID from filename
            filename = schema_file.stem
            if '_' in filename:
                parts = filename.split('_')
                table_id = parts[-1]  # Last part is the table ID

                # Load schema
                with open(schema_file, 'r') as f:
                    schema = json.load(f)

                # Get table from model
                table = data_model.get_table(table_id)
                if table:
                    # Parse and merge schema
                    parser = SchemaParser()
                    updated_table = parser.merge_table_with_schema(table, schema)
                    schema_count += 1

        print(f"Merged {schema_count} schemas")

    # Extract enums
    print("\nExtracting enum fields...")
    extractor = EnumExtractor(data_model)
    enum_fields = extractor.extract_from_data_model(data_model)

    # Print results
    print(f"\nFound {len(enum_fields)} enum fields")

    # Show sample with IDs
    print("\n" + "="*60)
    print("SAMPLE ENUM FIELDS WITH IDS:")
    print("="*60)

    for field in enum_fields[:5]:
        print(f"\nTable: {field.table_name}")
        print(f"  Table ID: {field.table_id}")
        print(f"Column: {field.column_name}")
        print(f"  Column ID: {field.column_id}")
        print(f"Options ({field.option_count}): {', '.join(field.options[:5])}")
        if field.option_count > 5:
            print(f"    ... and {field.option_count - 5} more")

    # Export with IDs
    output_dir = Path("output/enum_analysis_with_ids")
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_file = output_dir / "enum_fields_with_ids.csv"
    json_file = output_dir / "enum_fields_with_ids.json"

    extractor.export_to_csv(str(csv_file))
    extractor.export_to_json(str(json_file))

    print("\n" + "="*60)
    print("EXPORT COMPLETE:")
    print("="*60)
    print(f"CSV exported to: {csv_file}")
    print(f"JSON exported to: {json_file}")

    # Verify IDs are present in CSV
    print("\nVerifying IDs in CSV...")
    with open(csv_file, 'r') as f:
        lines = f.readlines()
        header = lines[0]
        print(f"CSV Header: {header.strip()}")

        if len(lines) > 1:
            first_row = lines[1]
            fields = first_row.split(',')
            if fields[0].strip() and fields[2].strip():  # Table ID and Column ID
                print("✅ IDs are present in CSV!")
                print(f"Sample row: {first_row.strip()}")
            else:
                print("❌ IDs are missing in CSV")
                print(f"Sample row: {first_row.strip()}")

    return extractor


if __name__ == "__main__":
    test_enum_extraction_with_complete_model()