#!/usr/bin/env python3
"""
Generate an interactive, draggable graph visualization of table interconnections using vis.js.
Users can drag nodes, zoom, pan, and rearrange the layout through the web interface.
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple
import hashlib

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

def extract_relationships(schemas: Dict[str, dict]) -> Tuple[Dict[str, str], List[Tuple[str, str, str]], Dict[str, List[Dict]]]:
    """
    Extract table names, relationships, and field information from schemas.
    Returns:
        - Dict mapping table_id -> table_name
        - List of (source_table_id, target_table_id, column_name) tuples
        - Dict mapping table_id -> list of field info dicts
    """
    table_names = {}
    relationships = []
    table_fields = {}

    for table_id, schema in schemas.items():
        table_data = schema['data']['downloadTableJson']
        table_name = table_data['tableName']
        table_names[table_id] = table_name

        # Extract field information
        fields = []
        for column in table_data['columns']:
            column_name = column['columnName']
            column_type = column['type']

            # Handle array types
            if column_type == 'ARRAY' and 'innerType' in column:
                column_type = f"ARRAY<{column.get('innerType')}>"

            # Mark lookup fields
            if 'lookupColumn' in column:
                target_table = column['lookupColumn']['table'].get('tableName', 'Unknown')
                column_type += f" → {target_table}"

            fields.append({
                'name': column_name,
                'type': column_type
            })

            # Find lookup columns for relationships
            if column['type'] == 'LOOKUP' and 'lookupColumn' in column:
                target_table_id = column['lookupColumn']['table']['id']
                relationships.append((table_id, target_table_id, column_name))
            elif column['type'] == 'ARRAY' and column.get('innerType') == 'LOOKUP' and 'lookupColumn' in column:
                target_table_id = column['lookupColumn']['table']['id']
                relationships.append((table_id, target_table_id, column_name))

        table_fields[table_id] = fields

    return table_names, relationships, table_fields

def generate_color_from_string(s: str) -> str:
    """Generate a consistent color from a string using hash"""
    hash_obj = hashlib.md5(s.encode())
    hash_hex = hash_obj.hexdigest()

    # Use first 6 characters of hash for color
    color = '#' + hash_hex[:6]

    # Ensure the color is not too dark by lightening it
    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)

    # Lighten the color
    r = min(255, r + 100)
    g = min(255, g + 100)
    b = min(255, b + 100)

    return f'#{r:02x}{g:02x}{b:02x}'

def create_vis_data(table_names: Dict[str, str], relationships: List[Tuple[str, str, str]], table_fields: Dict[str, List[Dict]]) -> Dict:
    """Create vis.js compatible data structure"""

    # Create nodes
    nodes = []
    for idx, (table_id, table_name) in enumerate(table_names.items()):
        color = generate_color_from_string(table_name)

        node_config = {
            'id': table_id,
            'label': table_name,
            'title': f'<b>{table_name}</b><br>ID: {table_id}<br>{len(table_fields.get(table_id, []))} fields',  # Tooltip on hover
            'color': {
                'background': color,
                'border': '#2B7CE9',
                'highlight': {
                    'background': '#D2E5FF',
                    'border': '#2B7CE9'
                }
            },
            'font': {
                'color': '#343434',
                'size': 14,
                'align': 'center'
            },
            'shape': 'box',
            'margin': 10
        }

        nodes.append(node_config)

    # Create edges
    edges = []
    edge_id = 0
    for source_id, target_id, column_name in relationships:
        if target_id in table_names:  # Only add edge if target table exists
            edges.append({
                'id': edge_id,
                'from': source_id,
                'to': target_id,
                'label': column_name,
                'title': f'{column_name}',  # Tooltip on hover
                'arrows': {
                    'to': {
                        'enabled': True,
                        'type': 'arrow'
                    }
                },
                'color': {
                    'color': '#848484',
                    'highlight': '#2B7CE9',
                    'hover': '#2B7CE9'
                },
                'font': {
                    'color': '#343434',
                    'size': 11,
                    'strokeWidth': 3,
                    'strokeColor': '#ffffff'
                },
                'smooth': {
                    'enabled': True,
                    'type': 'dynamic'
                }
            })
            edge_id += 1

    return {'nodes': nodes, 'edges': edges}

def generate_interactive_html(vis_data: Dict, table_names: Dict[str, str], relationships: List[Tuple[str, str, str]], table_fields: Dict[str, List[Dict]]) -> str:
    """Generate an interactive HTML file with vis.js visualization"""

    # Calculate statistics
    num_tables = len(table_names)
    num_relationships = len(relationships)

    # Find most connected tables
    connection_counts = {}
    for source_id, target_id, _ in relationships:
        connection_counts[source_id] = connection_counts.get(source_id, 0) + 1
        connection_counts[target_id] = connection_counts.get(target_id, 0) + 1

    most_connected = sorted(connection_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    most_connected_names = [(table_names.get(tid, tid), count) for tid, count in most_connected]

    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Table Relationships Graph</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            display: flex;
            flex-direction: column;
            height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }}

        #header {{
            background: rgba(255, 255, 255, 0.95);
            padding: 15px 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 1000;
        }}

        #header h1 {{
            margin: 0 0 10px 0;
            color: #333;
            font-size: 24px;
        }}

        #controls {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            align-items: center;
        }}

        button {{
            background: #4CAF50;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.3s;
        }}

        button:hover {{
            background: #45a049;
        }}

        button.secondary {{
            background: #2196F3;
        }}

        button.secondary:hover {{
            background: #0b7dda;
        }}

        #search-container {{
            display: flex;
            gap: 5px;
            align-items: center;
        }}

        #search {{
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            width: 200px;
        }}

        #main-container {{
            display: flex;
            flex: 1;
            overflow: hidden;
        }}

        #network {{
            flex: 1;
            background: white;
            margin: 10px;
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        }}

        #sidebar {{
            width: 300px;
            background: rgba(255, 255, 255, 0.95);
            margin: 10px 10px 10px 0;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            overflow-y: auto;
        }}

        #sidebar h2 {{
            margin-top: 0;
            color: #333;
            font-size: 18px;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }}

        #sidebar h3 {{
            color: #555;
            font-size: 16px;
            margin-top: 20px;
        }}

        .stat {{
            background: #f5f5f5;
            padding: 10px;
            margin: 10px 0;
            border-radius: 4px;
            border-left: 4px solid #4CAF50;
        }}

        .stat-number {{
            font-size: 24px;
            font-weight: bold;
            color: #4CAF50;
        }}

        .stat-label {{
            color: #666;
            font-size: 14px;
        }}

        #selected-info {{
            margin-top: 20px;
            padding: 15px;
            background: #e8f5e9;
            border-radius: 4px;
            display: none;
        }}

        #selected-info h3 {{
            margin-top: 0;
            color: #2e7d32;
        }}

        .connection-list {{
            font-size: 14px;
            color: #555;
            line-height: 1.6;
        }}

        .controls-group {{
            display: flex;
            gap: 10px;
            align-items: center;
        }}

        label {{
            font-size: 14px;
            color: #555;
        }}

        select {{
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }}

        #loading {{
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            z-index: 2000;
        }}
    </style>
</head>
<body>
    <div id="loading">Loading graph...</div>

    <div id="header">
        <h1>📊 Interactive Table Relationships Graph</h1>
        <div id="controls">
            <div class="controls-group">
                <button onclick="resetLayout()">🔄 Reset Layout</button>
                <button onclick="fitNetwork()" class="secondary">🔍 Fit to Screen</button>
            </div>

            <div class="controls-group">
                <label>Layout:</label>
                <select id="layout-select" onchange="changeLayout(this.value)">
                    <option value="hierarchical">Hierarchical</option>
                    <option value="circular">Circular</option>
                    <option value="grid">Grid</option>
                </select>
            </div>

            <div id="search-container">
                <input type="text" id="search" placeholder="Search tables..." onkeyup="searchTable(event)">
                <button onclick="clearSearch()">Clear</button>
            </div>
        </div>
    </div>

    <div id="main-container">
        <div id="network"></div>
        <div id="sidebar">
            <h2>📈 Graph Statistics</h2>

            <div class="stat">
                <div class="stat-number">{num_tables}</div>
                <div class="stat-label">Total Tables</div>
            </div>

            <div class="stat">
                <div class="stat-number">{num_relationships}</div>
                <div class="stat-label">Total Relationships</div>
            </div>

            <h3>🏆 Most Connected Tables</h3>
            <div class="connection-list">
                {most_connected_html}
            </div>

            <div id="selected-info">
                <h3>Selected Node</h3>
                <div id="selected-details"></div>
            </div>

            <h3>💡 Tips</h3>
            <ul style="font-size: 14px; color: #666; line-height: 1.6;">
                <li>Click and drag nodes to rearrange</li>
                <li>Scroll to zoom in/out</li>
                <li>Click on a node to see its connections</li>
                <li>Double-click empty space to center view</li>
                <li>Use search to find specific tables</li>
                <li>Try different layout algorithms</li>
            </ul>
        </div>
    </div>

    <script type="text/javascript">
        // Global variables
        var network;
        var nodes, edges;

        // Wait for DOM to be fully loaded
        document.addEventListener('DOMContentLoaded', function() {{
            // Data for the network
            nodes = new vis.DataSet({nodes_json});
            edges = new vis.DataSet({edges_json});

            // Create network
            var container = document.getElementById('network');
            var data = {{
                nodes: nodes,
                edges: edges
            }};

            var options = {{
                physics: {{
                    enabled: false  // Disabled for instant loading
                }},
                layout: {{
                    hierarchical: {{
                        enabled: true,
                        direction: 'LR',
                        sortMethod: 'directed',
                        shakeTowards: 'roots',
                        nodeSpacing: 150,
                        levelSeparation: 200
                    }}
                }},
                interaction: {{
                    hover: true,
                    tooltipDelay: 200,
                    navigationButtons: true,
                    keyboard: true
                }},
                edges: {{
                    smooth: {{
                        type: 'continuous',
                        roundness: 0.5
                    }}
                }},
                nodes: {{
                    borderWidth: 2
                }}
            }};

            network = new vis.Network(container, data, options);

            // Hide loading indicator immediately since we're not using physics
            setTimeout(function() {{
                document.getElementById('loading').style.display = 'none';
                fitNetwork();
            }}, 100);

            // Handle node selection
            network.on("selectNode", function(params) {{
                if (params.nodes.length === 1) {{
                    var nodeId = params.nodes[0];
                    var node = nodes.get(nodeId);
                    var connectedNodes = network.getConnectedNodes(nodeId);
                    var connectedEdges = network.getConnectedEdges(nodeId);

                    var incomingEdges = edges.get(connectedEdges).filter(e => e.to === nodeId);
                    var outgoingEdges = edges.get(connectedEdges).filter(e => e.from === nodeId);

                    var details = '<strong>' + node.label + '</strong><br>';
                    details += '<small>ID: ' + nodeId + '</small><br><br>';

                    if (outgoingEdges.length > 0) {{
                        details += '<strong>Outgoing relationships (' + outgoingEdges.length + '):</strong><br>';
                        outgoingEdges.forEach(function(edge) {{
                            var targetNode = nodes.get(edge.to);
                            details += '→ ' + edge.label + ' to <em>' + targetNode.label + '</em><br>';
                        }});
                        details += '<br>';
                    }}

                    if (incomingEdges.length > 0) {{
                        details += '<strong>Incoming relationships (' + incomingEdges.length + '):</strong><br>';
                        incomingEdges.forEach(function(edge) {{
                            var sourceNode = nodes.get(edge.from);
                            details += '← ' + edge.label + ' from <em>' + sourceNode.label + '</em><br>';
                        }});
                    }}

                    document.getElementById('selected-details').innerHTML = details;
                    document.getElementById('selected-info').style.display = 'block';
                }}
            }});

            // Handle deselection
            network.on("deselectNode", function(params) {{
                document.getElementById('selected-info').style.display = 'none';
            }});
        }}); // End of DOMContentLoaded

        // Control functions (global scope for onclick handlers)
        function resetLayout() {{
            network.fit();
            network.redraw();
        }}

        function fitNetwork() {{
            network.fit({{
                animation: {{
                    duration: 1000,
                    easingFunction: 'easeInOutQuad'
                }}
            }});
        }}


        function changeLayout(layoutType) {{
            var newOptions = {{
                physics: {{ enabled: false }}
            }};

            if (layoutType === 'hierarchical') {{
                newOptions.layout = {{
                    hierarchical: {{
                        enabled: true,
                        direction: 'LR',
                        sortMethod: 'directed',
                        shakeTowards: 'roots',
                        nodeSpacing: 150,
                        levelSeparation: 200
                    }}
                }};
            }} else if (layoutType === 'circular') {{
                // Disable hierarchical layout first
                newOptions.layout = {{
                    hierarchical: {{
                        enabled: false
                    }}
                }};

                // Calculate circular positions
                var nodeIds = currentNodes.getIds();
                var radius = 500;
                var center = {{ x: 0, y: 0 }};

                var updates = [];
                nodeIds.forEach(function(id, index) {{
                    var angle = (2 * Math.PI * index) / nodeIds.length;
                    updates.push({{
                        id: id,
                        x: center.x + radius * Math.cos(angle),
                        y: center.y + radius * Math.sin(angle)
                    }});
                }});

                currentNodes.update(updates);
            }} else if (layoutType === 'grid') {{
                // Disable hierarchical layout
                newOptions.layout = {{
                    hierarchical: {{
                        enabled: false
                    }}
                }};

                // Arrange nodes in a grid
                var nodeIds = currentNodes.getIds();
                var cols = Math.ceil(Math.sqrt(nodeIds.length));
                var spacing = 250;

                var updates = [];
                nodeIds.forEach(function(id, index) {{
                    var row = Math.floor(index / cols);
                    var col = index % cols;
                    updates.push({{
                        id: id,
                        x: col * spacing - (cols * spacing) / 2,
                        y: row * spacing - (Math.ceil(nodeIds.length / cols) * spacing) / 2
                    }});
                }});

                currentNodes.update(updates);
            }}

            network.setOptions(newOptions);
            setTimeout(function() {{
                fitNetwork();
            }}, 100);
        }}

        function searchTable(event) {{
            var searchTerm = event.target.value.toLowerCase();

            if (searchTerm === '') {{
                clearSearch();
                return;
            }}

            if (event.key === 'Enter' || searchTerm.length >= 2) {{
                var matchingNodes = nodes.get({{
                    filter: function(node) {{
                        return node.label.toLowerCase().includes(searchTerm);
                    }}
                }});

                if (matchingNodes.length > 0) {{
                    var nodeIds = matchingNodes.map(n => n.id);
                    network.selectNodes(nodeIds);

                    if (matchingNodes.length === 1) {{
                        network.focus(nodeIds[0], {{
                            scale: 1.5,
                            animation: {{
                                duration: 1000,
                                easingFunction: 'easeInOutQuad'
                            }}
                        }});
                    }} else {{
                        network.fit({{
                            nodes: nodeIds,
                            animation: {{
                                duration: 1000,
                                easingFunction: 'easeInOutQuad'
                            }}
                        }});
                    }}
                }}
            }}
        }}

        function clearSearch() {{
            document.getElementById('search').value = '';
            network.selectNodes([]);
            fitNetwork();
        }}
    </script>
</body>
</html>"""

    # Generate most connected HTML
    most_connected_html = ""
    for table_name, count in most_connected_names:
        most_connected_html += f'<div style="margin: 5px 0;">• <strong>{table_name}</strong> ({count} connections)</div>'

    # Convert data to JSON (without quotes for direct JavaScript embedding)
    nodes_json = json.dumps(vis_data['nodes'], indent=2)
    edges_json = json.dumps(vis_data['edges'], indent=2)

    return html_template.format(
        nodes_json=nodes_json,
        edges_json=edges_json,
        num_tables=num_tables,
        num_relationships=num_relationships,
        most_connected_html=most_connected_html
    )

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
    print("\nExtracting relationships and field information...")
    table_names, relationships, table_fields = extract_relationships(schemas)

    # Print summary
    print("\nGraph Summary:")
    print("=" * 50)
    print_summary(table_names, relationships)

    # Create vis.js data
    print("\nGenerating interactive graph data...")
    vis_data = create_vis_data(table_names, relationships, table_fields)

    # Generate HTML
    print("Creating interactive HTML visualization...")
    html_content = generate_interactive_html(vis_data, table_names, relationships, table_fields)

    # Save HTML file
    output_file = "table_relationships_interactive.html"
    with open(output_file, 'w') as f:
        f.write(html_content)

    print(f"\n✅ Interactive graph saved to '{output_file}'")
    print("\n📊 Features:")
    print("  • Drag nodes to rearrange the layout")
    print("  • Zoom with mouse wheel or touch gestures")
    print("  • Click nodes to see their connections")
    print("  • Search for specific tables")
    print("  • Switch between different layout algorithms")
    print("\nOpen the HTML file in any modern web browser to start exploring!")

if __name__ == "__main__":
    main()