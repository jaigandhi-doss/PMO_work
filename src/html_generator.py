"""
HTML visualization generator for DOSS data models.
Standalone module with no API dependencies.
"""

import json
from data_model import DataModel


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
