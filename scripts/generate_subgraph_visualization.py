#!/usr/bin/env python3
"""
Generate static PNG visualizations of data model subgraphs.

This script extracts subgraphs from a complete data model and generates
static visualizations showing specific views of the table relationships.

Usage:
    python3 generate_subgraph_visualization.py <data_model_dir> --table <table_name> --mode <mode> [options]

Modes:
    neighbors   - Show all tables directly connected to target table
    upstream    - Show tables that point TO target table (dependencies)
    downstream  - Show tables that target points TO (dependents)
    component   - Show entire connected component containing target

Examples:
    # Show all neighbors of "Orders" table
    python3 generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Orders --mode neighbors

    # Show 2 generations upstream of "Products"
    python3 generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Products --mode upstream --depth 2

    # Show all downstream dependencies of "Users"
    python3 generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Users --mode downstream --depth all

    # Show entire connected component
    python3 generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Orders --mode component
"""

import sys
import os
import json
import argparse
import subprocess
from pathlib import Path
from typing import Set, List, Optional

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from data_model import DataModel, Table, Relationship
from graph_analyzer import GraphAnalyzer


def load_data_model(data_model_dir: str) -> DataModel:
    """Load a data model from the complete_data_model.json file."""
    json_path = Path(data_model_dir) / 'complete_data_model.json'

    if not json_path.exists():
        raise FileNotFoundError(f"Data model JSON not found: {json_path}")

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Reconstruct DataModel
    data_model = DataModel(
        organization_id=data['organization_id'],
        organization_name=data['organization_name']
    )

    # Reconstruct tables
    for table_id, table_data in data['tables'].items():
        from data_model import Column

        columns = []
        for col_data in table_data['columns']:
            col = Column(
                id=col_data['id'],
                name=col_data['name'],
                type=col_data['type'],
                lookup_table_id=col_data.get('lookup_table_id'),
                lookup_table_name=col_data.get('lookup_table_name'),
                lookup_column_id=col_data.get('lookup_column_id'),
                lookup_column_name=col_data.get('lookup_column_name')
            )
            columns.append(col)

        table = Table(
            id=table_data['id'],
            name=table_data['name'],
            columns=columns,
            parent_table_id=table_data.get('parent_table_id'),
            parent_table_name=table_data.get('parent_table_name'),
            child_table_ids=table_data.get('child_table_ids', []),
            workspace_ids=table_data.get('workspace_ids', [])
        )
        data_model.add_table(table)

    return data_model


def get_subgraph_tables(analyzer: GraphAnalyzer, table_id: str, mode: str, depth: Optional[int]) -> Set[str]:
    """
    Extract table IDs for the requested subgraph.

    Args:
        analyzer: GraphAnalyzer instance
        table_id: Target table ID
        mode: Subgraph mode (neighbors, upstream, downstream, component)
        depth: Depth for traversal (None for "all")

    Returns:
        Set of table IDs to include in subgraph
    """
    tables = {table_id}  # Always include the target table

    if mode == 'neighbors':
        tables.update(analyzer.get_direct_neighbors(table_id))

    elif mode == 'upstream':
        tables.update(analyzer.get_upstream_nodes(table_id, depth))

    elif mode == 'downstream':
        tables.update(analyzer.get_downstream_nodes(table_id, depth))

    elif mode == 'component':
        tables = analyzer.get_connected_component(table_id)

    return tables


def generate_dot_subgraph(data_model: DataModel, table_ids: Set[str],
                          target_table_id: str, mode: str) -> str:
    """
    Generate DOT format graph for subgraph.

    Args:
        data_model: DataModel instance
        table_ids: Set of table IDs to include
        target_table_id: The focal table (highlighted differently)
        mode: Mode used (for title)

    Returns:
        DOT format string
    """
    lines = ['digraph Subgraph {']
    lines.append('  rankdir=LR;')
    lines.append('  node [shape=box];')
    lines.append('')

    # Title
    target_table = data_model.get_table(target_table_id)
    title = f"{target_table.name} - {mode.title()} View"
    lines.append(f'  labelloc="t";')
    lines.append(f'  label="{title}";')
    lines.append('')

    # Add nodes
    for table_id in table_ids:
        table = data_model.get_table(table_id)
        if not table:
            continue

        # Highlight target table differently
        if table_id == target_table_id:
            color = 'gold'
            penwidth = 3
        elif table.is_child_table:
            color = 'peachpuff'
            penwidth = 1
        else:
            color = 'lightblue'
            penwidth = 1

        label = f"{table.name}\\n({len(table.columns)} fields)"
        lines.append(f'  "{table_id}" [label="{label}", fillcolor={color}, '
                    f'style=filled, penwidth={penwidth}];')

    lines.append('')

    # Add edges (only between tables in subgraph)
    for rel in data_model.get_all_relationships():
        if rel.source_table_id in table_ids and rel.target_table_id in table_ids:
            if rel.relationship_type == "LOOKUP":
                label = rel.source_column_name or "lookup"
                color = 'blue'
                style = 'solid'
            elif rel.relationship_type == "PARENT_CHILD":
                label = "child of"
                color = 'red'
                style = 'dashed'
            else:  # WORKSPACE
                label = "on workspace"
                color = 'green'
                style = 'dotted'

            lines.append(f'  "{rel.source_table_id}" -> "{rel.target_table_id}" '
                        f'[label="{label}", color={color}, style={style}];')

    lines.append('}')

    return '\n'.join(lines)


def generate_png(dot_content: str, output_path: Path):
    """
    Generate PNG from DOT content using Graphviz.

    Args:
        dot_content: DOT format graph
        output_path: Path for output PNG file

    Raises:
        RuntimeError: If Graphviz is not available
    """
    try:
        result = subprocess.run(
            ['dot', '-Tpng'],
            input=dot_content.encode('utf-8'),
            capture_output=True,
            check=True
        )

        with open(output_path, 'wb') as f:
            f.write(result.stdout)

    except FileNotFoundError:
        raise RuntimeError("Graphviz 'dot' command not found. Install with: brew install graphviz")
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Graphviz failed: {e.stderr.decode()}")


def sanitize_filename(name: str) -> str:
    """Sanitize a string for use in filename."""
    replacements = {
        '/': '-', '\\': '-', ':': '-', '*': '', '?': '',
        '"': '', '<': '', '>': '', '|': '', ' ': '_'
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    return name


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Generate static PNG visualizations of data model subgraphs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('data_model_dir', help='Path to extracted data model directory')
    parser.add_argument('--table', '-t', required=True, help='Target table name')
    parser.add_argument('--mode', '-m', required=True,
                       choices=['neighbors', 'upstream', 'downstream', 'component'],
                       help='Subgraph extraction mode')
    parser.add_argument('--depth', '-d', default='1',
                       help='Depth for traversal (number or "all", default: 1)')
    parser.add_argument('--output', '-o', help='Output PNG file path (optional)')

    args = parser.parse_args()

    # Parse depth
    if args.depth.lower() == 'all':
        depth = None
    else:
        try:
            depth = int(args.depth)
            if depth < 1:
                print("Error: Depth must be positive or 'all'", file=sys.stderr)
                sys.exit(1)
        except ValueError:
            print(f"Error: Invalid depth '{args.depth}'. Use a number or 'all'", file=sys.stderr)
            sys.exit(1)

    # Load data model
    print(f"Loading data model from: {args.data_model_dir}")
    try:
        data_model = load_data_model(args.data_model_dir)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded: {data_model.organization_name}")
    print(f"  {len(data_model.tables)} tables")

    # Find target table
    target_table = data_model.get_table_by_name(args.table)
    if not target_table:
        print(f"Error: Table '{args.table}' not found", file=sys.stderr)
        print(f"\nAvailable tables:")
        for table in sorted(data_model.tables.values(), key=lambda t: t.name):
            print(f"  - {table.name}")
        sys.exit(1)

    print(f"\nTarget table: {target_table.name} ({target_table.id})")

    # Initialize analyzer
    analyzer = GraphAnalyzer(data_model)

    # Extract subgraph
    print(f"Extracting subgraph: mode={args.mode}, depth={depth or 'all'}")
    subgraph_table_ids = get_subgraph_tables(analyzer, target_table.id, args.mode, depth)

    print(f"  Found {len(subgraph_table_ids)} tables in subgraph:")
    for tid in sorted(subgraph_table_ids):
        table = data_model.get_table(tid)
        marker = " [TARGET]" if tid == target_table.id else ""
        print(f"    - {table.name}{marker}")

    # Generate DOT content
    print("\nGenerating DOT graph...")
    dot_content = generate_dot_subgraph(data_model, subgraph_table_ids,
                                        target_table.id, args.mode)

    # Save DOT file
    data_model_path = Path(args.data_model_dir)
    viz_dir = data_model_path / 'visualizations'
    viz_dir.mkdir(exist_ok=True)

    depth_str = 'all' if depth is None else str(depth)
    dot_filename = f"subgraph_{sanitize_filename(target_table.name)}_{args.mode}_depth{depth_str}.dot"
    dot_path = viz_dir / dot_filename

    with open(dot_path, 'w', encoding='utf-8') as f:
        f.write(dot_content)
    print(f"  Saved DOT file: {dot_path}")

    # Determine output PNG path
    if args.output:
        png_path = Path(args.output)
    else:
        png_filename = f"subgraph_{sanitize_filename(target_table.name)}_{args.mode}_depth{depth_str}.png"
        png_path = viz_dir / png_filename

    # Generate PNG
    print(f"\nGenerating PNG visualization...")
    try:
        generate_png(dot_content, png_path)
        print(f"  Saved PNG: {png_path}")
        print(f"\n✓ Subgraph visualization complete!")
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
