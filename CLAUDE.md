# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based database schema visualization tool that extracts and describes the data model for a specified organization on the DOSS platform. The project fetches table schemas via GraphQL API, analyzes relationships through LOOKUP columns and parent-child hierarchies, and generates multiple visualization formats.

DOSS organizes its data model using tables, lookup columns, child tables, and tables that appear on workspaces. This project supports a complete workflow for data model analysis, migration, and data operations:

1. **Data Model Extraction**: Retrieve all tables and schemas (including child tables and workspace relationships) and generate:
   - Easy reference CSV with all tables, fields, and relations
   - Interactive visualizations of the schema
   - Analysis of enum fields with allowed values

2. **Migration Template Generation**: Generate pre-formatted CSV templates for data migration based on the extracted schema

3. **Migration Validation**: Validate planned migration data against the schema, checking lookup references, enum values, and generating upload order

4. **Migration File Preparation**: Automatically clean migration files by removing type hint rows and marker columns, creating upload-ready copies

5. **Icon Update Mutation Generation**: Generate GraphQL mutations to bulk update table icons by matching extracted table names with icon mappings

6. **CSV Download**: Export table data as CSV with automatic pagination, proper column names, and Row ID column included. Supports both single-table downloads and bulk organization-wide downloads with configurable row limits and truncation detection.

7. **CSV Upload**: Import CSV data directly to DOSS tables with validation and auto-generation of Row IDs

8. **Workflow Extraction & Analysis** (NEW): Extract and analyze DOSS workflows, actions, and steps to understand automation and data flows:
   - Extract complete workflow hierarchies (workflows → actions → steps)
   - Download full action JSONs with triggers and configurations
   - Build table dependency graphs showing which workflows read from/write to tables
   - Generate impact analysis reports (what workflows affect a specific table?)
   - Create visual network diagrams of workflow-table relationships
   - Trace direct and indirect dependencies between tables via workflow logic

These are the key relations between tables:
1. TABLE_LOOKS_UP_TO(A, B). This holds if there is a field in Table A that looks up to a field in Table B.
      This depends on the more specific relation: FIELD_LOOKS_UP_TO(A.X, B.Y), which holds if field X on Table A looks up to field Y on Table B
2. IS_CHILD_OF(A, B). This holds if Table A is a child table of Table B. Note that child tables are children of exactly one parent, and never themselves have children.
3. ON_WORKSPACE(A, B). This holds if Table A appears on the workspace associated with Table B. 

### Spec for the Reference CSV
The csv should have the following headers: On Table Workspace (Table Name), On Table Workspace (Table ID), Is Child Of (Table Name), Is Child Of (Table ID), Table Name, Table ID, Field Name, Field ID, Field Type, Field Required?, Field Looks Up to Table (Name), Field Looks Up to Table (ID), Field Looks Up to Field (Name), Field Looks Up to Field (ID).

The rows in this csv should correspond to all fields on all tables in the organization.
If the table that a row appears on is not on a Workspace associated with another table, the first two columns of the CSV should be left blank.
If the table that a row appears on is not a child of another table, the third and fourth columns should be blank.
The "Field Required?" column should contain TRUE if the field has `isNullable: false` in the schema, and FALSE otherwise.
If the field that the row corresponds to is not of type LOOKUP, the last four columns in that row should be blank.
If this is properly formed, all of the key relations will be captured in this reference table. The generation of visualizations should be based on the relations as captured by the .csv, and should NOT be dervied separately from the RJSF files themselves. This ensures perfect representational parity between the reference csv and the visualizations. 

## Project Status (Updated: 2025-10-01)

### ✅ Complete Implementation - All Features Working
The codebase has been successfully refactored into a modular architecture and now captures ALL three key relationships:

1. **Authentication Management** - No more hardcoded tokens. Auth tokens now use:
   - Environment variable `DOSS_AUTH_TOKEN`
   - `.env` file
   - `config.json` file

2. **Modular Architecture** - Core functionality separated into distinct modules:
   - `config.py` - Authentication and configuration management
   - `doss_api.py` - Centralized GraphQL queries and API interactions (schema operations)
   - `data_model.py` - Core data structures (Table, Column, Workspace, DataModel, Relationship)
   - `schema_parser.py` - RJSF schema parsing logic
   - `data_discovery.py` - Comprehensive table and relationship discovery
   - `csv_generator.py` - Spec-compliant CSV generation
   - `graph_analyzer.py` - Graph analysis and subgraph extraction (neighbors, upstream, downstream, components, paths)
   - `table_data_download.py` - Table data download API (row operations)
   - `table_data_upload.py` - Table data upload API (CSV import)
   - `retrieve_complete_data_model.py` - Main script using modular architecture

3. **Full Working Functionality**:
   - ✅ Successfully retrieves all top-level tables
   - ✅ Discovers and retrieves all child tables recursively
   - ✅ Captures complete column/field information with correct data types
   - ✅ Identifies LOOKUP relationships (TABLE_LOOKS_UP_TO) with target table/column info
   - ✅ Maintains parent-child relationships (IS_CHILD_OF)
   - ✅ **NEW: Discovers workspace relationships (ON_WORKSPACE)** - tables appearing on other tables' workspaces
   - ✅ **NEW: Extracts ENUM fields with all allowed options** - identifies and exports enum fields with their values
   - ✅ **NEW: Tracks required fields** - identifies fields with `isNullable: false` throughout the pipeline
   - ✅ Generates spec-compliant CSV with all 14 required columns properly populated
   - ✅ Creates interactive visualizations and DOT graphs showing all relationship types
   - ✅ Exports enum analysis with complete table and column IDs

### Recent Updates (2025-10-01)

**Field Required Tracking & Template Improvements (2025-10-01):**
- Added "Field Required?" column to reference CSV showing TRUE/FALSE for each field
- Migration templates now show "REQUIRED - " prefix in type hints for required fields
- DOSS autogenerated ID fields (type='ID') now completely excluded from migration templates
- Added `is_nullable` field to Column dataclass with `is_required` property
- Schema parser extracts `isNullable` from JSON schemas throughout data model pipeline
- Example type hints: "REQUIRED - LOOKUP TO: Name ON Organizations" vs "LOOKUP TO: Name ON Organizations"

**FORMULA and ID Field Exclusion (2025-10-01):**
- FORMULA fields completely excluded from migration templates (previously included with warnings)
- DOSS ID fields no longer appear in templates (previously showed "DOSS ID - delete before upload")
- Migration templates now only contain user-editable fields

**CSV Download & Upload Implementation:**
- Added `table_data_download.py` module for downloading table rows as CSV
- Added `table_data_upload.py` module for uploading CSV data to tables
- Implemented `download_table_data.py` script with pagination support (500 rows per batch)
- Implemented `upload_table_data.py` script with multipart/form-data file upload
- Implemented `download_all_table_data.py` for bulk organization-wide CSV downloads
- Row ID column now included as first column in downloaded CSVs
- Automatic column name resolution from table schema
- Server-side type conversion and LOOKUP resolution on upload

**Migration Template & Validation Improvements (2025-09-30):**
- Added `TYPE_HINT_DELETE_BEFORE_UPLOAD` marker column to all generated templates for reliable type hint row detection
- Updated validation script to update files in-place instead of creating _updated.csv or _generated.csv files
- Added automatic backup to `migration/originals/` folder before modifying any files
- Improved type hint row detection with explicit marker column check (fallback to pattern matching for older templates)
- Fixed lookup table generation to update existing files instead of always creating new ones
- Type hint rows properly preserved during file updates

**Data Model Extraction (2025-09-25):**
- Added enum field extraction capability with `EnumExtractor` module
- Fixed schema parser to handle both RJSF and columns array formats
- Improved column merging to match by name when IDs unavailable
- Enum options now properly captured and exported with full IDs
- Added `enum_options` field to Column dataclass

**Migration Validation Tool (2025-09-25):**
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

### Step 1: Data Model Extraction (Required First Step)

**Retrieve complete data model with all relationships:**
```bash
python3 scripts/retrieve_complete_data_model.py <organization_id>
# Example: python3 scripts/retrieve_complete_data_model.py b70991b4-e31d-4a19-b3bc-f62e58eb3653
```

This creates a directory `{OrganizationName}_Complete_Data_Model_{timestamp}/` with:
- **Complete reference CSV** - All tables, fields, and relationships (14 columns per spec)
- **Individual JSON schemas** - One file per table in `schemas/` subdirectory
- **Interactive HTML visualization** - Draggable graph showing relationships
- **GraphViz files** - DOT format and PNG diagram
- **Summary report** - Statistics on tables, fields, and relationships
- **Enum analysis** - In `enum_analysis/` subdirectory:
  - `enum_fields.csv` - All enum fields with table/column IDs and allowed values
  - `enum_fields.json` - JSON export with statistics and unique values

### Step 2: Migration Template Generation (Optional)

**Generate pre-formatted CSV templates for data migration:**
```bash
python3 scripts/generate_migration_templates.py <extracted_data_model_dir> [table_names...]

# Generate templates for all tables
python3 scripts/generate_migration_templates.py output/Bootloader_Complete_Data_Model_20250925_162013

# Generate templates for specific tables only
python3 scripts/generate_migration_templates.py output/Bootloader_Complete_Data_Model_20250925_162013 Contacts Products Orders
```

This creates a `migration/` directory with:
- **CSV templates for each table** with proper column headers matching exact schema field names
- **Type hint rows** (row 2) containing guidance like "TEXT", "REQUIRED - LOOKUP TO:", "ENUM: {options}", etc.
- **Marker column** (`TYPE_HINT_DELETE_BEFORE_UPLOAD`) for reliable type hint row detection by validation script
- **Auto-generated ID fields excluded** - System-managed fields with `indexAutogenerate: true` are not included
- **DOSS ID fields excluded** - Autogenerated ID fields (type='ID') are completely omitted
- **FORMULA fields excluded** - Computed fields are not included in templates
- **Empty data row** (row 3) ready for you to populate with migration data

Template features:
- **Required fields** show "REQUIRED - " prefix: `REQUIRED - TEXT` or `REQUIRED - LOOKUP TO: Name ON Organizations`
- **Optional fields** show no prefix: `TEXT` or `LOOKUP TO: Name ON Organizations`
- Enum fields show all allowed values: `ENUM: {Active, Inactive}` or `REQUIRED - ENUM: {Active, Inactive}`
- Lookup fields show target: `LOOKUP TO: Name ON Organizations`
- Date fields show format: `DATE (YYYY-MM-DD)`

**Important**: Before uploading to DOSS, you must delete the type hint row (row 2) from each file. You can do this manually, or use the automated prep script (Step 3.5) to clean all files at once.

### Step 3: Migration Validation (Optional)

**Validate migration data before uploading to DOSS:**
```bash
# After populating the migration templates with your data
python3 scripts/validate_migration.py <extracted_data_model_dir>

# Example
python3 scripts/validate_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
```

The validator expects CSV files in a `migration/` subdirectory.

**What the migration validator does:**

1. **Type hint row detection** - Automatically detects and excludes type hint rows from validation using the marker column
2. **Schema validation** - Ensures CSV columns match target table definitions (excluding auto-generated ID fields)
3. **Missing column addition** - Adds any missing columns required by the schema to existing files
4. **Lookup validation** - Verifies all lookup values exist in referenced table columns
5. **Lookup table generation/update** - If lookup values are missing:
   - Checks if the target table file exists in `migration/`
   - If exists: Updates it by adding missing lookup values
   - If not: Creates a new file with the required values
6. **Enum validation** - Ensures enum values match allowed options
7. **Upload order generation** - Creates dependency-based upload sequence (only includes tables with data + their dependencies)

**File handling:**
- **Original files are backed up** to `migration/originals/` before any modifications
- **Files are updated in-place** - No `_updated.csv` or `_generated.csv` suffixes
- **Type hint rows are preserved** during updates but excluded from validation
- If you run validation multiple times, each run backs up the current state before modifying

**Output files** (created in data model root directory):
- `validation_warnings.csv` - Detailed error list with row numbers and suggested fixes
- `upload_order_with_instructions.txt` - Recommended upload sequence with detailed notes on:
  - Modified files (columns added)
  - Generated files (new lookup tables)
  - Type hint row warnings
  - Dependencies for each table
- `migration/originals/` - Backup folder containing original files before modification
- Console report with summary statistics

**Important notes:**
- You must delete type hint rows before uploading to DOSS (use Step 3.5 to automate this)
- Review any generated lookup table files - they contain only the minimum required data
- Follow the upload order to ensure referential integrity

### Step 3.5: Prepare Migration Files for Upload (Optional)

**Clean migration files before uploading to DOSS:**
```bash
python3 scripts/prep_migration_for_upload.py <extracted_data_model_dir>

# Example
python3 scripts/prep_migration_for_upload.py output/Bootloader_Complete_Data_Model_20250925_162013
```

This script:
- Reads all CSV files from the `migration/` subdirectory
- Creates a `prepped_to_migrate/` folder with cleaned copies
- Removes the type hint row (if still present)
- Removes the `TYPE_HINT_DELETE_BEFORE_UPLOAD` marker column

The files in `prepped_to_migrate/` are ready to upload directly to DOSS without any manual editing.

**What gets cleaned:**
1. **Type hint rows** - Automatically detected and removed (whether on row 2 or row 3)
2. **Marker column** - The `TYPE_HINT_DELETE_BEFORE_UPLOAD` column is removed
3. **Original files preserved** - Source files in `migration/` remain unchanged

Use this script after completing validation (Step 3) to prepare your final upload files.

### Step 4: Icon Updates (Optional)

**Option A: Generate mutation file (manual execution in GraphQL playground):**
```bash
python3 scripts/get_icon_updater_graphQL_command.py <extracted_data_model_dir>

# Example
python3 scripts/get_icon_updater_graphQL_command.py output/Bootloader_Complete_Data_Model_20250925_162013
```

**Option B: Execute icon updates automatically:**
```bash
python3 scripts/execute_icon_updates.py <extracted_data_model_dir> [--yes]

# Example
python3 scripts/execute_icon_updates.py output/Bootloader_Complete_Data_Model_20250925_162013 --yes
```

**IMPORTANT**: Icon updates require a token from `app.doss.com` (not admin.doss.com):
1. Open https://app.doss.com in your browser
2. Open DevTools (F12) → Network tab
3. Look for any request to `api.doss.com/graphql`
4. Copy the Bearer token from the Authorization header
5. Set it: `export DOSS_AUTH_TOKEN="your_app_token_here"`

Both scripts:
- Read the extracted data model's `tables_and_fields_reference.csv`
- Match table names with `icon_updater/table_names_and_icons.csv`
- Generate/execute a GraphQL mutation for bulk icon updates

Output:
- `icon_update_mutation.txt` - GraphQL mutation saved for reference
- Console summary showing matched/updated tables

### CSV Download: Export Table Data

**Download single table as CSV:**
```bash
python3 scripts/download_table_data.py <table_id> [output_file] [max_rows]

# Example
python3 scripts/download_table_data.py 85b8aefc-54ac-484c-8e51-721cd5418dfe departments.csv
python3 scripts/download_table_data.py 85b8aefc-54ac-484c-8e51-721cd5418dfe departments.csv 100
```

This script:
- Downloads table rows using `paginatedTableRows` GraphQL query
- Includes Row ID as first column
- Fetches column names from schema automatically
- Handles automatic pagination (500 rows per batch)
- Supports all data types (TEXT, NUMBER, ENUM, ARRAY, LOOKUP, etc.)

**Download all tables in organization as CSV:**
```bash
python3 scripts/download_all_table_data.py <extracted_data_model_dir>

# Example - download all tables with default 2000 row limit per table
python3 scripts/download_all_table_data.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304

# Download specific tables with custom limits
python3 scripts/download_all_table_data.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --tables "SKUs:5000" "Orders:0"
```

This script:
- Downloads CSV data for all tables in an organization
- Creates an `all instance data/` subdirectory with all CSV files
- Default limit: 2000 rows per table (configurable)
- Automatically skips empty tables
- Detects and flags truncated tables (tables with more rows than downloaded)
- Generates comprehensive reports:
  - `extraction_report.csv` - Detailed per-table results
  - `extraction_summary.txt` - Overall statistics
  - `truncated_tables.csv` - List of tables that hit the row limit with re-download commands
- **Custom limits with `--tables` flag:**
  - Specify `TableName:MaxRows` for custom limits
  - Use `TableName:0` for unlimited rows
  - When `--tables` is used, **only** the specified tables are downloaded
  - Existing files are overwritten, allowing incremental downloads

**Use cases:**
- Initial bulk download: Run without flags to get 2000 rows from each table
- Incremental extraction: Use `--tables` to download specific tables with higher limits
- Full table extraction: Use `--tables "TableName:0"` for unlimited rows

### CSV Upload: Import Data to Tables

**Upload CSV data to a table:**
```bash
python3 scripts/upload_table_data.py <table_id> <csv_file>

# Example
python3 scripts/upload_table_data.py 01e7eccc-f88d-4cb6-b35c-6baaa9de2c9f Departments.csv
```

This script:
- Validates CSV file before upload
- Uses `uploadTableDataCsv` GraphQL mutation with multipart/form-data
- Server auto-generates Row IDs and indexed column values
- Server handles type conversion and LOOKUP resolution automatically
- Prompts for confirmation before uploading

### Workflow Extraction & Analysis

The workflow extraction feature allows you to extract and analyze DOSS workflows, actions, and steps to understand how workflows interact with your data model.

**Setup (first time):**
```bash
# Install workflow extraction dependencies
pip install -r requirements-workflow-extraction.txt

# Set authentication token
export DOSS_AUTH_TOKEN="your_admin_token_here"
```

**Extract all workflows and actions:**
```bash
python src/robopmo/workflow_extraction_scripts/scripts/extraction/extract_all_action_jsons.py <org_id>

# Example
python src/robopmo/workflow_extraction_scripts/scripts/extraction/extract_all_action_jsons.py b70991b4-e31d-4a19-b3bc-f62e58eb3653
```

This creates a timestamped directory (e.g., `action_jsons_20251009_134523/`) with:
- Individual JSON files for each action
- `extraction_report.md` - Summary statistics
- `action_index.json` - Index of all actions with metadata

**Build table dependency graph:**
```bash
python src/robopmo/workflow_extraction_scripts/scripts/postprocessing/build_table_graph.py <extraction_dir> \
  [--data-model <data_model_json>] \
  [--output-dir <output_dir>]

# Example
python src/robopmo/workflow_extraction_scripts/scripts/postprocessing/build_table_graph.py ./action_jsons_20251009_134523/ \
  --data-model Extracted_Orgs/MyOrg_Complete_Data_Model_20250101/complete_data_model.json
```

Output files:
- `table_graph_nodes.json` - All tables with workflow connections
- `table_graph_edges.json` - All workflow→table relationships
- `table_graph_summary.json` - Statistics
- `table_graph_pairs.csv` - Flat adjacency list

**Table impact analysis (what affects a specific table?):**
```bash
python src/robopmo/workflow_extraction_scripts/scripts/postprocessing/table_impact_report.py <extraction_dir> \
  --table <TABLE_ID_OR_SLUG> \
  [--field <FIELD_ID>] \
  [--data-model <data_model_json>] \
  [--json]

# Example - Find what workflows impact the "Orders" table
python src/robopmo/workflow_extraction_scripts/scripts/postprocessing/table_impact_report.py ./action_jsons_20251009_134523/ \
  --table "Table:orders" \
  --data-model Extracted_Orgs/MyOrg_Complete_Data_Model_20250101/complete_data_model.json
```

This shows:
- Direct impacts: workflows that write to or trigger on the target table
- Indirect impacts: upstream tables that cascade changes
- Which workflow/action/step creates each relationship

**Visualize workflow-table relationships:**
```bash
python src/robopmo/workflow_extraction_scripts/scripts/postprocessing/visualize_table_graph.py <extraction_dir> \
  [--output <output_path>] \
  [--data-model <data_model_json>] \
  [--include-read] \
  [--max-nodes <N>]

# Example
python src/robopmo/workflow_extraction_scripts/scripts/postprocessing/visualize_table_graph.py ./action_jsons_20251009_134523/ \
  --output workflow_table_network.png \
  --data-model Extracted_Orgs/MyOrg_Complete_Data_Model_20250101/complete_data_model.json \
  --max-nodes 30
```

Generates PNG network diagram with:
- Red edges: Write operations
- Orange edges: Trigger operations
- Blue edges: Read operations (if `--include-read` flag used)
- Action/step names on edges

**For complete documentation**, see:
- `docs/workflow_extraction/README.md` - Full feature documentation
- `docs/workflow_extraction/CLAUDE.md` - AI assistant guide for this feature

### Subgraph Visualization: Generate Focused PNG Diagrams

**Generate static PNG visualizations of specific subgraphs:**
```bash
python3 scripts/generate_subgraph_visualization.py <data_model_dir> --table <table_name> --mode <mode> [--depth <n|all>]

# Show all direct neighbors of "Orders" table
python3 scripts/generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Orders --mode neighbors

# Show 2 generations of upstream dependencies for "Products"
python3 scripts/generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Products --mode upstream --depth 2

# Show all downstream dependencies of "Users"
python3 scripts/generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Users --mode downstream --depth all

# Show entire connected component
python3 scripts/generate_subgraph_visualization.py Extracted_Orgs/MyOrg_Model_20250101 --table Orders --mode component
```

**Modes:**
- `neighbors` - Show all tables directly connected to target table (1-hop in any direction)
- `upstream` - Show tables that point TO target table (dependencies)
- `downstream` - Show tables that target points TO (dependents)
- `component` - Show entire connected component containing target table

**Options:**
- `--depth <n>` - Number of generations to traverse (default: 1)
- `--depth all` - Show all nodes in the direction
- `--output <file>` - Custom output path for PNG (optional)

**Output:**
- PNG file saved to `visualizations/` subdirectory in data model directory
- DOT file also generated for reference
- Target table highlighted in gold with thicker border
- Includes all three relationship types (LOOKUP, PARENT_CHILD, WORKSPACE)

### Enhanced Interactive HTML Visualizations

The interactive HTML visualization generated in Step 1 includes several optional enhancements available on separate feature branches:

**Feature Branch: `feature/html-details-panel`**
- **Details Panel**: Click any table node to view complete information in a right-side panel
  - All fields with types, required status, and IDs
  - Lookup targets and enum options
  - Copy-to-clipboard buttons for table and field IDs
  - Parent/child relationship information
  - Workspace relationships shown as green dotted edges

**Feature Branch: `feature/html-layout-persistence`**
- **Layout Persistence**: Save and restore your custom node arrangements
  - Auto-save node positions after dragging
  - Restore layout on next page load (stored in browser localStorage)
  - Save/Reset buttons in header
  - Persists zoom level and view position
  - Unique storage key per organization

**Feature Branch: `feature/html-keyboard-shortcuts`**
- **Keyboard Controls**: Efficient node visibility management
  - `H` - Hide selected node(s) and their edges
  - `Shift+H` - Hide entire connected component
  - `Esc` - Show all hidden nodes / reset selection
  - `?` - Toggle help box visibility
  - Visual help box with shortcuts reference
  - Status messages for feedback

**Feature Branch: `feature/html-visual-enhancements`**
- **Smart Highlighting**: Focus on relationships when nodes are selected
  - Selected node highlighted with gold border
  - Non-connected nodes fade to 15% opacity
  - Connected nodes stay visible at 70% opacity
  - Connected edges highlighted with increased width
  - Click empty space to reset highlighting

**Note:** These HTML enhancements are on separate feature branches for testing. Each can be merged independently after verification.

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
- `scripts/retrieve_complete_data_model.py` - Main script for extracting complete data models (Step 1)
- `scripts/generate_migration_templates.py` - Generates CSV templates for data migration (Step 2)
- `scripts/validate_migration.py` - Validates migration data before DOSS upload (Step 3)
- `scripts/prep_migration_for_upload.py` - Prepares migration files by removing type hints and markers (Step 3.5)
- `scripts/get_icon_updater_graphQL_command.py` - Generates GraphQL mutation for bulk icon updates (Step 4 - Option A)
- `scripts/execute_icon_updates.py` - Executes bulk icon updates against DOSS API (Step 4 - Option B)
- `scripts/download_table_data.py` - Downloads single table data as CSV
- `scripts/download_all_table_data.py` - Downloads all table data for an organization as CSV
- `scripts/upload_table_data.py` - Uploads CSV data to tables

**Core Modules (in src/):**
- `config.py` - Authentication and configuration management
- `doss_api.py` - GraphQL API client for DOSS platform (schema operations)
- `data_model.py` - Core data structures (Table, Column, Workspace, DataModel, Relationship)
- `schema_parser.py` - Parse RJSF schemas and column formats
- `data_discovery.py` - Discover tables, relationships, and workspaces
- `csv_generator.py` - Generate spec-compliant CSV output
- `enum_extractor.py` - Extract and analyze enum fields with allowed options
- `table_data_download.py` - Table data download API (row operations)
- `table_data_upload.py` - Table data upload API (CSV import)



### Relationship Detection
The system identifies table relationships by:
1. Scanning for columns with type "LOOKUP" or "ARRAY<LOOKUP>"
2. Extracting the referenced table ID from lookup definitions
3. Discovering parent-child relationships through getTable queries
4. Discovering workspace relationships through workspace view parsing
5. Building a directed graph of table dependencies
6. Color-coding visualizations (blue for top-level, peach for children)

### Authentication

**IMPORTANT: DOSS has two different API endpoints with separate authentication:**

1. **Admin API** (`https://api-admin.doss.com/graphql`)
   - Used for: Data model extraction, schema operations, table data download/upload
   - Token source: admin.doss.com (Network tab in DevTools)
   - Used by: `retrieve_complete_data_model.py`, `download_table_data.py`, `upload_table_data.py`

2. **Front-End API** (`https://api.doss.com/graphql`)
   - Used for: Icon updates and other front-end mutations
   - Token source: app.doss.com (Network tab in DevTools)
   - Used by: `execute_icon_updates.py`
   - **Note**: Tokens from admin.doss.com will NOT work for this endpoint

Scripts use the `DOSS_AUTH_TOKEN` from environment variables, `.env` file, or `config.json` in the root directory.
Set your token using one of these methods:
```bash
# Environment variable
export DOSS_AUTH_TOKEN="your_token_here"

# Or create .env file
echo 'DOSS_AUTH_TOKEN="your_token_here"' > .env

# Or create config.json
echo '{"DOSS_AUTH_TOKEN": "your_token_here"}' > config.json
```

**Getting the correct token:**
- For data extraction: Use token from admin.doss.com
- For icon updates: Use token from app.doss.com (look for requests to api.doss.com/graphql) 


## Development Notes

- Python 3.9+ with standard library only (no pip dependencies required)
- Interactive visualizations use embedded vis.js library (CDN loaded)
- Graphviz required only for PNG generation (optional)
- Special characters in table names are automatically sanitized
- Scripts handle organization names with spaces and special characters