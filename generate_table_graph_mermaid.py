#!/usr/bin/env python3
"""
Generate a Mermaid graph representation of table interconnections from schema JSON files.
Nodes represent tables, edges represent lookup relationships between tables.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple

def extract_table_id_from_filename(filename: str) -> str:
    """Extract table ID from filename like 'table_uuid.json'"""
    return filename.replace('table_', '').replace('.json', '')

def load_schema_files(schemas_dir: str) -> Dict[str, dict]:
    """Load all schema JSON files from the schemas directory"""
    schemas = {}
    schemas_path = Path(schemas_dir)

    for file_path in schemas_path.glob('table_*.json'):
        table_id = extract_table_id_from_filename(file_path.name)
        with open(file_path, 'r') as f:
            schema_data = json.load(f)
            schemas[table_id] = schema_data

    return schemas

def extract_relationships(schemas: Dict[str, dict]) -> Tuple[Dict[str, str], List[Tuple[str, str, str]]]:
    """
    Extract table names and relationships from schemas.
    Returns:
        - Dict mapping table_id -> table_name
        - List of (source_table_id, target_table_id, column_name) tuples
    """
    table_names = {}
    relationships = []

    for table_id, schema in schemas.items():
        table_data = schema['data']['downloadTableJson']
        table_name = table_data['tableName']
        table_names[table_id] = table_name

        # Find lookup columns
        for column in table_data['columns']:
            column_name = column['columnName']

            # Direct lookup columns
            if column['type'] == 'LOOKUP' and 'lookupColumn' in column:
                target_table_id = column['lookupColumn']['table']['id']
                relationships.append((table_id, target_table_id, column_name))

            # Array of lookups
            elif column['type'] == 'ARRAY' and column.get('innerType') == 'LOOKUP' and 'lookupColumn' in column:
                target_table_id = column['lookupColumn']['table']['id']
                relationships.append((table_id, target_table_id, column_name))

    return table_names, relationships

def sanitize_mermaid_id(text: str) -> str:
    """Sanitize text to be used as a Mermaid node ID"""
    # Replace spaces and special characters with underscores
    return ''.join(c if c.isalnum() else '_' for c in text)

def escape_mermaid_label(text: str) -> str:
    """Escape text for use in Mermaid labels"""
    # Escape quotes and other special characters
    return text.replace('"', '&quot;').replace('|', '&#124;').replace('<', '&lt;').replace('>', '&gt;')

def generate_mermaid_graph(table_names: Dict[str, str], relationships: List[Tuple[str, str, str]]) -> str:
    """Generate Mermaid format graph representation"""
    mermaid = ["graph LR"]
    mermaid.append("")

    # Create a mapping from table_id to sanitized node ID
    node_ids = {}
    for table_id in table_names:
        # Use a shortened version of UUID for cleaner node IDs
        node_ids[table_id] = f"table_{table_id[:8]}"

    # Add nodes with table names as labels
    mermaid.append("    %% Table nodes")
    for table_id, table_name in sorted(table_names.items(), key=lambda x: x[1]):
        node_id = node_ids[table_id]
        escaped_name = escape_mermaid_label(table_name)
        mermaid.append(f'    {node_id}["{escaped_name}"]')

    mermaid.append("")
    mermaid.append("    %% Relationships")

    # Add edges with column names as labels
    for source_id, target_id, column_name in relationships:
        if target_id in table_names:  # Only add edge if target table exists
            source_node = node_ids[source_id]
            target_node = node_ids[target_id]
            escaped_column = escape_mermaid_label(column_name)
            mermaid.append(f'    {source_node} -->|"{escaped_column}"| {target_node}')

    # Add styling
    mermaid.append("")
    mermaid.append("    %% Styling")
    mermaid.append("    classDef default fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#000")

    return "\n".join(mermaid)

def generate_html_preview(mermaid_diagram: str) -> str:
    """Generate an HTML file with the Mermaid diagram for easy viewing"""
    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Table Relationships Diagram</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        h1 {{
            color: #333;
        }}
        #diagram {{
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .info {{
            margin-top: 20px;
            padding: 15px;
            background-color: #e3f2fd;
            border-left: 4px solid #2196f3;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <h1>Table Relationships Diagram</h1>
    <div id="diagram">
        <pre class="mermaid">
{diagram}
        </pre>
    </div>
    <div class="info">
        <p><strong>Tip:</strong> You can zoom and pan the diagram. Click on nodes to interact with them.</p>
    </div>
    <script>
        mermaid.initialize({{
            startOnLoad: true,
            theme: 'default',
            flowchart: {{
                useMaxWidth: true,
                htmlLabels: true
            }}
        }});
    </script>
</body>
</html>"""
    return html_template.format(diagram=mermaid_diagram)

def print_summary(table_names: Dict[str, str], relationships: List[Tuple[str, str, str]]):
    """Print a summary of the graph structure"""
    print(f"Found {len(table_names)} tables:")
    for table_id, table_name in sorted(table_names.items(), key=lambda x: x[1]):
        print(f"  {table_name} ({table_id})")

    print(f"\nFound {len(relationships)} relationships:")
    for source_id, target_id, column_name in relationships:
        source_name = table_names.get(source_id, source_id)
        target_name = table_names.get(target_id, target_id)
        print(f"  {source_name}.{column_name} -> {target_name}")

def main():
    schemas_dir = "./schemas"

    # Check if schemas directory exists
    if not os.path.exists(schemas_dir):
        print(f"Error: Schemas directory '{schemas_dir}' not found.")
        return

    # Load schema files
    print("Loading schema files...")
    schemas = load_schema_files(schemas_dir)
    print(f"Loaded {len(schemas)} schema files.")

    # Extract relationships
    print("\nExtracting relationships...")
    table_names, relationships = extract_relationships(schemas)

    # Print summary
    print("\nGraph Summary:")
    print("=" * 50)
    print_summary(table_names, relationships)

    # Generate Mermaid graph
    print("\nGenerating Mermaid diagram...")
    mermaid_diagram = generate_mermaid_graph(table_names, relationships)

    # Save Mermaid diagram to file
    mermaid_file = "table_relationships.mmd"
    with open(mermaid_file, 'w') as f:
        f.write(mermaid_diagram)

    print(f"\nMermaid diagram saved to '{mermaid_file}'")

    # Generate HTML preview
    html_content = generate_html_preview(mermaid_diagram)
    html_file = "table_relationships.html"
    with open(html_file, 'w') as f:
        f.write(html_content)

    print(f"HTML preview saved to '{html_file}'")

    print("\nTo view the diagram:")
    print(f"  1. Open '{html_file}' in a web browser for an interactive view")
    print(f"  2. Copy the contents of '{mermaid_file}' to any Mermaid-compatible viewer")
    print("  3. Use the Mermaid Live Editor: https://mermaid.live")
    print("\nYou can also embed the diagram in Markdown files using:")
    print("  ```mermaid")
    print("  [contents of table_relationships.mmd]")
    print("  ```")

if __name__ == "__main__":
    main()