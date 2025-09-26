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

## Project Status (Updated: 2025-09-19)

### ✅ Complete Implementation - All Features Working
The codebase has been successfully refactored into a modular architecture and now captures ALL three key relationships:

1. **Authentication Management** - No more hardcoded tokens. Auth tokens now use:
   - Environment variable `DOSS_AUTH_TOKEN`
   - `.env` file
   - `config.json` file

2. **Modular Architecture** - Core functionality separated into distinct modules:
   - `config.py` - Authentication and configuration management
   - `doss_api.py` - Centralized GraphQL queries and API interactions
   - `data_model.py` - Core data structures (Table, Column, Workspace, DataModel, Relationship)
   - `schema_parser.py` - RJSF schema parsing logic
   - `data_discovery.py` - Comprehensive table and relationship discovery
   - `csv_generator.py` - Spec-compliant CSV generation
   - `retrieve_complete_data_model.py` - Main script using modular architecture

3. **Full Working Functionality**:
   - ✅ Successfully retrieves all top-level tables
   - ✅ Discovers and retrieves all child tables recursively
   - ✅ Captures complete column/field information with correct data types
   - ✅ Identifies LOOKUP relationships (TABLE_LOOKS_UP_TO) with target table/column info
   - ✅ Maintains parent-child relationships (IS_CHILD_OF)
   - ✅ **NEW: Discovers workspace relationships (ON_WORKSPACE)** - tables appearing on other tables' workspaces
   - ✅ **NEW: Extracts ENUM fields with all allowed options** - identifies and exports enum fields with their values
   - ✅ Generates spec-compliant CSV with all 13 required columns properly populated
   - ✅ Creates interactive visualizations and DOT graphs showing all relationship types
   - ✅ Exports enum analysis with complete table and column IDs

### Recent Updates (2025-09-25)

**Data Model Extraction:**
- Added enum field extraction capability with `EnumExtractor` module
- Fixed schema parser to handle both RJSF and columns array formats
- Improved column merging to match by name when IDs unavailable
- Enum options now properly captured and exported with full IDs
- Added `enum_options` field to Column dataclass

**NEW: Migration Validation Tool:**
- Added `validate_migration.py` script for pre-upload data validation
- Validates CSV data against extracted DOSS schema
- Checks lookup column references for data integrity
- Validates enum values against allowed options
- Generates dependency-based upload order using topological sorting
- Creates detailed error reports with row-level validation issues
- Supports partial migrations (subset of tables)

### Previous Fixes (2025-09-19)
- Fixed workspace relationship discovery by using correct `workspaces(organizationId:)` GraphQL query
- Implemented proper workspace view parsing to identify tables appearing on other tables' workspaces
- Updated Relationship dataclass to support all three relationship types
- All "On Table Workspace" columns in CSV now correctly populated

### Development Notes
- Latest changes in `fix-workspace-relationships` branch successfully tested
- The system now captures all 3 key relationships (TABLE_LOOKS_UP_TO, IS_CHILD_OF, and ON_WORKSPACE)
- Successfully identifies tables like "SKU Alias" appearing on "SKUs" workspace 
 


## Commands

### Primary Data Retrieval (Recommended)

**Retrieve complete data model with all relationships:**
```bash
python3 scripts/retrieve_complete_data_model.py <organization_id>
# Example: python3 scripts/retrieve_complete_data_model.py b70991b4-e31d-4a19-b3bc-f62e58eb3653
```
This creates a directory `{OrganizationName}_Complete_Data_Model_{timestamp}/` with:
- Complete CSV with all tables, fields, and relationships
- Individual JSON schemas for each table
- Interactive HTML visualization
- GraphViz DOT file and PNG diagram
- Summary report with statistics
- **Enum analysis** in `enum_analysis/` subdirectory:
  - `enum_fields.csv` - All enum fields with table/column IDs and allowed values
  - `enum_fields.json` - JSON export with statistics and unique values

### Data Migration Validation (NEW)

**Validate data before uploading to DOSS:**
```bash
# First, extract the data model
python3 scripts/retrieve_complete_data_model.py <organization_id>

# Create migration directory and add CSV files
mkdir <extracted_data_model_dir>/migration
# Add CSV files named after target tables (e.g., Contacts.csv, Products.csv)

# Run validation
python3 scripts/validate_migration.py <extracted_data_model_dir>
# Example: python3 scripts/validate_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
```

The migration validator:
- **Validates schemas** - Ensures CSV columns match target table definitions
- **Checks lookups** - Verifies all lookup values exist in referenced tables
- **Validates enums** - Ensures enum values match allowed options
- **Generates upload order** - Creates dependency-based upload sequence
- **Produces error reports** - Detailed CSV with all validation issues

Output files:
- `migration/validation_errors.csv` - Detailed error list with row numbers
- `migration/upload_order.txt` - Recommended upload sequence
- Console report with summary statistics

**Create test migration data:**
```bash
# Basic example with generic tables
python3 scripts/setup_migration_example.py <extracted_data_model_dir>

# Realistic example with actual DOSS tables
python3 scripts/create_realistic_migration.py <extracted_data_model_dir>
```

**Legacy scripts (still available):**
```bash
python3 retrieve_child_tables.py <organization_id>  # Older version
python3 retrieve_organization_data_model.py <organization_id>  # Basic version
```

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
- `scripts/retrieve_complete_data_model.py` - Main script for extracting data models (recommended)
- `scripts/validate_migration.py` - Validates migration data before DOSS upload (NEW)

**Migration Helper Scripts:**
- `scripts/setup_migration_example.py` - Creates basic test migration data
- `scripts/create_realistic_migration.py` - Creates realistic migration data with actual table names

**Core Modules (in src/):**
- `config.py` - Authentication and configuration management
- `doss_api.py` - GraphQL API client for DOSS platform
- `data_model.py` - Core data structures (Table, Column, Workspace, DataModel, Relationship)
- `schema_parser.py` - Parse RJSF schemas and column formats
- `data_discovery.py` - Discover tables, relationships, and workspaces
- `csv_generator.py` - Generate spec-compliant CSV output
- `enum_extractor.py` - Extract and analyze enum fields with allowed options

**Legacy Scripts (in legacy/):**
- `retrieve_child_tables.py` - Older complete data model script
- `retrieve_organization_data_model.py` - Basic data model retrieval
- `retrieve-full-table-schemas.py` - Fetches schemas via GraphQL
- `parse_tables.py` - Converts JSON schemas to CSV

**Visualization Generators (in visualizations/):**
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