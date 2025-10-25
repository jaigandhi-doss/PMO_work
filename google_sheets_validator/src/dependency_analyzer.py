"""
Analyze table dependencies from lookup relationships
"""

from typing import Dict, List, Set
from .schema_parser import TableSchema


class DependencyAnalyzer:
    """
    Extract and analyze table dependencies
    """

    @staticmethod
    def extract_dependencies(tables: Dict[str, TableSchema]) -> Dict[str, List[str]]:
        """
        Extract dependencies from table schemas

        A table depends on another table if it has a lookup column referencing that table,
        or if it's a child table (depends on parent).

        Args:
            tables: Dictionary of table schemas

        Returns:
            Dictionary mapping table name to list of dependency table names
        """
        dependencies: Dict[str, Set[str]] = {}

        for table_name, table in tables.items():
            deps = set()

            # Add lookup dependencies
            for column in table.columns.values():
                if column.lookup_table:
                    # Only add if the lookup table exists in our schema
                    if column.lookup_table in tables:
                        deps.add(column.lookup_table)

            # Add parent dependency
            if table.parent_table and table.parent_table in tables:
                deps.add(table.parent_table)

            if deps:
                dependencies[table_name] = deps

        # Convert sets to sorted lists
        return {
            table: sorted(list(deps))
            for table, deps in dependencies.items()
        }

    @staticmethod
    def topological_sort(dependencies: Dict[str, List[str]], all_tables: List[str]) -> List[str]:
        """
        Topological sort of tables based on dependencies

        Args:
            dependencies: Dictionary mapping table to its dependencies
            all_tables: List of all table names

        Returns:
            Ordered list of table names (dependencies first)
        """
        # Build in-degree map
        in_degree = {table: 0 for table in all_tables}

        for table, deps in dependencies.items():
            for dep in deps:
                if dep in in_degree:
                    in_degree[table] += 1

        # Find tables with no dependencies
        queue = [table for table, degree in in_degree.items() if degree == 0]
        result = []

        while queue:
            # Sort queue for deterministic output
            queue.sort()
            table = queue.pop(0)
            result.append(table)

            # Reduce in-degree for dependent tables
            for other_table, deps in dependencies.items():
                if table in deps:
                    in_degree[other_table] -= 1
                    if in_degree[other_table] == 0:
                        queue.append(other_table)

        # Check for cycles
        if len(result) < len(all_tables):
            remaining = set(all_tables) - set(result)
            print(f"  WARNING: Circular dependencies detected involving: {remaining}")
            # Add remaining tables at end
            result.extend(sorted(remaining))

        return result

    @staticmethod
    def get_dependency_summary(tables: Dict[str, TableSchema], dependencies: Dict[str, List[str]]) -> str:
        """
        Generate a human-readable summary of dependencies

        Args:
            tables: Dictionary of table schemas
            dependencies: Dependency mapping

        Returns:
            Multi-line summary string
        """
        lines = []
        lines.append("Table Dependencies:")
        lines.append("-" * 60)

        # Tables with no dependencies
        no_deps = [name for name in sorted(tables.keys()) if name not in dependencies]
        if no_deps:
            lines.append(f"\nTables with no dependencies ({len(no_deps)}):")
            for table in no_deps:
                lines.append(f"  • {table}")

        # Tables with dependencies
        if dependencies:
            lines.append(f"\nTables with dependencies ({len(dependencies)}):")
            for table in sorted(dependencies.keys()):
                deps = dependencies[table]
                lines.append(f"  • {table} → {', '.join(deps)}")

        # Parent-child relationships
        parent_children = {}
        for table_name, table in tables.items():
            if table.parent_table:
                if table.parent_table not in parent_children:
                    parent_children[table.parent_table] = []
                parent_children[table.parent_table].append(table_name)

        if parent_children:
            lines.append(f"\nParent-Child Relationships:")
            for parent in sorted(parent_children.keys()):
                children = parent_children[parent]
                lines.append(f"  • {parent}:")
                for child in sorted(children):
                    lines.append(f"      ↳ {child}")

        return '\n'.join(lines)
