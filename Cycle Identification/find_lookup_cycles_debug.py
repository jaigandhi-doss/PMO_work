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

    print("\nBuilding graph from schemas...")
    lookup_count = 0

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
                        lookup_count += 1

                        print(f"  Edge #{lookup_count}: ({table_name}, {column_name}) -> ({target_table_name}, {target_column_name})")

    print(f"\nTotal edges added: {lookup_count}")
    return graph, table_names

def find_all_paths(graph: Dict[Tuple[str, str], List[Tuple[str, str]]], max_depth: int = 10) -> Dict[str, List[List[Tuple[str, str]]]]:
    """
    Find all paths in the graph, categorized by type:
    - 'cycles': Paths that return to the same table
    - 'simple_paths': Regular paths between different tables
    """
    results = {
        'cycles': [],
        'simple_paths': []
    }

    print(f"\nSearching for paths (max depth: {max_depth})...")

    for start_node in graph:
        start_table = start_node[0]

        # BFS to find all paths from this node
        queue = deque([(start_node, [start_node])])
        visited_paths = set()
        paths_from_node = []

        while queue:
            current_node, path = queue.popleft()

            path_tuple = tuple(path)
            if path_tuple in visited_paths:
                continue
            visited_paths.add(path_tuple)

            if current_node in graph:
                for next_node in graph[current_node]:
                    next_table = next_node[0]

                    # Check if this would create a loop in the path
                    if next_node not in path:
                        new_path = path + [next_node]

                        # Check if this completes a cycle back to the start table
                        if next_table == start_table and len(new_path) > 2:
                            results['cycles'].append(new_path)
                            print(f"  Found cycle of length {len(new_path)} starting from {start_node[0]}")

                        # Continue exploring if under max depth
                        if len(new_path) < max_depth:
                            queue.append((next_node, new_path))

                        # Record this as a simple path
                        if len(new_path) >= 2:
                            paths_from_node.append(new_path)

        # Add non-cycle paths to results
        for path in paths_from_node:
            if path not in results['cycles']:
                results['simple_paths'].append(path)

    # Remove duplicates
    unique_cycles = []
    seen_cycles = set()
    for cycle in results['cycles']:
        cycle_tuple = tuple(cycle)
        if cycle_tuple not in seen_cycles:
            seen_cycles.add(cycle_tuple)
            unique_cycles.append(cycle)
    results['cycles'] = unique_cycles

    print(f"\nFound {len(results['cycles'])} unique cycles")
    print(f"Found {len(results['simple_paths'])} simple paths")

    return results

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
        print("Usage: python3 find_lookup_cycles_debug.py <organization_subdirectory_path>")
        print("Example: python3 find_lookup_cycles_debug.py 'A_Bar_Above Data Model - 20250913_080929'")
        sys.exit(1)

    org_dir = sys.argv[1]

    if not os.path.exists(org_dir):
        print(f"Error: Directory '{org_dir}' does not exist")
        sys.exit(1)

    print(f"Analyzing lookup relationships in: {org_dir}")
    print("-" * 60)

    # Load schemas
    schemas = load_schema_files(org_dir)
    print(f"Loaded {len(schemas)} table schemas")

    # Build graph
    graph, table_names = build_lookup_graph(schemas)

    # Calculate graph statistics
    total_nodes = len(set(list(graph.keys()) + [n for neighbors in graph.values() for n in neighbors]))
    total_edges = sum(len(neighbors) for neighbors in graph.values())
    print(f"\nGraph statistics:")
    print(f"  Total nodes: {total_nodes}")
    print(f"  Total edges: {total_edges}")
    print(f"  Nodes with outgoing edges: {len(graph)}")

    # Find paths
    print("-" * 60)
    paths = find_all_paths(graph, max_depth=7)

    # Display results
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)

    if paths['cycles']:
        print(f"\n### CYCLES (paths that return to same table): {len(paths['cycles'])} found ###\n")
        for i, path in enumerate(paths['cycles'][:5], 1):  # Show first 5
            start_table_id = path[0][0]
            start_table_name = table_names.get(start_table_id, start_table_id)

            print(f"Cycle {i}: Table '{start_table_name}' (length: {len(path)} nodes)")
            print(format_path(path, table_names))
            print("-" * 40)
    else:
        print("\n### No cycles found ###")

    # Show some example non-cycle paths
    if paths['simple_paths']:
        print(f"\n### SAMPLE PATHS (first 10 of {len(paths['simple_paths'])} total): ###\n")
        for i, path in enumerate(paths['simple_paths'][:10], 1):
            start_table = table_names.get(path[0][0], path[0][0])
            end_table = table_names.get(path[-1][0], path[-1][0])
            print(f"Path {i}: {start_table} -> ... -> {end_table} (length: {len(path)})")
            if len(path) <= 4:  # Show details for short paths
                print(format_path(path, table_names))
                print()

    print(f"\nAnalysis complete.")

if __name__ == "__main__":
    main()