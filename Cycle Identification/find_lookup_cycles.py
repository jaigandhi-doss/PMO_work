#!/usr/bin/env python3

import json
import os
import sys
from collections import defaultdict, deque
from typing import Dict, List, Tuple, Set

def load_schema_files(org_dir: str) -> Dict[str, dict]:
    """Load all JSON schema files from the organization's schemas directory."""
    schemas = {}
    schemas_dir = None

    for item in os.listdir(org_dir):
        if item.endswith('_schemas'):
            schemas_dir = os.path.join(org_dir, item)
            break

    if not schemas_dir or not os.path.exists(schemas_dir):
        print(f"Error: Could not find schemas directory in {org_dir}")
        sys.exit(1)

    for filename in os.listdir(schemas_dir):
        if filename.startswith('table_') and filename.endswith('.json'):
            table_id = filename.replace('table_', '').replace('.json', '')
            filepath = os.path.join(schemas_dir, filename)
            with open(filepath, 'r') as f:
                schemas[table_id] = json.load(f)

    return schemas

def build_lookup_graph(schemas: Dict[str, dict]) -> Tuple[Dict[Tuple[str, str], List[Tuple[str, str]]], Dict[str, str]]:
    """
    Build a directed graph where nodes are (table_id, field_name) tuples
    and edges represent lookup relationships.
    Returns: (graph, table_names_map)
    """
    graph = defaultdict(list)
    table_names = {}

    for table_id, schema in schemas.items():
        table_data = schema.get('data', {}).get('downloadTableJson', {})
        table_name = table_data.get('tableName', table_id)
        table_names[table_id] = table_name

        columns = table_data.get('columns', [])

        for column in columns:
            column_name = column.get('columnName', '')
            column_type = column.get('type', '')

            if column_type == 'LOOKUP':
                lookup_info = column.get('lookupColumn', {})
                if lookup_info:
                    target_table_id = lookup_info.get('table', {}).get('id')
                    target_table_name = lookup_info.get('table', {}).get('name')
                    target_column_id = lookup_info.get('column', {}).get('id')
                    target_column_name = lookup_info.get('column', {}).get('name')

                    if target_table_id and target_column_name:
                        if target_table_id not in table_names and target_table_name:
                            table_names[target_table_id] = target_table_name

                        source_node = (table_id, column_name)
                        target_node = (target_table_id, target_column_name)
                        graph[source_node].append(target_node)

    return graph, table_names

def find_paths_to_same_table(graph: Dict[Tuple[str, str], List[Tuple[str, str]]]) -> List[List[Tuple[str, str]]]:
    """
    Find all paths that start and end at nodes with the same table ID.
    Uses BFS to explore all paths from each starting node.
    """
    cycles = []

    for start_node in graph:
        start_table = start_node[0]

        queue = deque([(start_node, [start_node])])
        visited_paths = set()

        while queue:
            current_node, path = queue.popleft()

            path_tuple = tuple(path)
            if path_tuple in visited_paths:
                continue
            visited_paths.add(path_tuple)

            if current_node in graph:
                for next_node in graph[current_node]:
                    next_table = next_node[0]

                    if next_node not in path:
                        new_path = path + [next_node]

                        if next_table == start_table and len(new_path) > 2:
                            cycles.append(new_path)

                        if len(new_path) < 10:
                            queue.append((next_node, new_path))

    unique_cycles = []
    seen_cycles = set()
    for cycle in cycles:
        cycle_tuple = tuple(cycle)
        if cycle_tuple not in seen_cycles:
            seen_cycles.add(cycle_tuple)
            unique_cycles.append(cycle)

    return unique_cycles

def format_path(path: List[Tuple[str, str]], table_names: Dict[str, str]) -> str:
    """Format a path for readable output."""
    formatted_steps = []
    for i, (table_id, field_name) in enumerate(path):
        table_name = table_names.get(table_id, table_id)
        step = f"  {i+1}. ({table_name}, {field_name})"
        formatted_steps.append(step)

    return "\n".join(formatted_steps)

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 find_lookup_cycles.py <organization_subdirectory_path>")
        print("Example: python3 find_lookup_cycles.py 'A_Bar_Above Data Model - 20250913_080929'")
        sys.exit(1)

    org_dir = sys.argv[1]

    if not os.path.exists(org_dir):
        print(f"Error: Directory '{org_dir}' does not exist")
        sys.exit(1)

    print(f"Analyzing lookup relationships in: {org_dir}")
    print("-" * 60)

    schemas = load_schema_files(org_dir)
    print(f"Loaded {len(schemas)} table schemas")

    graph, table_names = build_lookup_graph(schemas)

    total_nodes = len(set(list(graph.keys()) + [n for neighbors in graph.values() for n in neighbors]))
    total_edges = sum(len(neighbors) for neighbors in graph.values())
    print(f"Built graph with {total_nodes} nodes and {total_edges} edges")
    print("-" * 60)

    cycles = find_paths_to_same_table(graph)

    if cycles:
        print(f"\nFound {len(cycles)} path(s) that begin and end at the same table:\n")

        for i, path in enumerate(cycles, 1):
            start_table_id = path[0][0]
            start_table_name = table_names.get(start_table_id, start_table_id)

            print(f"Path {i}: Circular reference in table '{start_table_name}'")
            print(f"Length: {len(path)} nodes")
            print("Path:")
            print(format_path(path, table_names))
            print("-" * 40)
    else:
        print("\nNo circular lookup paths found.")

    print(f"\nAnalysis complete.")

if __name__ == "__main__":
    main()