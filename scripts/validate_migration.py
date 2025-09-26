#!/usr/bin/env python3
"""
Migration validation script for DOSS data uploads.
Validates CSV files against a DOSS data model and generates an upload order.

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


class MigrationValidator:
    """Validates migration data against DOSS schema"""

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

            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                migration_table.headers = reader.fieldnames or []
                migration_table.data = list(reader)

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

            # Allow CSV to have subset of columns (not all columns required)
            missing_required = []
            for col in table_def.columns:
                # Check if column is likely required (this is a heuristic)
                # In practice, you might need to check the schema for required fields
                if col.name not in csv_columns and col.name.lower() in ['id', 'name']:
                    missing_required.append(col.name)

            if missing_required:
                for col_name in missing_required:
                    self.validation_errors.append(ValidationError(
                        table_name=table_name,
                        row_number=0,
                        column_name=col_name,
                        error_type='SCHEMA_MISMATCH',
                        message=f"Required column '{col_name}' missing from CSV"
                    ))

            # Warn about extra columns (not an error)
            extra_columns = csv_columns - expected_columns
            if extra_columns:
                print(f"  WARNING: Table '{table_name}' has extra columns not in schema: {extra_columns}")

        return len(self.validation_errors) == 0

    def validate_lookups(self) -> bool:
        """
        Validate that all lookup column values exist in referenced tables.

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
                        available_values[table_name][col_name].add(str(value).strip())

        # Now validate lookup columns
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

                        # Check if value exists in target table/column
                        target_table = lookup_col.lookup_table_name
                        target_column = lookup_col.lookup_column_name

                        # If no target column specified, try common ID columns
                        if not target_column:
                            # Try to find the best column to match against
                            if target_table in available_values:
                                target_columns = available_values[target_table].keys()
                                # Priority order for matching columns
                                for candidate in ['ID', 'id', 'Name', 'name', target_table + ' ID']:
                                    if candidate in target_columns:
                                        target_column = candidate
                                        break
                                if not target_column and target_columns:
                                    # Use first available column as fallback
                                    target_column = list(target_columns)[0]
                            else:
                                target_column = 'ID'  # Default fallback

                        if target_table not in available_values:
                            # Check if target table is in migration set
                            if target_table not in self.migration_tables:
                                print(f"  WARNING: Lookup target table '{target_table}' not in migration set - cannot validate")
                                continue

                        available_in_target = available_values.get(target_table, {}).get(target_column, set())

                        if val not in available_in_target:
                            self.validation_errors.append(ValidationError(
                                table_name=table_name,
                                row_number=row_num,
                                column_name=lookup_col.name,
                                error_type='LOOKUP_NOT_FOUND',
                                message=f"Lookup value '{val}' not found in {target_table}.{target_column}",
                                value=val,
                                expected_values=sorted(list(available_in_target))[:10]  # Show first 10 valid values
                            ))

        return len(self.validation_errors) == 0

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

    def generate_upload_order(self) -> List[str]:
        """
        Generate the order in which tables should be uploaded based on dependencies.

        Returns:
            Ordered list of table names
        """
        print("\nGenerating upload order based on dependencies...")

        # Build dependency graph
        dependency_graph: Dict[str, Set[str]] = {}
        for table_name, migration_table in self.migration_tables.items():
            dependency_graph[table_name] = migration_table.dependencies.copy()

        # Add parent-child dependencies
        for table_name, migration_table in self.migration_tables.items():
            table_def = migration_table.table_definition
            if table_def and table_def.parent_table_name:
                if table_def.parent_table_name in self.migration_tables:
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
        if len(upload_order) < len(self.migration_tables):
            remaining = set(self.migration_tables.keys()) - set(upload_order)
            print(f"  WARNING: Circular dependencies detected involving tables: {remaining}")
            # Add remaining tables at the end
            upload_order.extend(remaining)

        return upload_order

    def generate_report(self, upload_order: List[str]):
        """
        Generate a validation report.

        Args:
            upload_order: Ordered list of table names for upload
        """
        print("\n" + "="*60)
        print("MIGRATION VALIDATION REPORT")
        print("="*60)

        print(f"\nData Model Directory: {self.data_model_dir}")
        print(f"Migration Directory: {self.migration_dir}")
        print(f"Tables to Migrate: {len(self.migration_tables)}")

        # Summary of data
        print("\nMigration Data Summary:")
        total_rows = 0
        for table_name in upload_order:
            migration_table = self.migration_tables[table_name]
            rows = len(migration_table.data)
            total_rows += rows
            print(f"  {table_name}: {rows} rows")
        print(f"  Total: {total_rows} rows")

        # Validation results
        print(f"\nValidation Results:")
        if not self.validation_errors:
            print("  ✅ All validations passed!")
        else:
            print(f"  ❌ Found {len(self.validation_errors)} validation errors:")

            # Group errors by type
            errors_by_type = defaultdict(list)
            for error in self.validation_errors:
                errors_by_type[error.error_type].append(error)

            for error_type, errors in errors_by_type.items():
                print(f"\n  {error_type} ({len(errors)} errors):")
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
        print("RECOMMENDED UPLOAD ORDER")
        print("="*60)
        print("\nUpload the CSV files in this order to satisfy dependencies:\n")

        for i, table_name in enumerate(upload_order, 1):
            migration_table = self.migration_tables[table_name]
            deps = migration_table.dependencies
            if deps:
                deps_str = f" (depends on: {', '.join(sorted(deps))})"
            else:
                deps_str = " (no dependencies)"

            print(f"  {i}. {table_name}{deps_str}")
            print(f"     File: {migration_table.file_path}")

        # Save detailed error report if there are errors
        if self.validation_errors:
            error_file = self.migration_dir / "validation_errors.csv"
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
            print(f"\nDetailed error report saved to: {error_file}")

        # Save upload order
        order_file = self.migration_dir / "upload_order.txt"
        with open(order_file, 'w') as f:
            f.write("Upload Order for DOSS Migration\n")
            f.write("================================\n\n")
            for i, table_name in enumerate(upload_order, 1):
                migration_table = self.migration_tables[table_name]
                f.write(f"{i}. {table_name}\n")
                f.write(f"   File: {Path(migration_table.file_path).name}\n")
                if migration_table.dependencies:
                    f.write(f"   Dependencies: {', '.join(sorted(migration_table.dependencies))}\n")
                f.write("\n")
        print(f"Upload order saved to: {order_file}")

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

        # Generate upload order
        upload_order = self.generate_upload_order()

        # Generate report
        self.generate_report(upload_order)

        return len(self.validation_errors) == 0


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python3 validate_migration.py <data_model_directory>")
        print("\nThe data_model_directory should contain:")
        print("  - A CSV file with table/field definitions (*_tables_and_fields.csv)")
        print("  - A 'migration' subdirectory with CSV files to upload")
        print("\nEach CSV in 'migration' should be named after the target table")
        sys.exit(1)

    data_model_dir = sys.argv[1]

    if not os.path.exists(data_model_dir):
        print(f"ERROR: Directory '{data_model_dir}' does not exist")
        sys.exit(1)

    # Run validation
    validator = MigrationValidator(data_model_dir)
    success = validator.run()

    if success:
        print("\n✅ Migration validation completed successfully!")
        print("You can proceed with uploading the files in the recommended order.")
        sys.exit(0)
    else:
        print("\n❌ Migration validation found issues that need to be resolved.")
        print("Please review the validation errors and fix the data before uploading.")
        sys.exit(1)


if __name__ == "__main__":
    main()