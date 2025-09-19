#!/usr/bin/env python3
"""
Generate a graph representation of table interconnections from schema JSON files.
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

def generate_dot_graph(table_names: Dict[str, str], relationships: List[Tuple[str, str, str]]) -> str:
    """Generate DOT format graph representation"""
    dot = ["digraph TableRelationships {"]
    dot.append("    rankdir=LR;")
    dot.append("    node [shape=box, style=filled, fillcolor=lightblue];")
    dot.append("")
    
    # Add nodes
    for table_id, table_name in table_names.items():
        # Escape quotes and special characters in table names
        safe_name = table_name.replace('"', '\\"').replace('\\', '\\\\')
        dot.append(f'    "{table_id}" [label="{safe_name}"];')
    
    dot.append("")
    
    # Add edges
    for source_id, target_id, column_name in relationships:
        if target_id in table_names:  # Only add edge if target table exists
            safe_column = column_name.replace('"', '\\"').replace('\\', '\\\\')
            dot.append(f'    "{source_id}" -> "{target_id}" [label="{safe_column}"];')
    
    dot.append("}")
    return "\n".join(dot)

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
    
    # Generate DOT graph
    print("\nGenerating DOT graph...")
    dot_graph = generate_dot_graph(table_names, relationships)
    
    # Save to file
    output_file = "table_relationships.dot"
    with open(output_file, 'w') as f:
        f.write(dot_graph)
    
    print(f"\nDOT graph saved to '{output_file}'")
    print("\nTo visualize the graph, you can use Graphviz:")
    print(f"  dot -Tpng {output_file} -o table_relationships.png")
    print(f"  dot -Tsvg {output_file} -o table_relationships.svg")
    print(f"  dot -Tpdf {output_file} -o table_relationships.pdf")

if __name__ == "__main__":
    main()