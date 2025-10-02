"""
Dependency resolution for table upload ordering.

Extracts and encapsulates the topological sorting logic from validate_migration.py
to be reused across upload scripts.
"""

from typing import Dict, List, Set, Optional, Tuple
from collections import deque
from pathlib import Path
import csv
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src'))

from data_model import DataModel, Table, Column


class DependencyResolver:
    """Resolves table dependencies and generates upload order"""

    def __init__(self, data_model: DataModel):
        """
        Initialize resolver with a data model.

        Args:
            data_model: DataModel instance with loaded tables
        """
        self.data_model = data_model
        self.dependency_graph: Dict[str, Set[str]] = {}
        self.required_dependency_graph: Dict[str, Set[str]] = {}  # Only required fields

    def build_dependency_graph(
        self,
        table_names: List[str],
        include_child_dependencies: bool = True
    ) -> Dict[str, Set[str]]:
        """
        Build dependency graph for given tables based on lookup relationships.

        Builds two graphs:
        - dependency_graph: All lookup dependencies (optional + required)
        - required_dependency_graph: Only required lookup dependencies

        Args:
            table_names: List of table names to include
            include_child_dependencies: Whether to include parent-child relationships

        Returns:
            Dictionary mapping table name to set of tables it depends on
        """
        self.dependency_graph = {}
        self.required_dependency_graph = {}

        for table_name in table_names:
            # Find table in data model
            table = None
            for t in self.data_model.tables.values():
                if t.name == table_name:
                    table = t
                    break

            if not table:
                # Table not in data model, assume no dependencies
                self.dependency_graph[table_name] = set()
                self.required_dependency_graph[table_name] = set()
                continue

            dependencies = set()
            required_dependencies = set()

            # Add lookup dependencies
            for column in table.columns:
                if column.is_lookup and column.lookup_table_name:
                    # Only add if the lookup target is in our table list
                    if column.lookup_table_name in table_names:
                        dependencies.add(column.lookup_table_name)

                        # Track required dependencies separately
                        if column.is_required:
                            required_dependencies.add(column.lookup_table_name)

            # Add parent-child dependencies if requested (always required)
            if include_child_dependencies and table.parent_table_name:
                if table.parent_table_name in table_names:
                    dependencies.add(table.parent_table_name)
                    required_dependencies.add(table.parent_table_name)

            self.dependency_graph[table_name] = dependencies
            self.required_dependency_graph[table_name] = required_dependencies

        return self.dependency_graph

    def topological_sort(
        self,
        dependency_graph: Optional[Dict[str, Set[str]]] = None,
        check_required_only: bool = False
    ) -> Tuple[List[str], Set[str]]:
        """
        Perform topological sort on dependency graph.

        Args:
            dependency_graph: Optional graph to sort. If None, uses self.dependency_graph
            check_required_only: If True, only report cycles in required dependencies

        Returns:
            Tuple of (sorted_list, circular_dependencies)
            - sorted_list: Tables in dependency order (best effort, includes tables with optional cycles)
            - circular_dependencies: Set of tables involved in REQUIRED cycles (if any)
        """
        if dependency_graph is None:
            dependency_graph = self.dependency_graph

        # Calculate in-degrees
        in_degree = {table: len(deps) for table, deps in dependency_graph.items()}

        # Find tables with no dependencies
        queue = deque([table for table, degree in in_degree.items() if degree == 0])

        sorted_order = []

        while queue:
            table = queue.popleft()
            sorted_order.append(table)

            # Reduce in-degree for dependent tables
            for other_table, deps in dependency_graph.items():
                if table in deps:
                    in_degree[other_table] -= 1
                    if in_degree[other_table] == 0:
                        queue.append(other_table)

        # Check for circular dependencies
        all_circular = set(dependency_graph.keys()) - set(sorted_order)

        if check_required_only:
            # Check for cycles in required dependency graph only
            required_sorted, required_circular = self.topological_sort(
                self.required_dependency_graph,
                check_required_only=False
            )

            # If there are optional cycles, add those tables to sorted_order
            # (they can be uploaded with null values in optional fields)
            optional_circular = all_circular - required_circular
            if optional_circular:
                # Add tables with only optional cycles to the end of sorted_order
                sorted_order.extend(sorted(optional_circular))

            return sorted_order, required_circular
        else:
            return sorted_order, all_circular

    def resolve_with_dependencies(
        self,
        table_names: List[str],
        include_child_dependencies: bool = True
    ) -> Tuple[List[str], Set[str], Set[str]]:
        """
        Resolve upload order including transitive dependencies.

        This finds all tables needed to upload the given tables (including
        tables they depend on transitively) and returns them in upload order.

        Args:
            table_names: Initial list of tables to upload
            include_child_dependencies: Whether to include parent-child relationships

        Returns:
            Tuple of (upload_order, circular_deps, added_deps)
            - upload_order: Tables in dependency order (using all deps, optional + required)
            - circular_deps: Tables involved in REQUIRED cycles (actual blockers)
            - added_deps: Additional tables added as dependencies
        """
        # Build graph for all tables we might need
        all_table_names = set(table_names)

        # Find all transitive dependencies (including optional ones)
        def find_deps(table_name: str, visited: Set[str] = None) -> Set[str]:
            if visited is None:
                visited = set()

            if table_name in visited:
                return set()

            visited.add(table_name)

            # Find table in data model
            table = None
            for t in self.data_model.tables.values():
                if t.name == table_name:
                    table = t
                    break

            if not table:
                return set()

            deps = set()

            # Add lookup dependencies (all of them, not just required)
            for column in table.columns:
                if column.is_lookup and column.lookup_table_name:
                    deps.add(column.lookup_table_name)
                    deps.update(find_deps(column.lookup_table_name, visited))

            # Add parent dependencies
            if include_child_dependencies and table.parent_table_name:
                deps.add(table.parent_table_name)
                deps.update(find_deps(table.parent_table_name, visited))

            return deps

        # Find all needed tables
        for table_name in table_names:
            all_table_names.update(find_deps(table_name))

        # Build dependency graph for all needed tables
        self.build_dependency_graph(list(all_table_names), include_child_dependencies)

        # Sort topologically using ALL dependencies
        # But only report circular dependencies for REQUIRED fields
        upload_order, circular = self.topological_sort(check_required_only=True)

        # Calculate which deps were added
        added_deps = all_table_names - set(table_names)

        return upload_order, circular, added_deps


def load_data_model_from_csv(csv_file_path: Path) -> DataModel:
    """
    Load data model from tables_and_fields CSV file.

    Args:
        csv_file_path: Path to the CSV file

    Returns:
        DataModel instance
    """
    data_model = DataModel("", "")

    with open(csv_file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            table_id = row['Table ID']
            table_name = row['Table Name']

            # Get or create table
            table = data_model.get_table(table_id)
            if not table:
                table = Table(id=table_id, name=table_name)

                # Set parent info
                if row.get('Is Child Of (Table ID)'):
                    table.parent_table_id = row['Is Child Of (Table ID)']
                    table.parent_table_name = row['Is Child Of (Table Name)']

                # Set workspace info
                if row.get('On Table Workspace (Table ID)'):
                    table.workspace_ids = [row['On Table Workspace (Table ID)']]
                    table.workspace_names = [row['On Table Workspace (Table Name)']]

                data_model.add_table(table)

            # Add column if present
            if row.get('Field Name') and row.get('Field ID'):
                column = Column(
                    id=row['Field ID'],
                    name=row['Field Name'],
                    type=row['Field Type']
                )

                # Set lookup info
                if row.get('Field Looks Up to Table (ID)'):
                    column.lookup_table_id = row['Field Looks Up to Table (ID)']
                    column.lookup_table_name = row['Field Looks Up to Table (Name)']
                    column.lookup_column_id = row['Field Looks Up to Field (ID)']
                    column.lookup_column_name = row['Field Looks Up to Field (Name)']

                table.columns.append(column)

    # Second pass: populate child relationships on parent tables
    for table in data_model.tables.values():
        if table.parent_table_id:
            parent = data_model.get_table(table.parent_table_id)
            if parent:
                if table.id not in parent.child_table_ids:
                    parent.child_table_ids.append(table.id)
                    parent.child_table_names.append(table.name)

    return data_model
