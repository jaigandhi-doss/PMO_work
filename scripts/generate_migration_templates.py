#!/usr/bin/env python3
"""
Generate migration template CSVs from extracted data model folders.

Creates a 'migration' folder containing CSV templates for each table,
with headers and a type hint row to guide data entry.
"""

import os
import sys
import csv
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
import re


def find_reference_csv(data_model_dir: Path) -> Optional[Path]:
    """Find the tables and fields reference CSV in the data model directory."""
    # Look for CSV files with expected naming patterns
    patterns = [
        '*_tables_and_fields.csv',
        '*_complete_tables_and_fields.csv',
        'tables_and_fields.csv'
    ]

    for pattern in patterns:
        csv_files = list(data_model_dir.glob(pattern))
        if csv_files:
            return csv_files[0]

    # If no pattern matches, look for any CSV with the right columns
    for csv_file in data_model_dir.glob('*.csv'):
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                headers = reader.fieldnames
                # Check for expected columns
                if headers and 'Table Name' in headers and 'Field Name' in headers:
                    return csv_file
        except Exception:
            continue

    return None


def find_enum_analysis(data_model_dir: Path) -> Optional[Path]:
    """Find the enum analysis CSV file if it exists."""
    candidates = [
        data_model_dir / 'enum_analysis',
        data_model_dir / 'data_model' / 'enum_analysis'
    ]

    for enum_dir in candidates:
        if enum_dir.exists():
            enum_csv = enum_dir / 'enum_fields.csv'
            if enum_csv.exists():
                return enum_csv
    return None


def load_enum_data(enum_csv_path: Path) -> Dict[str, Dict[str, str]]:
    """Load enum data from the enum analysis CSV."""
    enum_data = {}
    try:
        with open(enum_csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                table_name = row.get('Table Name', '')
                field_name = row.get('Column Name', '')
                allowed_values = row.get('Options', '')

                if table_name and field_name and allowed_values:
                    if table_name not in enum_data:
                        enum_data[table_name] = {}
                    # Format as set notation for clarity
                    enum_data[table_name][field_name] = allowed_values
    except Exception as e:
        print(f"Warning: Could not load enum data: {e}")

    return enum_data


def load_schema_metadata(data_model_dir: Path) -> Dict[str, Dict[str, Dict[str, Any]]]:
    """
    Load schema metadata from JSON files to get column properties like indexAutogenerate.

    Returns:
        Dict mapping table_name -> field_name -> metadata
    """
    schema_metadata = {}

    # Look for schemas directory
    schema_dirs = list(data_model_dir.glob("*_schemas"))
    if not schema_dirs:
        schema_dirs = list(data_model_dir.glob("schemas"))
    if not schema_dirs:
        schema_dirs = [data_model_dir / 'data_model' / 'schemas']
        schema_dirs = [path for path in schema_dirs if path.exists()]

    if not schema_dirs:
        return schema_metadata

    schema_dir = schema_dirs[0]

    try:
        for schema_file in schema_dir.glob("table_*.json"):
            with open(schema_file, 'r', encoding='utf-8') as f:
                schema = json.load(f)
                table_name = schema.get('tableName', '')

                if not table_name:
                    continue

                if table_name not in schema_metadata:
                    schema_metadata[table_name] = {}

                # Extract column metadata
                for col in schema.get('columns', []):
                    col_name = col.get('columnName', '')
                    if col_name:
                        schema_metadata[table_name][col_name] = {
                            'indexAutogenerate': col.get('indexAutogenerate', False),
                            'type': col.get('type', ''),
                            'isReadOnly': col.get('isReadOnly', False),
                            'isNullable': col.get('isNullable', True)
                        }
    except Exception as e:
        print(f"Warning: Could not load schema metadata: {e}")

    return schema_metadata


def parse_reference_csv(csv_path: Path) -> Dict[str, List[Dict[str, Any]]]:
    """Parse the reference CSV and organize fields by table."""
    tables = {}

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            table_name = row.get('Table Name', '').strip()
            if not table_name:
                continue

            if table_name not in tables:
                tables[table_name] = []

            field_info = {
                'field_name': row.get('Field Name', '').strip(),
                'field_type': row.get('Field Type', '').strip(),
                'lookup_field': row.get('Field Looks Up to Field (Name)', '').strip(),
                'lookup_table': row.get('Field Looks Up to Table (Name)', '').strip()
            }

            # Only add if field has a name
            if field_info['field_name']:
                tables[table_name].append(field_info)

    return tables


def generate_type_hint(field_info: Dict[str, Any], enum_data: Dict[str, Dict[str, str]], table_name: str, is_required: bool = False) -> str:
    """Generate the type hint for a field based on its type and metadata."""
    field_name = field_info['field_name']
    field_type = field_info['field_type'].upper() if field_info['field_type'] else ''

    # Check for ID field
    if field_type == 'ID' or field_name.lower() == 'id':
        return 'DOSS ID - delete before upload'

    # Build the base type hint
    base_hint = None

    # Check for LOOKUP
    if 'LOOKUP' in field_type:
        if field_info['lookup_table'] and field_info['lookup_field']:
            base_hint = f"LOOKUP TO: {field_info['lookup_field']} ON {field_info['lookup_table']}"
        else:
            base_hint = 'LOOKUP (reference table unknown)'

    # Check for ENUM
    elif field_type == 'ENUM' or field_type == 'SELECT':
        # First check enum_data
        if table_name in enum_data and field_name in enum_data[table_name]:
            allowed_values = enum_data[table_name][field_name]
            base_hint = f"ENUM: {{{allowed_values}}}"
        else:
            base_hint = 'ENUM (options not found)'

    # Check for array types
    elif field_type.startswith('ARRAY'):
        inner_type = field_type.replace('ARRAY<', '').replace('>', '').strip()
        if inner_type:
            base_hint = f"ARRAY of {inner_type}"
        else:
            base_hint = 'ARRAY/LIST'

    # Common field types with hints
    else:
        type_hints = {
            'STRING': 'TEXT',
            'TEXT': 'TEXT',
            'NUMBER': 'NUMBER',
            'INTEGER': 'INTEGER',
            'FLOAT': 'DECIMAL',
            'BOOLEAN': 'TRUE/FALSE',
            'BOOL': 'TRUE/FALSE',
            'DATE': 'DATE (YYYY-MM-DD)',
            'DATETIME': 'DATETIME (YYYY-MM-DD HH:MM:SS)',
            'TIMESTAMP': 'TIMESTAMP',
            'EMAIL': 'EMAIL',
            'URL': 'URL',
            'PHONE': 'PHONE',
            'CURRENCY': 'CURRENCY',
            'PERCENTAGE': 'PERCENTAGE',
            'JSON': 'JSON',
            'ARRAY': 'ARRAY/LIST'
        }
        base_hint = type_hints.get(field_type, field_type if field_type else 'TEXT')

    # Prepend REQUIRED if the field is required
    if is_required:
        return f"REQUIRED - {base_hint}"
    else:
        return base_hint


def sanitize_filename(name: str) -> str:
    """Sanitize table name for use as filename."""
    # Replace problematic characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    # Limit length
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    return sanitized


def get_existing_migration_tables(data_model_dir: Path) -> set:
    """
    Get the set of table names that already have files in the migration/ directory.

    Args:
        data_model_dir: The data model directory to check

    Returns:
        Set of table names (without .csv extension)
    """
    migration_dir = data_model_dir / 'migration'
    existing_tables = set()

    if migration_dir.exists() and migration_dir.is_dir():
        for csv_file in migration_dir.glob('*.csv'):
            # Remove .csv extension to get table name
            table_name = csv_file.stem
            existing_tables.add(table_name)

    return existing_tables


def create_migration_templates(data_model_dir: Path, output_dir: Optional[Path] = None,
                               specific_tables: Optional[List[str]] = None, debug: bool = False):
    """Create migration template CSVs from data model directory."""

    # Find reference CSV
    reference_csv = find_reference_csv(data_model_dir)
    if not reference_csv:
        print(f"Error: Could not find reference CSV in {data_model_dir}")
        sys.exit(1)

    print(f"Found reference CSV: {reference_csv.name}")

    # Load enum data if available
    enum_csv = find_enum_analysis(data_model_dir)
    enum_data = {}
    if enum_csv:
        print(f"Found enum analysis: {enum_csv.name}")
        enum_data = load_enum_data(enum_csv)

    # Load schema metadata to identify auto-generated columns
    schema_metadata = load_schema_metadata(data_model_dir)
    if schema_metadata:
        print(f"Loaded schema metadata for {len(schema_metadata)} tables")

    # Parse reference CSV
    tables = parse_reference_csv(reference_csv)
    print(f"Found {len(tables)} tables in data model")

    # Filter out auto-generated columns, formula columns, and ID fields from each table
    autogen_count = 0
    formula_count = 0
    id_field_count = 0
    for table_name, fields in tables.items():
        original_count = len(fields)
        # Filter out fields with indexAutogenerate=true, type=FORMULA, or type=ID
        filtered_fields = []
        for f in fields:
            # Check if field is FORMULA (from CSV field_type)
            if f['field_type'].upper() == 'FORMULA':
                formula_count += 1
                continue

            # Check if field is an ID field (DOSS autogenerated)
            field_type_upper = f['field_type'].upper() if f['field_type'] else ''
            field_name_lower = f['field_name'].lower() if f['field_name'] else ''
            if field_type_upper == 'ID' or field_name_lower == 'id':
                id_field_count += 1
                continue

            # Check if field is auto-generated (from schema metadata)
            if table_name in schema_metadata:
                field_meta = schema_metadata[table_name].get(f['field_name'], {})
                if field_meta.get('indexAutogenerate', False):
                    autogen_count += 1
                    continue

            filtered_fields.append(f)
        fields[:] = filtered_fields

    if autogen_count > 0:
        print(f"Excluded {autogen_count} auto-generated ID fields from templates")
    if id_field_count > 0:
        print(f"Excluded {id_field_count} DOSS ID fields from templates")
    if formula_count > 0:
        print(f"Excluded {formula_count} FORMULA fields from templates")

    if debug:
        print("\nDebug: Tables found:")
        for table_name, fields in tables.items():
            field_count = len([f for f in fields if f['field_name']])
            print(f"  - {table_name}: {field_count} fields")

    # Check for existing migration files (only when generating all tables)
    existing_migration_tables = set()
    if specific_tables is None:
        existing_migration_tables = get_existing_migration_tables(data_model_dir)
        if existing_migration_tables:
            print(f"\nFound {len(existing_migration_tables)} existing tables in migration/ directory")
            print("These tables will be skipped:")
            for table_name in sorted(existing_migration_tables):
                print(f"  - {table_name}")

    # Filter tables based on specific_tables argument
    if specific_tables:
        # Only process requested tables
        requested_tables = set(specific_tables)
        tables = {name: fields for name, fields in tables.items() if name in requested_tables}

        # Warn about tables not found
        found_tables = set(tables.keys())
        not_found = requested_tables - found_tables
        if not_found:
            print(f"\nWarning: The following requested tables were not found in the data model:")
            for table_name in sorted(not_found):
                print(f"  - {table_name}")

        print(f"\nGenerating templates for {len(tables)} requested table(s)")
    else:
        print(f"\nGenerating templates for all tables")

    # Create output directory
    if output_dir is None:
        output_dir = data_model_dir / 'migration'

    output_dir.mkdir(exist_ok=True)
    print(f"\nCreating migration templates in: {output_dir}")

    # Generate template CSV for each table
    created_files = []
    skipped_tables = []

    for table_name, fields in tables.items():
        # Skip if table already exists in migration/ (only when not specifying specific tables)
        if specific_tables is None and sanitize_filename(table_name) in existing_migration_tables:
            skipped_tables.append((table_name, "Already exists in migration/ directory"))
            continue
        if not fields:
            skipped_tables.append((table_name, "No fields found"))
            continue

        # Get field names for headers
        field_names = [field['field_name'] for field in fields if field['field_name']]

        if not field_names:
            skipped_tables.append((table_name, "All fields have empty names"))
            continue

        # Create CSV filename
        safe_name = sanitize_filename(table_name)
        csv_filename = output_dir / f"{safe_name}.csv"

        # Write CSV with headers and type hint row
        try:
            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)

                # Write headers - add marker column at the end
                headers_with_marker = field_names + ['TYPE_HINT_DELETE_BEFORE_UPLOAD']
                writer.writerow(headers_with_marker)

                # Write type hint row
                type_hints = []
                for field in fields:
                    if field['field_name']:
                        # Determine if field is required from schema metadata
                        is_required = False
                        if table_name in schema_metadata:
                            field_meta = schema_metadata[table_name].get(field['field_name'], {})
                            is_nullable = field_meta.get('isNullable', True)
                            is_required = not is_nullable

                        hint = generate_type_hint(field, enum_data, table_name, is_required)
                        type_hints.append(hint)

                # Add marker value at the end of type hint row
                type_hints.append('TYPE HINT ROW, DELETE BEFORE UPLOADING')
                writer.writerow(type_hints)

                # Optionally add a blank row for actual data entry
                writer.writerow([''] * len(headers_with_marker))

            created_files.append((table_name, csv_filename.name))
        except Exception as e:
            skipped_tables.append((table_name, f"Error writing file: {e}"))

    # Create summary file in the data model directory (not in migration/)
    summary_file = data_model_dir / 'TEMPLATE_GUIDE.md'
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("# Migration Template Guide\n\n")
        f.write("The migration/ subdirectory contains CSV templates for data migration.\n\n")
        f.write("## How to Use\n\n")
        f.write("1. Each CSV file corresponds to a table in the data model\n")
        f.write("2. The first row contains the field names (column headers)\n")
        f.write("3. The second row contains type hints:\n")
        f.write("   - `DOSS ID - delete before upload`: System-generated ID, remove this column\n")
        f.write("   - `LOOKUP TO: field ON table`: Reference to another table's field\n")
        f.write("   - `ENUM: {option1, option2, ...}`: Must be one of the listed values\n")
        f.write("   - Other types: Follow the format indicated (TEXT, NUMBER, DATE, etc.)\n")
        f.write("4. Add your data starting from row 3\n")
        f.write("5. Move populated files to the migration/ directory when ready\n\n")
        f.write("## Important Notes\n\n")
        f.write("- Auto-generated ID columns (like 'Contact ID', 'Order ID') are automatically excluded from templates\n")
        f.write("- These fields use indexAutogenerate and are created by DOSS during upload\n")
        f.write("- Ensure LOOKUP values exist in referenced tables\n")
        f.write("- ENUM values must match exactly (case-sensitive)\n")
        f.write("- Upload tables in dependency order (referenced tables first)\n")
        f.write("- Files moved to migration/ directory will be skipped on subsequent template generation\n\n")
        f.write("## Tables in this Migration\n\n")
        for table_name, filename in sorted(created_files):
            f.write(f"- **{table_name}**: `{filename}`\n")

    print(f"\n✅ Created {len(created_files)} template CSV files")

    if skipped_tables:
        print(f"\n⚠️  Skipped {len(skipped_tables)} tables:")
        for table_name, reason in skipped_tables:
            print(f"   - {table_name}: {reason}")

    print(f"\n📄 Template guide saved to: {summary_file.relative_to(data_model_dir.parent)}")
    print("\nMigration templates ready for data entry!")


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_migration_templates.py <data_model_directory> [table_names...] [--debug]")
        print("\nExamples:")
        print("  # Generate templates for all tables")
        print("  python generate_migration_templates.py output/MyOrg_Complete_Data_Model_20250101_120000")
        print()
        print("  # Generate templates for specific tables only")
        print("  python generate_migration_templates.py output/MyOrg_Complete_Data_Model_20250101_120000 Contacts Products Orders")
        print()
        print("  # With debug output")
        print("  python generate_migration_templates.py output/MyOrg_Complete_Data_Model_20250101_120000 --debug")
        print("\nNote: When generating all tables, existing tables in migration/ directory will be skipped.")
        print("This will create a 'migration' folder with CSV templates for each table.")
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])

    if not data_model_dir.exists():
        print(f"Error: Directory '{data_model_dir}' does not exist")
        sys.exit(1)

    output_dir = None
    debug = False
    table_names = []

    # Parse additional arguments
    for arg in sys.argv[2:]:
        if arg == '--debug':
            debug = True
        elif arg.startswith('-'):
            # Unknown flag, ignore or warn
            print(f"Warning: Unknown flag '{arg}', ignoring")
        else:
            # Treat as table name
            table_names.append(arg)

    # If table_names is empty, pass None to indicate "all tables"
    specific_tables = table_names if table_names else None

    create_migration_templates(data_model_dir, output_dir, specific_tables, debug)


if __name__ == "__main__":
    main()