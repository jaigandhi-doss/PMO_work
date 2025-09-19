#!/usr/bin/env python3

import json
import os
import sys
from collections import defaultdict, deque

def test_simple_path():
    """Test with a simple graph to verify logic."""

    # Create a simple test graph:
    # (A, f1) -> (B, f2) -> (C, f3) -> (A, f4)
    # This should find a path from A back to A

    graph = {
        ('A', 'f1'): [('B', 'f2')],
        ('B', 'f2'): [('C', 'f3')],
        ('C', 'f3'): [('A', 'f4')]
    }

    print("Test Graph:")
    for src, targets in graph.items():
        for tgt in targets:
            print(f"  {src} -> {tgt}")
    print()

    # Find paths that start and end at same table
    cycles = []

    for start_node in graph:
        start_table = start_node[0]
        print(f"Starting from node: {start_node}")

        # BFS to find all paths
        queue = deque([(start_node, [start_node])])
        visited_paths = set()

        while queue:
            current_node, path = queue.popleft()

            # Convert path to tuple for set membership
            path_tuple = tuple(path)
            if path_tuple in visited_paths:
                continue
            visited_paths.add(path_tuple)

            print(f"  Exploring from {current_node}, path so far: {path}")

            if current_node in graph:
                for next_node in graph[current_node]:
                    next_table = next_node[0]

                    # Check if we found a cycle back to start table
                    if next_table == start_table and len(path) >= 1:
                        complete_path = path + [next_node]
                        print(f"    Found cycle! {complete_path}")
                        cycles.append(complete_path)

                    # Continue exploring if not visited
                    if next_node not in path:
                        new_path = path + [next_node]
                        if len(new_path) < 10:  # Limit depth
                            queue.append((next_node, new_path))

    print(f"\nFound {len(cycles)} cycles:")
    for cycle in cycles:
        print(f"  {' -> '.join(str(n) for n in cycle)}")

def test_real_data_path():
    """Test finding a specific path we know exists."""

    # From the debug output, we know these relationships exist:
    # Bill of Materials -> Master Product Catalog
    # Master Product Catalog -> Vendors
    # Let's trace if we can find these

    org_dir = "A_Bar_Above Data Model - 20250913_080929"
    schemas_dir = os.path.join(org_dir, "A_Bar_Above_schemas")

    if not os.path.exists(schemas_dir):
        print(f"Directory not found: {schemas_dir}")
        return

    # Build the graph manually for specific tables
    print("\nChecking specific known relationships:")

    # Load Bill of Materials
    bom_file = os.path.join(schemas_dir, "table_04a5bb94-9ad6-4b8a-a15c-d032bad8a33c.json")
    with open(bom_file, 'r') as f:
        bom_data = json.load(f)

    print("\nBill of Materials lookups:")
    for col in bom_data['data']['downloadTableJson']['columns']:
        if col['type'] == 'LOOKUP':
            lookup = col.get('lookupColumn', {})
            print(f"  {col['columnName']} -> {lookup.get('table', {}).get('name')}.{lookup.get('column', {}).get('name')}")

    # Load Master Product Catalog
    mpc_file = os.path.join(schemas_dir, "table_e4de878e-3fd8-4a0d-8b2b-1a0a23c056d7.json")
    with open(mpc_file, 'r') as f:
        mpc_data = json.load(f)

    print("\nMaster Product Catalog lookups:")
    for col in mpc_data['data']['downloadTableJson']['columns']:
        if col['type'] == 'LOOKUP':
            lookup = col.get('lookupColumn', {})
            print(f"  {col['columnName']} -> {lookup.get('table', {}).get('name')}.{lookup.get('column', {}).get('name')}")

if __name__ == "__main__":
    print("=" * 60)
    print("Simple Graph Test:")
    print("=" * 60)
    test_simple_path()

    print("\n" + "=" * 60)
    print("Real Data Test:")
    print("=" * 60)
    test_real_data_path()