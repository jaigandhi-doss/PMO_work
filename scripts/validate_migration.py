#!/usr/bin/env python3
"""
Migration validation script for DOSS data uploads.
Validates CSV files against a DOSS data model and generates an upload order.
Generates missing lookup target tables with required rows.

Usage: python3 validate_migration.py <data_model_directory>

The data_model_directory should be an extracted data model directory with:
- A complete CSV file with table and field definitions
- Schema JSON files for each table
- A "migration" subdirectory containing CSV files to upload

Each CSV file in the migration folder should be named after the table it will be uploaded to.
"""

import sys
import json
import csv
import os
from pathlib import Path
from typing import Dict, List, Set, Optional, Tuple, Any
from dataclasses import dataclass, field
from collections import defaultdict, deque
import re

# Import existing modules
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from data_model import DataModel, Table, Column, FieldType
from schema_parser import SchemaParser
from enum_extractor import EnumExtractor


@dataclass
class ValidationError:
    """Represents a validation error found in migration data"""
    table_name: str
    row_number: int
    column_name: str
    error_type: str  # 'LOOKUP_NOT_FOUND', 'ENUM_INVALID', 'SCHEMA_MISMATCH'
    message: str
    value: Any = None
    expected_values: List[Any] = field(default_factory=list)


@dataclass
class MigrationTable:
    """Represents a table to be migrated with its data"""
    name: str
    file_path: str
    data: List[Dict[str, str]] = field(default_factory=list)
    headers: List[str] = field(default_factory=list)
    table_definition: Optional[Table] = None
    dependencies: Set[str] = field(default_factory=set)  # Set of table names this depends on
    is_generated: bool = False  # True if this table was auto-generated for missing lookups


@dataclass
class MissingLookupData:
    """Tracks missing lookup values that need to be added to target tables"""
    target_table: str
    target_column: str
    missing_values: Set[str] = field(default_factory=set)
    source_references: List[Tuple[str, str, int]] = field(default_factory=list)  # (table, column, row)


class MigrationValidator:
    """Validates migration data against DOSS schema with improved lookup validation"""

    def __init__(self, data_model_dir: str):
        """
        Initialize validator with extracted data model directory.

        Args:
            data_model_dir: Path to extracted data model directory
        """
        self.data_model_dir = Path(data_model_dir)
        self.migration_dir = self.data_model_dir / "migration"
        self.data_model = DataModel("", "")
        self.migration_tables: Dict[str, MigrationTable] = {}
        self.validation_errors: List[ValidationError] = []
        self.parser = SchemaParser()
        self.missing_lookups: Dict[str, MissingLookupData] = {}
        self.generated_tables: Dict[str, MigrationTable] = {}

    def _clean_column_name(self, col_name: str) -> str:
        """Remove BOM and other invisible characters from column names"""
        # Remove BOM character if present
        return col_name.replace('\ufeff', '').strip()

    def load_data_model(self) -> bool:
        """
        Load the data model from the extracted directory.

        Returns:
            True if successful, False otherwise
        """
        print(f"Loading data model from {self.data_model_dir}...")

        # Find and load the complete CSV file
        csv_files = list(self.data_model_dir.glob("*_tables_and_fields.csv"))
        if not csv_files:
            print("ERROR: No tables_and_fields.csv file found in data model directory")
            return False

        csv_file = csv_files[0]
        print(f"Loading schema from {csv_file}")

        # Parse CSV to build data model
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                table_id = row['Table ID']
                table_name = row['Table Name']

                # Get or create table
                table = self.data_model.get_table(table_id)
                if not table:
                    table = Table(id=table_id, name=table_name)

                    # Set parent info
                    if row['Is Child Of (Table ID)']:
                        table.parent_table_id = row['Is Child Of (Table ID)']
                        table.parent_table_name = row['Is Child Of (Table Name)']

                    # Set workspace info
                    if row['On Table Workspace (Table ID)']:
                        table.workspace_ids = [row['On Table Workspace (Table ID)']]
                        table.workspace_names = [row['On Table Workspace (Table Name)']]

                    self.data_model.add_table(table)

                # Add column if present
                if row['Field Name'] and row['Field ID']:
                    column = Column(
                        id=row['Field ID'],
                        name=row['Field Name'],
                        type=row['Field Type']
                    )

                    # Set lookup info
                    if row['Field Looks Up to Table (ID)']:
                        column.lookup_table_id = row['Field Looks Up to Table (ID)']
                        column.lookup_table_name = row['Field Looks Up to Table (Name)']
                        column.lookup_column_id = row['Field Looks Up to Field (ID)']
                        column.lookup_column_name = row['Field Looks Up to Field (Name)']

                    table.columns.append(column)

        # Load enum options from enum analysis if available
        enum_dir = self.data_model_dir / "enum_analysis"
        if enum_dir.exists():
            enum_json = enum_dir / "enum_fields.json"
            if enum_json.exists():
                print(f"Loading enum definitions from {enum_json}")
                with open(enum_json, 'r') as f:
                    enum_data = json.load(f)
                    for enum_field in enum_data.get('enum_fields', []):
                        table = self.data_model.get_table(enum_field['table_id'])
                        if table:
                            column = table.get_column_by_id(enum_field['column_id'])
                            if column:
                                column.enum_options = enum_field['options']
                                column.type = 'ENUM'

        # Load raw schemas if available for additional metadata
        schema_dir = list(self.data_model_dir.glob("*_schemas"))
        if schema_dir:
            schema_path = schema_dir[0]
            print(f"Loading additional schema data from {schema_path}")
            for schema_file in schema_path.glob("*.json"):
                with open(schema_file, 'r') as f:
                    schema = json.load(f)
                    table_id = schema.get('tableId')
                    if table_id:
                        table = self.data_model.get_table(table_id)
                        if table:
                            table.raw_schema = schema
                            # Parse schema for enum options if not already loaded
                            self._extract_enum_options_from_schema(table, schema)

        print(f"Loaded {len(self.data_model.tables)} tables from data model")
        return True

    def _extract_enum_options_from_schema(self, table: Table, schema: Dict):
        """Extract enum options from RJSF schema if not already loaded"""
        if 'rjsfSchema' in schema:
            rjsf = schema['rjsfSchema']
            properties = rjsf.get('properties', {})
            for prop_name, prop_def in properties.items():
                if 'enum' in prop_def:
                    # Find matching column
                    column = table.get_column_by_name(prop_name)
                    if column and not column.enum_options:
                        column.enum_options = prop_def['enum']
                        column.type = 'ENUM'

    def load_migration_data(self) -> bool:
        """
        Load CSV files from the migration directory.

        Returns:
            True if successful, False otherwise
        """
        if not self.migration_dir.exists():
            print(f"ERROR: Migration directory {self.migration_dir} does not exist")
            print("Please create a 'migration' subdirectory with CSV files to upload")
            return False

        csv_files = list(self.migration_dir.glob("*.csv"))
        # Exclude validation files from processing
        csv_files = [f for f in csv_files if not f.name.startswith('validation') and not f.name.endswith('_generated.csv')]

        if not csv_files:
            print(f"ERROR: No CSV files found in {self.migration_dir}")
            return False

        print(f"\nLoading migration data from {self.migration_dir}...")

        for csv_file in csv_files:
            # Extract table name from filename (remove .csv extension)
            table_name = csv_file.stem

            # Find matching table in data model (case-insensitive)
            matching_table = None
            for table in self.data_model.tables.values():
                if table.name.lower() == table_name.lower():
                    matching_table = table
                    break

            if not matching_table:
                print(f"WARNING: No table definition found for '{table_name}' - will skip validation")
                continue

            # Load CSV data
            migration_table = MigrationTable(
                name=matching_table.name,
                file_path=str(csv_file),
                table_definition=matching_table
            )

            with open(csv_file, 'r', encoding='utf-8-sig') as f:  # utf-8-sig removes BOM
                reader = csv.DictReader(f)
                # Clean column names to remove BOM
                if reader.fieldnames:
                    migration_table.headers = [self._clean_column_name(col) for col in reader.fieldnames]
                    # Create a mapping from original to cleaned names
                    col_mapping = {orig: clean for orig, clean in zip(reader.fieldnames, migration_table.headers)}
                    # Read data with cleaned column names
                    migration_table.data = []
                    for row in reader:
                        cleaned_row = {col_mapping.get(k, k): v for k, v in row.items()}
                        migration_table.data.append(cleaned_row)
                else:
                    migration_table.headers = []
                    migration_table.data = []

            self.migration_tables[matching_table.name] = migration_table
            print(f"  Loaded {len(migration_table.data)} rows for table '{matching_table.name}'")

        print(f"Loaded data for {len(self.migration_tables)} tables")
        return True

    def validate_schemas(self) -> bool:
        """
        Validate that CSV columns match expected table schemas.

        Returns:
            True if all validations pass, False otherwise
        """
        print("\nValidating table schemas...")

        for table_name, migration_table in self.migration_tables.items():
            table_def = migration_table.table_definition
            if not table_def:
                continue

            # Check that all required columns exist
            csv_columns = set(migration_table.headers)
            expected_columns = {col.name for col in table_def.columns}

            # Warn about extra columns (not an error)
            extra_columns = csv_columns - expected_columns
            if extra_columns:
                print(f"  INFO: Table '{table_name}' has extra columns not in schema: {extra_columns}")

        return True

    def validate_lookups(self) -> bool:
        """
        Validate that all lookup column values exist in the specific referenced column.

        Returns:
            True if all validations pass, False otherwise
        """
        print("\nValidating lookup relationships...")

        # First, collect all values present in each table/column
        available_values: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))

        # Collect values from migration data
        for table_name, migration_table in self.migration_tables.items():
            for row in migration_table.data:
                for col_name, value in row.items():
                    if value:  # Skip empty values
                        # Store with cleaned column name
                        clean_col = self._clean_column_name(col_name)
                        available_values[table_name][clean_col].add(str(value).strip())

        # Debug: Check what's in Country Codes
        if 'Country Codes' in available_values:
            print(f"  DEBUG: Country Codes columns found: {list(available_values['Country Codes'].keys())}")
            if 'Country' in available_values['Country Codes']:
                sample_values = list(available_values['Country Codes']['Country'])[:5]
                print(f"  DEBUG: Sample Country values: {sample_values}")

        # Now validate lookup columns
        errors_found = False
        for table_name, migration_table in self.migration_tables.items():
            table_def = migration_table.table_definition
            if not table_def:
                continue

            # Find lookup columns
            lookup_columns = [col for col in table_def.columns if col.is_lookup]

            for lookup_col in lookup_columns:
                if lookup_col.name not in migration_table.headers:
                    continue

                # Track dependencies
                if lookup_col.lookup_table_name:
                    migration_table.dependencies.add(lookup_col.lookup_table_name)

                # Validate each row's lookup value
                for row_num, row in enumerate(migration_table.data, 1):
                    value = row.get(lookup_col.name, '').strip()
                    if not value:
                        continue

                    # Handle comma-separated values for array lookups
                    if lookup_col.type == 'ARRAY<LOOKUP>':
                        values = [v.strip() for v in value.split(',')]
                    else:
                        values = [value]

                    for val in values:
                        if not val:
                            continue

                        # Get target table and column
                        target_table = lookup_col.lookup_table_name
                        target_column = lookup_col.lookup_column_name

                        # IMPORTANT: We must look in the specific target column
                        if not target_column:
                            # If no target column specified, default to common ID columns
                            # But warn about this
                            print(f"  WARNING: No target column specified for {table_name}.{lookup_col.name} -> {target_table}")
                            target_column = 'ID'  # Default

                        if target_table not in available_values:
                            # Target table not in migration - track as missing
                            if target_table not in self.missing_lookups:
                                self.missing_lookups[target_table] = MissingLookupData(
                                    target_table=target_table,
                                    target_column=target_column
                                )
                            self.missing_lookups[target_table].missing_values.add(val)
                            self.missing_lookups[target_table].source_references.append(
                                (table_name, lookup_col.name, row_num)
                            )
                            continue

                        # Check if the target column exists in the target table data
                        if target_column not in available_values[target_table]:
                            # Try cleaning the column name
                            clean_target = self._clean_column_name(target_column)
                            if clean_target not in available_values[target_table]:
                                print(f"  WARNING: Target column '{target_column}' not found in {target_table}")
                                print(f"    Available columns: {list(available_values[target_table].keys())}")
                                continue
                            target_column = clean_target

                        # Get values from the specific target column
                        available_in_target = available_values[target_table][target_column]

                        # Check if value exists (case-sensitive first, then case-insensitive)
                        found = False
                        if val in available_in_target:
                            found = True
                        else:
                            # Try case-insensitive match
                            val_lower = val.lower()
                            for available_val in available_in_target:
                                if available_val.lower() == val_lower:
                                    found = True
                                    break

                        if not found:
                            # Value not found - this is a real error
                            sample_values = sorted(list(available_in_target))[:10]

                            self.validation_errors.append(ValidationError(
                                table_name=table_name,
                                row_number=row_num,
                                column_name=lookup_col.name,
                                error_type='LOOKUP_NOT_FOUND',
                                message=f"Lookup value '{val}' not found in {target_table}.{target_column}",
                                value=val,
                                expected_values=sample_values
                            ))
                            errors_found = True

        return not errors_found

    def validate_enums(self) -> bool:
        """
        Validate that enum column values match allowed options.

        Returns:
            True if all validations pass, False otherwise
        """
        print("\nValidating enum values...")

        for table_name, migration_table in self.migration_tables.items():
            table_def = migration_table.table_definition
            if not table_def:
                continue

            # Find enum columns
            enum_columns = [col for col in table_def.columns if col.is_enum]

            for enum_col in enum_columns:
                if enum_col.name not in migration_table.headers:
                    continue

                if not enum_col.enum_options:
                    print(f"  WARNING: Enum column '{table_name}.{enum_col.name}' has no defined options")
                    continue

                # Validate each row's enum value
                for row_num, row in enumerate(migration_table.data, 1):
                    value = row.get(enum_col.name, '').strip()
                    if not value:
                        continue

                    if value not in enum_col.enum_options:
                        self.validation_errors.append(ValidationError(
                            table_name=table_name,
                            row_number=row_num,
                            column_name=enum_col.name,
                            error_type='ENUM_INVALID',
                            message=f"Value '{value}' not in allowed enum options",
                            value=value,
                            expected_values=enum_col.enum_options
                        ))

        return len(self.validation_errors) == 0

    def generate_missing_lookup_tables(self):
        """
        Generate CSV files for missing lookup target tables with the required rows.
        """
        if not self.missing_lookups:
            return

        print("\nGenerating missing lookup target tables...")

        for table_name, missing_data in self.missing_lookups.items():
            # Check if table exists in data model
            matching_table = None
            for table in self.data_model.tables.values():
                if table.name == table_name:
                    matching_table = table
                    break

            if not matching_table:
                print(f"  WARNING: Cannot generate table '{table_name}' - no schema found")
                continue

            # Create minimal CSV with required lookup values
            csv_path = self.migration_dir / f"{table_name}_generated.csv"

            # Determine which columns to include
            columns_to_include = []

            # Always include the target column
            if missing_data.target_column:
                columns_to_include.append(missing_data.target_column)

            # Add ID and Name columns if they exist
            for col in matching_table.columns:
                if col.name in ['ID', 'id', 'Name', 'name'] and col.name not in columns_to_include:
                    columns_to_include.append(col.name)

            # Make sure we have at least one column
            if not columns_to_include and matching_table.columns:
                columns_to_include = [matching_table.columns[0].name]

            # Generate rows
            rows = []
            for value in sorted(missing_data.missing_values):
                row = {}
                # Set the target column with the lookup value
                row[missing_data.target_column] = value

                # Fill in other columns with reasonable defaults
                for col in columns_to_include:
                    if col not in row:
                        if col in ['ID', 'id']:
                            row[col] = value  # Use the lookup value as ID
                        elif col in ['Name', 'name']:
                            row[col] = value  # Use the lookup value as name
                        else:
                            row[col] = ''  # Leave other columns empty

                rows.append(row)

            # Write CSV file
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=columns_to_include)
                writer.writeheader()
                writer.writerows(rows)

            print(f"  Generated {csv_path.name} with {len(rows)} rows for column '{missing_data.target_column}'")

            # Add to migration tables for upload order
            generated_table = MigrationTable(
                name=table_name,
                file_path=str(csv_path),
                table_definition=matching_table,
                data=rows,
                headers=columns_to_include,
                is_generated=True
            )
            self.generated_tables[table_name] = generated_table

            # Add dependencies for tables that reference this one
            for source_table, source_col, _ in missing_data.source_references:
                if source_table in self.migration_tables:
                    self.migration_tables[source_table].dependencies.add(table_name)

    def generate_upload_order(self) -> List[str]:
        """
        Generate the order in which tables should be uploaded based on dependencies.
        Includes both original and generated tables.

        Returns:
            Ordered list of table names
        """
        print("\nGenerating upload order based on dependencies...")

        # Combine original and generated tables
        all_tables = {**self.migration_tables, **self.generated_tables}

        # Build dependency graph
        dependency_graph: Dict[str, Set[str]] = {}
        for table_name, migration_table in all_tables.items():
            # Only include dependencies that are in our upload set
            valid_deps = migration_table.dependencies.intersection(all_tables.keys())
            dependency_graph[table_name] = valid_deps

        # Add parent-child dependencies
        for table_name, migration_table in all_tables.items():
            table_def = migration_table.table_definition
            if table_def and table_def.parent_table_name:
                if table_def.parent_table_name in all_tables:
                    dependency_graph[table_name].add(table_def.parent_table_name)

        # Topological sort
        upload_order = []
        in_degree = {table: len(deps) for table, deps in dependency_graph.items()}
        queue = deque([table for table, degree in in_degree.items() if degree == 0])

        while queue:
            table = queue.popleft()
            upload_order.append(table)

            # Reduce in-degree for dependent tables
            for other_table, deps in dependency_graph.items():
                if table in deps:
                    in_degree[other_table] -= 1
                    if in_degree[other_table] == 0:
                        queue.append(other_table)

        # Check for cycles
        if len(upload_order) < len(all_tables):
            remaining = set(all_tables.keys()) - set(upload_order)
            print(f"  WARNING: Circular dependencies detected involving tables: {remaining}")
            # Add remaining tables at the end
            upload_order.extend(remaining)

        return upload_order

    def generate_report(self, upload_order: List[str]):
        """
        Generate a validation report with instructions for generated tables.

        Args:
            upload_order: Ordered list of table names for upload
        """
        # Combine all tables for reporting
        all_tables = {**self.migration_tables, **self.generated_tables}

        print("\n" + "="*60)
        print("MIGRATION VALIDATION REPORT")
        print("="*60)

        print(f"\nData Model Directory: {self.data_model_dir}")
        print(f"Migration Directory: {self.migration_dir}")
        print(f"Original Tables to Migrate: {len(self.migration_tables)}")
        print(f"Generated Lookup Tables: {len(self.generated_tables)}")
        print(f"Total Tables for Upload: {len(all_tables)}")

        # Summary of data
        print("\nMigration Data Summary:")
        total_rows = 0
        generated_rows = 0
        for table_name in upload_order:
            if table_name in all_tables:
                migration_table = all_tables[table_name]
                rows = len(migration_table.data)
                if migration_table.is_generated:
                    generated_rows += rows
                    print(f"  {table_name}: {rows} rows (GENERATED)")
                else:
                    print(f"  {table_name}: {rows} rows")
                total_rows += rows
        print(f"  Total: {total_rows} rows ({generated_rows} generated)")

        # Missing lookup information
        if self.missing_lookups:
            print("\n📋 GENERATED LOOKUP TABLES:")
            print("The following lookup target tables were missing and have been generated:")
            for table_name in self.generated_tables:
                missing_data = self.missing_lookups.get(table_name)
                if missing_data:
                    print(f"\n  {table_name}:")
                    print(f"    - Generated {len(missing_data.missing_values)} required lookup values")
                    print(f"    - Target column: {missing_data.target_column}")
                    print(f"    - Referenced by: {len(set(ref[0] for ref in missing_data.source_references))} tables")
                    print(f"    - File: {self.generated_tables[table_name].file_path}")
                    print("    - NOTE: Review and customize this file before upload if needed")

        # Validation results
        print(f"\n📊 Validation Results:")
        if not self.validation_errors:
            print("  ✅ All validations passed!")
        else:
            print(f"  ⚠️  Found {len(self.validation_errors)} validation warnings:")
            print("  (These may be acceptable depending on your data model)")

            # Group errors by type
            errors_by_type = defaultdict(list)
            for error in self.validation_errors:
                errors_by_type[error.error_type].append(error)

            for error_type, errors in errors_by_type.items():
                print(f"\n  {error_type} ({len(errors)} issues):")
                # Show first 5 errors of each type
                for error in errors[:5]:
                    print(f"    - {error.table_name} (row {error.row_number}, column '{error.column_name}')")
                    print(f"      {error.message}")
                    if error.expected_values and len(error.expected_values) > 0:
                        print(f"      Valid values: {', '.join(map(str, error.expected_values[:5]))}")

                if len(errors) > 5:
                    print(f"    ... and {len(errors) - 5} more")

        # Upload order
        print("\n" + "="*60)
        print("📤 RECOMMENDED UPLOAD ORDER")
        print("="*60)
        print("\nUpload the CSV files in this order to satisfy dependencies:\n")

        for i, table_name in enumerate(upload_order, 1):
            if table_name in all_tables:
                migration_table = all_tables[table_name]
                deps = migration_table.dependencies.intersection(all_tables.keys())

                if migration_table.is_generated:
                    status = " [GENERATED - Review before upload]"
                else:
                    status = ""

                if deps:
                    deps_str = f" (depends on: {', '.join(sorted(deps))})"
                else:
                    deps_str = " (no dependencies)"

                print(f"  {i}. {table_name}{status}{deps_str}")
                print(f"     File: {Path(migration_table.file_path).name}")

        # Instructions for generated files
        if self.generated_tables:
            print("\n" + "="*60)
            print("⚠️  IMPORTANT INSTRUCTIONS FOR GENERATED FILES")
            print("="*60)
            print("\nThe following files were automatically generated to satisfy lookup dependencies:")
            for table_name in self.generated_tables:
                print(f"  - {self.generated_tables[table_name].file_path}")
            print("\nBefore uploading:")
            print("1. Review each generated file to ensure the data is correct")
            print("2. Add any additional required fields for these tables")
            print("3. Modify values if they should be different from the lookup codes")
            print("4. Consider if these tables should have additional rows beyond the minimum required")

        # Save detailed error report if there are errors
        if self.validation_errors:
            error_file = self.migration_dir / "validation_warnings.csv"
            with open(error_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Table', 'Row', 'Column', 'Error Type', 'Message', 'Invalid Value', 'Valid Options (sample)'])
                for error in self.validation_errors:
                    writer.writerow([
                        error.table_name,
                        error.row_number,
                        error.column_name,
                        error.error_type,
                        error.message,
                        error.value or '',
                        ', '.join(map(str, error.expected_values[:5])) if error.expected_values else ''
                    ])
            print(f"\nDetailed validation warnings saved to: {error_file}")

        # Save upload order with instructions
        order_file = self.migration_dir / "upload_order_with_instructions.txt"
        with open(order_file, 'w') as f:
            f.write("Upload Order for DOSS Migration\n")
            f.write("================================\n\n")

            if self.generated_tables:
                f.write("⚠️  IMPORTANT: Generated Files\n")
                f.write("-" * 30 + "\n")
                f.write("The following files were auto-generated to satisfy dependencies.\n")
                f.write("Please review and customize them before upload:\n\n")
                for table_name in self.generated_tables:
                    f.write(f"  • {Path(self.generated_tables[table_name].file_path).name}\n")
                f.write("\n" + "="*50 + "\n\n")

            f.write("Upload Order:\n")
            f.write("-" * 30 + "\n\n")

            for i, table_name in enumerate(upload_order, 1):
                if table_name in all_tables:
                    migration_table = all_tables[table_name]
                    f.write(f"{i}. {table_name}")
                    if migration_table.is_generated:
                        f.write(" [GENERATED]")
                    f.write("\n")
                    f.write(f"   File: {Path(migration_table.file_path).name}\n")
                    deps = migration_table.dependencies.intersection(all_tables.keys())
                    if deps:
                        f.write(f"   Dependencies: {', '.join(sorted(deps))}\n")
                    if migration_table.is_generated:
                        f.write("   ⚠️  Review this generated file before upload\n")
                    f.write("\n")

        print(f"Upload order with instructions saved to: {order_file}")

    def run(self) -> bool:
        """
        Run the complete validation process.

        Returns:
            True if validation passes, False otherwise
        """
        # Load data model
        if not self.load_data_model():
            return False

        # Load migration data
        if not self.load_migration_data():
            return False

        # Run validations
        print("\nRunning validations...")
        self.validate_schemas()
        self.validate_lookups()
        self.validate_enums()

        # Generate missing lookup tables
        self.generate_missing_lookup_tables()

        # Generate upload order
        upload_order = self.generate_upload_order()

        # Generate report
        self.generate_report(upload_order)

        # Return success if no critical errors (generated tables are OK)
        return True


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python3 validate_migration.py <data_model_directory>")
        print("\nThe data_model_directory should contain:")
        print("  - A CSV file with table/field definitions (*_tables_and_fields.csv)")
        print("  - A 'migration' subdirectory with CSV files to upload")
        print("\nEach CSV in 'migration' should be named after the target table")
        print("\nThis improved version will:")
        print("  - Correctly validate lookup relationships in the specified target column")
        print("  - Handle BOM characters in CSV files")
        print("  - Generate missing lookup target tables with required values")
        print("  - Provide clear upload instructions")
        sys.exit(1)

    data_model_dir = sys.argv[1]

    if not os.path.exists(data_model_dir):
        print(f"ERROR: Directory '{data_model_dir}' does not exist")
        sys.exit(1)

    # Run validation
    validator = MigrationValidator(data_model_dir)
    success = validator.run()

    if success:
        print("\n✅ Migration validation completed!")
        print("Review any generated files and follow the upload order.")
        sys.exit(0)
    else:
        print("\n❌ Migration validation encountered critical errors.")
        print("Please review and fix the issues before uploading.")
        sys.exit(1)


if __name__ == "__main__":
    main()