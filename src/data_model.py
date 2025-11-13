"""
Core data structures for DOSS data model representation
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Set, Any
from enum import Enum


class FieldType(Enum):
    """Enumeration of field types"""
    LOOKUP = "LOOKUP"
    ARRAY_LOOKUP = "ARRAY<LOOKUP>"
    TEXT = "TEXT"
    NUMBER = "NUMBER"
    DATE = "DATE"
    BOOLEAN = "BOOLEAN"
    FORMULA = "FORMULA"
    ARRAY = "ARRAY"
    OBJECT = "OBJECT"
    OTHER = "OTHER"


@dataclass
class Column:
    """Represents a column/field in a table"""
    id: str
    name: str
    type: str
    slug: Optional[str] = None
    order: int = 0  # Display order for the column
    # For LOOKUP columns
    lookup_table_id: Optional[str] = None
    lookup_table_name: Optional[str] = None
    lookup_table_slug: Optional[str] = None
    lookup_column_id: Optional[str] = None
    lookup_column_name: Optional[str] = None
    lookup_column_slug: Optional[str] = None
    lookup_group_id: Optional[str] = None
    lookup_group_label: Optional[str] = None
    # For ENUM columns
    enum_options: List[str] = field(default_factory=list)
    # Auto-generated index field flag
    index_autogenerate: bool = False
    # Nullable/required field flag
    is_nullable: bool = True
    # Original schema data if needed
    raw_schema: Optional[Dict] = None

    @property
    def is_lookup(self) -> bool:
        """Check if this column is a lookup type"""
        return self.type in ["LOOKUP", "ARRAY<LOOKUP>", "lookup", "array"]

    @property
    def is_enum(self) -> bool:
        """Check if this column is an enum type"""
        return self.type == "ENUM" or bool(self.enum_options)

    @property
    def is_required(self) -> bool:
        """Check if this column is required (not nullable)"""
        return not self.is_nullable

    @property
    def field_type_enum(self) -> FieldType:
        """Get the field type as an enum"""
        type_upper = self.type.upper() if self.type else "OTHER"
        if type_upper == "LOOKUP":
            return FieldType.LOOKUP
        elif type_upper == "ARRAY<LOOKUP>" or (type_upper == "ARRAY" and self.lookup_table_id):
            return FieldType.ARRAY_LOOKUP
        elif type_upper in ["TEXT", "STRING"]:
            return FieldType.TEXT
        elif type_upper in ["NUMBER", "INTEGER", "FLOAT"]:
            return FieldType.NUMBER
        elif type_upper == "DATE":
            return FieldType.DATE
        elif type_upper == "BOOLEAN":
            return FieldType.BOOLEAN
        elif type_upper == "FORMULA":
            return FieldType.FORMULA
        elif type_upper == "ARRAY":
            return FieldType.ARRAY
        elif type_upper == "OBJECT":
            return FieldType.OBJECT
        else:
            return FieldType.OTHER


@dataclass
class Table:
    """Represents a table in the data model"""
    id: str
    name: str
    slug: Optional[str] = None
    icon_id: Optional[str] = None
    columns: List[Column] = field(default_factory=list)
    # Parent table if this is a child table
    parent_table_id: Optional[str] = None
    parent_table_name: Optional[str] = None
    parent_table_slug: Optional[str] = None
    # Child tables of this table
    child_table_ids: List[str] = field(default_factory=list)
    child_table_names: List[str] = field(default_factory=list)
    child_table_slugs: List[str] = field(default_factory=list)
    # Workspace associations
    workspace_ids: List[str] = field(default_factory=list)
    workspace_names: List[str] = field(default_factory=list)
    workspace_slugs: List[str] = field(default_factory=list)
    # Original schema data if needed
    raw_schema: Optional[Dict] = None

    @property
    def is_child_table(self) -> bool:
        """Check if this table is a child of another table"""
        return bool(self.parent_table_id)

    @property
    def has_children(self) -> bool:
        """Check if this table has child tables"""
        return bool(self.child_table_ids)

    def get_lookup_columns(self) -> List[Column]:
        """Get all lookup columns in this table"""
        return [col for col in self.columns if col.is_lookup]

    def get_column_by_id(self, column_id: str) -> Optional[Column]:
        """Get a column by its ID"""
        for col in self.columns:
            if col.id == column_id:
                return col
        return None

    def get_column_by_name(self, column_name: str) -> Optional[Column]:
        """Get a column by its name"""
        for col in self.columns:
            if col.name == column_name:
                return col
        return None


@dataclass
class Workspace:
    """Represents a workspace in the data model"""
    id: str
    name: str
    table_ids: List[str] = field(default_factory=list)
    table_names: List[str] = field(default_factory=list)


@dataclass
class Relationship:
    """Represents a relationship between tables"""
    source_table_id: str
    source_table_name: str
    target_table_id: str
    target_table_name: str
    relationship_type: str = "LOOKUP"  # LOOKUP, PARENT_CHILD, WORKSPACE
    # Column information (only for LOOKUP relationships)
    source_column_id: Optional[str] = None
    source_column_name: Optional[str] = None
    target_column_id: Optional[str] = None
    target_column_name: Optional[str] = None


class DataModel:
    """Complete data model for an organization"""

    def __init__(self, organization_id: str, organization_name: str = None):
        self.organization_id = organization_id
        self.organization_name = organization_name or organization_id
        self.tables: Dict[str, Table] = {}
        self.workspaces: Dict[str, Workspace] = {}
        self.relationships: List[Relationship] = []

    def add_table(self, table: Table):
        """Add a table to the data model"""
        self.tables[table.id] = table

    def add_workspace(self, workspace: Workspace):
        """Add a workspace to the data model"""
        self.workspaces[workspace.id] = workspace

    def get_table(self, table_id: str) -> Optional[Table]:
        """Get a table by ID"""
        return self.tables.get(table_id)

    def get_table_by_name(self, table_name: str) -> Optional[Table]:
        """Get a table by name"""
        for table in self.tables.values():
            if table.name == table_name:
                return table
        return None

    def get_workspace(self, workspace_id: str) -> Optional[Workspace]:
        """Get a workspace by ID"""
        return self.workspaces.get(workspace_id)

    def get_lookup_relationships(self) -> List[Relationship]:
        """
        Get all LOOKUP relationships (TABLE_LOOKS_UP_TO).
        Returns list of relationships where a field in one table looks up to another.
        """
        relationships = []
        for table in self.tables.values():
            for column in table.columns:
                if column.is_lookup and column.lookup_table_id:
                    rel = Relationship(
                        source_table_id=table.id,
                        source_table_name=table.name,
                        target_table_id=column.lookup_table_id,
                        target_table_name=column.lookup_table_name or column.lookup_table_id,
                        relationship_type="LOOKUP",
                        source_column_id=column.id,
                        source_column_name=column.name,
                        target_column_id=column.lookup_column_id,
                        target_column_name=column.lookup_column_name
                    )
                    relationships.append(rel)
        return relationships

    def get_parent_child_relationships(self) -> List[Relationship]:
        """
        Get all parent-child relationships (IS_CHILD_OF).
        Returns list of relationships where a table is a child of another.
        """
        relationships = []
        for table in self.tables.values():
            if table.is_child_table and table.parent_table_id:
                rel = Relationship(
                    source_table_id=table.id,
                    source_table_name=table.name,
                    target_table_id=table.parent_table_id,
                    target_table_name=table.parent_table_name or table.parent_table_id,
                    relationship_type="PARENT_CHILD"
                )
                relationships.append(rel)
        return relationships

    def get_workspace_relationships(self) -> List[Relationship]:
        """
        Get all workspace relationships (ON_WORKSPACE).
        Returns list of relationships where a table appears on another table's workspace.
        """
        relationships = []

        # For each table, check if it appears on any other table's workspace
        for table in self.tables.values():
            # workspace_ids contains the IDs of tables whose workspaces this table appears on
            for i, workspace_owner_id in enumerate(table.workspace_ids):
                workspace_owner_name = table.workspace_names[i] if i < len(table.workspace_names) else ""

                # Create a relationship: table appears on workspace_owner's workspace
                rel = Relationship(
                    source_table_id=table.id,
                    source_table_name=table.name,
                    target_table_id=workspace_owner_id,
                    target_table_name=workspace_owner_name,
                    relationship_type="ON_WORKSPACE"
                )
                relationships.append(rel)

        return relationships

    def get_all_relationships(self) -> List[Relationship]:
        """Get all relationships of all types"""
        all_rels = []
        all_rels.extend(self.get_lookup_relationships())
        all_rels.extend(self.get_parent_child_relationships())
        all_rels.extend(self.get_workspace_relationships())
        return all_rels

    def get_child_tables(self, parent_table_id: str) -> List[Table]:
        """Get all child tables of a given parent table"""
        children = []
        for table in self.tables.values():
            if table.parent_table_id == parent_table_id:
                children.append(table)
        return children

    def get_top_level_tables(self) -> List[Table]:
        """Get all top-level tables (not child tables)"""
        return [table for table in self.tables.values() if not table.is_child_table]

    def get_tables_on_workspace(self, workspace_id: str) -> List[Table]:
        """Get all tables that appear on a specific workspace"""
        workspace = self.workspaces.get(workspace_id)
        if not workspace:
            return []

        tables = []
        for table_id in workspace.table_ids:
            table = self.tables.get(table_id)
            if table:
                tables.append(table)
        return tables

    def to_dict(self) -> Dict:
        """Convert data model to dictionary for serialization"""
        return {
            "organization_id": self.organization_id,
            "organization_name": self.organization_name,
            "tables": {
                tid: {
                    "id": t.id,
                    "name": t.name,
                    "parent_table_id": t.parent_table_id,
                    "parent_table_name": t.parent_table_name,
                    "child_table_ids": t.child_table_ids,
                    "workspace_ids": t.workspace_ids,
                    "columns": [
                        {
                            "id": c.id,
                            "name": c.name,
                            "type": c.type,
                            "lookup_table_id": c.lookup_table_id,
                            "lookup_table_name": c.lookup_table_name,
                            "lookup_column_id": c.lookup_column_id,
                            "lookup_column_name": c.lookup_column_name,
                            "lookup_group_id": c.lookup_group_id,
                            "lookup_group_label": c.lookup_group_label
                        }
                        for c in t.columns
                    ]
                }
                for tid, t in self.tables.items()
            },
            "workspaces": {
                wid: {
                    "id": w.id,
                    "name": w.name,
                    "table_ids": w.table_ids
                }
                for wid, w in self.workspaces.items()
            }
        }

    def validate(self) -> List[str]:
        """
        Validate the data model for consistency.
        Returns list of validation errors/warnings.
        """
        issues = []

        # Check for orphaned child tables
        for table in self.tables.values():
            if table.parent_table_id and table.parent_table_id not in self.tables:
                issues.append(f"Table {table.name} ({table.id}) references non-existent parent {table.parent_table_id}")

        # Check for invalid lookup references
        for table in self.tables.values():
            for column in table.columns:
                if column.is_lookup and column.lookup_table_id:
                    if column.lookup_table_id not in self.tables:
                        issues.append(f"Column {column.name} in table {table.name} references non-existent table {column.lookup_table_id}")

        # Check workspace references
        for workspace in self.workspaces.values():
            for table_id in workspace.table_ids:
                if table_id not in self.tables:
                    issues.append(f"Workspace {workspace.name} references non-existent table {table_id}")

        return issues