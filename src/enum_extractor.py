"""
Enum field extraction module for DOSS data model
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
import json
from pathlib import Path

from data_model import Table, Column, DataModel


@dataclass
class EnumField:
    """Represents an enum field with its allowed options"""
    table_id: str
    table_name: str
    column_id: str
    column_name: str
    options: List[str] = field(default_factory=list)

    @property
    def fully_qualified_name(self) -> str:
        """Get fully qualified field name"""
        return f"{self.table_name}.{self.column_name}"

    @property
    def option_count(self) -> int:
        """Get count of enum options"""
        return len(self.options)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation"""
        return {
            'table_id': self.table_id,
            'table_name': self.table_name,
            'column_id': self.column_id,
            'column_name': self.column_name,
            'options': self.options,
            'option_count': self.option_count
        }


class EnumExtractor:
    """Extract and analyze enum fields from DOSS data model"""

    def __init__(self, data_model: DataModel = None):
        """
        Initialize enum extractor.

        Args:
            data_model: Optional DataModel object to extract from
        """
        self.data_model = data_model
        self.enum_fields: List[EnumField] = []
        self._enum_fields_by_table: Dict[str, List[EnumField]] = {}
        self._all_enum_values: Set[str] = set()

    def extract_from_data_model(self, data_model: DataModel = None) -> List[EnumField]:
        """
        Extract enum fields from a DataModel object.

        Args:
            data_model: DataModel to extract from (or use self.data_model)

        Returns:
            List of EnumField objects
        """
        model = data_model or self.data_model
        if not model:
            raise ValueError("No data model provided")

        self.enum_fields = []
        self._enum_fields_by_table = {}
        self._all_enum_values = set()

        for table_id, table in model.tables.items():
            table_enums = self._extract_enums_from_table(table)
            if table_enums:
                self.enum_fields.extend(table_enums)
                self._enum_fields_by_table[table_id] = table_enums

        return self.enum_fields

    def extract_from_schema_directory(self, schema_dir: str) -> List[EnumField]:
        """
        Extract enum fields from a directory of schema JSON files.

        Args:
            schema_dir: Path to directory containing schema JSON files

        Returns:
            List of EnumField objects
        """
        schema_path = Path(schema_dir)
        if not schema_path.exists():
            raise ValueError(f"Schema directory does not exist: {schema_dir}")

        self.enum_fields = []
        self._enum_fields_by_table = {}
        self._all_enum_values = set()

        for json_file in schema_path.glob("*.json"):
            with open(json_file, 'r', encoding='utf-8') as f:
                schema = json.load(f)
                enums = self._extract_enums_from_schema(schema)
                if enums:
                    self.enum_fields.extend(enums)
                    # Extract table ID from filename if available
                    if '_' in json_file.stem:
                        parts = json_file.stem.split('_')
                        if len(parts) >= 2:
                            table_id = parts[-1]  # Last part is usually the ID
                            self._enum_fields_by_table[table_id] = enums

        return self.enum_fields

    def _extract_enums_from_table(self, table: Table) -> List[EnumField]:
        """
        Extract enum fields from a Table object.

        Args:
            table: Table to extract from

        Returns:
            List of EnumField objects for this table
        """
        enum_fields = []

        for column in table.columns:
            # Check if column is an enum (either by type or by having options)
            if column.is_enum and column.enum_options:
                enum_field = EnumField(
                    table_id=table.id,
                    table_name=table.name,
                    column_id=column.id,
                    column_name=column.name,
                    options=column.enum_options
                )
                enum_fields.append(enum_field)
                self._all_enum_values.update(column.enum_options)

        return enum_fields

    def _extract_enums_from_schema(self, schema: Dict[str, Any]) -> List[EnumField]:
        """
        Extract enum fields from a schema dictionary.

        Args:
            schema: Schema dictionary from JSON file

        Returns:
            List of EnumField objects for this schema
        """
        enum_fields = []

        table_name = schema.get('tableName', '')
        table_id = schema.get('id', '')

        for column in schema.get('columns', []):
            column_type = column.get('type', '')
            enum_options = column.get('enumOptions', [])

            # Check if this is an enum field (either by type or by having options)
            if column_type == 'ENUM' or (enum_options and len(enum_options) > 0):
                enum_field = EnumField(
                    table_id=table_id,
                    table_name=table_name,
                    column_id=column.get('id', ''),
                    column_name=column.get('columnName', ''),
                    options=enum_options
                )
                enum_fields.append(enum_field)
                self._all_enum_values.update(enum_options)

        return enum_fields

    def _get_enum_options_from_column(self, column: Column) -> List[str]:
        """
        Extract enum options from a Column object.

        Args:
            column: Column to extract options from

        Returns:
            List of enum option strings
        """
        # Enum options are now stored directly in the Column object
        return column.enum_options

    def get_enums_by_table(self, table_id: str) -> List[EnumField]:
        """
        Get all enum fields for a specific table.

        Args:
            table_id: ID of the table

        Returns:
            List of EnumField objects for that table
        """
        return self._enum_fields_by_table.get(table_id, [])

    def get_all_unique_enum_values(self) -> List[str]:
        """
        Get all unique enum values across all tables.

        Returns:
            Sorted list of unique enum values
        """
        return sorted(list(self._all_enum_values))

    def get_enum_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about enum fields in the data model.

        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_enum_fields': len(self.enum_fields),
            'tables_with_enums': len(self._enum_fields_by_table),
            'total_unique_values': len(self._all_enum_values),
            'avg_options_per_field': 0,
            'max_options': 0,
            'min_options': 0,
            'fields_by_option_count': {}
        }

        if self.enum_fields:
            option_counts = [field.option_count for field in self.enum_fields]
            stats['avg_options_per_field'] = sum(option_counts) / len(option_counts)
            stats['max_options'] = max(option_counts)
            stats['min_options'] = min(option_counts)

            # Count fields by option count
            for count in option_counts:
                stats['fields_by_option_count'][count] = stats['fields_by_option_count'].get(count, 0) + 1

        return stats

    def export_to_csv(self, output_file: str):
        """
        Export enum fields to CSV format.

        Args:
            output_file: Path to output CSV file
        """
        import csv

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Write header
            writer.writerow(['Table ID', 'Table Name', 'Column ID', 'Column Name', 'Option Count', 'Options'])

            # Write enum fields
            for enum_field in sorted(self.enum_fields, key=lambda x: (x.table_name, x.column_name)):
                writer.writerow([
                    enum_field.table_id,
                    enum_field.table_name,
                    enum_field.column_id,
                    enum_field.column_name,
                    enum_field.option_count,
                    ', '.join(enum_field.options)
                ])

    def export_to_json(self, output_file: str):
        """
        Export enum fields to JSON format.

        Args:
            output_file: Path to output JSON file
        """
        output = {
            'enum_fields': [field.to_dict() for field in self.enum_fields],
            'statistics': self.get_enum_statistics(),
            'all_unique_values': self.get_all_unique_enum_values()
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2)

    def print_summary(self):
        """Print a summary of enum fields found."""
        print(f"\n{'='*60}")
        print("ENUM FIELD EXTRACTION SUMMARY")
        print(f"{'='*60}")

        stats = self.get_enum_statistics()
        print(f"Total enum fields found: {stats['total_enum_fields']}")
        print(f"Tables with enum fields: {stats['tables_with_enums']}")
        print(f"Unique enum values: {stats['total_unique_values']}")

        if self.enum_fields:
            print(f"Average options per field: {stats['avg_options_per_field']:.1f}")
            print(f"Max options in a field: {stats['max_options']}")
            print(f"Min options in a field: {stats['min_options']}")

            print(f"\n{'='*60}")
            print("ENUM FIELDS BY TABLE:")
            print(f"{'='*60}")

            for table_id, table_enums in self._enum_fields_by_table.items():
                if table_enums:
                    print(f"\n{table_enums[0].table_name}:")
                    for enum_field in table_enums:
                        print(f"  - {enum_field.column_name}: {enum_field.option_count} options")
                        if enum_field.option_count <= 10:
                            print(f"    Options: {', '.join(enum_field.options)}")
                        else:
                            print(f"    Options: {', '.join(enum_field.options[:5])}... (+{enum_field.option_count - 5} more)")