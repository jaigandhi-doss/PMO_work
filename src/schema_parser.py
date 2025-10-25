"""
RJSF schema parsing module for extracting table and column information
"""

from typing import Dict, Any, List, Optional, Tuple
from data_model import Table, Column, Workspace


class SchemaParser:
    """Parse RJSF schemas and extract structured data"""

    @staticmethod
    def parse_table_schema(schema: Dict[str, Any], table_id: str = None, table_name: str = None) -> Table:
        """
        Parse a complete table schema from downloadTableJson response.

        Args:
            schema: The schema dictionary from downloadTableJson
            table_id: Optional table ID if not in schema
            table_name: Optional table name if not in schema

        Returns:
            Table object with all columns parsed
        """
        # Extract basic table info
        table_id = table_id or schema.get('id', '')
        table_name = table_name or schema.get('name', schema.get('title', ''))

        table = Table(id=table_id, name=table_name, raw_schema=schema)

        # Parse columns from the schema
        if 'columns' in schema:
            # Handle the columns array format (from downloadTableJson)
            table.columns = SchemaParser._parse_columns_from_array(schema['columns'])
            # Also store table name if present
            if 'tableName' in schema:
                table.name = schema['tableName']
        elif 'properties' in schema:
            table.columns = SchemaParser._parse_columns_from_properties(schema['properties'])
        elif 'items' in schema and isinstance(schema['items'], dict) and 'properties' in schema['items']:
            # Handle array-type schemas
            table.columns = SchemaParser._parse_columns_from_properties(schema['items']['properties'])

        # Extract parent table info if present
        if 'parentTable' in schema:
            parent_info = schema['parentTable']
            if isinstance(parent_info, dict):
                table.parent_table_id = parent_info.get('id')
                table.parent_table_name = parent_info.get('name')
            elif isinstance(parent_info, str):
                table.parent_table_id = parent_info

        # Extract child table IDs if present
        if 'childTables' in schema:
            child_tables = schema['childTables']
            if isinstance(child_tables, list):
                for child in child_tables:
                    if isinstance(child, dict):
                        table.child_table_ids.append(child.get('id', ''))
                        table.child_table_names.append(child.get('name', ''))
                    elif isinstance(child, str):
                        table.child_table_ids.append(child)

        return table

    @staticmethod
    def _parse_columns_from_array(columns_array: List[Dict[str, Any]]) -> List[Column]:
        """
        Parse columns from columns array format (from downloadTableJson).

        Args:
            columns_array: Array of column definitions

        Returns:
            List of Column objects
        """
        columns = []

        for col_def in columns_array:
            # Extract column information
            column_name = col_def.get('columnName', '')
            column_type = col_def.get('type', 'TEXT')
            enum_options = col_def.get('enumOptions', [])
            is_nullable = col_def.get('isNullable', True)

            # Note: Column IDs are not available in this format
            # They need to come from the getTable query
            column = Column(
                id='',  # Will be populated from getTable response
                name=column_name,
                type=column_type,
                enum_options=enum_options,
                is_nullable=is_nullable,
                raw_schema=col_def
            )

            # Handle LOOKUP columns
            if column_type == 'LOOKUP' or 'lookupColumn' in col_def:
                lookup_col = col_def.get('lookupColumn', {})
                if isinstance(lookup_col, dict):
                    lookup_col_info = lookup_col.get('column', {})
                    lookup_table_info = lookup_col.get('table', {})

                    group_value = lookup_col.get('group')
                    if group_value is not None:
                        column.lookup_group_id = str(group_value)

                    if isinstance(lookup_col_info, dict):
                        column.lookup_column_id = lookup_col_info.get('id', '')
                        column.lookup_column_name = lookup_col_info.get('name', '')

                    if isinstance(lookup_table_info, dict):
                        column.lookup_table_id = lookup_table_info.get('id', '')
                        column.lookup_table_name = lookup_table_info.get('name', '')

            columns.append(column)

        return columns

    @staticmethod
    def _parse_columns_from_properties(properties: Dict[str, Any]) -> List[Column]:
        """
        Parse columns from schema properties.

        Args:
            properties: The properties section of a schema

        Returns:
            List of Column objects
        """
        columns = []

        for field_key, field_schema in properties.items():
            column = SchemaParser._parse_single_column(field_key, field_schema)
            if column:
                columns.append(column)

        return columns

    @staticmethod
    def _parse_single_column(field_id: str, field_schema: Dict[str, Any]) -> Optional[Column]:
        """
        Parse a single column from its schema definition.

        Args:
            field_id: The field/column ID
            field_schema: The schema definition for this field

        Returns:
            Column object or None if parsing fails
        """
        # Extract basic column info
        column_name = field_schema.get('title', field_id)
        column_type = SchemaParser._determine_column_type(field_schema)

        column = Column(
            id=field_id,
            name=column_name,
            type=column_type,
            raw_schema=field_schema
        )

        # Extract enum options if present
        enum_options = field_schema.get('enumOptions', [])
        if enum_options:
            column.enum_options = enum_options
            if column_type != 'ENUM':
                column.type = 'ENUM'

        # Handle LOOKUP columns
        if column_type in ["LOOKUP", "lookup"]:
            lookup_info = SchemaParser._extract_lookup_info(field_schema)
            if lookup_info:
                column.lookup_table_id = lookup_info[0]
                column.lookup_table_name = lookup_info[1]
                column.lookup_column_id = lookup_info[2]
                column.lookup_column_name = lookup_info[3]

        # Handle ARRAY<LOOKUP> columns
        elif column_type in ["ARRAY<LOOKUP>", "array"] and 'items' in field_schema:
            items_schema = field_schema['items']
            if isinstance(items_schema, dict):
                lookup_info = SchemaParser._extract_lookup_info(items_schema)
                if lookup_info:
                    column.lookup_table_id = lookup_info[0]
                    column.lookup_table_name = lookup_info[1]
                    column.lookup_column_id = lookup_info[2]
                    column.lookup_column_name = lookup_info[3]
                    column.type = "ARRAY<LOOKUP>"

        return column

    @staticmethod
    def _determine_column_type(field_schema: Dict[str, Any]) -> str:
        """
        Determine the column type from its schema.

        Args:
            field_schema: The field schema

        Returns:
            String representation of the column type
        """
        # Check for explicit type
        if 'columnType' in field_schema:
            return field_schema['columnType']

        # Check for RJSF type
        schema_type = field_schema.get('type', '')

        # Check for lookup indicators
        if 'lookupTableId' in field_schema or 'relatedTable' in field_schema:
            return "LOOKUP"

        # Check for array of lookups
        if schema_type == 'array' and 'items' in field_schema:
            items = field_schema['items']
            if isinstance(items, dict):
                if 'lookupTableId' in items or 'relatedTable' in items:
                    return "ARRAY<LOOKUP>"

        # Map JSON schema types to our types
        type_mapping = {
            'string': 'TEXT',
            'number': 'NUMBER',
            'integer': 'NUMBER',
            'boolean': 'BOOLEAN',
            'array': 'ARRAY',
            'object': 'OBJECT'
        }

        return type_mapping.get(schema_type, schema_type.upper() if schema_type else 'TEXT')

    @staticmethod
    def _extract_lookup_info(schema: Dict[str, Any]) -> Optional[Tuple[str, str, str, str]]:
        """
        Extract lookup information from a schema.

        Args:
            schema: The field or items schema containing lookup info

        Returns:
            Tuple of (table_id, table_name, column_id, column_name) or None
        """
        table_id = None
        table_name = None
        column_id = None
        column_name = None

        # Try different possible locations for lookup info
        if 'lookupTableId' in schema:
            table_id = schema['lookupTableId']
        elif 'relatedTable' in schema:
            related = schema['relatedTable']
            if isinstance(related, dict):
                table_id = related.get('id')
                table_name = related.get('name')
            elif isinstance(related, str):
                table_id = related

        # Extract column info if available
        if 'lookupColumnId' in schema:
            column_id = schema['lookupColumnId']
        elif 'lookupColumn' in schema:
            lookup_col = schema['lookupColumn']
            if isinstance(lookup_col, dict):
                column_id = lookup_col.get('id')
                column_name = lookup_col.get('name')
            elif isinstance(lookup_col, str):
                column_id = lookup_col
        elif 'relatedColumn' in schema:
            related_col = schema['relatedColumn']
            if isinstance(related_col, dict):
                column_id = related_col.get('id')
                column_name = related_col.get('name')
            elif isinstance(related_col, str):
                column_id = related_col

        # Also check for references in oneOf/anyOf structures
        if not table_id:
            for key in ['oneOf', 'anyOf']:
                if key in schema and isinstance(schema[key], list):
                    for option in schema[key]:
                        if isinstance(option, dict) and 'const' in option:
                            # This might contain the lookup ID
                            pass

        if table_id:
            return (table_id, table_name or '', column_id or '', column_name or '')
        return None

    @staticmethod
    def parse_table_detail_response(response: Dict[str, Any]) -> Tuple[Table, List[str]]:
        """
        Parse a getTable GraphQL response.

        Args:
            response: The complete GraphQL response

        Returns:
            Tuple of (Table object, list of child table IDs)
        """
        if not response or 'data' not in response or 'table' not in response['data']:
            return None, []

        table_data = response['data']['table']
        if not table_data:
            return None, []

        table = Table(
            id=table_data.get('id', ''),
            name=table_data.get('name', ''),
            slug=table_data.get('slug')
        )

        # Parse parent table info
        parent_data = table_data.get('parentTable')
        if parent_data and isinstance(parent_data, dict):
            table.parent_table_id = parent_data.get('id')
            table.parent_table_name = parent_data.get('name')
            table.parent_table_slug = parent_data.get('slug')

        # Parse columns with full details
        columns_data = table_data.get('columns', [])
        for col_data in columns_data:
            # Get the actual column type from the response
            column_type = col_data.get('type', 'TEXT')
            is_nullable = col_data.get('isNullable', True)

            column = Column(
                id=col_data.get('id', ''),
                name=col_data.get('name', ''),
                slug=col_data.get('slug'),
                type=column_type,
                is_nullable=is_nullable,
                order=col_data.get('order', 0)
            )

            # Extract enum options if present
            enum_options = col_data.get('enumOptions', [])
            if enum_options:
                column.enum_options = enum_options
                if column_type != 'ENUM':
                    column.type = 'ENUM'

            # Handle LOOKUP columns
            lookup_col = col_data.get('lookupColumn')
            lookup_group = col_data.get('lookupColumnGroup')

            if lookup_col and isinstance(lookup_col, dict):
                # Direct lookup column
                column.lookup_column_id = lookup_col.get('id')
                column.lookup_column_name = lookup_col.get('name')
                column.lookup_column_slug = lookup_col.get('slug')

                group_value = lookup_col.get('group')
                if group_value is not None:
                    column.lookup_group_id = str(group_value)

                lookup_table = lookup_col.get('table')
                if lookup_table and isinstance(lookup_table, dict):
                    column.lookup_table_id = lookup_table.get('id')
                    column.lookup_table_name = lookup_table.get('name')
                    column.lookup_table_slug = lookup_table.get('slug')
                    # Mark as LOOKUP type if not already
                    if column_type == 'ARRAY':
                        column.type = 'ARRAY<LOOKUP>'
                    elif column_type not in ['LOOKUP', 'ARRAY<LOOKUP>']:
                        column.type = 'LOOKUP'

            elif lookup_group and isinstance(lookup_group, dict):
                # Lookup column group
                lookup_table = lookup_group.get('lookupTable')
                if lookup_table and isinstance(lookup_table, dict):
                    column.lookup_table_id = lookup_table.get('id')
                    column.lookup_table_name = lookup_table.get('name')
                    column.lookup_table_slug = lookup_table.get('slug')

                group_identifier = lookup_group.get('id') or lookup_group.get('groupKey')
                if group_identifier:
                    column.lookup_group_id = str(group_identifier)

                group_label = lookup_group.get('name') or lookup_group.get('label')
                if group_label:
                    column.lookup_group_label = group_label

                    # Use first column from group if available
                    group_columns = lookup_group.get('columns', [])
                    if group_columns and isinstance(group_columns[0], dict):
                        column.lookup_column_id = group_columns[0].get('id')
                        column.lookup_column_name = group_columns[0].get('name')
                        column.lookup_column_slug = group_columns[0].get('slug')

                    # Mark as LOOKUP type if not already
                    if column_type == 'ARRAY':
                        column.type = 'ARRAY<LOOKUP>'
                    elif column_type not in ['LOOKUP', 'ARRAY<LOOKUP>']:
                        column.type = 'LOOKUP'

            table.columns.append(column)

        # Extract child table IDs and names
        child_table_ids = []
        child_tables_data = table_data.get('childTables', [])
        for child in child_tables_data:
            if isinstance(child, dict):
                child_id = child.get('id')
                child_name = child.get('name', '')
                child_slug = child.get('slug', '')
                if child_id:
                    child_table_ids.append(child_id)
                    table.child_table_ids.append(child_id)
                    table.child_table_names.append(child_name)
                    table.child_table_slugs.append(child_slug)
            elif isinstance(child, str):
                child_table_ids.append(child)
                table.child_table_ids.append(child)

        return table, child_table_ids

    @staticmethod
    def parse_tables_list_response(response: Dict[str, Any]) -> List[Table]:
        """
        Parse a getTables GraphQL response.

        Args:
            response: The complete GraphQL response

        Returns:
            List of Table objects (basic info only)
        """
        tables = []

        if not response or 'data' not in response or 'tables' not in response['data']:
            return tables

        tables_data = response['data']['tables']
        if not isinstance(tables_data, list):
            return tables

        for table_data in tables_data:
            table = Table(
                id=table_data.get('id', ''),
                name=table_data.get('name', ''),
                slug=table_data.get('slug'),
                icon_id=(table_data.get('icon') or {}).get('id') if table_data.get('icon') else None
            )

            # Parse basic column info
            columns_data = table_data.get('columns', [])
            for col_data in columns_data:
                column = Column(
                    id=col_data.get('id', ''),
                    name=col_data.get('name', ''),
                    slug=col_data.get('slug'),
                    type='TEXT'  # Default, will be updated from schema
                )
                table.columns.append(column)

            tables.append(table)

        return tables

    @staticmethod
    def parse_workspace_response(response: Dict[str, Any]) -> Workspace:
        """
        Parse a workspace GraphQL response.

        Args:
            response: The workspace response data

        Returns:
            Workspace object
        """
        if not response or 'data' not in response:
            return None

        workspace_data = response.get('data', {}).get('workspace') or response.get('data', {}).get('workspaces', [])

        if isinstance(workspace_data, dict):
            # Single workspace
            workspace = Workspace(
                id=workspace_data.get('id', ''),
                name=workspace_data.get('name', '')
            )

            tables_data = workspace_data.get('tables', [])
            for table in tables_data:
                if isinstance(table, dict):
                    workspace.table_ids.append(table.get('id', ''))
                    workspace.table_names.append(table.get('name', ''))
                elif isinstance(table, str):
                    workspace.table_ids.append(table)

            return workspace

        elif isinstance(workspace_data, list):
            # Multiple workspaces - return first one for now
            # This method should be called per workspace
            if workspace_data:
                return SchemaParser.parse_workspace_response({'data': {'workspace': workspace_data[0]}})

        return None

    @staticmethod
    def merge_table_with_schema(table: Table, schema: Dict[str, Any]) -> Table:
        """
        Merge a table object with additional schema information.

        Args:
            table: Existing Table object
            schema: Schema data from downloadTableJson

        Returns:
            Updated Table object with merged information
        """
        # Parse the schema
        schema_table = SchemaParser.parse_table_schema(schema, table.id, table.name)

        # Merge column information
        # Try to match by ID first, then by name
        column_map_by_id = {col.id: col for col in table.columns if col.id}
        column_map_by_name = {col.name: col for col in table.columns}

        for schema_col in schema_table.columns:
            existing_col = None

            # Try to find matching column
            if schema_col.id and schema_col.id in column_map_by_id:
                existing_col = column_map_by_id[schema_col.id]
            elif schema_col.name in column_map_by_name:
                existing_col = column_map_by_name[schema_col.name]

            if existing_col:
                # Update existing column with schema info
                # Update type if schema has more specific type
                if schema_col.type and (existing_col.type == 'TEXT' or schema_col.type == 'ENUM'):
                    existing_col.type = schema_col.type

                # IMPORTANT: Merge enum options
                if schema_col.enum_options:
                    existing_col.enum_options = schema_col.enum_options

                # Update lookup info if not already set
                if not existing_col.lookup_table_id and schema_col.lookup_table_id:
                    existing_col.lookup_table_id = schema_col.lookup_table_id
                    existing_col.lookup_table_name = schema_col.lookup_table_name
                    existing_col.lookup_column_id = schema_col.lookup_column_id
                    existing_col.lookup_column_name = schema_col.lookup_column_name

                if not existing_col.lookup_group_id and schema_col.lookup_group_id:
                    existing_col.lookup_group_id = schema_col.lookup_group_id
                if not existing_col.lookup_group_label and schema_col.lookup_group_label:
                    existing_col.lookup_group_label = schema_col.lookup_group_label

                existing_col.raw_schema = schema_col.raw_schema
            else:
                # Add new column from schema (shouldn't normally happen)
                # But set the ID from existing column if we can find it by name
                if schema_col.name in column_map_by_name:
                    schema_col.id = column_map_by_name[schema_col.name].id
                table.columns.append(schema_col)

        # Merge parent/child information
        if schema_table.parent_table_id:
            table.parent_table_id = schema_table.parent_table_id
            table.parent_table_name = schema_table.parent_table_name

        if schema_table.child_table_ids:
            # Merge child lists, avoiding duplicates
            existing_children = set(table.child_table_ids)
            for i, child_id in enumerate(schema_table.child_table_ids):
                if child_id not in existing_children:
                    table.child_table_ids.append(child_id)
                    if i < len(schema_table.child_table_names):
                        table.child_table_names.append(schema_table.child_table_names[i])

        table.raw_schema = schema

        return table