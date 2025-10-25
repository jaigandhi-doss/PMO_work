"""
Parse DOSS data model from CSV files
"""

import csv
from pathlib import Path
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field


@dataclass
class ColumnSchema:
    """Schema definition for a single column"""
    name: str
    field_type: str
    required: bool = False
    lookup_table: Optional[str] = None
    lookup_column: Optional[str] = None
    enum_options: List[str] = field(default_factory=list)
    description: str = ""


@dataclass
class TableSchema:
    """Schema definition for a table"""
    name: str
    columns: Dict[str, ColumnSchema] = field(default_factory=dict)
    parent_table: Optional[str] = None

    def add_column(self, column: ColumnSchema):
        """Add a column to the table"""
        self.columns[column.name] = column


class DataModelSchemaParser:
    """
    Parse DOSS data model from extracted CSV files
    """

    def __init__(self, data_model_dir: Path):
        """
        Initialize parser with data model directory

        Args:
            data_model_dir: Path to extracted data model directory
        """
        self.data_model_dir = Path(data_model_dir)
        self.tables: Dict[str, TableSchema] = {}
        self.enum_options: Dict[str, Dict[str, List[str]]] = {}

    def parse(self, table_filter: Optional[Set[str]] = None) -> Dict[str, TableSchema]:
        """
        Parse the data model and return table schemas

        Args:
            table_filter: Optional set of table names to include (None = all tables)

        Returns:
            Dictionary mapping table name to TableSchema
        """
        print(f"Parsing data model from {self.data_model_dir}...")

        # Find and load reference CSV
        reference_csv = self._find_reference_csv()
        if not reference_csv:
            raise FileNotFoundError(
                f"Could not find tables_and_fields_reference.csv in {self.data_model_dir}"
            )

        print(f"  Loading schema from {reference_csv.name}")
        self._parse_reference_csv(reference_csv, table_filter)

        # Load enum options if available
        enum_csv = self._find_enum_csv()
        if enum_csv:
            print(f"  Loading enum options from {enum_csv.name}")
            self._parse_enum_csv(enum_csv)
            self._merge_enum_options()

        print(f"  Parsed {len(self.tables)} tables")
        return self.tables

    def _find_reference_csv(self) -> Optional[Path]:
        """Find the tables and fields reference CSV"""
        patterns = [
            '*_tables_and_fields.csv',
            '*_complete_tables_and_fields.csv',
            'tables_and_fields.csv',
            'Tables_and_Fields_Reference.csv'
        ]

        for pattern in patterns:
            matches = list(self.data_model_dir.glob(pattern))
            if matches:
                return matches[0]

        return None

    def _find_enum_csv(self) -> Optional[Path]:
        """Find the enum analysis CSV if it exists"""
        enum_paths = [
            self.data_model_dir / 'enum_analysis' / 'enum_fields.csv',
            self.data_model_dir / 'enum_fields.csv'
        ]

        for path in enum_paths:
            if path.exists():
                return path

        return None

    def _parse_reference_csv(self, csv_path: Path, table_filter: Optional[Set[str]]):
        """Parse the main reference CSV"""
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                table_name = row.get('Table Name', '').strip()
                field_name = row.get('Field Name', '').strip()

                if not table_name or not field_name:
                    continue

                # Filter tables if specified
                if table_filter and table_name not in table_filter:
                    continue

                # Get or create table
                if table_name not in self.tables:
                    table = TableSchema(name=table_name)

                    # Set parent table if this is a child
                    parent_name = row.get('Is Child Of (Table Name)', '').strip()
                    if parent_name:
                        table.parent_table = parent_name

                    self.tables[table_name] = table
                else:
                    table = self.tables[table_name]

                # Create column schema
                field_type = row.get('Field Type', '').strip()
                is_required = row.get('Field Required?', '').strip().upper() == 'TRUE'

                column = ColumnSchema(
                    name=field_name,
                    field_type=field_type,
                    required=is_required
                )

                # Add lookup information if present
                lookup_table = row.get('Field Looks Up to Table (Name)', '').strip()
                lookup_column = row.get('Field Looks Up to Field (Name)', '').strip()
                if lookup_table and lookup_column:
                    column.lookup_table = lookup_table
                    column.lookup_column = lookup_column

                # Generate description from field info
                column.description = self._generate_column_description(column)

                table.add_column(column)

    def _parse_enum_csv(self, csv_path: Path):
        """Parse enum options from enum_fields.csv"""
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                table_name = row.get('Table Name', '').strip()
                column_name = row.get('Column Name', '').strip()
                options_str = row.get('Options', '').strip()

                if not table_name or not column_name or not options_str:
                    continue

                # Parse comma-separated options
                options = [opt.strip() for opt in options_str.split(',')]

                if table_name not in self.enum_options:
                    self.enum_options[table_name] = {}

                self.enum_options[table_name][column_name] = options

    def _merge_enum_options(self):
        """Merge enum options into table schemas"""
        for table_name, columns in self.enum_options.items():
            if table_name not in self.tables:
                continue

            table = self.tables[table_name]
            for column_name, options in columns.items():
                if column_name in table.columns:
                    table.columns[column_name].enum_options = options
                    # Update type to ENUM if not already
                    if table.columns[column_name].field_type.upper() != 'ENUM':
                        table.columns[column_name].field_type = 'ENUM'

    def _generate_column_description(self, column: ColumnSchema) -> str:
        """Generate human-readable description for column"""
        field_type = column.field_type.upper()

        # Build base description
        if 'LOOKUP' in field_type and column.lookup_table:
            desc = f"LOOKUP TO: {column.lookup_column} ON {column.lookup_table}"
        elif field_type == 'ENUM':
            desc = "ENUM (options to be loaded)"
        elif field_type == 'TEXT' or field_type == 'STRING':
            desc = "TEXT"
        elif field_type == 'NUMBER' or field_type == 'INTEGER':
            desc = "NUMBER"
        elif field_type == 'DATE':
            desc = "DATE (YYYY-MM-DD)"
        elif field_type == 'EMAIL':
            desc = "EMAIL"
        elif field_type == 'URL':
            desc = "URL"
        elif field_type == 'BOOLEAN' or field_type == 'BOOL':
            desc = "TRUE/FALSE"
        else:
            desc = field_type

        # Prepend REQUIRED if needed
        if column.required:
            desc = f"REQUIRED - {desc}"

        return desc

    def get_table_names(self) -> List[str]:
        """Get sorted list of all table names"""
        return sorted(self.tables.keys())

    def get_column_count(self) -> int:
        """Get total number of columns across all tables"""
        return sum(len(table.columns) for table in self.tables.values())
