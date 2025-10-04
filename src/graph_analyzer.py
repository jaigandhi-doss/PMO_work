"""
Graph analysis module for DOSS data model relationships.
Provides utilities for subgraph extraction, path finding, and graph metrics.
"""

from typing import Dict, List, Set, Optional, Tuple
from collections import deque, defaultdict
from data_model import DataModel, Table, Relationship


class GraphAnalyzer:
    """Analyzes the graph structure of a DOSS data model."""

    def __init__(self, data_model: DataModel):
        """Initialize analyzer with a data model."""
        self.data_model = data_model
        self._build_adjacency_lists()

    def _build_adjacency_lists(self):
        """Build adjacency lists for efficient graph traversal."""
        # Forward edges: source -> [targets]
        self.forward_edges: Dict[str, Set[str]] = defaultdict(set)
        # Reverse edges: target -> [sources]
        self.reverse_edges: Dict[str, Set[str]] = defaultdict(set)
        # Edge details: (source, target) -> [relationships]
        self.edge_details: Dict[Tuple[str, str], List[Relationship]] = defaultdict(list)

        # Process all relationships
        for rel in self.data_model.get_all_relationships():
            self.forward_edges[rel.source_table_id].add(rel.target_table_id)
            self.reverse_edges[rel.target_table_id].add(rel.source_table_id)
            self.edge_details[(rel.source_table_id, rel.target_table_id)].append(rel)

    def get_direct_neighbors(self, table_id: str) -> Set[str]:
        """
        Get all tables directly connected to the given table (bidirectional).

        Args:
            table_id: ID of the table

        Returns:
            Set of table IDs that are directly connected
        """
        neighbors = set()
        neighbors.update(self.forward_edges.get(table_id, set()))
        neighbors.update(self.reverse_edges.get(table_id, set()))
        return neighbors

    def get_upstream_nodes(self, table_id: str, depth: Optional[int] = 1) -> Set[str]:
        """
        Get all tables that point TO the given table (upstream dependencies).

        Args:
            table_id: ID of the table
            depth: Number of generations to traverse (None for all)

        Returns:
            Set of table IDs that point to this table
        """
        if depth is not None and depth < 1:
            return set()

        visited = set()
        queue = deque([(table_id, 0)])
        upstream = set()

        while queue:
            current_id, current_depth = queue.popleft()

            if current_id in visited:
                continue
            visited.add(current_id)

            # Get tables that point to current table
            for source_id in self.reverse_edges.get(current_id, set()):
                if source_id != table_id:  # Don't include the original table
                    upstream.add(source_id)

                    # Continue traversal if depth allows
                    if depth is None or current_depth + 1 < depth:
                        queue.append((source_id, current_depth + 1))

        return upstream

    def get_downstream_nodes(self, table_id: str, depth: Optional[int] = 1) -> Set[str]:
        """
        Get all tables that the given table points TO (downstream dependencies).

        Args:
            table_id: ID of the table
            depth: Number of generations to traverse (None for all)

        Returns:
            Set of table IDs that this table points to
        """
        if depth is not None and depth < 1:
            return set()

        visited = set()
        queue = deque([(table_id, 0)])
        downstream = set()

        while queue:
            current_id, current_depth = queue.popleft()

            if current_id in visited:
                continue
            visited.add(current_id)

            # Get tables that current table points to
            for target_id in self.forward_edges.get(current_id, set()):
                if target_id != table_id:  # Don't include the original table
                    downstream.add(target_id)

                    # Continue traversal if depth allows
                    if depth is None or current_depth + 1 < depth:
                        queue.append((target_id, current_depth + 1))

        return downstream

    def get_subgraph(self, table_ids: Set[str]) -> Tuple[Set[str], List[Relationship]]:
        """
        Extract a subgraph containing only the specified tables and their relationships.

        Args:
            table_ids: Set of table IDs to include

        Returns:
            Tuple of (table_ids, relationships) for the subgraph
        """
        relationships = []

        for rel in self.data_model.get_all_relationships():
            if rel.source_table_id in table_ids and rel.target_table_id in table_ids:
                relationships.append(rel)

        return table_ids, relationships

    def get_connected_component(self, table_id: str) -> Set[str]:
        """
        Get all tables in the same connected component (ignoring edge direction).

        Args:
            table_id: ID of the table

        Returns:
            Set of table IDs in the same connected component
        """
        visited = set()
        queue = deque([table_id])

        while queue:
            current_id = queue.popleft()

            if current_id in visited:
                continue
            visited.add(current_id)

            # Add all neighbors (both forward and reverse)
            for neighbor_id in self.get_direct_neighbors(current_id):
                if neighbor_id not in visited:
                    queue.append(neighbor_id)

        return visited

    def find_shortest_path(self, source_id: str, target_id: str) -> Optional[List[str]]:
        """
        Find the shortest path from source to target table (following edge direction).

        Args:
            source_id: Starting table ID
            target_id: Destination table ID

        Returns:
            List of table IDs representing the path, or None if no path exists
        """
        if source_id == target_id:
            return [source_id]

        visited = set()
        queue = deque([(source_id, [source_id])])

        while queue:
            current_id, path = queue.popleft()

            if current_id in visited:
                continue
            visited.add(current_id)

            # Check neighbors
            for neighbor_id in self.forward_edges.get(current_id, set()):
                if neighbor_id == target_id:
                    return path + [neighbor_id]

                if neighbor_id not in visited:
                    queue.append((neighbor_id, path + [neighbor_id]))

        return None

    def find_all_paths(self, source_id: str, target_id: str, max_depth: int = 10) -> List[List[str]]:
        """
        Find all paths from source to target table (with depth limit).

        Args:
            source_id: Starting table ID
            target_id: Destination table ID
            max_depth: Maximum path length to consider

        Returns:
            List of paths, where each path is a list of table IDs
        """
        if source_id == target_id:
            return [[source_id]]

        all_paths = []

        def dfs(current_id: str, path: List[str], visited: Set[str]):
            if len(path) > max_depth:
                return

            if current_id == target_id:
                all_paths.append(path.copy())
                return

            for neighbor_id in self.forward_edges.get(current_id, set()):
                if neighbor_id not in visited:
                    dfs(neighbor_id, path + [neighbor_id], visited | {neighbor_id})

        dfs(source_id, [source_id], {source_id})
        return all_paths

    def get_node_degrees(self, table_id: str) -> Dict[str, int]:
        """
        Get in-degree and out-degree for a table.

        Args:
            table_id: ID of the table

        Returns:
            Dictionary with 'in_degree' and 'out_degree'
        """
        return {
            'in_degree': len(self.reverse_edges.get(table_id, set())),
            'out_degree': len(self.forward_edges.get(table_id, set())),
            'total_degree': len(self.get_direct_neighbors(table_id))
        }

    def get_all_node_degrees(self) -> Dict[str, Dict[str, int]]:
        """
        Get degree information for all tables.

        Returns:
            Dictionary mapping table_id to degree information
        """
        degrees = {}
        for table_id in self.data_model.tables.keys():
            degrees[table_id] = self.get_node_degrees(table_id)
        return degrees

    def detect_cycles(self) -> List[List[str]]:
        """
        Detect cycles in the dependency graph.

        Returns:
            List of cycles, where each cycle is a list of table IDs
        """
        cycles = []
        visited = set()
        rec_stack = set()

        def dfs(node_id: str, path: List[str]) -> bool:
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            for neighbor_id in self.forward_edges.get(node_id, set()):
                if neighbor_id not in visited:
                    if dfs(neighbor_id, path):
                        return True
                elif neighbor_id in rec_stack:
                    # Found a cycle
                    cycle_start = path.index(neighbor_id)
                    cycles.append(path[cycle_start:] + [neighbor_id])
                    return True

            path.pop()
            rec_stack.remove(node_id)
            return False

        for table_id in self.data_model.tables.keys():
            if table_id not in visited:
                dfs(table_id, [])

        return cycles

    def calculate_centrality(self) -> Dict[str, float]:
        """
        Calculate simple degree centrality for all tables.
        Higher values indicate more connected/important tables.

        Returns:
            Dictionary mapping table_id to centrality score (0.0 to 1.0)
        """
        if not self.data_model.tables:
            return {}

        centrality = {}
        max_possible = len(self.data_model.tables) - 1

        if max_possible == 0:
            return {tid: 0.0 for tid in self.data_model.tables.keys()}

        for table_id in self.data_model.tables.keys():
            degree = self.get_node_degrees(table_id)['total_degree']
            centrality[table_id] = degree / max_possible

        return centrality

    def get_strongly_connected_components(self) -> List[Set[str]]:
        """
        Find all strongly connected components using Tarjan's algorithm.

        Returns:
            List of sets, where each set contains table IDs in a component
        """
        index_counter = [0]
        stack = []
        lowlink = {}
        index = {}
        on_stack = set()
        components = []

        def strongconnect(node_id: str):
            index[node_id] = index_counter[0]
            lowlink[node_id] = index_counter[0]
            index_counter[0] += 1
            stack.append(node_id)
            on_stack.add(node_id)

            for neighbor_id in self.forward_edges.get(node_id, set()):
                if neighbor_id not in index:
                    strongconnect(neighbor_id)
                    lowlink[node_id] = min(lowlink[node_id], lowlink[neighbor_id])
                elif neighbor_id in on_stack:
                    lowlink[node_id] = min(lowlink[node_id], index[neighbor_id])

            if lowlink[node_id] == index[node_id]:
                component = set()
                while True:
                    w = stack.pop()
                    on_stack.remove(w)
                    component.add(w)
                    if w == node_id:
                        break
                components.append(component)

        for table_id in self.data_model.tables.keys():
            if table_id not in index:
                strongconnect(table_id)

        return components

    def get_dependency_levels(self) -> Dict[str, int]:
        """
        Calculate dependency level for each table (useful for upload ordering).
        Tables with no dependencies have level 0, tables depending on them have level 1, etc.

        Returns:
            Dictionary mapping table_id to dependency level
        """
        levels = {}
        in_degree = {tid: len(self.reverse_edges.get(tid, set()))
                     for tid in self.data_model.tables.keys()}

        queue = deque([tid for tid, deg in in_degree.items() if deg == 0])
        current_level = 0

        while queue:
            level_size = len(queue)

            for _ in range(level_size):
                table_id = queue.popleft()
                levels[table_id] = current_level

                # Reduce in-degree for neighbors
                for neighbor_id in self.forward_edges.get(table_id, set()):
                    in_degree[neighbor_id] -= 1
                    if in_degree[neighbor_id] == 0:
                        queue.append(neighbor_id)

            current_level += 1

        # Handle any remaining tables (cycles)
        for table_id in self.data_model.tables.keys():
            if table_id not in levels:
                levels[table_id] = -1  # Mark as cyclic

        return levels

    def get_orphaned_tables(self) -> Set[str]:
        """
        Find tables with no relationships (neither incoming nor outgoing).

        Returns:
            Set of table IDs for orphaned tables
        """
        orphans = set()

        for table_id in self.data_model.tables.keys():
            if (table_id not in self.forward_edges or not self.forward_edges[table_id]) and \
               (table_id not in self.reverse_edges or not self.reverse_edges[table_id]):
                orphans.add(table_id)

        return orphans

    def get_critical_tables(self, top_n: int = 10) -> List[Tuple[str, float]]:
        """
        Identify the most critical tables based on centrality.

        Args:
            top_n: Number of top tables to return

        Returns:
            List of (table_id, centrality_score) tuples, sorted by importance
        """
        centrality = self.calculate_centrality()
        sorted_tables = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
        return sorted_tables[:top_n]
