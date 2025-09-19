# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based database schema visualization tool that extracts and describes the data model for a specified organization on the DOSS platform. The project fetches table schemas via GraphQL API, analyzes relationships through LOOKUP columns and parent-child hierarchies, and generates multiple visualization formats.

DOSS organizes its data model using tables, lookup columns, child tables, and tables that appear on workspaces. The objective of this project is to retrieve all of the tables and their schemas (along with their ids) and create two things:
1. An easy reference guide, in the form of a csv that records all of the tables, their fields, and relations between fields
2. A visualization (or a couple of them) of that schema

Later extensions of the project could see the addition of more sophisticated analytical tools, but this is strictly optional and not a priority. Currently the project includes some code for a cycle detection algorithm, but the current priority should be getting the core functionality working. The codebase needs to be refactored to separate out key functionality so that it can be developed and debugged independently. Currently, the code does not successfully retreive child tables, or tables which appear on other table's workspaces.

These are the key relations between tables:
1. TABLE_LOOKS_UP_TO(A, B). This holds if there is a field in Table A that looks up to a field in Table B. 
      This depends on the more specific relation: FIELD_LOOKS_UP_TO(A.X, B.Y), which holds if field X on Table A looks up to field Y on Table B
2. IS_CHILD_OF(A, B). This holds if Table A is a child table of Table B. Note that child tables are children of exactly one parent, and never themselves have children.
3. ON_WORKSPACE(A, B). This holds if Table A appears on the workspace associated with Table B.

The subdirectory /GraphQL\ Requests\ and\ Responses contains examples of the sorts of GraphQL queries and responses that can be used to identify these relationships. 

### Spec for the Reference CSV
The csv should have the following headers: On Table Workspace (Table Name), On Table Workspace (Table ID), Is Child Of (Table Name), Is Child Of (Table ID), Table Name, Table ID, Field Name, Field ID, Field Type, Field Looks Up to Table (Name), Field Looks Up to Table (ID), Field Looks Up to Field (Name), Field Looks Up to Field (ID). 

The rows in this csv should correspond to all fields on all tables in the organization. 
If the table that a row appears on is not on a Workspace associated with another table, the first two columns of the CSV should be left blank. 
If the table that a row appears on is not a child of another table, the third and fourth columns should be blank. 
If the field that the row corresponds to is not of type LOOKUP, the last four columns in that row should be blank. 
If this is properly formed, all of the key relations will be captured in this reference table. The generation of visualizations should be based on the relations as captured by the .csv, and should NOT be dervied separately from the RJSF files themselves. This ensures perfect representational parity between the reference csv and the visualizations. 

## Priorities
- Refactor the existing code to separate out distinct aspects of its core functionality. 
- Make sure that there is functionality to extract (and organize) all RJSF files necessary for completely identifying all of the key relations above
- Make sure that there is functionality to parse/query all of the RJSF files to capture the key relations
- Thoroughly test the querying and parsing to ensure the behavior is as expected

MAKE SURE TO DO ALL CHANGES IN A NEW BRANCH AND TO THOROUGHLY TEST AND CHECK WITH ME BEFORE MERGING ANYTHING. 
It likely makes sense to begin with a minor refactor so that auth tokens are no longer hardcoded in the scripts where they are used, and instead go in either an environment variable or a config file so that I can provide you a fresh one to test with. 
 


## Commands

### Primary Data Retrieval (Recommended)

**Retrieve complete data model with child tables:**
```bash
python3 retrieve_child_tables.py <organization_id>
# Example: python3 retrieve_child_tables.py 42477070-7a61-40b6-aad7-45467081bd80
```
This creates a directory `{OrganizationName}_child_tables_{timestamp}/` with all outputs.

**Retrieve basic data model (without child tables):**
```bash
python3 retrieve_organization_data_model.py <organization_id>
# Example: python3 retrieve_organization_data_model.py 7f003700-c3b0-45bf-b3c1-38d2f58afcca
```
This creates a directory `{OrganizationName} Data Model - {timestamp}/` with basic outputs.

### Manual Pipeline Steps (Legacy)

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
   cd "Generate Graphs"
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
4. For PNG generation, ensure Graphviz is installed: `brew install graphviz` (macOS)

## Architecture

### Data Flow
1. **API Retrieval** → GraphQL queries to `api-admin.doss.com` fetch table schemas
2. **Schema Storage** → JSON files saved in organization-specific directories
3. **CSV Parsing** → Flattens nested JSON to CSV format with parent relationships
4. **Relationship Analysis** → Identifies LOOKUP columns and parent-child hierarchies
5. **Visualization** → Interactive HTML (vis.js), DOT (GraphViz), PNG, or Mermaid formats

### Key Scripts

**Primary Scripts:**
- `retrieve_child_tables.py` - Complete data model with child table discovery (recommended)
- `retrieve_organization_data_model.py` - Basic data model retrieval

**Legacy Scripts:**
- `retrieve-full-table-schemas.py` - Fetches schemas via GraphQL (contains hardcoded auth token)
- `parse_tables.py` - Converts JSON schemas to CSV

**Visualization Generators (in Generate Graphs/):**
- `generate_table_graph_interactive.py` - Creates draggable web visualization
- `generate_table_graph.py` - Creates GraphViz DOT format
- `generate_table_graph_mermaid.py` - Creates Mermaid diagram format


### Relationship Detection
The system identifies table relationships by:
1. Scanning for columns with type "LOOKUP" or "ARRAY<LOOKUP>"
2. Extracting the referenced table ID from lookup definitions
3. Discovering parent-child relationships through getTable queries
4. Building a directed graph of table dependencies
5. Color-coding visualizations (blue for top-level, peach for children)
TODO: rethink visualization for representing each of the key relations. 
We know that the nodes should be Tables (all of them!) and the directed edges should correspond to the key relations identified at the top.


### Authentication
Scripts require a Bearer token in the `HARDCODED_AUTH_TOKEN` variable. Update this token in the script before running:
```python
HARDCODED_AUTH_TOKEN = "your_token_here"
```
This should probably be 

### Output Structure

**retrieve_child_tables.py outputs:**
- `{org}_tables_and_fields.csv` - Complete table/field inventory with parent relationships
- `{org}_complete_table_list.json` - Full table metadata and relationships
- `{org}_table_hierarchy.txt` - Human-readable parent-child hierarchy
- `{org}_schemas/` - Directory containing all table schemas
- `{org}_table_relationships.html` - Interactive visualization
- `{org}_table_relationships.dot` - GraphViz format
- `{org}_table_relationships.png` - Static relationship diagram

**retrieve_organization_data_model.py outputs:**
- `{org}_tables_and_fields.csv` - Table and field inventory
- `{org}_schemas/` - Directory with individual schema JSON files
- `{org}_table_relationships.dot` - GraphViz relationship graph
- `{org}_table_relationships.png` - Visual relationship diagram

## Development Notes

- Python 3.9+ with standard library only (no pip dependencies required)
- Interactive visualizations use embedded vis.js library (CDN loaded)
- Graphviz required only for PNG generation (optional)
- Special characters in table names are automatically sanitized
- Scripts handle organization names with spaces and special characters