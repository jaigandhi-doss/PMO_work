# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based database schema visualization tool that analyzes table relationships from the Verve inventory management system. The project fetches table schemas via GraphQL API, analyzes relationships through LOOKUP columns, and generates multiple visualization formats.

## Commands

### Running the Data Pipeline

1. **Fetch table schemas from API:**
   ```bash
   python3 retrieve-full-table-schemas.py
   ```
   Downloads table schemas to `all_verve_schemas/` directory

2. **Parse schemas to CSV:**
   ```bash
   python3 parse_tables.py all_verve_schemas verve_tables_and_fields.csv
   ```
   Converts JSON schemas to flat CSV format

3. **Generate visualizations:**
   ```bash
   # Interactive HTML visualization (recommended)
   python3 generate_table_graph_interactive.py

   # GraphViz DOT format
   python3 generate_table_graph.py

   # Mermaid diagram format
   python3 generate_table_graph_mermaid.py
   ```

### Testing Changes

No automated tests exist. To verify changes:
1. Run the script and check output files are generated
2. Open HTML visualizations in a browser to verify rendering
3. Check console for Python errors

## Architecture

### Data Flow
1. **API Retrieval** → GraphQL queries to `api-admin.doss.com` fetch table schemas
2. **Schema Storage** → JSON files saved in `all_verve_schemas/` directory
3. **CSV Parsing** → `parse_tables.py` flattens nested JSON to CSV format
4. **Relationship Analysis** → Scripts identify LOOKUP columns to map table relationships
5. **Visualization** → Generate interactive HTML (vis.js), DOT (GraphViz), or Mermaid formats

### Key Files
- `retrieve-full-table-schemas.py` - Fetches schemas via GraphQL (contains hardcoded auth token)
- `parse_tables.py` - Converts JSON schemas to CSV
- `generate_table_graph_interactive.py` - Creates draggable web visualization (main output)
- `generate_table_graph.py` - Creates GraphViz DOT format
- `generate_table_graph_mermaid.py` - Creates Mermaid diagram format

### Relationship Detection
The system identifies table relationships by:
1. Scanning for columns with type "LOOKUP"
2. Extracting the referenced table ID from lookup definitions
3. Building a directed graph of table dependencies
4. Visualizing connections between related tables

### Output Files
- `table_relationships_interactive.html` - Main interactive visualization
- `table_relationships.dot` - GraphViz format
- `table_relationships.mmd` - Mermaid format
- `verve_tables_and_fields.csv` - Parsed table/field data

## Development Notes

- Python 3.9+ with standard library only (no pip dependencies)
- Auth token is hardcoded in `retrieve-full-table-schemas.py`
- Interactive visualizations use embedded vis.js library (CDN loaded)
- No external package dependencies or virtual environment needed