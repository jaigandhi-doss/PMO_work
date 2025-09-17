#!/usr/bin/env python3

import json
import os
import sys
from collections import defaultdict, deque

def build_graph_from_org(org_dir):
    """Build lookup graph from organization data."""
    schemas_dir = None
    for item in os.listdir(org_dir):
        if item.endswith('_schemas'):
            schemas_dir = os.path.join(org_dir, item)
            break

    if not schemas_dir:
        return None, None

    graph = defaultdict(list)
    table_names = {}

    for filename in os.listdir(schemas_dir):
        if filename.startswith('table_') and filename.endswith('.json'):
            table_id = filename.replace('table_', '').replace('.json', '')
            filepath = os.path.join(schemas_dir, filename)

            with open(filepath, 'r') as f:
                schema = json.load(f)

            table_data = schema.get('data', {}).get('downloadTableJson', {})
            table_name = table_data.get('tableName', table_id)
            table_names[table_id] = table_name

            for column in table_data.get('columns', []):
                if column.get('type') == 'LOOKUP':
                    lookup = column.get('lookupColumn', {})
                    if lookup:
                        target_table_id = lookup.get('table', {}).get('id')
                        target_column = lookup.get('column', {}).get('name')

                        if target_table_id and target_column:
                            source = (table_id, column.get('columnName'))
                            target = (target_table_id, target_column)
                            graph[source].append(target)

    return graph, table_names

def trace_paths_from_table(graph, table_names, start_table_name):
    """Trace all paths from a specific table."""
    # Find starting nodes for this table
    start_nodes = []
    for node in graph:
        table_id, field = node
        if table_names.get(table_id) == start_table_name:
            start_nodes.append(node)

    if not start_nodes:
        print(f"No nodes found for table '{start_table_name}'")
        return

    print(f"\nTracing paths from table '{start_table_name}':")
    print(f"Found {len(start_nodes)} fields with lookups in this table")

    for start_node in start_nodes:
        table_id, field = start_node
        print(f"\nFrom field '{field}':")

        # BFS to trace all paths
        queue = deque([(start_node, [start_node], 0)])
        visited_at_depth = defaultdict(set)

        while queue:
            current, path, depth = queue.popleft()

            # Skip if we've seen this node at this depth
            if current in visited_at_depth[depth]:
                continue
            visited_at_depth[depth].add(current)

            # Show path
            if depth > 0:
                path_str = " -> ".join([f"({table_names.get(t, t)}, {f})" for t, f in path])
                print(f"  Depth {depth}: {path_str}")

            # Follow edges
            if current in graph and depth < 5:
                for next_node in graph[current]:
                    if next_node not in path:  # Avoid loops
                        queue.append((next_node, path + [next_node], depth + 1))

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 trace_longer_paths.py <org_dir> [table_name]")
        sys.exit(1)

    org_dir = sys.argv[1]
    table_name = sys.argv[2] if len(sys.argv) > 2 else None

    graph, table_names = build_graph_from_org(org_dir)

    if not graph:
        print("Failed to build graph")
        return

    print(f"Graph has {len(graph)} nodes with outgoing edges")

    # If specific table requested
    if table_name:
        trace_paths_from_table(graph, table_names, table_name)
    else:
        # Show tables that have lookups
        tables_with_lookups = set()
        for node in graph:
            table_id, _ = node
            tables_with_lookups.add(table_names.get(table_id, table_id))

        print("\nTables with outgoing lookups:")
        for t in sorted(tables_with_lookups):
            print(f"  - {t}")

        # Trace from Sales Orders as example
        trace_paths_from_table(graph, table_names, "Sales Orders")

if __name__ == "__main__":
    main()