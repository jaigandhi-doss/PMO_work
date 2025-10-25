"""
Generate JavaScript code from Python schema objects
"""

import json
from typing import Dict, List
from .schema_parser import TableSchema, ColumnSchema


class JavaScriptGenerator:
    """
    Generate JavaScript object literals from Python data structures
    """

    @staticmethod
    def generate_schema_object(tables: Dict[str, TableSchema]) -> str:
        """
        Generate JavaScript SCHEMA constant

        Args:
            tables: Dictionary of table schemas

        Returns:
            JavaScript code string
        """
        lines = ['const SCHEMA = {']

        for table_name in sorted(tables.keys()):
            table = tables[table_name]
            lines.append(f"  '{JavaScriptGenerator._escape_js_string(table_name)}': {{")
            lines.append('    columns: {')

            for column_name in sorted(table.columns.keys()):
                column = table.columns[column_name]
                lines.extend(JavaScriptGenerator._generate_column_object(column, indent=6))

            lines.append('    }')
            lines.append('  },')
            lines.append('')

        lines.append('};')
        return '\n'.join(lines)

    @staticmethod
    def _generate_column_object(column: ColumnSchema, indent: int = 6) -> List[str]:
        """Generate JavaScript object for a single column"""
        ind = ' ' * indent
        lines = []

        lines.append(f"{ind}'{JavaScriptGenerator._escape_js_string(column.name)}': {{")

        # Type
        lines.append(f"{ind}  type: '{column.field_type}',")

        # Required
        lines.append(f"{ind}  required: {str(column.required).lower()},")

        # Lookup info
        if column.lookup_table:
            lines.append(
                f"{ind}  lookupTable: '{JavaScriptGenerator._escape_js_string(column.lookup_table)}',"
            )
            lines.append(
                f"{ind}  lookupColumn: '{JavaScriptGenerator._escape_js_string(column.lookup_column)}',"
            )

        # Enum options
        if column.enum_options:
            options_str = ', '.join([
                f"'{JavaScriptGenerator._escape_js_string(opt)}'"
                for opt in column.enum_options
            ])
            lines.append(f"{ind}  options: [{options_str}],")

        # Description
        if column.description:
            desc = JavaScriptGenerator._escape_js_string(column.description)
            lines.append(f"{ind}  description: '{desc}'")

        lines.append(f"{ind}}},")

        return lines

    @staticmethod
    def generate_dependencies_object(dependencies: Dict[str, List[str]]) -> str:
        """
        Generate JavaScript DEPENDENCIES constant

        Args:
            dependencies: Dictionary mapping table name to list of dependency table names

        Returns:
            JavaScript code string
        """
        lines = ['const DEPENDENCIES = {']

        for table_name in sorted(dependencies.keys()):
            deps = dependencies[table_name]
            deps_str = ', '.join([
                f"'{JavaScriptGenerator._escape_js_string(dep)}'"
                for dep in sorted(deps)
            ])
            table_name_escaped = JavaScriptGenerator._escape_js_string(table_name)
            lines.append(f"  '{table_name_escaped}': [{deps_str}],")

        lines.append('};')
        return '\n'.join(lines)

    @staticmethod
    def generate_parent_child_object(tables: Dict[str, TableSchema]) -> str:
        """
        Generate JavaScript PARENT_CHILD_RELATIONSHIPS constant

        Args:
            tables: Dictionary of table schemas

        Returns:
            JavaScript code string
        """
        lines = ['const PARENT_CHILD_RELATIONSHIPS = {']

        for table_name in sorted(tables.keys()):
            table = tables[table_name]
            if table.parent_table:
                table_name_escaped = JavaScriptGenerator._escape_js_string(table_name)
                parent_escaped = JavaScriptGenerator._escape_js_string(table.parent_table)
                lines.append(f"  '{table_name_escaped}': '{parent_escaped}',")

        lines.append('};')
        return '\n'.join(lines)

    @staticmethod
    def _escape_js_string(s: str) -> str:
        """
        Escape a string for use in JavaScript string literal

        Handles:
        - Single quotes
        - Double quotes
        - Backslashes
        - Newlines
        - Tabs
        """
        if not s:
            return ''

        # Replace backslashes first (must be first!)
        s = s.replace('\\', '\\\\')
        # Replace quotes
        s = s.replace("'", "\\'")
        s = s.replace('"', '\\"')
        # Replace newlines and tabs
        s = s.replace('\n', '\\n')
        s = s.replace('\r', '\\r')
        s = s.replace('\t', '\\t')

        return s

    @staticmethod
    def generate_metadata_object(org_name: str, generated_date: str, table_count: int, column_count: int) -> str:
        """
        Generate JavaScript METADATA constant

        Args:
            org_name: Organization name
            generated_date: Generation timestamp
            table_count: Number of tables
            column_count: Number of columns

        Returns:
            JavaScript code string
        """
        org_name_escaped = JavaScriptGenerator._escape_js_string(org_name)
        generated_date_escaped = JavaScriptGenerator._escape_js_string(generated_date)

        return f"""const METADATA = {{
  organizationName: '{org_name_escaped}',
  generatedDate: '{generated_date_escaped}',
  tableCount: {table_count},
  columnCount: {column_count},
  version: '1.0.0'
}};"""
