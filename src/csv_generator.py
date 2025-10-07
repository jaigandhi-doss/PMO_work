"""
CSV generator module for spec-compliant output
"""

import csv
from typing import List, Dict, Any, Optional, Tuple
from data_model import DataModel, Table, Column


class CSVGenerator:
    """Generate CSV files matching the exact specification from CLAUDE.md"""

    # CSV headers as specified in CLAUDE.md
    CSV_HEADERS = [
        'On Table Workspace (Table Name)',
        'On Table Workspace (Table ID)',
        'On Table Workspace (Table Slug)',
        'Is Child Of (Table Name)',
        'Is Child Of (Table ID)',
        'Is Child Of (Table Slug)',
        'Table Name',
        'Table ID',
        'Table Slug',
        'Field Name',
        'Field ID',
        'Field Slug',
        'Field Type',
        'Field Required?',
        'Field Looks Up to Table (Name)',
        'Field Looks Up to Table (ID)',
        'Field Looks Up to Table (Slug)',
        'Field Looks Up to Field (Name)',
        'Field Looks Up to Field (ID)',
        'Field Looks Up to Field (Slug)',
        'Field Lookup Group ID',
        'Field Lookup Group Label'
    ]

    @staticmethod
    def generate_complete_csv(data_model: DataModel, output_path: str) -> int:
        """
        Generate a complete CSV file with all relationships as specified.

        Args:
            data_model: Complete DataModel with all tables and relationships
            output_path: Path to write the CSV file

        Returns:
            Number of rows written (excluding header)
        """
        rows = CSVGenerator._generate_all_rows(data_model)

        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=CSVGenerator.CSV_HEADERS)
            writer.writeheader()
            writer.writerows(rows)

        return len(rows)

    @staticmethod
    def _generate_all_rows(data_model: DataModel) -> List[Dict[str, str]]:
        """
        Generate all CSV rows from the data model.

        Args:
            data_model: Complete DataModel

        Returns:
            List of row dictionaries
        """
        rows = []

        # Process all tables
        for table in data_model.tables.values():
            # Generate a row for each field in the table
            for column in table.columns:
                row = CSVGenerator._generate_row_for_field(table, column, data_model)
                rows.append(row)

            # If table has no columns, still create a row for the table
            if not table.columns:
                row = CSVGenerator._generate_row_for_table_only(table, data_model)
                rows.append(row)

        # Sort rows for better readability
        rows.sort(key=lambda r: (r['Table Name'], r['Field Name']))

        return rows

    @staticmethod
    def _generate_row_for_field(table: Table, column: Column, data_model: DataModel) -> Dict[str, str]:
        """
        Generate a CSV row for a single field.

        Args:
            table: The table containing the field
            column: The column/field
            data_model: Complete data model for lookups

        Returns:
            Dictionary representing one CSV row
        """
        row = {
            'On Table Workspace (Table Name)': '',
            'On Table Workspace (Table ID)': '',
            'On Table Workspace (Table Slug)': '',
            'Is Child Of (Table Name)': '',
            'Is Child Of (Table ID)': '',
            'Is Child Of (Table Slug)': '',
            'Table Name': table.name,
            'Table ID': table.id,
            'Table Slug': table.slug or '',
            'Field Name': column.name,
            'Field ID': column.id,
            'Field Slug': column.slug or '',
            'Field Type': column.type,
            'Field Required?': 'TRUE' if column.is_required else 'FALSE',
            'Field Looks Up to Table (Name)': '',
            'Field Looks Up to Table (ID)': '',
            'Field Looks Up to Table (Slug)': '',
            'Field Looks Up to Field (Name)': '',
            'Field Looks Up to Field (ID)': '',
            'Field Looks Up to Field (Slug)': '',
            'Field Lookup Group ID': '',
            'Field Lookup Group Label': ''
        }

        # Add workspace information if table is on a workspace
        workspace_info = CSVGenerator._get_workspace_owner(table, data_model)
        if workspace_info:
            row['On Table Workspace (Table Name)'] = workspace_info[0]
            row['On Table Workspace (Table ID)'] = workspace_info[1]
            row['On Table Workspace (Table Slug)'] = workspace_info[2]

        # Add parent table information if this is a child table
        if table.is_child_table:
            row['Is Child Of (Table Name)'] = table.parent_table_name or ''
            row['Is Child Of (Table ID)'] = table.parent_table_id or ''
            row['Is Child Of (Table Slug)'] = table.parent_table_slug or ''

        # Add lookup information if this is a lookup field
        if column.is_lookup:
            row['Field Looks Up to Table (Name)'] = column.lookup_table_name or ''
            row['Field Looks Up to Table (ID)'] = column.lookup_table_id or ''
            row['Field Looks Up to Table (Slug)'] = column.lookup_table_slug or ''
            row['Field Looks Up to Field (Name)'] = column.lookup_column_name or ''
            row['Field Looks Up to Field (ID)'] = column.lookup_column_id or ''
            row['Field Looks Up to Field (Slug)'] = column.lookup_column_slug or ''
            row['Field Lookup Group ID'] = column.lookup_group_id or ''
            row['Field Lookup Group Label'] = column.lookup_group_label or ''

        elif column.lookup_group_id:
            # Handle rare cases where group info exists without lookup metadata
            row['Field Lookup Group ID'] = column.lookup_group_id or ''
            row['Field Lookup Group Label'] = column.lookup_group_label or ''

        return row

    @staticmethod
    def _generate_row_for_table_only(table: Table, data_model: DataModel) -> Dict[str, str]:
        """
        Generate a CSV row for a table with no fields.

        Args:
            table: The table
            data_model: Complete data model

        Returns:
            Dictionary representing one CSV row
        """
        row = {
            'On Table Workspace (Table Name)': '',
            'On Table Workspace (Table ID)': '',
            'On Table Workspace (Table Slug)': '',
            'Is Child Of (Table Name)': '',
            'Is Child Of (Table ID)': '',
            'Is Child Of (Table Slug)': '',
            'Table Name': table.name,
            'Table ID': table.id,
            'Table Slug': table.slug or '',
            'Field Name': '',
            'Field ID': '',
            'Field Slug': '',
            'Field Type': '',
            'Field Required?': '',
            'Field Looks Up to Table (Name)': '',
            'Field Looks Up to Table (ID)': '',
            'Field Looks Up to Table (Slug)': '',
            'Field Looks Up to Field (Name)': '',
            'Field Looks Up to Field (ID)': '',
            'Field Looks Up to Field (Slug)': '',
            'Field Lookup Group ID': '',
            'Field Lookup Group Label': ''
        }

        # Add workspace information if table is on a workspace
        workspace_info = CSVGenerator._get_workspace_owner(table, data_model)
        if workspace_info:
            row['On Table Workspace (Table Name)'] = workspace_info[0]
            row['On Table Workspace (Table ID)'] = workspace_info[1]
            row['On Table Workspace (Table Slug)'] = workspace_info[2]

        # Add parent table information if this is a child table
        if table.is_child_table:
            row['Is Child Of (Table Name)'] = table.parent_table_name or ''
            row['Is Child Of (Table ID)'] = table.parent_table_id or ''
            row['Is Child Of (Table Slug)'] = table.parent_table_slug or ''

        return row

    @staticmethod
    def _get_workspace_owner(table: Table, data_model: DataModel) -> Optional[Tuple[str, str, str]]:
        """
        Find the table that owns the workspace this table appears on.

        Args:
            table: The table to check
            data_model: Complete data model

        Returns:
            Tuple of (owner_table_name, owner_table_id, owner_table_slug) or None
        """
        # Check if table appears on any workspace
        if not table.workspace_ids:
            return None

        # The workspace_ids list contains the IDs of tables whose workspaces this table appears on
        # The workspace_names list contains the corresponding table names
        # The workspace_slugs list contains the corresponding table slugs
        # Return the first one (could be multiple in theory)
        if table.workspace_ids and table.workspace_names and table.workspace_slugs:
            return (table.workspace_names[0], table.workspace_ids[0], table.workspace_slugs[0])
        elif table.workspace_ids and table.workspace_names:
            # Fallback if slugs not populated
            return (table.workspace_names[0], table.workspace_ids[0], '')

        # If we only have IDs but not names, try to look up the name and slug
        if table.workspace_ids:
            owner_id = table.workspace_ids[0]
            owner_table = data_model.get_table(owner_id)
            if owner_table:
                return (owner_table.name, owner_id, owner_table.slug or '')

        return None

    @staticmethod
    def generate_summary_report(data_model: DataModel) -> str:
        """
        Generate a text summary report of the data model.

        Args:
            data_model: Complete data model

        Returns:
            String containing the summary report
        """
        report = []
        report.append("="*60)
        report.append(f"DATA MODEL SUMMARY FOR {data_model.organization_name}")
        report.append("="*60)
        report.append("")

        # Table counts
        top_level_tables = data_model.get_top_level_tables()
        child_tables = [t for t in data_model.tables.values() if t.is_child_table]

        report.append("TABLES:")
        report.append(f"  Total Tables: {len(data_model.tables)}")
        report.append(f"  Top-Level Tables: {len(top_level_tables)}")
        report.append(f"  Child Tables: {len(child_tables)}")
        report.append("")

        # Relationship counts
        lookup_rels = data_model.get_lookup_relationships()
        parent_child_rels = data_model.get_parent_child_relationships()
        workspace_rels = data_model.get_workspace_relationships()

        report.append("RELATIONSHIPS:")
        report.append(f"  Lookup Relationships: {len(lookup_rels)}")
        report.append(f"  Parent-Child Relationships: {len(parent_child_rels)}")
        report.append(f"  Workspace Relationships: {len(workspace_rels)}")
        report.append("")

        # Field statistics
        total_fields = sum(len(t.columns) for t in data_model.tables.values())
        lookup_fields = sum(len(t.get_lookup_columns()) for t in data_model.tables.values())

        report.append("FIELDS:")
        report.append(f"  Total Fields: {total_fields}")
        report.append(f"  Lookup Fields: {lookup_fields}")
        report.append("")

        # Top-level tables list
        report.append("TOP-LEVEL TABLES:")
        for table in sorted(top_level_tables, key=lambda t: t.name):
            child_count = len(table.child_table_ids)
            field_count = len(table.columns)
            lookup_count = len(table.get_lookup_columns())
            report.append(f"  - {table.name} ({table.id})")
            report.append(f"      Fields: {field_count}, Lookups: {lookup_count}, Children: {child_count}")

        report.append("")

        # Child tables by parent
        if child_tables:
            report.append("CHILD TABLES BY PARENT:")
            parent_map = {}
            for child in child_tables:
                parent_id = child.parent_table_id
                if parent_id not in parent_map:
                    parent_map[parent_id] = []
                parent_map[parent_id].append(child)

            for parent_id, children in parent_map.items():
                parent = data_model.get_table(parent_id)
                parent_name = parent.name if parent else parent_id
                report.append(f"  {parent_name}:")
                for child in sorted(children, key=lambda t: t.name):
                    report.append(f"    - {child.name} ({child.id})")

        report.append("")

        # Validation issues
        issues = data_model.validate()
        if issues:
            report.append("VALIDATION ISSUES:")
            for issue in issues:
                report.append(f"  - {issue}")
        else:
            report.append("VALIDATION: No issues found")

        return "\n".join(report)

    @staticmethod
    def export_to_dict(data_model: DataModel) -> List[Dict[str, Any]]:
        """
        Export the data model as a list of dictionaries (for JSON export).

        Args:
            data_model: Complete data model

        Returns:
            List of dictionaries representing all fields
        """
        rows = CSVGenerator._generate_all_rows(data_model)
        return rows