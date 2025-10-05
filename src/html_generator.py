"""
HTML visualization generator for DOSS data models.
Standalone module with no API dependencies.
"""

import json
from data_model import DataModel


def generate_interactive_html(data_model: DataModel, *, debug: bool = False) -> str:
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

    # Build table metadata for details panel
    tables_data = {}
    for table in data_model.tables.values():
        tables_data[table.id] = {
            'id': table.id,
            'name': table.name,
            'is_child': table.is_child_table,
            'parent_table_name': table.parent_table_name,
            'child_count': len(table.child_table_ids),
            'columns': [
                {
                    'id': col.id,
                    'name': col.name,
                    'type': col.type,
                    'is_required': col.is_required,
                    'is_lookup': col.is_lookup,
                    'is_enum': col.is_enum,
                    'lookup_table_name': col.lookup_table_name,
                    'lookup_column_name': col.lookup_column_name,
                    'enum_options': col.enum_options if col.enum_options else []
                }
                for col in table.columns
            ]
        }

    # Convert to JavaScript
    nodes_js = json.dumps(nodes)
    edges_js = json.dumps(edges)
    tables_data_js = json.dumps(tables_data)
    organization_id_js = json.dumps(data_model.organization_id or data_model.organization_name)

    debug_js = ""

    if debug:
        debug_js = """
        console.log('[viz] booting visualization');
        console.log('[viz] nodes', nodes.length, 'edges', edges.length);

        var containerRect = container.getBoundingClientRect();
        console.log('[viz] container size', containerRect.width, containerRect.height);

        var logContainerSize = function() {
            var rect = container.getBoundingClientRect();
            console.log('[viz] container resize', rect.width, rect.height);
        };

        var logOnce = false;
        var throttledProgress = function(iterations, total) {
            if (iterations === total || iterations % 10 === 0) {
                console.log('[viz] stabilization progress', iterations, '/', total);
            }
        };

        window.addEventListener('resize', logContainerSize);

        network.on('stabilizationProgress', function(params) {
            throttledProgress(params.iterations, params.total);
        });

        network.once('stabilizationIterationsDone', function() {
            console.log('[viz] stabilization done');
        });

        network.once('afterDrawing', function() {
            if (!logOnce) {
                console.log('[viz] first draw complete');
                logOnce = true;
            }
        });
"""

    boot_function = f"""
        var organizationId = {organization_id_js};
        var layoutStorageKey = 'doss_viz_positions_' + organizationId;
        var supportsStorage = true;

        try {{
            var storageProbeKey = '__viz_layout_probe__';
            localStorage.setItem(storageProbeKey, storageProbeKey);
            localStorage.removeItem(storageProbeKey);
        }} catch (error) {{
            supportsStorage = false;
            console.warn('[viz] localStorage unavailable', error);
        }}

        var baseNodeData = {nodes_js};
        var baseEdgeData = {edges_js};
        var storedLayout = null;

        if (supportsStorage) {{
            try {{
                var rawLayout = localStorage.getItem(layoutStorageKey);
                if (rawLayout) {{
                    storedLayout = JSON.parse(rawLayout);
                }}
            }} catch (error) {{
                console.warn('[viz] failed to parse stored layout', error);
            }}
        }}

        var nodeData = baseNodeData.map(function(node) {{
            return Object.assign({{}}, node);
        }});
        var edgeData = baseEdgeData.map(function(edge) {{
            return Object.assign({{}}, edge);
        }});

        if (storedLayout && storedLayout.positions) {{
            Object.keys(storedLayout.positions).forEach(function(nodeId) {{
                var position = storedLayout.positions[nodeId];
                if (!position || typeof position.x !== 'number' || typeof position.y !== 'number') {{
                    return;
                }}
                for (var i = 0; i < nodeData.length; i += 1) {{
                    if (nodeData[i].id === nodeId) {{
                        nodeData[i] = Object.assign({{}}, nodeData[i], {{ x: position.x, y: position.y }});
                        break;
                    }}
                }}
            }});
        }}

        var nodes = new vis.DataSet(nodeData);
        var edges = new vis.DataSet(edgeData);
        var tablesData = {tables_data_js};

        var container = document.getElementById('mynetwork');
        if (!container) {{
            console.error('[viz] container not found');
            return;
        }}

        var data = {{
            nodes: nodes,
            edges: edges
        }};

        var physicsInitiallyEnabled = !(storedLayout && storedLayout.positions);

        var physicsConfig = {{
            enabled: true,
            barnesHut: {{
                gravitationalConstant: -8000,
                springConstant: 0.001,
                springLength: 200
            }}
        }};

        if (!physicsInitiallyEnabled) {{
            physicsConfig.enabled = false;
        }}

        var options = {{
            physics: physicsConfig,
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
        var originalPhysicsOptions = JSON.parse(JSON.stringify(physicsConfig));
        originalPhysicsOptions.enabled = true;

        var rightPanel = document.getElementById('right-panel');
        var placeholderHtml = '<div class="placeholder-icon">📋</div><p>Select a table to view details.</p>';

        var originalNodeStyles = {{}};
        var originalEdgeStyles = {{}};
        var highlightActive = false;
        var hiddenNodes = new Set();
        var selectedNodes = [];
        var helpBox = document.getElementById('helpBox');
        var statusMessage = document.getElementById('statusMessage');
        var layoutStatus = document.getElementById('layoutStatus');
        var saveLayoutBtn = document.getElementById('saveLayoutBtn');
        var resetLayoutBtn = document.getElementById('resetLayoutBtn');
        var layoutWasLoaded = !!(storedLayout && storedLayout.positions);
        var autoSaveHandle = null;
        var layoutReady = !physicsInitiallyEnabled;

        var captureOriginalStyles = function() {{
            originalNodeStyles = {{}};
            originalEdgeStyles = {{}};

            nodes.forEach(function(node) {{
                originalNodeStyles[node.id] = {{
                    color: node.color,
                    borderWidth: node.borderWidth || 1
                }};
            }});

            edges.forEach(function(edge) {{
                originalEdgeStyles[edge.id] = {{
                    color: edge.color,
                    width: edge.width || 1
                }};
            }});
        }};

        captureOriginalStyles();

        var updateLayoutStatus = function(saved) {{
            if (!layoutStatus) {{
                return;
            }}

            if (saved) {{
                layoutStatus.textContent = 'Layout saved';
                layoutStatus.classList.add('saved');
                layoutStatus.classList.remove('disabled');
            }} else {{
                layoutStatus.textContent = 'Layout not saved';
                layoutStatus.classList.remove('saved');
                layoutStatus.classList.remove('disabled');
            }}
        }};

        if (!supportsStorage) {{
            if (layoutStatus) {{
                layoutStatus.textContent = 'Layout controls unavailable';
                layoutStatus.classList.add('disabled');
            }}
            if (saveLayoutBtn) {{
                saveLayoutBtn.disabled = true;
            }}
            if (resetLayoutBtn) {{
                resetLayoutBtn.disabled = true;
            }}
        }} else {{
            updateLayoutStatus(layoutWasLoaded);
        }}

        var disablePhysics = function() {{
            network.setOptions({{
                physics: {{ enabled: false }}
            }});
        }};

        var enablePhysicsWithCallback = function(callback) {{
            layoutReady = false;
            network.setOptions({{
                physics: originalPhysicsOptions
            }});
            network.once('stabilizationIterationsDone', function() {{
                disablePhysics();
                layoutReady = true;
                if (typeof callback === 'function') {{
                    callback();
                }}
            }});
            network.stabilize();
        }};

        if (storedLayout && storedLayout.view && storedLayout.view.position) {{
            try {{
                network.moveTo({{
                    position: storedLayout.view.position,
                    scale: storedLayout.view.scale || 1,
                    animation: false
                }});
            }} catch (error) {{
                console.warn('[viz] failed to apply stored view', error);
            }}
        }}

        if (physicsInitiallyEnabled) {{
            network.once('stabilizationIterationsDone', function() {{
                disablePhysics();
                layoutReady = true;
            }});
        }} else {{
            disablePhysics();
            layoutReady = true;
        }}

        var escapeHtml = function(value) {{
            return String(value === null || value === undefined ? '' : value)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#39;');
        }};

        var showPlaceholder = function() {{
            if (!rightPanel) {{
                return;
            }}
            rightPanel.innerHTML = placeholderHtml;
            rightPanel.classList.remove('hidden');
            rightPanel.classList.add('placeholder-active');
        }};

        var renderTableDetails = function(table) {{
            var html = '';
            html += '<div class="details-header">';
            html += '<h2>' + escapeHtml(table.name || 'Table') + '</h2>';
            html += '<button class="close-btn" data-close-panel="true">Close</button>';
            html += '</div>';

            html += '<div class="info-section">';
            html += '<div class="info-label">Table ID</div>';
            html += '<div class="info-value"><code>' + escapeHtml(table.id || '') + '</code>';
            if (table.id) {{
                html += '<button class="copy-btn" data-copy-text="' + escapeHtml(table.id) + '">Copy</button>';
            }}
            html += '</div>';
            html += '</div>';

            html += '<div class="info-section">';
            html += '<div class="info-label">Table Type</div>';
            if (table.is_child && table.parent_table_name) {{
                html += '<div class="info-value">Child table of <strong>' + escapeHtml(table.parent_table_name) + '</strong></div>';
            }} else {{
                html += '<div class="info-value">Top-level table</div>';
            }}
            if (table.child_count && table.child_count > 0) {{
                html += '<div class="info-value info-subtext">Has ' + table.child_count + ' child table(s)</div>';
            }}
            html += '</div>';

            html += '<div class="info-section">';
            html += '<div class="info-label">Fields (' + (table.columns ? table.columns.length : 0) + ')</div>';
            if (!table.columns || table.columns.length === 0) {{
                html += '<div class="info-value">No fields found.</div>';
            }} else {{
                html += '<div class="field-list">';
                table.columns.forEach(function(col) {{
                    var fieldName = col.name ? col.name : '(Unnamed Field)';
                    var fieldType = col.type ? col.type : 'Unknown';
                    html += '<div class="field-item">';
                    html += '<div class="field-name">' + escapeHtml(fieldName);
                    if (col.is_required) {{
                        html += '<span class="field-badge required">REQUIRED</span>';
                    }}
                    if (col.is_lookup) {{
                        html += '<span class="field-badge lookup">LOOKUP</span>';
                    }}
                    if (col.is_enum) {{
                        html += '<span class="field-badge enum">ENUM</span>';
                    }}
                    html += '</div>';

                    html += '<div class="field-type">Type: <strong>' + escapeHtml(fieldType) + '</strong></div>';

                    if (col.is_lookup && col.lookup_table_name) {{
                        var targetField = col.lookup_column_name ? escapeHtml(col.lookup_column_name) : 'Unknown Field';
                        var targetTable = escapeHtml(col.lookup_table_name);
                        html += '<div class="field-details">Looks up to <strong>' + targetField + '</strong> on <strong>' + targetTable + '</strong></div>';
                    }}

                    if (col.is_enum && col.enum_options && col.enum_options.length) {{
                        var options = col.enum_options.map(escapeHtml).join(', ');
                        html += '<div class="field-details">Options: ' + options + '</div>';
                    }}

                    if (col.id) {{
                        html += '<div class="field-details"><code style="font-size:10px;">' + escapeHtml(col.id) + '</code> ';
                        html += '<button class="copy-btn" data-copy-text="' + escapeHtml(col.id) + '">Copy</button></div>';
                    }}

                    html += '</div>';
                }});
                html += '</div>';
            }}
            html += '</div>';

            return html;
        }};

        var bindPanelEvents = function() {{
            if (!rightPanel) {{
                return;
            }}

            var closeBtn = rightPanel.querySelector('[data-close-panel]');
            if (closeBtn) {{
                closeBtn.addEventListener('click', function() {{
                    showPlaceholder();
                }});
            }}

            rightPanel.querySelectorAll('[data-copy-text]').forEach(function(btn) {{
                btn.addEventListener('click', function() {{
                    var text = btn.getAttribute('data-copy-text');
                    if (!text) {{
                        return;
                    }}
                    var original = btn.textContent;
                    navigator.clipboard.writeText(text).then(function() {{
                        btn.textContent = 'Copied!';
                        setTimeout(function() {{
                            btn.textContent = original;
                        }}, 1000);
                    }}).catch(function() {{
                        btn.textContent = 'Error';
                        setTimeout(function() {{
                            btn.textContent = original;
                        }}, 1000);
                    }});
                }});
            }});
        }};

        var showTableDetails = function(tableId) {{
            if (!rightPanel) {{
                return;
            }}
            var table = tablesData[tableId];
            if (!table) {{
                showPlaceholder();
                return;
            }}

            rightPanel.classList.remove('placeholder-active');
            rightPanel.classList.remove('hidden');
            rightPanel.innerHTML = renderTableDetails(table);
            bindPanelEvents();
        }};

        showPlaceholder();

        var resetHighlighting = function() {{
            if (!highlightActive) {{
                return;
            }}

            nodes.forEach(function(node) {{
                var style = originalNodeStyles[node.id] || {{}};
                nodes.update({{
                    id: node.id,
                    opacity: 1,
                    color: style.color,
                    borderWidth: style.borderWidth
                }});
            }});

            edges.forEach(function(edge) {{
                var style = originalEdgeStyles[edge.id] || {{}};
                edges.update({{
                    id: edge.id,
                    opacity: 1,
                    color: style.color,
                    width: style.width
                }});
            }});

            highlightActive = false;
        }};

        var applyHighlighting = function(selectedNodeId) {{
            highlightActive = true;

            var connectedNodes = new Set(network.getConnectedNodes(selectedNodeId));
            connectedNodes.add(selectedNodeId);

            var connectedEdges = new Set(network.getConnectedEdges(selectedNodeId));

            nodes.forEach(function(node) {{
                var update = {{ id: node.id }};

                if (!connectedNodes.has(node.id)) {{
                    update.opacity = 0.1;
                }} else if (node.id === selectedNodeId) {{
                    var style = originalNodeStyles[node.id] || {{}};
                    update.opacity = 1;
                    update.borderWidth = 4;
                    update.color = {{
                        background: style.color && style.color.background ? style.color.background : style.color,
                        border: '#FFD700',
                        highlight: {{
                            background: style.color && style.color.background ? style.color.background : style.color,
                            border: '#FFD700'
                        }}
                    }};
                }} else {{
                    update.opacity = 0.6;
                }}

                nodes.update(update);
            }});

            edges.forEach(function(edge) {{
                var update = {{ id: edge.id }};
                var style = originalEdgeStyles[edge.id] || {{}};
                var baseColor = style.color && style.color.color ? style.color.color : style.color;

                if (!connectedEdges.has(edge.id)) {{
                    update.opacity = 0.05;
                    update.width = 1;
                    if (baseColor) {{
                        update.color = {{
                            color: baseColor,
                            opacity: 0.05
                        }};
                    }}
                }} else {{
                    update.opacity = 1;
                    update.width = 3;
                    if (baseColor) {{
                        update.color = {{
                            color: baseColor,
                            highlight: baseColor,
                            hover: baseColor
                        }};
                    }}
                }}

                edges.update(update);
            }});
        }};

        var showStatus = function(message) {{
            if (!statusMessage) {{
                return;
            }}

            statusMessage.textContent = message;
            statusMessage.style.display = 'block';

            setTimeout(function() {{
                statusMessage.style.display = 'none';
            }}, 2400);
        }};

        var serializeLayout = function() {{
            return {{
                positions: network.getPositions(),
                view: {{
                    position: network.getViewPosition(),
                    scale: network.getScale()
                }}
            }};
        }};

        var clearPendingAutoSave = function() {{
            if (autoSaveHandle) {{
                clearTimeout(autoSaveHandle);
                autoSaveHandle = null;
            }}
        }};

        var persistLayout = function(message) {{
            if (!supportsStorage) {{
                showStatus('Layout controls unavailable in this browser.');
                return;
            }}

            try {{
                localStorage.setItem(layoutStorageKey, JSON.stringify(serializeLayout()));
                updateLayoutStatus(true);
                layoutWasLoaded = true;
                layoutReady = true;
                if (message) {{
                    showStatus(message);
                }}
            }} catch (error) {{
                console.error('[viz] failed to save layout', error);
                showStatus('Failed to save layout.');
            }}
        }};

        var scheduleAutoSave = function(message) {{
            if (!supportsStorage) {{
                return;
            }}

            if (!layoutReady) {{
                return;
            }}

            if (autoSaveHandle) {{
                clearTimeout(autoSaveHandle);
            }}

            autoSaveHandle = setTimeout(function() {{
                autoSaveHandle = null;
                persistLayout(message);
            }}, 400);
        }};

        var resetLayout = function() {{
            if (supportsStorage) {{
                try {{
                    localStorage.removeItem(layoutStorageKey);
                }} catch (error) {{
                    console.warn('[viz] failed to clear stored layout', error);
                }}
            }}

            clearPendingAutoSave();
            hiddenNodes.clear();
            selectedNodes = [];
            resetHighlighting();
            showPlaceholder();
            network.unselectAll();

            nodes.clear();
            baseNodeData.forEach(function(node) {{
                nodes.add(Object.assign({{}}, node));
            }});
            edges.clear();
            baseEdgeData.forEach(function(edge) {{
                edges.add(Object.assign({{}}, edge));
            }});

            captureOriginalStyles();
            if (supportsStorage) {{
                updateLayoutStatus(false);
            }}
            layoutWasLoaded = false;
            layoutReady = false;

            network.setData({{
                nodes: nodes,
                edges: edges
            }});

            enablePhysicsWithCallback(function() {{
                showStatus('Layout reset to default arrangement.');
                network.fit({{
                    animation: {{
                        duration: 300,
                        easing: 'easeInOutCubic'
                    }}
                }});
            }});
        }};

        if (saveLayoutBtn && supportsStorage) {{
            saveLayoutBtn.addEventListener('click', function() {{
                persistLayout('Layout saved.');
            }});
        }}

        if (resetLayoutBtn) {{
            resetLayoutBtn.addEventListener('click', function() {{
                resetLayout();
            }});
        }}

        network.on('dragEnd', function(params) {{
            if (!supportsStorage) {{
                return;
            }}

            var message = (params && params.nodes && params.nodes.length > 0)
                ? 'Layout auto-saved.'
                : null;
            scheduleAutoSave(message);
        }});

        network.on('zoom', function() {{
            if (!supportsStorage) {{
                return;
            }}

            scheduleAutoSave();
        }});

        if (layoutWasLoaded && supportsStorage) {{
            showStatus('Loaded saved layout.');
        }}

        var toggleHelpVisibility = function() {{
            if (!helpBox) {{
                return;
            }}

            helpBox.style.display = helpBox.style.display === 'none' ? 'block' : 'none';
        }};

        var hideSelectedNodes = function() {{
            if (selectedNodes.length === 0) {{
                showStatus('Select a node first, then press H to hide.');
                return;
            }}

            selectedNodes.forEach(function(nodeId) {{
                hiddenNodes.add(nodeId);
                nodes.update({{ id: nodeId, hidden: true }});
            }});

            edges.forEach(function(edge) {{
                if (hiddenNodes.has(edge.from) || hiddenNodes.has(edge.to)) {{
                    edges.update({{ id: edge.id, hidden: true }});
                }}
            }});

            showStatus('Hidden ' + selectedNodes.length + ' node(s). Press Esc to restore.');
            network.unselectAll();
            selectedNodes = [];
            resetHighlighting();
        }};

        var hideConnectedComponent = function() {{
            if (selectedNodes.length === 0) {{
                showStatus('Select a node first, then press Shift+H to hide its component.');
                return;
            }}

            var queue = selectedNodes.slice();
            var visited = new Set(selectedNodes);

            while (queue.length) {{
                var current = queue.shift();
                hiddenNodes.add(current);

                network.getConnectedEdges(current).forEach(function(edgeId) {{
                    var edgeData = edges.get(edgeId);
                    if (!edgeData) {{
                        return;
                    }}
                    var adjacent = edgeData.from === current ? edgeData.to : edgeData.from;
                    if (!visited.has(adjacent)) {{
                        visited.add(adjacent);
                        queue.push(adjacent);
                    }}
                }});
            }}

            hiddenNodes.forEach(function(nodeId) {{
                nodes.update({{ id: nodeId, hidden: true }});
            }});

            edges.forEach(function(edge) {{
                if (hiddenNodes.has(edge.from) || hiddenNodes.has(edge.to)) {{
                    edges.update({{ id: edge.id, hidden: true }});
                }}
            }});

            showStatus('Hidden connected component (' + hiddenNodes.size + ' node(s)). Press Esc to restore.');
            network.unselectAll();
            selectedNodes = [];
            resetHighlighting();
        }};

        var restoreAll = function() {{
            if (hiddenNodes.size === 0) {{
                resetHighlighting();
                return;
            }}

            hiddenNodes.forEach(function(nodeId) {{
                nodes.update({{ id: nodeId, hidden: false }});
            }});

            edges.forEach(function(edge) {{
                edges.update({{ id: edge.id, hidden: false }});
            }});

            showStatus('Restored ' + hiddenNodes.size + ' node(s).');
            hiddenNodes.clear();
            resetHighlighting();
            network.unselectAll();
            selectedNodes = [];
        }};

        network.on('selectNode', function(params) {{
            if (!params.nodes || params.nodes.length === 0) {{
                resetHighlighting();
                return;
            }}

            applyHighlighting(params.nodes[0]);
            selectedNodes = params.nodes.slice();
        }});

        network.on('deselectNode', function() {{
            resetHighlighting();
            selectedNodes = [];
        }});

        network.on('click', function(params) {{
            if (params.nodes && params.nodes.length > 0) {{
                showTableDetails(params.nodes[0]);
            }} else {{
                showPlaceholder();
                resetHighlighting();
                selectedNodes = [];
            }}
        }});

        document.addEventListener('keydown', function(event) {{
            if (event.target && (event.target.tagName === 'INPUT' || event.target.tagName === 'TEXTAREA')) {{
                return;
            }}

            if (event.key === 'h' || event.key === 'H') {{
                event.preventDefault();
                if (event.shiftKey) {{
                    hideConnectedComponent();
                }} else {{
                    hideSelectedNodes();
                }}
            }} else if (event.key === 'Escape') {{
                event.preventDefault();
                restoreAll();
            }} else if (event.key === '?') {{
                event.preventDefault();
                toggleHelpVisibility();
            }}
        }});
{debug_js}
"""

    init_js = """
        var bootVisualization = function() {
{boot_body}
        };

        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', bootVisualization);
        } else {
            bootVisualization();
        }
""".replace('{boot_body}', '\n'.join('            ' + line for line in boot_function.strip('\n').split('\n')))

    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Table Relationships - {data_model.organization_name}</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style type="text/css">
        html, body {{
            height: 100%;
            margin: 0;
        }}

        body {{
            font-family: Arial, sans-serif;
            display: flex;
            flex-direction: column;
        }}

        #header {{
            background: #333;
            color: white;
            padding: 16px 24px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.15);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            flex-wrap: wrap;
        }}

        #header h1 {{
            margin: 0;
            font-size: 24px;
        }}

        .header-left {{
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .header-actions {{
            display: flex;
            gap: 8px;
            align-items: center;
            flex-wrap: wrap;
        }}

        .header-button {{
            background: #4169E1;
            color: white;
            border: none;
            padding: 8px 14px;
            border-radius: 4px;
            font-size: 13px;
            cursor: pointer;
            transition: background 0.2s ease;
        }}

        .header-button:hover {{
            background: #3657b7;
        }}

        .header-button.secondary {{
            background: transparent;
            border: 1px solid rgba(255,255,255,0.6);
        }}

        .header-button.secondary:hover {{
            background: rgba(255,255,255,0.1);
        }}

        .header-button:disabled {{
            opacity: 0.5;
            cursor: not-allowed;
        }}

        .layout-status {{
            font-size: 12px;
            color: rgba(255,255,255,0.7);
        }}

        .layout-status.saved {{
            color: #90EE90;
        }}

        .layout-status.disabled {{
            color: rgba(255,255,255,0.5);
        }}

        #container {{
            display: flex;
            flex: 1;
            min-height: 0;
        }}

        #left-panel {{
            flex: 1;
            display: flex;
            flex-direction: column;
            min-width: 0;
            min-height: 0;
        }}

        #mynetwork {{
            flex: 1;
            min-height: 400px;
            border-right: 1px solid #ddd;
        }}

        .legend {{
            flex-shrink: 0;
            padding: 12px 24px;
            background: #f9f9f9;
            border-top: 1px solid #ddd;
        }}

        .legend h3 {{
            margin: 0 0 8px 0;
            font-size: 16px;
            color: #333;
        }}

        .legend-item {{
            margin: 4px 0;
            color: #555;
            font-size: 13px;
        }}

        #right-panel {{
            width: 360px;
            background: #fff;
            border-left: 1px solid #ddd;
            padding: 24px;
            display: flex;
            flex-direction: column;
            overflow-y: auto;
        }}

        #right-panel.hidden {{
            display: none;
        }}

        #right-panel.placeholder-active {{
            justify-content: center;
            align-items: center;
            color: #888;
        }}

        #right-panel.placeholder-active p {{
            margin: 0;
            text-align: center;
        }}

        #right-panel .placeholder-icon {{
            font-size: 48px;
            margin-bottom: 12px;
        }}

        .details-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
            padding-bottom: 10px;
            border-bottom: 2px solid #333;
        }}

        .details-header h2 {{
            margin: 0;
            font-size: 20px;
            color: #333;
        }}

        .close-btn {{
            background: #ff6347;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 13px;
        }}

        .close-btn:hover {{
            background: #e5533d;
        }}

        .info-section {{
            margin: 16px 0;
        }}

        .info-label {{
            font-weight: bold;
            color: #555;
            font-size: 11px;
            text-transform: uppercase;
            margin-bottom: 6px;
        }}

        .info-value {{
            color: #333;
            font-size: 14px;
        }}

        .info-value + .info-value {{
            margin-top: 6px;
        }}

        .info-subtext {{
            color: #666;
            font-size: 12px;
        }}

        .field-list {{
            display: flex;
            flex-direction: column;
            gap: 10px;
        }}

        .field-item {{
            background: #f5f5f5;
            border-left: 3px solid #4169E1;
            border-radius: 5px;
            padding: 10px 12px;
        }}

        .field-name {{
            font-weight: bold;
            color: #333;
            font-size: 14px;
        }}

        .field-type {{
            color: #666;
            font-size: 12px;
            margin-top: 4px;
        }}

        .field-badge {{
            display: inline-block;
            margin-left: 6px;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 10px;
            color: white;
        }}

        .field-badge.lookup {{
            background: #32CD32;
        }}

        .field-badge.enum {{
            background: #FFA500;
        }}

        .field-badge.required {{
            background: #ff6347;
        }}

        .field-details {{
            font-size: 12px;
            color: #555;
            margin-top: 6px;
        }}

        .copy-btn {{
            background: #4169E1;
            color: white;
            border: none;
            padding: 3px 8px;
            border-radius: 3px;
            cursor: pointer;
            font-size: 11px;
            margin-left: 6px;
        }}

        .copy-btn:hover {{
            background: #3152b8;
        }}

        .help-box {{
            position: fixed;
            top: 90px;
            right: 24px;
            background: rgba(255, 255, 255, 0.95);
            border: 2px solid #4169E1;
            border-radius: 8px;
            padding: 14px 16px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.15);
            max-width: 260px;
            font-size: 12px;
            line-height: 1.4;
        }}

        .help-box h3 {{
            margin: 0 0 8px 0;
            color: #4169E1;
            font-size: 14px;
        }}

        .help-item {{
            margin: 6px 0;
            color: #333;
        }}

        .key {{
            display: inline-block;
            background: #f0f0f0;
            border: 1px solid #ccc;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: monospace;
            font-size: 11px;
            margin-right: 6px;
        }}

        .status-message {{
            position: fixed;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: #4169E1;
            color: white;
            padding: 8px 16px;
            border-radius: 4px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.2);
            font-size: 12px;
            display: none;
        }}
    </style>
</head>
<body>
    <div id="header">
        <div class="header-left">
            <h1>Table Relationships - {data_model.organization_name}</h1>
            <div id="layoutStatus" class="layout-status">Layout not saved</div>
        </div>
        <div class="header-actions">
            <button id="saveLayoutBtn" class="header-button">Save Layout</button>
            <button id="resetLayoutBtn" class="header-button secondary">Reset Layout</button>
        </div>
    </div>
    <div id="container">
        <div id="left-panel">
            <div id="mynetwork"></div>
            <div class="legend">
                <h3>Legend</h3>
                <div class="legend-item">🔵 Blue edges: Lookup relationships</div>
                <div class="legend-item">🔴 Red dashed edges: Parent-child relationships</div>
                <div class="legend-item">🟦 Light blue nodes: Top-level tables</div>
                <div class="legend-item">🟧 Peach nodes: Child tables</div>
            </div>
        </div>
        <div id="right-panel" class="hidden">
            <div class="placeholder-icon">📋</div>
            <p>Interactive panel coming soon.</p>
        </div>
    </div>

    <div class="help-box" id="helpBox">
        <h3>Keyboard Shortcuts</h3>
        <div class="help-item"><span class="key">H</span> Hide selected node(s)</div>
        <div class="help-item"><span class="key">Shift + H</span> Hide connected component</div>
        <div class="help-item"><span class="key">Esc</span> Show all nodes</div>
        <div class="help-item"><span class="key">?</span> Toggle help</div>
    </div>

    <div class="status-message" id="statusMessage"></div>

    <script type="text/javascript">
{init_js}
    </script>
</body>
</html>"""

    return html
