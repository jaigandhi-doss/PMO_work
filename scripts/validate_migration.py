#!/usr/bin/env python3
"""
Migration validation script for DOSS data uploads - Version 2.
Validates CSV files against a DOSS data model and generates an upload order.
Generates missing lookup target tables with required rows.
Adds missing columns to existing CSV files.

Usage: python3 validate_migration_v2.py <data_model_directory>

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
import argparse
from pathlib import Path
from typing import Dict, List, Set, Optional, Tuple, Any
from dataclasses import dataclass, field
from collections import defaultdict, deque
import shutil
from datetime import datetime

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
    columns_added: List[str] = field(default_factory=list)  # Columns added to match schema
    had_type_hint_row: bool = False  # True if a type hint row was found
    type_hint_row: Optional[Dict[str, str]] = None  # The actual type hint row data


@dataclass
class MissingLookupData:
    """Tracks missing lookup values that need to be added to target tables"""
    target_table: str
    target_column: str
    missing_values: Set[str] = field(default_factory=set)
    source_references: List[Tuple[str, str, int]] = field(default_factory=list)  # (table, column, row)


@dataclass
class MissingLookupGroupRow:
    """Represents a combination of values required for a lookup group"""
    values: Dict[str, str]
    source_references: List[Tuple[str, List[str], int]] = field(default_factory=list)


@dataclass
class MissingLookupGroupData:
    """Tracks missing row combinations for lookup groups"""
    target_table: str
    target_table_id: Optional[str]
    group_id: str
    target_columns: List[str]
    rows: Dict[Tuple[str, ...], MissingLookupGroupRow] = field(default_factory=dict)

    def record(self, values: Dict[str, str], source_table: str, source_columns: List[str], row_number: int):
        key = tuple(values.get(col, '') for col in self.target_columns)
        entry = self.rows.setdefault(key, MissingLookupGroupRow(values=values.copy()))
        entry.source_references.append((source_table, source_columns, row_number))


@dataclass
class TableBackfillRequirements:
    """Aggregates missing lookup requirements per target table"""
    table_name: str
    table_id: Optional[str]
    single_columns: List[MissingLookupData] = field(default_factory=list)
    group_requirements: List[MissingLookupGroupData] = field(default_factory=list)


class MigrationValidator:
    """Validates migration data against DOSS schema with improved lookup validation"""

    def __init__(self, data_model_dir: str, force_correct: bool = False):
        """
        Initialize validator with extracted data model directory.

        Args:
            data_model_dir: Path to extracted data model directory
        """
        self.data_model_dir = Path(data_model_dir)
        self.migration_root = self.data_model_dir / "migration"
        self.migration_root.mkdir(parents=True, exist_ok=True)
        self.migration_dir = self._determine_active_migration_dir()
        self.data_model = DataModel("", "")
        self.migration_tables: Dict[str, MigrationTable] = {}
        self.validation_errors: List[ValidationError] = []
        self.parser = SchemaParser()
        self.missing_lookups: Dict[Tuple[str, str], MissingLookupData] = {}
        self.missing_lookup_groups: Dict[Tuple[str, str], MissingLookupGroupData] = {}
        self.generated_tables: Dict[str, MigrationTable] = {}
        self.modified_files: List[str] = []
        self.backup_dir: Optional[Path] = None
        self.force_correct = force_correct

    def _determine_active_migration_dir(self) -> Path:
        """Prefer migration/target_schemas if present."""
        target_dir = self.migration_root / "target_schemas"
        if target_dir.exists() and target_dir.is_dir():
            return target_dir
        return self.migration_root

    def _clean_column_name(self, col_name: str) -> str:
        """Remove BOM and other invisible characters from column names"""
        # Remove BOM character if present
        return col_name.replace('\ufeff', '').strip()

    def _is_type_hint_row(self, row: Dict[str, str]) -> bool:
        """
        Detect if a row is a type hint row from the migration template.

        First checks for the explicit marker column added by generate_migration_templates.py,
        then falls back to pattern matching for older templates.
        """
        # Check for explicit marker column (most reliable method)
        marker_value = (row.get('TYPE_HINT_DELETE_BEFORE_UPLOAD') or '').strip()
        if marker_value:
            return True

        # Fall back to pattern matching for older templates without the marker
        type_hint_patterns = [
            'LOOKUP TO:',
            'ENUM:',
            'DOSS ID - delete before upload',
            'TEXT',
            'NUMBER',
            'INTEGER',
            'DECIMAL',
            'TRUE/FALSE',
            'DATE (',
            'DATETIME (',
            'TIMESTAMP',
            'EMAIL',
            'URL',
            'PHONE',
            'CURRENCY',
            'PERCENTAGE',
            'JSON',
            'ARRAY',
            '(options not found)'
        ]

        # Count how many cells match type hint patterns
        matches = 0
        non_empty_cells = 0

        for value in row.values():
            if value and value.strip():
                non_empty_cells += 1
                value_upper = value.strip().upper()
                for pattern in type_hint_patterns:
                    if pattern.upper() in value_upper:
                        matches += 1
                        break

        # If more than 50% of non-empty cells match type hint patterns, it's a type hint row
        return non_empty_cells > 0 and matches >= max(2, non_empty_cells * 0.5)

    def _backup_to_originals(self, file_path: Path) -> None:
        """
        Move original file to originals/ subdirectory before modifying it.

        Args:
            file_path: Path to the file to backup
        """
        if not self.force_correct:
            return

        originals_dir = self.migration_root / 'originals'
        originals_dir.mkdir(exist_ok=True)

        if file_path.exists():
            dest = originals_dir / file_path.name

            # If backup already exists, add timestamp to avoid overwriting
            if dest.exists():
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                dest = originals_dir / f"{file_path.stem}_{timestamp}{file_path.suffix}"

            shutil.move(str(file_path), str(dest))
            print(f"  Backed up original to: originals/{dest.name}")

    def load_data_model(self) -> bool:
        """
        Load the data model from the extracted directory.

        Returns:
            True if successful, False otherwise
        """
        print(f"Loading data model from {self.data_model_dir}...")

        # Find and load the complete CSV file (try multiple naming patterns)
        csv_files = list(self.data_model_dir.glob("*_tables_and_fields.csv"))
        if not csv_files:
            # Try alternative naming: Tables_and_Fields_Reference.csv
            csv_files = list(self.data_model_dir.glob("Tables_and_Fields_Reference.csv"))
        if not csv_files:
            # Try case-insensitive search
            csv_files = list(self.data_model_dir.glob("*[Tt]ables*[Ff]ields*.csv"))
        if not csv_files:
            print("ERROR: No tables_and_fields.csv or Tables_and_Fields_Reference.csv found in data model directory")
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

                    lookup_group_id = row.get('Field Lookup Group ID')
                    lookup_group_label = row.get('Field Lookup Group Label')
                    if lookup_group_id:
                        column.lookup_group_id = lookup_group_id
                    if lookup_group_label:
                        column.lookup_group_label = lookup_group_label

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
        if not schema_dir:
            # Try alternate pattern
            schema_dir = list(self.data_model_dir.glob("schemas"))
        if schema_dir:
            schema_path = schema_dir[0]
            print(f"Loading additional schema data from {schema_path}")
            metadata_loaded = 0
            for schema_file in schema_path.glob("*.json"):
                with open(schema_file, 'r') as f:
                    schema = json.load(f)
                    # Schema files use tableName, not tableId
                    table_name = schema.get('tableName')
                    if table_name:
                        # Find table by name
                        table = None
                        for t in self.data_model.tables.values():
                            if t.name == table_name:
                                table = t
                                break

                        if table:
                            table.raw_schema = schema
                            # Parse schema for enum options if not already loaded
                            self._extract_enum_options_from_schema(table, schema)
                            # Extract column metadata including indexAutogenerate
                            self._extract_column_metadata_from_schema(table, schema)
                            metadata_loaded += 1

            print(f"Loaded column metadata (including indexAutogenerate flags) for {metadata_loaded} tables")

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

    def _extract_column_metadata_from_schema(self, table: Table, schema: Dict):
        """Extract column metadata like indexAutogenerate from schema"""
        if 'columns' in schema:
            for col_schema in schema['columns']:
                col_name = col_schema.get('columnName', '')
                if col_name:
                    # Find matching column by name
                    column = table.get_column_by_name(col_name)
                    if column:
                        # Extract indexAutogenerate flag
                        column.index_autogenerate = col_schema.get('indexAutogenerate', False)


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
        # Exclude validation files, generated files, original backups, and updated files from processing
        csv_files = [f for f in csv_files if not f.name.startswith('validation') and
                     not f.name.endswith('_generated.csv') and
                     not f.name.endswith('_updated.csv')]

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
                    # Read data with cleaned column names, filtering out type hint rows
                    migration_table.data = []
                    for row_num, row in enumerate(reader, start=1):
                        cleaned_row = {col_mapping.get(k, k): v for k, v in row.items()}

                        # Check if this is a type hint row
                        if self._is_type_hint_row(cleaned_row):
                            migration_table.had_type_hint_row = True
                            migration_table.type_hint_row = cleaned_row.copy()  # Store it
                            continue  # Skip this row for validation

                        # Skip completely empty rows
                        if all(not v or not v.strip() for v in cleaned_row.values()):
                            continue

                        migration_table.data.append(cleaned_row)
                else:
                    migration_table.headers = []
                    migration_table.data = []

            self.migration_tables[matching_table.name] = migration_table
            rows_text = f"{len(migration_table.data)} rows"
            if migration_table.had_type_hint_row:
                rows_text += " (type hint row excluded from validation)"
            print(f"  Loaded {rows_text} for table '{matching_table.name}'")

        print(f"Loaded data for {len(self.migration_tables)} tables")

        # Warn about tables with type hint rows
        tables_with_hints = [name for name, table in self.migration_tables.items() if table.had_type_hint_row]
        if tables_with_hints:
            print(f"\n⚠️  WARNING: {len(tables_with_hints)} table(s) contain type hint rows:")
            for table_name in sorted(tables_with_hints):
                print(f"   - {table_name}")
            print("\nType hint rows have been automatically excluded from validation.")
            print("Please remove the type hint row (typically row 2) from these CSV files before uploading to DOSS.")

        return True

    def create_backup(self):
        """Create backup directory and copy original files"""
        self.backup_dir = self.migration_root / 'original_backup'
        self.backup_dir.mkdir(exist_ok=True)
        return self.backup_dir

    def add_missing_columns(self):
        """Handle missing columns in CSV files (excluding auto-generated fields and FORMULA fields)."""
        print("\nChecking for missing columns in CSV files...")

        for table_name, migration_table in self.migration_tables.items():
            table_def = migration_table.table_definition
            if not table_def:
                continue

            # Get expected columns from schema, excluding:
            # - Auto-generated index fields (indexAutogenerate: true)
            # - FORMULA fields (type='FORMULA') - these are computed
            expected_columns = {col.name for col in table_def.columns
                              if not col.index_autogenerate
                              and col.type != 'FORMULA'}

            # Get current columns (excluding empty column names and marker column)
            current_columns = set(h for h in migration_table.headers if h and h != 'TYPE_HINT_DELETE_BEFORE_UPLOAD')

            # Find missing columns
            missing_columns = expected_columns - current_columns

            if missing_columns:
                sorted_missing = sorted(missing_columns)
                if not self.force_correct:
                    print(
                        f"  WARNING: Table '{table_name}' is missing columns: {', '.join(sorted_missing)}"
                        " (run with --force-correct to add automatically)"
                    )
                    for col in sorted_missing:
                        self.validation_errors.append(ValidationError(
                            table_name=table_name,
                            row_number=0,
                            column_name=col,
                            error_type='SCHEMA_MISSING_COLUMN',
                            message=f"Column '{col}' is required by schema but missing from CSV",
                        ))
                    continue

                print(f"  Adding {len(sorted_missing)} missing columns to {table_name}: {', '.join(sorted_missing)}")

                original_file = Path(migration_table.file_path)

                # Backup original file to originals/ folder
                self._backup_to_originals(original_file)

                # Add missing columns to headers (before the marker column if it exists)
                if 'TYPE_HINT_DELETE_BEFORE_UPLOAD' in migration_table.headers:
                    # Insert missing columns before the marker
                    marker_index = migration_table.headers.index('TYPE_HINT_DELETE_BEFORE_UPLOAD')
                    for col in sorted_missing:
                        migration_table.headers.insert(marker_index, col)
                        marker_index += 1
                else:
                    migration_table.headers.extend(sorted_missing)

                migration_table.columns_added = list(sorted_missing)

                # Add empty values for missing columns in all rows
                for row in migration_table.data:
                    for col in sorted_missing:
                        row[col] = ''

                # Also add missing columns to type hint row if it exists
                if migration_table.type_hint_row:
                    for col in sorted_missing:
                        # Leave empty for new columns in type hint row
                        migration_table.type_hint_row[col] = ''

                # Write updated CSV file in place (same filename)
                with open(original_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=migration_table.headers)
                    writer.writeheader()

                    # Write type hint row first if it exists
                    if migration_table.type_hint_row:
                        writer.writerow(migration_table.type_hint_row)

                    # Then write data rows
                    writer.writerows(migration_table.data)

                self.modified_files.append(table_name)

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

            # Check that all required columns exist (after adding missing ones)
            csv_columns = set(migration_table.headers)
            # Expected columns excluding auto-generated index fields and FORMULA fields
            expected_columns = {col.name for col in table_def.columns
                              if not col.index_autogenerate
                              and col.type != 'FORMULA'}

            # Only show extra columns as info
            extra_columns = csv_columns - expected_columns - {''}  # Exclude empty column name
            if extra_columns:
                print(f"  INFO: Table '{table_name}' has extra columns not in schema: {extra_columns}")

        return True

    def validate_lookups(self) -> bool:
        """
        Validate that all lookup column values exist in the specific referenced column and
        that lookup groups map to consistent rows.

        Returns:
            True if all validations pass, False otherwise
        """
        print("\nValidating lookup relationships...")

        available_values: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))

        for table_name, migration_table in self.migration_tables.items():
            for row in migration_table.data:
                for col_name, value in row.items():
                    if value:
                        clean_col = self._clean_column_name(col_name)
                        available_values[table_name][clean_col].add(str(value).strip())

        errors_found = False

        for table_name, migration_table in self.migration_tables.items():
            table_def = migration_table.table_definition
            if not table_def:
                continue

            lookup_columns = [col for col in table_def.columns if col.is_lookup]

            group_columns_map: Dict[Tuple[str, str], List[Column]] = {}
            non_group_columns: List[Column] = []

            for lookup_col in lookup_columns:
                if lookup_col.name not in migration_table.headers:
                    continue

                resolved_target_name = self._resolve_target_table_name(lookup_col)
                if resolved_target_name:
                    migration_table.dependencies.add(resolved_target_name)

                group_id = lookup_col.lookup_group_id
                target_identifier = resolved_target_name or (lookup_col.lookup_table_id or lookup_col.lookup_table_name or "")

                if group_id and target_identifier:
                    group_columns_map.setdefault((group_id, target_identifier), []).append(lookup_col)
                else:
                    non_group_columns.append(lookup_col)

            if non_group_columns and self._validate_non_group_lookups(
                table_name,
                migration_table,
                non_group_columns,
                available_values,
            ):
                errors_found = True

            for (group_id, target_identifier), columns in group_columns_map.items():
                resolved_target_name = self._resolve_target_table_name(columns[0])
                target_table_id = columns[0].lookup_table_id
                if self._validate_lookup_group(
                    source_table=migration_table,
                    group_id=group_id,
                    target_table_name=resolved_target_name or target_identifier,
                    target_table_id=target_table_id,
                    columns=columns,
                ):
                    errors_found = True

        return not errors_found

    def _validate_non_group_lookups(
        self,
        table_name: str,
        migration_table: MigrationTable,
        lookup_columns: List[Column],
        available_values: Dict[str, Dict[str, Set[str]]],
    ) -> bool:
        errors_found = False

        for lookup_col in lookup_columns:
            target_table_name = self._resolve_target_table_name(lookup_col)
            target_table_key = target_table_name or lookup_col.lookup_table_name
            if not target_table_key:
                continue

            target_column = lookup_col.lookup_column_name or lookup_col.lookup_column_id or 'ID'
            clean_target_column = self._clean_column_name(target_column)

            for row_num, row in enumerate(migration_table.data, 1):
                value = row.get(lookup_col.name, '')
                value = value.strip() if isinstance(value, str) else value
                if not value:
                    continue

                if lookup_col.type == 'ARRAY<LOOKUP>':
                    values = [v.strip() for v in str(value).split(',') if v.strip()]
                else:
                    values = [str(value)]

                for val in values:
                    if target_table_key not in available_values:
                        key = (target_table_key, clean_target_column)
                        if key not in self.missing_lookups:
                            self.missing_lookups[key] = MissingLookupData(
                                target_table=target_table_key,
                                target_column=clean_target_column,
                            )
                        self.missing_lookups[key].missing_values.add(val)
                        self.missing_lookups[key].source_references.append(
                            (table_name, lookup_col.name, row_num)
                        )
                        errors_found = True
                        continue

                    target_columns_map = available_values[target_table_key]
                    if clean_target_column not in target_columns_map:
                        continue

                    available_in_target = target_columns_map[clean_target_column]
                    if val in available_in_target:
                        continue

                    val_lower = val.lower()
                    if any(existing.lower() == val_lower for existing in available_in_target):
                        continue

                    sample_values = sorted(list(available_in_target))[:10]
                    self.validation_errors.append(ValidationError(
                        table_name=table_name,
                        row_number=row_num,
                        column_name=lookup_col.name,
                        error_type='LOOKUP_NOT_FOUND',
                        message=f"Lookup value '{val}' not found in {target_table_key}.{clean_target_column}",
                        value=val,
                        expected_values=sample_values,
                    ))
                    errors_found = True

        return errors_found

    def _validate_lookup_group(
        self,
        source_table: MigrationTable,
        group_id: str,
        target_table_name: Optional[str],
        target_table_id: Optional[str],
        columns: List[Column],
    ) -> bool:
        errors_found = False
        if not columns:
            return False

        target_columns = [
            self._clean_column_name(col.lookup_column_name or col.lookup_column_id or 'ID')
            for col in columns
        ]

        dataset = self._get_table_dataset(target_table_name, target_table_id)

        for row_num, row in enumerate(source_table.data, 1):
            filled_values: Dict[str, str] = {}
            source_columns: List[str] = []

            for col, target_col in zip(columns, target_columns):
                raw_value = row.get(col.name, '')
                value = raw_value.strip() if isinstance(raw_value, str) else raw_value
                if value:
                    filled_values[target_col] = str(value)
                    source_columns.append(col.name)

            if not filled_values:
                continue

            if not self._lookup_group_row_exists(dataset, filled_values):
                display_table = target_table_name or target_table_id or "target table"
                formatted_values = ", ".join(
                    f"{col}='{filled_values[col]}'" for col in filled_values
                )
                self.validation_errors.append(ValidationError(
                    table_name=source_table.name,
                    row_number=row_num,
                    column_name=", ".join(source_columns),
                    error_type='LOOKUP_GROUP_MISSING',
                    message=(
                        f"No row in {display_table} matches lookup group '{group_id}' "
                        f"with values {formatted_values}"
                    ),
                    value=formatted_values,
                ))
                self._record_missing_lookup_group(
                    target_table_name=target_table_name,
                    target_table_id=target_table_id,
                    group_id=group_id,
                    target_columns=list(filled_values.keys()),
                    values=filled_values,
                    source_table_name=source_table.name,
                    source_columns=source_columns,
                    row_number=row_num,
                )
                errors_found = True

        return errors_found

    def _resolve_target_table_name(self, column: Column) -> Optional[str]:
        if column.lookup_table_name:
            return column.lookup_table_name
        if column.lookup_table_id:
            table = self.data_model.get_table(column.lookup_table_id)
            if table:
                return table.name
        return None

    def _get_table_dataset(
        self, table_name: Optional[str], table_id: Optional[str]
    ) -> List[Dict[str, str]]:
        if table_name:
            if table_name in self.migration_tables:
                return self.migration_tables[table_name].data
            if table_name in self.generated_tables:
                return self.generated_tables[table_name].data

            lowered = table_name.lower()
            for name, table in self.migration_tables.items():
                if name.lower() == lowered:
                    return table.data
            for name, table in self.generated_tables.items():
                if name.lower() == lowered:
                    return table.data

        if table_id:
            table = self.data_model.get_table(table_id)
            if table and table.name:
                return self._get_table_dataset(table.name, None)

        return []

    def _lookup_group_row_exists(
        self,
        dataset: List[Dict[str, str]],
        values: Dict[str, str],
    ) -> bool:
        if not dataset:
            return False

        for candidate in dataset:
            match = True
            for column, expected_value in values.items():
                candidate_value = candidate.get(column, '')
                candidate_value = candidate_value.strip() if isinstance(candidate_value, str) else candidate_value
                if not expected_value:
                    continue
                if isinstance(candidate_value, str):
                    if candidate_value == expected_value:
                        continue
                    if candidate_value.lower() == expected_value.lower():
                        continue
                elif candidate_value == expected_value:
                    continue
                match = False
                break

            if match:
                return True

        return False

    def _record_missing_lookup_group(
        self,
        target_table_name: Optional[str],
        target_table_id: Optional[str],
        group_id: str,
        target_columns: List[str],
        values: Dict[str, str],
        source_table_name: str,
        source_columns: List[str],
        row_number: int,
    ) -> None:
        resolved_name = target_table_name
        if not resolved_name and target_table_id:
            table = self.data_model.get_table(target_table_id)
            if table and table.name:
                resolved_name = table.name

        table_key = resolved_name or target_table_id or ""
        if not table_key:
            return

        group_key = (table_key, group_id)
        if group_key not in self.missing_lookup_groups:
            self.missing_lookup_groups[group_key] = MissingLookupGroupData(
                target_table=resolved_name or table_key,
                target_table_id=target_table_id,
                group_id=group_id,
                target_columns=target_columns,
            )

        self.missing_lookup_groups[group_key].record(
            values,
            source_table_name,
            source_columns,
            row_number,
        )

    def _synthesize_group_identifier(self, values: Dict[str, str]) -> str:
        non_empty = [v for v in values.values() if v]
        return " | ".join(non_empty) if non_empty else ""

    def _row_matches_existing(
        self,
        existing_rows: List[Dict[str, str]],
        target_columns: List[str],
        values: Dict[str, str],
    ) -> bool:
        for row in existing_rows:
            matches = True
            for column in target_columns:
                expected_value = values.get(column, '')
                if not expected_value:
                    matches = False
                    break
                row_value = row.get(column, '')
                row_value = row_value.strip() if isinstance(row_value, str) else row_value
                if isinstance(row_value, str):
                    if row_value == expected_value or row_value.lower() == expected_value.lower():
                        continue
                elif row_value == expected_value:
                    continue
                matches = False
                break
            if matches:
                return True
        return False

    def validate_enums(self) -> bool:
        """
        Validate that enum column values match allowed options.
        Handles multi-select enums with comma-separated values.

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
                    continue

                # Validate each row's enum value
                for row_num, row in enumerate(migration_table.data, 1):
                    value = row.get(enum_col.name, '').strip()
                    if not value:
                        continue

                    # Check if this might be a multi-select enum (value contains comma)
                    if ',' in value:
                        # Split by comma and validate each part
                        individual_values = [v.strip() for v in value.split(',')]
                        all_valid = all(v in enum_col.enum_options for v in individual_values if v)  # Skip empty values

                        if all_valid and individual_values:  # Ensure we have at least one value
                            # All individual values are valid enum options
                            continue
                        elif value in enum_col.enum_options:
                            # The entire comma-separated string is itself a valid option
                            continue
                        else:
                            # Neither individual values nor the whole string is valid
                            # Provide helpful error message
                            invalid_parts = [v for v in individual_values if v and v not in enum_col.enum_options]
                            if invalid_parts:
                                msg = f"Value '{value}' contains invalid options: {', '.join(invalid_parts)}"
                            else:
                                msg = f"Value '{value}' not in allowed enum options"

                            self.validation_errors.append(ValidationError(
                                table_name=table_name,
                                row_number=row_num,
                                column_name=enum_col.name,
                                error_type='ENUM_INVALID',
                                message=msg,
                                value=value,
                                expected_values=enum_col.enum_options
                            ))
                    else:
                        # Single value - standard validation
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
        If a file already exists, it will be updated with missing values.
        """
        if not self.missing_lookups and not self.missing_lookup_groups:
            return

        print("\nGenerating/updating lookup target tables...")
        requirements: Dict[str, TableBackfillRequirements] = {}

        def ensure_requirement(table_name: str, table_id: Optional[str]) -> TableBackfillRequirements:
            entry = requirements.get(table_name)
            if entry:
                if not entry.table_id and table_id:
                    entry.table_id = table_id
                return entry
            requirements[table_name] = TableBackfillRequirements(table_name, table_id)
            return requirements[table_name]

        for missing_data in self.missing_lookups.values():
            req = ensure_requirement(missing_data.target_table, None)
            req.single_columns.append(missing_data)

        for group_data in self.missing_lookup_groups.values():
            req = ensure_requirement(group_data.target_table, group_data.target_table_id)
            req.group_requirements.append(group_data)

        if not self.force_correct:
            print("  Missing lookup values detected. Run with --force-correct to generate required rows.")
            for table_name, requirement in requirements.items():
                single_total = sum(len(data.missing_values) for data in requirement.single_columns)
                group_total = sum(len(data.rows) for data in requirement.group_requirements)
                parts = []
                if single_total:
                    parts.append(f"{single_total} single-column value(s)")
                if group_total:
                    parts.append(f"{group_total} group row(s)")
                detail = ", ".join(parts) if parts else "values"
                print(f"    • {table_name}: {detail}")
            return

        for table_name, requirement in requirements.items():
            matching_table = self.data_model.get_table_by_name(table_name)
            if not matching_table and requirement.table_id:
                matching_table = self.data_model.get_table(requirement.table_id)

            if not matching_table:
                print(f"  WARNING: Cannot generate table '{table_name}' - no schema found")
                continue

            csv_path = self.migration_dir / f"{table_name}.csv"
            existing_rows: List[Dict[str, str]] = []
            existing_headers: List[str] = []
            type_hint_row: Optional[Dict[str, str]] = None
            existing_values_by_column: Dict[str, Set[str]] = defaultdict(set)
            file_exists = csv_path.exists()

            if file_exists:
                print(f"  Updating existing file {csv_path.name}...")
                with open(csv_path, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    if reader.fieldnames:
                        existing_headers = [self._clean_column_name(col) for col in reader.fieldnames]
                        col_mapping = {orig: clean for orig, clean in zip(reader.fieldnames, existing_headers)}

                        for row in reader:
                            cleaned_row = {col_mapping.get(k, k): v for k, v in row.items()}

                            if self._is_type_hint_row(cleaned_row):
                                type_hint_row = cleaned_row
                                continue

                            if all(not v or not v.strip() for v in cleaned_row.values()):
                                continue

                            existing_rows.append(cleaned_row)
                            for col_name, val in cleaned_row.items():
                                if val and val.strip():
                                    existing_values_by_column[col_name].add(val.strip())

                self._backup_to_originals(csv_path)

            required_columns: Set[str] = set()
            for missing_data in requirement.single_columns:
                if missing_data.target_column:
                    required_columns.add(missing_data.target_column)
            for group_data in requirement.group_requirements:
                required_columns.update(group_data.target_columns)

            if file_exists:
                columns_to_include = existing_headers[:]
                marker_index = None
                if 'TYPE_HINT_DELETE_BEFORE_UPLOAD' in columns_to_include:
                    marker_index = columns_to_include.index('TYPE_HINT_DELETE_BEFORE_UPLOAD')

                for column in sorted(required_columns):
                    if column in columns_to_include:
                        continue
                    if marker_index is not None:
                        columns_to_include.insert(marker_index, column)
                        marker_index += 1
                    else:
                        columns_to_include.append(column)
            else:
                print(f"  Creating new file {csv_path.name}...")
                columns_to_include = []
                if matching_table:
                    for column in matching_table.columns:
                        if column.name in required_columns and column.name not in columns_to_include:
                            columns_to_include.append(column.name)
                    for fallback in ['ID', 'id', 'Name', 'name']:
                        if any(col.name == fallback for col in matching_table.columns) and fallback not in columns_to_include:
                            columns_to_include.append(fallback)
                for column in required_columns:
                    if column not in columns_to_include:
                        columns_to_include.append(column)
                if not columns_to_include and matching_table.columns:
                    columns_to_include.append(matching_table.columns[0].name)

            def ensure_row_defaults(row: Dict[str, str], identifier: str = "") -> None:
                for column in columns_to_include:
                    if column not in row:
                        if column in ['ID', 'id'] and identifier:
                            row[column] = identifier
                        elif column in ['Name', 'name'] and identifier:
                            row[column] = identifier
                        else:
                            row[column] = ''

            # Apply group requirements first so single-column fills can piggyback on them.
            group_rows_added = 0
            for group_data in requirement.group_requirements:
                for row_data in group_data.rows.values():
                    if self._row_matches_existing(existing_rows, group_data.target_columns, row_data.values):
                        continue

                    identifier = self._synthesize_group_identifier(row_data.values)
                    new_row = {column: row_data.values.get(column, '') for column in columns_to_include}
                    ensure_row_defaults(new_row, identifier)
                    existing_rows.append(new_row)
                    for col_name, val in new_row.items():
                        if val and val.strip():
                            existing_values_by_column[col_name].add(val.strip())
                    group_rows_added += 1

            if group_rows_added:
                print(f"  Added {group_rows_added} row(s) for lookup groups in {table_name}")

            for missing_data in requirement.single_columns:
                target_column = missing_data.target_column
                existing_values = existing_values_by_column.get(target_column, set())
                values_to_add = set(missing_data.missing_values) - existing_values
                if not values_to_add:
                    continue

                print(f"  Adding {len(values_to_add)} value(s) to {table_name}.{target_column}")
                for value in sorted(values_to_add):
                    new_row = {target_column: value}
                    ensure_row_defaults(new_row, value)
                    existing_rows.append(new_row)
                    for col_name, val in new_row.items():
                        if val and val.strip():
                            existing_values_by_column[col_name].add(val.strip())

            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=columns_to_include)
                writer.writeheader()
                if type_hint_row:
                    writer.writerow(type_hint_row)
                writer.writerows(existing_rows)

            generated_table = MigrationTable(
                name=table_name,
                file_path=str(csv_path),
                table_definition=matching_table,
                data=existing_rows,
                headers=columns_to_include,
                is_generated=not file_exists,
            )
            self.generated_tables[table_name] = generated_table

            # Register dependencies for referencing tables
            for missing_data in requirement.single_columns:
                for source_table, _, _ in missing_data.source_references:
                    if source_table in self.migration_tables:
                        self.migration_tables[source_table].dependencies.add(table_name)

            for group_data in requirement.group_requirements:
                for group_row in group_data.rows.values():
                    for source_table, _, _ in group_row.source_references:
                        if source_table in self.migration_tables:
                            self.migration_tables[source_table].dependencies.add(table_name)

    def generate_upload_order(self) -> List[str]:
        """
        Generate the order in which tables should be uploaded based on dependencies.
        Only includes tables with data and their dependencies.

        Returns:
            Ordered list of table names
        """
        print("\nGenerating upload order based on dependencies...")

        # Combine original and generated tables
        all_tables = {**self.migration_tables, **self.generated_tables}

        # Identify tables with actual data (non-empty)
        tables_with_data = {
            name for name, table in all_tables.items()
            if len(table.data) > 0
        }

        print(f"  Found {len(tables_with_data)} tables with data")
        if len(all_tables) - len(tables_with_data) > 0:
            empty_tables = set(all_tables.keys()) - tables_with_data
            print(f"  Excluding {len(empty_tables)} empty tables from upload order")

        # Build full dependency graph for all tables
        full_dependency_graph: Dict[str, Set[str]] = {}
        for table_name, migration_table in all_tables.items():
            # Only include dependencies that are in our upload set
            valid_deps = migration_table.dependencies.intersection(all_tables.keys())
            full_dependency_graph[table_name] = valid_deps

        # Add parent-child dependencies to full graph
        for table_name, migration_table in all_tables.items():
            table_def = migration_table.table_definition
            if table_def and table_def.parent_table_name:
                if table_def.parent_table_name in all_tables:
                    full_dependency_graph[table_name].add(table_def.parent_table_name)

        # Recursively find all dependencies of tables with data
        def find_all_dependencies(table_name: str, visited: Set[str] = None) -> Set[str]:
            """Recursively find all dependencies of a table"""
            if visited is None:
                visited = set()

            if table_name in visited:
                return set()

            visited.add(table_name)
            all_deps = set()

            if table_name in full_dependency_graph:
                for dep in full_dependency_graph[table_name]:
                    all_deps.add(dep)
                    all_deps.update(find_all_dependencies(dep, visited))

            return all_deps

        # Find all tables needed (tables with data + their dependencies)
        tables_to_include = set(tables_with_data)
        for table_name in tables_with_data:
            tables_to_include.update(find_all_dependencies(table_name))

        print(f"  Including {len(tables_to_include - tables_with_data)} additional tables as dependencies")
        print(f"  Total tables in upload order: {len(tables_to_include)}")

        # Build filtered dependency graph with only tables to include
        dependency_graph: Dict[str, Set[str]] = {}
        for table_name in tables_to_include:
            # Only include dependencies that are also in our filtered set
            deps = full_dependency_graph.get(table_name, set())
            dependency_graph[table_name] = deps.intersection(tables_to_include)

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
        if len(upload_order) < len(tables_to_include):
            remaining = tables_to_include - set(upload_order)
            print(f"  WARNING: Circular dependencies detected involving tables: {remaining}")
            # Add remaining tables at the end
            upload_order.extend(remaining)

        return upload_order

    def generate_report(self, upload_order: List[str]):
        """
        Generate a validation report with instructions for generated tables.
        Reduces terminal output verbosity.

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
        print(f"Modified Tables (columns added): {len(self.modified_files)}")

        # Report type hint rows
        tables_with_hints = [name for name, table in self.migration_tables.items() if table.had_type_hint_row]
        if tables_with_hints:
            print(f"Tables with type hint rows: {len(tables_with_hints)}")

        # Report excluded tables
        upload_order_set = set(upload_order)
        excluded_tables = [name for name, table in all_tables.items() if name not in upload_order_set]
        if excluded_tables:
            print(f"Tables excluded (empty): {len(excluded_tables)}")

        print(f"Total Tables for Upload: {len(upload_order)}")

        # Summary of data
        print("\nMigration Data Summary:")
        total_rows = 0
        for table_name in upload_order:
            if table_name in all_tables:
                migration_table = all_tables[table_name]
                rows = len(migration_table.data)
                status_parts = []
                if migration_table.is_generated:
                    status_parts.append("GENERATED")
                if migration_table.columns_added:
                    status_parts.append(f"{len(migration_table.columns_added)} columns added")

                status = f" ({', '.join(status_parts)})" if status_parts else ""
                print(f"  {table_name}: {rows} rows{status}")
                total_rows += rows
        print(f"  Total: {total_rows} rows")

        # Validation summary (reduced verbosity)
        if self.validation_errors:
            print(f"\n⚠️  {len(self.validation_errors)} validation warnings found")
            print("See validation_warnings.csv for details")
        else:
            print("\n✅ All validations passed")

        # Save detailed error report if there are errors
        if self.validation_errors:
            error_file = self.data_model_dir / "validation_warnings.csv"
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

        # Save upload order with detailed instructions
        order_file = self.data_model_dir / "upload_order_with_instructions.txt"
        with open(order_file, 'w') as f:
            f.write("Upload Order for DOSS Migration\n")
            f.write("================================\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            if self.modified_files:
                f.write("📝 MODIFIED FILES\n")
                f.write("-" * 30 + "\n")
                f.write("The following files have been modified to add missing columns:\n\n")
                for table_name in self.modified_files:
                    if table_name in self.migration_tables:
                        mt = self.migration_tables[table_name]
                        f.write(f"  • {table_name}.csv\n")
                        f.write(f"    Added columns: {', '.join(mt.columns_added)}\n")
                originals_dir = self.migration_root / 'originals'
                if originals_dir.exists():
                    f.write(f"\nOriginal files backed up to: migration/originals/\n")
                f.write("\n" + "="*50 + "\n\n")

            # Check for type hint rows
            tables_with_hints = [name for name, table in self.migration_tables.items() if table.had_type_hint_row]
            if tables_with_hints:
                f.write("⚠️  TYPE HINT ROWS DETECTED\n")
                f.write("-" * 30 + "\n")
                f.write("The following files contain type hint rows (row 2) that should be removed before upload:\n\n")
                for table_name in sorted(tables_with_hints):
                    f.write(f"  • {table_name}.csv\n")
                f.write("\nType hint rows have been automatically excluded from validation,\n")
                f.write("but you should manually delete them from the CSV files before uploading to DOSS.\n")
                f.write("These rows typically contain values like 'TEXT', 'LOOKUP TO:', 'ENUM:', etc.\n")
                f.write("\n" + "="*50 + "\n\n")

            if self.generated_tables:
                f.write("⚠️  GENERATED FILES\n")
                f.write("-" * 30 + "\n")
                f.write("The following files were auto-generated to satisfy lookup dependencies.\n")
                f.write("Please review and customize them before upload:\n\n")

                for table_name, generated_table in self.generated_tables.items():
                    singles = [data for data in self.missing_lookups.values() if data.target_table == table_name]
                    groups = [data for data in self.missing_lookup_groups.values() if data.target_table == table_name]
                    if not singles and not groups:
                        continue

                    f.write(f"  • {Path(generated_table.file_path).name}\n")

                    for missing_data in singles:
                        f.write(f"    - Column '{missing_data.target_column}' requires {len(missing_data.missing_values)} unique value(s)\n")
                        source_tables = list({ref[0] for ref in missing_data.source_references})
                        if source_tables:
                            f.write(f"    - Referenced by: {', '.join(source_tables[:3])}")
                            if len(source_tables) > 3:
                                f.write(f" and {len(source_tables) - 3} more")
                            f.write("\n")
                        sample_values = list(missing_data.missing_values)[:5]
                        if sample_values:
                            f.write(f"    - Sample values: {', '.join(sample_values)}")
                            if len(missing_data.missing_values) > 5:
                                f.write(f" ... ({len(missing_data.missing_values) - 5} more)")
                            f.write("\n")

                    for group_data in groups:
                        f.write(
                            f"    - Lookup group '{group_data.group_id}' covering columns {', '.join(group_data.target_columns)} "
                            f"requires {len(group_data.rows)} row(s)\n"
                        )
                        referenced_tables = list({ref[0] for row in group_data.rows.values() for ref in row.source_references})
                        if referenced_tables:
                            f.write(f"      Referenced by: {', '.join(referenced_tables[:3])}")
                            if len(referenced_tables) > 3:
                                f.write(f" and {len(referenced_tables) - 3} more")
                            f.write("\n")
                        sample_rows = list(group_data.rows.values())[:2]
                        for idx, group_row in enumerate(sample_rows, start=1):
                            formatted = ", ".join(
                                f"{col}='{group_row.values.get(col, '')}'" for col in group_data.target_columns
                            )
                            f.write(f"      Example {idx}: {formatted}\n")
                    f.write("\n")

                f.write("\n" + "="*50 + "\n\n")

            # Check for excluded tables
            upload_order_set = set(upload_order)
            excluded_tables = sorted([name for name, table in all_tables.items() if name not in upload_order_set])
            if excluded_tables:
                f.write("ℹ️  EXCLUDED TABLES\n")
                f.write("-" * 30 + "\n")
                f.write("The following tables have been excluded from the upload order because they are empty:\n\n")
                for table_name in excluded_tables:
                    f.write(f"  • {table_name}.csv\n")
                f.write("\nThese tables contain no data rows (excluding type hint rows) and are not needed\n")
                f.write("as dependencies for other tables. They will not be uploaded.\n")
                f.write("\n" + "="*50 + "\n\n")

            f.write("📤 UPLOAD ORDER\n")
            f.write("-" * 30 + "\n")
            f.write(f"Upload these {len(upload_order)} tables in the order shown below.\n")
            f.write("Tables are ordered to ensure dependencies are uploaded before tables that reference them.\n\n")

            for i, table_name in enumerate(upload_order, 1):
                if table_name in all_tables:
                    migration_table = all_tables[table_name]
                    f.write(f"{i}. {table_name}")

                    # Add status indicators
                    if migration_table.is_generated:
                        f.write(" [GENERATED]")
                    elif table_name in self.modified_files:
                        f.write(" [MODIFIED]")

                    # Indicate if table has no data but is included as dependency
                    if len(migration_table.data) == 0:
                        f.write(" [EMPTY - included as dependency]")

                    f.write("\n")
                    f.write(f"   File: {Path(migration_table.file_path).name}\n")
                    f.write(f"   Rows: {len(migration_table.data)}\n")

                    deps = migration_table.dependencies.intersection(all_tables.keys())
                    if deps:
                        f.write(f"   Dependencies: {', '.join(sorted(deps))}\n")

                    if migration_table.is_generated:
                        f.write("   ⚠️  Review this generated file before upload\n")
                    elif migration_table.columns_added:
                        f.write(f"   ℹ️  Added columns: {', '.join(migration_table.columns_added)}\n")

                    if len(migration_table.data) == 0:
                        f.write("   ℹ️  This table is empty but included because other tables reference it\n")

                    f.write("\n")

        print(f"\n📁 Output files:")
        print(f"  - Upload order: {order_file.name}")
        if self.validation_errors:
            print(f"  - Validation warnings: validation_warnings.csv")
        originals_dir = self.migration_root / 'originals'
        if originals_dir.exists():
            print(f"  - Original files backed up to: migration/originals/")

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

        # Add missing columns to existing files
        self.add_missing_columns()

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
    parser = argparse.ArgumentParser(
        description="Validate migration CSV files against a DOSS data model",
    )
    parser.add_argument(
        "data_model_directory",
        help="Path to the extracted data model directory containing migration CSVs",
    )
    parser.add_argument(
        "--force-correct",
        action="store_true",
        help=(
            "Copy the data model directory to '<name>-FORCED_VALID' and apply automatic"
            " corrections (add missing columns, generate lookup rows)."
        ),
    )

    args = parser.parse_args()

    data_model_path = Path(args.data_model_directory).resolve()

    if not data_model_path.exists():
        print(f"ERROR: Directory '{data_model_path}' does not exist")
        sys.exit(1)

    working_path = data_model_path

    if args.force_correct:
        forced_path = data_model_path.parent / f"{data_model_path.name}-FORCED_VALID"
        if forced_path.exists():
            print(f"ERROR: Forced-validation directory '{forced_path}' already exists. Remove it or choose a different location.")
            sys.exit(1)

        print(f"Creating forced-validation copy at {forced_path}...")
        shutil.copytree(str(data_model_path), str(forced_path))
        working_path = forced_path
        print("Running validation with automatic corrections in forced-validation directory.")
    else:
        print("Running in validation-only mode; source files will not be modified.")

    # Run validation
    validator = MigrationValidator(str(working_path), force_correct=args.force_correct)
    success = validator.run()

    if success:
        print("\n✅ Migration validation completed!")
        print("Review generated files and follow the upload order.")
        sys.exit(0)
    else:
        print("\n❌ Migration validation encountered critical errors.")
        print("Please review and fix the issues before uploading.")
        sys.exit(1)


if __name__ == "__main__":
    main()