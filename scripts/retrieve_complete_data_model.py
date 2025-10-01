#!/usr/bin/env python3
"""
Main script for retrieving complete DOSS organization data model.
Uses the new modular architecture to extract all tables, relationships, and generate outputs.

Usage: python3 retrieve_complete_data_model.py <organization_id>
"""

import sys
import json
import os
from datetime import datetime
from pathlib import Path

# Import new modules
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from config import get_auth_token
from doss_api import DossAPI
from data_discovery import DataDiscovery
from csv_generator import CSVGenerator
from data_model import DataModel
from enum_extractor import EnumExtractor


def sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename."""
    # Replace problematic characters
    replacements = {
        '/': '-',
        '\\': '-',
        ':': '-',
        '*': '',
        '?': '',
        '"': '',
        '<': '',
        '>': '',
        '|': '',
        ' ': '_'
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    return name


def create_output_directory(org_name: str) -> str:
    """Create output directory with timestamp in Extracted_Orgs subfolder."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = sanitize_filename(org_name)
    dir_name = f"{safe_name}_Complete_Data_Model_{timestamp}"

    # Create Extracted_Orgs parent directory
    extracted_orgs_dir = Path('Extracted_Orgs')
    extracted_orgs_dir.mkdir(exist_ok=True)

    # Create the output directory inside Extracted_Orgs
    output_dir = extracted_orgs_dir / dir_name
    output_dir.mkdir(exist_ok=True)

    # Create subdirectories
    (output_dir / 'schemas').mkdir(exist_ok=True)
    (output_dir / 'visualizations').mkdir(exist_ok=True)

    return str(output_dir)


def save_schemas(data_model: DataModel, output_dir: str):
    """Save individual table schemas to files."""
    schemas_dir = Path(output_dir) / 'schemas'

    for table_id, table in data_model.tables.items():
        if table.raw_schema:
            schema_file = schemas_dir / f"table_{sanitize_filename(table.name)}_{table_id}.json"
            with open(schema_file, 'w', encoding='utf-8') as f:
                json.dump(table.raw_schema, f, indent=2)


def save_data_model_json(data_model: DataModel, output_dir: str):
    """Save the complete data model as JSON."""
    output_file = Path(output_dir) / 'complete_data_model.json'

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data_model.to_dict(), f, indent=2)


def generate_visualizations(data_model: DataModel, output_dir: str):
    """Generate various visualization formats."""
    viz_dir = Path(output_dir) / 'visualizations'

    # Generate HTML visualization (interactive)
    html_content = generate_interactive_html(data_model)
    with open(viz_dir / 'table_relationships_interactive.html', 'w', encoding='utf-8') as f:
        f.write(html_content)

    # Generate DOT file
    dot_content = generate_dot_graph(data_model)
    with open(viz_dir / 'table_relationships.dot', 'w', encoding='utf-8') as f:
        f.write(dot_content)

    # Try to generate PNG if Graphviz is available
    try:
        import subprocess
        dot_file = viz_dir / 'table_relationships.dot'
        png_file = viz_dir / 'table_relationships.png'
        subprocess.run(['dot', '-Tpng', str(dot_file), '-o', str(png_file)],
                      capture_output=True, check=True)
        print(f"  Generated PNG visualization")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  Graphviz not available, skipping PNG generation")


def generate_interactive_html(data_model: DataModel) -> str:
    """Generate interactive HTML visualization using vis.js."""

    # Build nodes and edges
    nodes = []
    edges = []

    # Add table nodes
    for table in data_model.tables.values():
        color = '#87CEEB' if not table.is_child_table else '#FFDAB9'
        nodes.append({
            'id': table.id,
            'label': table.name,
            'color': color,
            'title': f"{table.name}\\n{len(table.columns)} fields"
        })

    # Add lookup relationships
    for rel in data_model.get_lookup_relationships():
        edges.append({
            'from': rel.source_table_id,
            'to': rel.target_table_id,
            'label': rel.source_column_name,
            'color': '#4169E1',
            'arrows': 'to'
        })

    # Add parent-child relationships
    for rel in data_model.get_parent_child_relationships():
        edges.append({
            'from': rel.source_table_id,
            'to': rel.target_table_id,
            'label': 'child of',
            'color': '#FF6347',
            'arrows': 'to',
            'dashes': True
        })

    # Convert to JavaScript
    nodes_js = json.dumps(nodes)
    edges_js = json.dumps(edges)

    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Table Relationships - {data_model.organization_name}</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style type="text/css">
        #mynetwork {{
            width: 100%;
            height: 800px;
            border: 1px solid lightgray;
        }}
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
        }}
        h1 {{
            color: #333;
        }}
        .legend {{
            margin-top: 20px;
            padding: 10px;
            border: 1px solid #ddd;
            background: #f9f9f9;
        }}
        .legend-item {{
            margin: 5px 0;
        }}
    </style>
</head>
<body>
    <h1>Table Relationships - {data_model.organization_name}</h1>
    <div id="mynetwork"></div>
    <div class="legend">
        <h3>Legend:</h3>
        <div class="legend-item">🔵 Blue edges: Lookup relationships</div>
        <div class="legend-item">🔴 Red dashed edges: Parent-child relationships</div>
        <div class="legend-item">🟦 Light blue nodes: Top-level tables</div>
        <div class="legend-item">🟧 Peach nodes: Child tables</div>
    </div>

    <script type="text/javascript">
        var nodes = new vis.DataSet({nodes_js});
        var edges = new vis.DataSet({edges_js});

        var container = document.getElementById('mynetwork');
        var data = {{
            nodes: nodes,
            edges: edges
        }};

        var options = {{
            physics: {{
                enabled: true,
                barnesHut: {{
                    gravitationalConstant: -8000,
                    springConstant: 0.001,
                    springLength: 200
                }}
            }},
            nodes: {{
                shape: 'box',
                font: {{
                    size: 12
                }}
            }},
            edges: {{
                font: {{
                    size: 10,
                    align: 'middle'
                }},
                smooth: {{
                    type: 'cubicBezier'
                }}
            }},
            interaction: {{
                hover: true,
                zoomView: true,
                dragView: true
            }}
        }};

        var network = new vis.Network(container, data, options);
    </script>
</body>
</html>"""

    return html


def generate_dot_graph(data_model: DataModel) -> str:
    """Generate DOT format graph."""

    lines = ['digraph DataModel {']
    lines.append('  rankdir=LR;')
    lines.append('  node [shape=box];')
    lines.append('')

    # Add nodes
    for table in data_model.tables.values():
        color = 'lightblue' if not table.is_child_table else 'peachpuff'
        label = f"{table.name}\\n({len(table.columns)} fields)"
        lines.append(f'  "{table.id}" [label="{label}", fillcolor={color}, style=filled];')

    lines.append('')

    # Add edges
    for rel in data_model.get_lookup_relationships():
        lines.append(f'  "{rel.source_table_id}" -> "{rel.target_table_id}" [label="{rel.source_column_name}", color=blue];')

    for rel in data_model.get_parent_child_relationships():
        lines.append(f'  "{rel.source_table_id}" -> "{rel.target_table_id}" [label="child of", color=red, style=dashed];')

    lines.append('}')

    return '\n'.join(lines)


def main():
    """Main execution function."""

    # Check arguments
    if len(sys.argv) < 2:
        print("Usage: python3 retrieve_complete_data_model.py <organization_id>")
        print("Example: python3 retrieve_complete_data_model.py 7f003700-c3b0-45bf-b3c1-38d2f58afcca")
        sys.exit(1)

    org_id = sys.argv[1]

    # Get authentication token
    auth_token = get_auth_token()
    if not auth_token:
        print("Error: No authentication token found.", file=sys.stderr)
        sys.exit(1)

    print("="*60)
    print("COMPLETE DATA MODEL EXTRACTION")
    print("="*60)
    print(f"Organization ID: {org_id}")
    print()

    try:
        # Initialize API client and discovery
        api_client = DossAPI(auth_token)
        discovery = DataDiscovery(api_client)

        # Build complete data model
        print("Building complete data model...")
        data_model = discovery.build_complete_data_model(org_id)

        # Create output directory
        output_dir = create_output_directory(data_model.organization_name)
        print(f"\nOutput directory: {output_dir}")

        # Generate spec-compliant CSV
        print("\nGenerating spec-compliant CSV...")
        csv_path = Path(output_dir) / f"{sanitize_filename(data_model.organization_name)}_tables_and_fields.csv"
        row_count = CSVGenerator.generate_complete_csv(data_model, str(csv_path))
        print(f"  Wrote {row_count} rows to CSV")

        # Save schemas
        print("\nSaving individual schemas...")
        save_schemas(data_model, output_dir)
        print(f"  Saved {len(data_model.tables)} schema files")

        # Save complete data model
        print("\nSaving complete data model...")
        save_data_model_json(data_model, output_dir)

        # Extract and save enum fields
        print("\nExtracting enum fields...")
        enum_extractor = EnumExtractor(data_model)
        enum_fields = enum_extractor.extract_from_data_model(data_model)

        if enum_fields:
            enum_dir = Path(output_dir) / 'enum_analysis'
            enum_dir.mkdir(exist_ok=True)

            # Save enum analysis
            enum_csv_path = enum_dir / 'enum_fields.csv'
            enum_json_path = enum_dir / 'enum_fields.json'

            enum_extractor.export_to_csv(str(enum_csv_path))
            enum_extractor.export_to_json(str(enum_json_path))

            stats = enum_extractor.get_enum_statistics()
            print(f"  Found {stats['total_enum_fields']} enum fields across {stats['tables_with_enums']} tables")
            print(f"  Total unique enum values: {stats['total_unique_values']}")
            print(f"  Enum analysis saved to: {enum_dir}")
        else:
            print("  No enum fields found in data model")

        # Generate visualizations
        print("\nGenerating visualizations...")
        generate_visualizations(data_model, output_dir)

        # Generate summary report
        print("\nGenerating summary report...")
        report = CSVGenerator.generate_summary_report(data_model)
        report_path = Path(output_dir) / 'summary_report.txt'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)

        # Print summary
        print("\n" + "="*60)
        print("EXTRACTION COMPLETE")
        print("="*60)
        print(report)

        print(f"\nAll files saved to: {output_dir}")

    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()