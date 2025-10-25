#!/usr/bin/env python3
"""
Generate Google Sheets validator for DOSS migration data

Usage:
    python generate_validator.py <data_model_dir> [options]

Examples:
    # Generate for all tables
    python generate_validator.py Bootloader_v1.0.2_20251025_103051/

    # Generate for specific tables
    python generate_validator.py Bootloader_v1.0.2_20251025_103051/ \\
        --tables "Organizations" "Contacts" "Products"

    # Generate from tables list file
    python generate_validator.py Bootloader_v1.0.2_20251025_103051/ \\
        --tables-file tables_to_include.txt

    # Custom output directory
    python generate_validator.py Bootloader_v1.0.2_20251025_103051/ \\
        --output ./my-validator/
"""

import sys
import os
import argparse
import json
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from schema_parser import DataModelSchemaParser
from js_generator import JavaScriptGenerator
from dependency_analyzer import DependencyAnalyzer
from template_engine import TemplateEngine


def main():
    parser = argparse.ArgumentParser(
        description='Generate Google Sheets validator for DOSS migration data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        'data_model_dir',
        help='Path to extracted DOSS data model directory'
    )

    parser.add_argument(
        '--tables',
        nargs='+',
        help='Specific table names to include (default: all tables)'
    )

    parser.add_argument(
        '--tables-file',
        type=str,
        help='File containing table names (one per line)'
    )

    parser.add_argument(
        '--output',
        type=str,
        help='Output directory (default: data model directory)'
    )

    parser.add_argument(
        '--include-dependencies',
        action='store_true',
        default=True,
        help='Automatically include tables that selected tables look up to (default: True)'
    )

    parser.add_argument(
        '--no-dependencies',
        dest='include_dependencies',
        action='store_false',
        help='Do NOT include lookup dependencies (only specified tables)'
    )

    parser.add_argument(
        '--ms',
        action='store_true',
        help='Include only tables with [MS] tag in description (and their dependencies if --include-dependencies)'
    )

    args = parser.parse_args()

    # Validate data model directory
    data_model_dir = Path(args.data_model_dir)
    if not data_model_dir.exists():
        print(f"ERROR: Data model directory not found: {data_model_dir}")
        sys.exit(1)

    # Determine table filter
    table_filter = None
    if args.ms:
        # Parse all tables first to get descriptions, then filter by [MS] tag
        print("Filtering to tables with [MS] tag...")
        parser = DataModelSchemaParser(data_model_dir)
        all_tables = parser.parse(table_filter=None)
        table_filter = set(
            name for name, table in all_tables.items()
            if '[MS]' in table.description
        )
        print(f"Found {len(table_filter)} tables with [MS] tag")
        if not table_filter:
            print("WARNING: No tables found with [MS] tag")
    elif args.tables:
        table_filter = set(args.tables)
        print(f"Filtering to {len(table_filter)} specified tables")
    elif args.tables_file:
        tables_file = Path(args.tables_file)
        if not tables_file.exists():
            print(f"ERROR: Tables file not found: {tables_file}")
            sys.exit(1)
        with open(tables_file, 'r') as f:
            table_filter = set(line.strip() for line in f if line.strip())
        print(f"Filtering to {len(table_filter)} tables from {tables_file.name}")

    # Determine output directory
    if args.output:
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = data_model_dir

    # Generate validator
    try:
        generate_validator(data_model_dir, output_dir, table_filter, args.include_dependencies)
        print(f"\n✅ Success! Validator generated in {output_dir}")
        print(f"\nNext steps:")
        print(f"  1. Read setup instructions: {output_dir}/google_sheets_setup_instructions.md")
        print(f"  2. Create new Google Sheet")
        print(f"  3. Paste Apps Script code: {output_dir}/google_sheets_validator.gs")
        print(f"  4. Create table tabs as described in instructions")

    except Exception as e:
        print(f"\n❌ Error generating validator: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def expand_with_dependencies(initial_tables: set, dependencies: dict) -> set:
    """
    Expand a set of tables to include all their transitive dependencies

    Args:
        initial_tables: Set of initial table names
        dependencies: Dictionary mapping table -> list of dependencies

    Returns:
        Expanded set including all transitive dependencies
    """
    expanded = set(initial_tables)
    to_process = list(initial_tables)

    while to_process:
        table = to_process.pop()
        deps = dependencies.get(table, [])

        for dep in deps:
            if dep not in expanded:
                expanded.add(dep)
                to_process.append(dep)

    return expanded


def generate_validator(data_model_dir: Path, output_dir: Path, table_filter: set = None, include_dependencies: bool = True):
    """
    Main validator generation logic

    Args:
        data_model_dir: Path to extracted data model
        output_dir: Path to write output files
        table_filter: Optional set of table names to include
        include_dependencies: If True, automatically include tables that selected tables depend on
    """
    print("="*70)
    print("GOOGLE SHEETS VALIDATOR GENERATOR")
    print("="*70)
    print()

    # If table filter is specified and we should include dependencies, expand it first
    if table_filter and include_dependencies:
        print("Expanding table filter to include dependencies...")

        # Parse full schema first to extract dependencies
        temp_parser = DataModelSchemaParser(data_model_dir)
        all_tables = temp_parser.parse(table_filter=None)
        all_dependencies = DependencyAnalyzer.extract_dependencies(all_tables)

        # Expand table filter with transitive dependencies
        expanded_filter = expand_with_dependencies(table_filter, all_dependencies)

        print(f"  Initial tables: {len(table_filter)}")
        print(f"  With dependencies: {len(expanded_filter)}")
        if len(expanded_filter) > len(table_filter):
            added = expanded_filter - table_filter
            print(f"  Added dependencies: {', '.join(sorted(added))}")
        print()

        table_filter = expanded_filter

    # Parse schema
    parser = DataModelSchemaParser(data_model_dir)
    tables = parser.parse(table_filter=table_filter)

    if not tables:
        raise ValueError("No tables found in data model")

    print(f"  ✓ Parsed {len(tables)} tables")
    print(f"  ✓ Total columns: {parser.get_column_count()}")
    print()

    # Extract dependencies
    dependencies = DependencyAnalyzer.extract_dependencies(tables)
    print(f"  ✓ Extracted dependencies for {len(dependencies)} tables")

    # Get organization name from directory
    org_name = extract_org_name(data_model_dir)
    generated_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    print()
    print(f"Organization: {org_name}")
    print(f"Generated: {generated_date}")
    print()

    # Generate JavaScript objects
    print("Generating JavaScript code...")
    schema_js = JavaScriptGenerator.generate_schema_object(tables)
    dependencies_js = JavaScriptGenerator.generate_dependencies_object(dependencies)
    parent_child_js = JavaScriptGenerator.generate_parent_child_object(tables)
    metadata_js = JavaScriptGenerator.generate_metadata_object(
        org_name=org_name,
        generated_date=generated_date,
        table_count=len(tables),
        column_count=parser.get_column_count()
    )
    print(f"  ✓ Generated SCHEMA object ({len(schema_js)} chars)")
    print(f"  ✓ Generated DEPENDENCIES object ({len(dependencies_js)} chars)")
    print(f"  ✓ Generated METADATA object")
    print()

    # Load and render Apps Script template
    print("Rendering Apps Script template...")
    templates_dir = Path(__file__).parent / 'templates'
    engine = TemplateEngine(templates_dir)

    apps_script = engine.render_template('validator_template.gs', {
        'ORG_NAME': org_name,
        'GENERATED_DATE': generated_date,
        'VERSION': '1.0.0',
        'SCHEMA': schema_js,
        'DEPENDENCIES': dependencies_js,
        'PARENT_CHILD': parent_child_js,
        'METADATA': metadata_js
    })

    # Write Apps Script file
    output_file = output_dir / 'google_sheets_validator.gs'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(apps_script)
    print(f"  ✓ Wrote Apps Script: {output_file.name} ({len(apps_script):,} chars)")
    print()

    # Generate setup instructions
    print("Generating setup instructions...")
    instructions = generate_setup_instructions(
        org_name=org_name,
        generated_date=generated_date,
        tables=tables,
        dependencies=dependencies,
        data_model_dir=data_model_dir
    )

    instructions_file = output_dir / 'google_sheets_setup_instructions.md'
    with open(instructions_file, 'w', encoding='utf-8') as f:
        f.write(instructions)
    print(f"  ✓ Wrote instructions: {instructions_file.name}")
    print()

    # Generate schema reference JSON
    print("Generating schema reference...")
    schema_json = generate_schema_reference(tables, dependencies)

    reference_file = output_dir / 'google_sheets_schema_reference.json'
    with open(reference_file, 'w', encoding='utf-8') as f:
        json.dump(schema_json, f, indent=2)
    print(f"  ✓ Wrote schema reference: {reference_file.name}")
    print()

    # Print summary
    print("="*70)
    print("GENERATION SUMMARY")
    print("="*70)
    print(f"Tables: {len(tables)}")
    print(f"Columns: {parser.get_column_count()}")
    print(f"Dependencies: {len(dependencies)}")
    print(f"Apps Script size: {len(apps_script):,} characters")
    print()

    # Print dependency summary
    if dependencies:
        print("Tables with dependencies:")
        for table in sorted(dependencies.keys())[:10]:  # Show first 10
            deps = dependencies[table]
            print(f"  • {table} → {', '.join(deps)}")
        if len(dependencies) > 10:
            print(f"  ... and {len(dependencies) - 10} more")
    print()


def extract_org_name(data_model_dir: Path) -> str:
    """
    Extract organization name from directory name

    Args:
        data_model_dir: Path to data model directory

    Returns:
        Organization name
    """
    dir_name = data_model_dir.name

    # Remove timestamp suffix (e.g., _20251025_103051)
    parts = dir_name.split('_')

    # Find where timestamp starts (8 digits followed by 6 digits)
    for i in range(len(parts) - 1, -1, -1):
        if len(parts[i]) == 8 and parts[i].isdigit():
            # Found date part
            org_parts = parts[:i]
            break
    else:
        # No timestamp found, use full name
        org_parts = parts

    return ' '.join(org_parts).replace('_', ' ')


def generate_setup_instructions(
    org_name: str,
    generated_date: str,
    tables: dict,
    dependencies: dict,
    data_model_dir: Path
) -> str:
    """Generate setup instructions markdown"""

    upload_order = DependencyAnalyzer.topological_sort(dependencies, list(tables.keys()))

    instructions = f"""# Google Sheets Validator - Setup Instructions

**Generated for**: {org_name}
**Generated on**: {generated_date}
**Tables**: {len(tables)}

## Quick Start

### 1. Create Google Sheet

1. Go to [sheets.google.com](https://sheets.google.com)
2. Create a new blank spreadsheet
3. Name it: **DOSS Migration - {org_name}**

### 2. Add Apps Script

1. In the sheet, click **Extensions → Apps Script**
2. Delete any existing code in the editor
3. Open `google_sheets_validator.gs` from this directory
4. Copy the **entire** contents
5. Paste into the Apps Script editor
6. Click **Save** (disk icon in toolbar)
7. Close the Apps Script tab

### 3. Create Table Tabs

Create a new sheet (tab) for each of these {len(tables)} tables:

"""

    # List all tables
    for i, table_name in enumerate(sorted(tables.keys()), 1):
        table = tables[table_name]
        instructions += f"{i}. **{table_name}**"
        if table.parent_table:
            instructions += f" (child of {table.parent_table})"
        instructions += f" - {len(table.columns)} columns\n"

    instructions += f"""

**For each tab:**

1. Right-click tab → **Rename**
2. Enter the exact table name (case-sensitive!)
3. In row 1, add column headers (see Column Headers section below)
4. Optionally, add type hints in row 2 (will be grayed out)
5. Start entering data in row 3

### 4. Create System Tabs

Create two additional tabs for validation output:

- **Validation Errors** - Will be populated by script with error details
- **Upload Order** - Will show dependency-based upload sequence

### 5. Run Validator

1. Refresh the page (Cmd+R / Ctrl+R) or close and reopen
2. You should see a new menu: **🔍 DOSS Migration**
3. Add your migration data to the table tabs
4. Click **🔍 DOSS Migration → Validate All Data**
5. Review errors in the "Validation Errors" tab
6. Fix errors and validate again
7. When validation passes, follow "Upload Order" tab

## Column Headers by Table

Copy these exact column names for each table:

"""

    # List column headers for each table
    for table_name in sorted(tables.keys()):
        table = tables[table_name]
        instructions += f"\n### {table_name}\n\n"
        instructions += "```\n"
        headers = sorted(table.columns.keys())
        instructions += "\t".join(headers)
        instructions += "\n```\n"

    instructions += f"""

## Upload Order

When validation passes, upload tables in this order:

"""

    for i, table_name in enumerate(upload_order, 1):
        deps = dependencies.get(table_name, [])
        instructions += f"{i}. **{table_name}**"
        if deps:
            instructions += f" (depends on: {', '.join(deps)})"
        instructions += "\n"

    instructions += """

## Validation Rules

The validator checks:

- ✅ **Required fields** - Non-empty values in required columns
- ✅ **Enum values** - Values must be in allowed options
- ✅ **Lookup references** - Values must exist in referenced table
- ✅ **Email format** - Valid email address pattern
- ✅ **URL format** - Valid URL with http/https
- ✅ **Number format** - Numeric values only
- ✅ **Schema match** - All required columns present

## Troubleshooting

### Menu doesn't appear

- **Solution 1**: Refresh the page (Cmd+R / Ctrl+R)
- **Solution 2**: Close and reopen the sheet
- **Solution 3**: In Apps Script, click **Run → onOpen**

### "Sheet not found" error

- **Problem**: Tab name doesn't match table name exactly
- **Solution**: Rename tab to match exactly (case-sensitive)
- **Check**: Compare tab name character-by-character with table list above

### Validation takes a long time

- **Cause**: Large dataset (1000+ rows)
- **Solution 1**: Reduce data set size and validate in batches
- **Solution 2**: Validate tables individually (comment out tables in SCHEMA)
- **Note**: Google Apps Script has 6-minute execution timeout

### "Column not found" error

- **Problem**: Column header doesn't match schema
- **Solution**: Copy exact column names from "Column Headers" section above
- **Check**: Look for extra spaces, typos, or wrong capitalization

### Lookup validation fails

- **Problem**: Referenced value doesn't exist in lookup table
- **Solution 1**: Add the missing value to the lookup table first
- **Solution 2**: Check for typos or extra spaces in the value
- **Note**: Lookup validation is case-insensitive

## Tips

- 📋 **Use formulas**: Google Sheets formulas work in data cells
- 🔄 **Version control**: Google Sheets automatically saves version history
- 👥 **Collaboration**: Share the sheet with team members for collaborative editing
- 📥 **Import data**: Use File → Import to load existing CSV files
- 📊 **Filters**: Use Data → Create a filter for easier data management
- 🎨 **Formatting**: Conditional formatting can highlight important rows

## Data Model Source

This validator was generated from:

**Data Model Directory**: `{data_model_dir.name}`

To regenerate with different tables:

```bash
python google_sheets_validator/generate_validator.py \\
    {data_model_dir} \\
    --tables "Table1" "Table2" "Table3"
```

Or create a file `tables_to_include.txt` with table names (one per line):

```bash
python google_sheets_validator/generate_validator.py \\
    {data_model_dir} \\
    --tables-file tables_to_include.txt
```

## Support

For questions or issues:

1. Check the troubleshooting section above
2. Review the PROJECT_PLAN.md in the generator directory
3. Contact DOSS team for assistance

---

**Note**: This validator runs entirely in your browser. No data is sent to external servers during validation.
"""

    return instructions


def generate_schema_reference(tables: dict, dependencies: dict) -> dict:
    """Generate machine-readable schema reference"""

    reference = {
        'tables': {},
        'dependencies': dependencies,
        'metadata': {
            'table_count': len(tables),
            'column_count': sum(len(t.columns) for t in tables.values())
        }
    }

    for table_name, table in tables.items():
        reference['tables'][table_name] = {
            'columns': {},
            'parent_table': table.parent_table
        }

        for col_name, col in table.columns.items():
            col_data = {
                'type': col.field_type,
                'required': col.required,
                'description': col.description
            }

            if col.lookup_table:
                col_data['lookup_table'] = col.lookup_table
                col_data['lookup_column'] = col.lookup_column

            if col.enum_options:
                col_data['enum_options'] = col.enum_options

            reference['tables'][table_name]['columns'][col_name] = col_data

    return reference


if __name__ == '__main__':
    main()
